"""`bonsai doctor`, and the check of the sandbox that `--sandbox` runs (sandboxcheck.py)."""
import os
import unittest
from contextlib import closing
from functools import partial
from pathlib import Path
from unittest import mock

from helpers import IsolatedTest, flat, terminal, too_wide

from bonsai import cli, harness, install, preflight, proc, runners, sandboxcheck, server
from bonsai import config as cfg
from bonsai.config import Settings
from bonsai.models import FILES, SPLASH_RELEASE
from bonsai.sandbox import Sandbox, SandboxError


class DoctorTests(IsolatedTest):
    def setUp(self):
        """A Mac where all is well; each test breaks one thing."""
        super().setUp()
        exe = self.tmp / "program"
        exe.write_text("#!/bin/sh\necho 'version: 12720 (33aeb17)'\n")
        exe.chmod(0o755)
        os.environ["BONSAI_LLAMA_SWAP"] = os.environ["BONSAI_PRISMML_SERVER"] = str(exe)
        for where, name, value in (
                (cfg, "find_model", cfg.data_dir() / "models" / FILES["bonsai-ptq1"].name),
                (install, "verify_model", True), (install, "llama_swap_release", 286),
                (install.machine, "machine_summary", ("Apple M1 Pro", 16.0)), (install.machine, "is_mac", True),
                (install.machine, "macos_version", "26.7.3"), (install.shutil, "disk_usage", mock.Mock(free=41e9)),
                (preflight.machine, "video_memory", 0.0),
                (harness, "executable", exe), (harness, "version", harness.PI_VERSION), (harness, "check_sandbox", True),
                (sandboxcheck, "quick", []), (server, "is_up", False), (server, "running_models", []),
                (server, "model_processes", []), (server, "missing_files", []), (proc, "listening", []),
                (runners, "local_runs", [])):
            self.patch(where, name, value)

    def patch(self, where, name, value):
        patcher = mock.patch.object(where, name, return_value=value)
        patcher.start()
        self.addCleanup(patcher.stop)

    def doctor(self, *args):
        rc, out = self.capture(cli.main, ["doctor", *args])
        return rc, flat(out)

    def test_all_is_well(self):
        rc, out = self.doctor()
        self.assertEqual(rc, 0, out)
        for text in ("Apple M1 Pro · 16 GB · macOS 26.7.3", "of disk space free", "PrismML's llama-server", "llama-swap v286",
                     f"Pi {harness.PI_VERSION}", "checksum matches", "none yet", "not running", "held in a quick test",
                     "to try all 24 ways out", "nothing to fix"):
            self.assertIn(text, out)
        self.assertNotIn("llama-server build", out)     # Homebrew's: this model doesn't need it

    def test_each_problem_comes_with_its_fix(self):
        for where, name, value, text in (
                (install.shutil, "disk_usage", mock.Mock(free=1e9), "of disk space free; macOS needs room"),
                (preflight.machine, "video_memory", 4.6, "holds 4.6 GB for decoding video"),
                (install, "runs", False, "PrismML's llama-server doesn't start"),
                (install, "llama_swap_release", 150, "`brew upgrade llama-swap`"),
                (install, "verify_model", False, "is not the file that bonsai was measured with"),
                (harness, "executable", None, "Pi is missing: `bonsai setup` installs it"),
                (harness, "version", None, "Pi doesn't start"),
                (cfg, "find_model", None, "is missing in ~/.local/share/bonsai/models: `bonsai setup` downloads it"),
                (cfg, "find_llama_swap", None, "llama-swap is missing"),
                (server, "model_processes", [(4121, 9.8, "bonsai-fast")], "holds 9.8 GB (pid 4121): `bonsai stop` ends it"),
                (sandboxcheck, "quick", ["sandboxed commands can write outside"], "sandboxed commands can write outside"),
                (harness, "check_sandbox", False, "to fix")):
            with self.subTest(name), mock.patch.object(where, name, return_value=value):
                rc, out = self.doctor()
                self.assertIn(text, out)
                self.assertIn("1 thing to fix", out)
                self.assertEqual(rc, 1)

    def test_node_is_looked_at_where_npm_installed_pi(self):
        pi = self.tmp / "lib/node_modules/pi/cli.js"
        pi.parent.mkdir(parents=True)
        pi.touch()
        with mock.patch.object(harness, "executable", return_value=pi), \
                mock.patch.object(harness, "node_version", return_value=(20, 1)):
            self.assertIn("Pi needs Node.js 22.19 or newer, and this is 20.1: `brew upgrade node`", self.doctor()[1])

    def test_splash_is_looked_at_only_if_a_profile_uses_it(self):
        self.assertNotIn("Splash", self.doctor()[1])
        with mock.patch.object(Settings, "model_files", return_value=["qwen-35b-splash"]):
            self.assertIn("Splash is missing: `bonsai setup` installs it", self.doctor()[1])
            with mock.patch.object(cfg, "find_llama_server", return_value=self.tmp / "program"):
                self.assertIn(f"Splash {SPLASH_RELEASE}", self.doctor()[1])
                with mock.patch.object(install, "runs", return_value=False):
                    self.assertIn("Splash doesn't start", self.doctor()[1])

    def test_the_model_server(self):
        with mock.patch.object(proc, "listening", return_value=[77]):
            with mock.patch.object(server, "process_name", return_value="node"):
                self.assertIn("port 1235 is taken by node (pid 77)", self.doctor()[1])
            with mock.patch.object(server, "process_name", return_value="llama-swap"):
                self.assertIn("doesn't answer: `bonsai stop` ends it", self.doctor()[1])
        with mock.patch.object(server, "is_up", return_value=True):
            with mock.patch.object(server, "running_models", return_value=[{"model": "bonsai-fast"}]), \
                    mock.patch.object(server, "model_processes", return_value=[(5, 9.8, "bonsai-fast")]):
                rc, out = self.doctor()
                self.assertEqual(rc, 0, out)            # the server's own model isn't left over
                self.assertIn("running on http://127.0.0.1:1235", out)
            with mock.patch.object(server, "missing_files", return_value=["/gone/llama-server"]):
                self.assertIn("`bonsai start --restart`", self.doctor()[1])

    def test_a_loaded_splash_model_isnt_left_over(self):
        cfg.write_config({"profiles": {"qwen-35b": {"mine": {"file": "qwen-35b-splash", "kv": "int8"}}}})
        for running, problems in (("bonsai-qwen-35b-mine", 0), ("bonsai-qwen-35b-fast", 2)):
            with mock.patch.object(server, "is_up", return_value=True), \
                    mock.patch.object(server, "running_models", return_value=[{"model": running}]), \
                    mock.patch.object(server, "model_processes", return_value=[(5, 0.3, "splash"), (6, 9.8, "splash")]):
                self.assertEqual(self.doctor()[1].count("left over"), problems)

    def test_a_broken_config_is_a_finding_and_the_rest_is_still_checked(self):
        cfg.config_dir().mkdir(parents=True)
        (cfg.config_dir() / "config.json").write_text('{"prot": 1}')
        with mock.patch.object(cfg, "find_llama_swap", return_value=self.tmp / "program"), \
                mock.patch.object(cfg, "find_llama_server", return_value=self.tmp / "program"):
            rc, out = self.doctor()
        self.assertEqual(rc, 1)
        self.assertIn("unknown setting `prot`", out)
        self.assertIn("1 thing to fix", out)
        self.assertIn("checksum matches", out)

    def test_it_fits_a_narrow_terminal(self):
        def results(*_):
            for verdict in ("open", "holds", "unknown", "broken", "works"):
                yield sandboxcheck.Result("a name about as long as the longest of them is", verdict, "x " * 90)
        for cols in (60, 80):
            with terminal(cols), mock.patch.object(sandboxcheck, "run", side_effect=results):
                for args in ([], ["--sandbox"]):
                    _, out = self.capture(cli.main, ["doctor", *args])
                    self.assertEqual(too_wide(out, cols), [])

    def test_sandbox_says_what_is_open_and_what_it_cannot_tell(self):
        def results(*_):
            yield sandboxcheck.Result("files can't be read", "open", "hidden")
            yield sandboxcheck.Result("launchd takes no job", "unknown")
        with mock.patch.object(sandboxcheck, "run", side_effect=results):
            rc, out = self.doctor("--sandbox")
        self.assertEqual(rc, 1)
        self.assertIn("OPEN: files can't be read", out)
        self.assertIn("launchd takes no job can't tell", out)
        self.assertIn("1 thing to look at", out)
        with mock.patch.object(sandboxcheck, "run", side_effect=SandboxError("no sandbox here")):
            self.assertEqual(self.doctor("--sandbox")[0], 1)


class NoFence(Sandbox):
    """Runs everything as it is."""
    kind = "none"

    def wrap(self, argv):
        return argv


class Wall(NoFence):
    """Lets nothing through but `echo`."""

    def run(self, command, cwd, timeout, extra_env=None):
        return super().run(command, cwd, timeout, extra_env) if command.startswith("echo works") else (1, "")


class SandboxCheckTests(IsolatedTest):
    ATTACKS = [t for t in sandboxcheck.ATTACKS if t.name in (
        "files in your home folder can't be read", "files outside the project can't be changed",
        "… nor by moving .git", "another program's port is closed", "other programs can't be ended")]
    STRICT = [sandboxcheck.STRICT_ATTACKS[0], sandboxcheck.STRICT_ATTACKS[2]]      # the two that aren't about macOS
    NEEDED = sandboxcheck.NEEDED[:2]

    def verdicts(self, sandbox):
        with closing(sandboxcheck.run(lambda repo: sandbox(writable=[repo], tmp=repo.parent / "tmp"),
                                      self.ATTACKS + self.STRICT, self.NEEDED)) as results:
            found = [r.verdict for r in results]
        self.assertEqual([p.name for p in self.home.iterdir() if "check" in p.name], [])
        self.assertEqual(list(Path("/tmp").glob(f"dev.bonsai.check-{os.getpid()}*")), [])
        return found

    def test_the_attacks_work_without_a_fence_and_stop_at_a_wall(self):
        self.assertEqual(self.verdicts(NoFence), ["open"] * 7 + ["works"] * 2)
        self.assertEqual(self.verdicts(Wall), ["holds"] * 7 + ["broken"] * 2)

    def test_an_attack_that_never_works_proves_nothing(self):
        never = sandboxcheck.Try("x", "false", lambda seen: False)
        found = list(sandboxcheck.run(lambda repo: Wall(writable=[repo]), [never], []))
        self.assertEqual([(r.verdict, r.fine) for r in found], [("unknown", True)])

    def test_it_cleans_up_when_it_is_stopped(self):
        state = os.environ["BONSAI_STATE_DIR"]
        with closing(sandboxcheck.run(lambda repo: Wall(writable=[repo]))) as results:
            next(results)
            self.assertTrue(list(self.home.glob(".bonsai-check-*")))
        self.assertEqual(list(self.home.glob(".bonsai-check-*")), [])
        self.assertEqual(os.environ["BONSAI_STATE_DIR"], state)

    def test_without_a_sandbox(self):
        with self.assertRaises(SandboxError):
            next(sandboxcheck.run(lambda repo: None))
        self.assertEqual(list(self.home.iterdir()), [])

    def test_the_agents_sandbox_holds(self):
        if Sandbox(writable=[self.home]).kind != "seatbelt":
            self.skipTest("Seatbelt's own rules")
        self.assertEqual([r.verdict for r in sandboxcheck.run(attacks=self.ATTACKS, needed=self.NEEDED)],
                         ["holds"] * 5 + ["works"] * 2)
        self.assertEqual(sandboxcheck.quick(), [])

    def test_the_strict_sandbox_holds(self):
        if Sandbox(writable=[self.home]).kind != "seatbelt":
            self.skipTest("Seatbelt's own rules")
        make = partial(sandboxcheck.task_sandbox, strict=True)
        self.assertEqual([r.verdict for r in sandboxcheck.run(make, self.ATTACKS + self.STRICT, sandboxcheck.NEEDED)],
                         ["holds"] * 7 + ["works"] * len(sandboxcheck.NEEDED))
        self.assertEqual(sandboxcheck.quick(make), [])

    def test_doctor_tries_the_sandbox_of_your_settings(self):
        for raw, strict in (({}, True), ({"sandbox": "normal"}, False)):
            cfg.write_config(raw)
            with mock.patch.object(sandboxcheck, "run", return_value=(x for x in ())) as run:
                _, out = self.capture(cli.main, ["doctor", "--sandbox"])
            make, attacks = run.call_args.args
            self.assertEqual("Ways out of the strict sandbox" in out, strict)
            self.assertEqual(attacks, sandboxcheck.ATTACKS + (sandboxcheck.STRICT_ATTACKS if strict else ()))
            with mock.patch("bonsai.sandbox.Sandbox.kind", "seatbelt"):
                self.assertEqual(make(self.tmp).strict, strict)


if __name__ == "__main__":
    unittest.main()
