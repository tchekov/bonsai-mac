"""llama-swap's config, the server's log, starting and stopping it."""
import shlex
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

from helpers import IsolatedTest

from bonsai import config as cfg
from bonsai import preflight, proc, runners, server
from bonsai.config import Settings
from bonsai.models import FILES, make_profile


class SwapConfigTests(IsolatedTest):
    def setUp(self):
        super().setUp()
        self.s = Settings.load()
        self.s.llama_server, self.s.prismml_server = "/opt/My Tools/llama-server", "/p/llama-server"
        for name, value in (("find_model", lambda s, key: Path("/models") / FILES[key].name),
                            ("find_llama_server", lambda s, runtime="upstream": Path(
                                s.prismml_server if runtime == "prismml" else s.llama_server))):
            p = mock.patch.object(cfg, name, side_effect=value)
            p.start()
            self.addCleanup(p.stop)

    def argv(self, profile) -> list[str]:
        """The command llama-swap runs for it."""
        text = server.swap_config(self.s, [profile])
        return shlex.split(text.split("cmd: |\n", 1)[1].splitlines()[0])

    def value(self, argv, flag) -> str:
        self.assertEqual(argv.count(flag), 1, flag)
        return argv[argv.index(flag) + 1]

    def test_every_models_profiles_with_their_file_and_server(self):
        text = server.swap_config(self.s, self.s.every_profile())
        for p in self.s.every_profile():
            self.assertIn(f"  {p.model_id}:\n", text)
        self.assertIn("ttl: 3600", text)
        self.assertIn("logToStdout: both", text)        # why a model process ended is only in its own output
        for p, exe in ((self.s.profile("fast"), "/p/llama-server"),
                       (self.s.profile("fast", "qwen-35b"), "/opt/My Tools/llama-server"),
                       (make_profile("q2", {"file": "bonsai"}), "/opt/My Tools/llama-server")):
            argv = self.argv(p)
            self.assertEqual((argv[0], self.value(argv, "-m")), (exe, f"/models/{p.gguf.name}"))
            self.assertEqual((self.value(argv, "--host"), self.value(argv, "--port")), ("127.0.0.1", "${PORT}"))

    def test_bonsais_flags(self):
        argv = self.argv(self.s.profile("fast"))
        for flag, want in (("-c", "49152"), ("-ctk", "f16"), ("-ctv", "f16"), ("-ub", "256"), ("--temp", "1"), ("--top-p", "0.95"),
                           ("--top-k", "20"), ("--min-p", "0"), ("--reasoning-effort", "medium"), ("--reasoning-budget", "2048"),
                           ("--reasoning-budget-message", "Enough planning. Produce the final answer now."),
                           ("--chat-template-file", str(server.template_copy("bonsai"))),
                           # the prompt cache and 32 context checkpoints took 7-11 GB of swap on a 16 GB Mac
                           ("--cache-ram", "0"), ("--ctx-checkpoints", "6")):
            self.assertEqual(self.value(argv, flag), want, flag)

    def test_qwens_flags(self):
        """Its n-gram table stays on the CPU, and it knows other effort levels than Bonsai."""
        argv = self.argv(self.s.profile("fast", "qwen-35b"))
        for flag, want in (("-ot", "per_layer_token_embd=CPU"), ("--load-mode", "mmap"), ("--lazy-mode", "on"),
                           ("--reasoning-effort", "high"), ("-ctk", "q4_0"), ("--min-p", "0.01")):
            self.assertEqual(self.value(argv, flag), want, flag)
        self.assertNotIn("--chat-template-file", argv)
        self.assertNotIn("--n-cpu-moe", argv)
        self.assertEqual(self.value(self.argv(self.s.profile("long", "qwen-35b")), "--n-cpu-moe"), "14")

    def test_server_args_come_last_and_switches_go_into_the_environment(self):
        p = make_profile("x", {"kv": "q4_0", "server_args": "LLAMA_ATTN_ROT_DISABLE=1 -ctv f16"})
        self.assertEqual(self.argv(p)[-2:], ["-ctv", "f16"])
        text = server.swap_config(self.s, [self.s.profile("lite"), p, self.s.profile("long")])
        self.assertEqual(text.count("env:"), 1)
        self.assertIn('    env:\n      - "LLAMA_ATTN_ROT_DISABLE=1"', text.split("  bonsai-x:\n")[1].split("  bonsai-long:")[0])

    def test_requests_need_the_api_key(self):
        text = server.swap_config(self.s, self.s.every_profile())
        key = server.api_key()
        self.assertRegex(key, r"^sk-bonsai-[0-9a-f]{48}$")
        self.assertIn(f'apiKeys: ["{key}"]', text)
        self.assertEqual(server.api_key(), key)                     # made once, then kept
        self.assertEqual(server.api_key_file().stat().st_mode & 0o777, 0o600)
        self.assertEqual(server._request(self.s, "/running").get_header("Authorization"), f"Bearer {key}")
        # the model process's own port needs it too: it reads the same file
        self.assertEqual(text.count(f"--api-key-file {server.api_key_file()} "), len(self.s.every_profile()))
        # and nobody with the key can read another project's requests afterwards
        self.assertIn("captureBuffer: 0", text)


class AvailableTests(IsolatedTest):
    """Which profiles can run here, and what to do about the others."""

    def setUp(self):
        super().setUp()
        self.s = Settings.load()
        self.exe = self.tmp / "llama-server"
        self.version("12720 (33aeb17)")
        self.addCleanup(server.llama_build.cache_clear)

    def version(self, text: str):
        self.exe.write_text(f"#!/bin/sh\necho 'version: {text}' >&2\n")
        self.exe.chmod(0o755)
        self.s.llama_server = self.s.llama_swap = str(self.exe)
        server.llama_build.cache_clear()

    def test_the_fix_is_named(self):
        fast = self.s.profile("fast")
        self.assertRegex(server.unavailable(self.s, fast), "PrismML's llama.cpp; run `bonsai setup`$")
        self.assertIn("run `bonsai setup --download bonsai-pq2`",             # a file a suite names
                      server.unavailable(self.s, make_profile("x", {"file": "bonsai-pq2"})))
        self.assertIn("not found; run `bonsai setup --model qwen-35b`",
                      server.unavailable(self.s, self.s.profile("fast", "qwen-35b")))

    def test_an_old_llama_cpp_is_named(self):
        qwen = self.s.profile("fast", "qwen-35b")
        with mock.patch.object(cfg, "find_model", return_value=Path("/m.gguf")):
            self.assertRegex(server.unavailable(self.s, qwen), "build 12969 or later, this .* 12720; run `brew upgrade llama.cpp`")
            self.assertEqual(server.unavailable(self.s, self.s.profile("fast", "glimmer")), "")       # no minimum
            self.version("1.1.1 (build 12977, commit 1579b0254)")
            self.assertEqual(server.unavailable(self.s, qwen), "")

    def test_the_others_are_served(self):
        self.s.profiles["bonsai"]["q2"] = make_profile("q2", {"file": "bonsai"})
        with mock.patch.object(cfg, "find_model", return_value=Path("/m.gguf")):
            with self.assertRaisesRegex(server.ServerError, "PrismML"):
                server.prepare(self.s, self.s.profile("fast"))              # pinned to one that can't run here
            command = server.prepare(self.s)
        self.assertEqual(command, [str(self.exe), "-config", str(server.swap_config_file()), "-listen", "127.0.0.1:1235"])
        text = server.swap_config_file().read_text()
        self.assertEqual(server.swap_config_file().stat().st_mode & 0o777, 0o600)
        self.assertIn("bonsai-q2:", text)
        self.assertNotIn("bonsai-fast:", text)

    def test_a_run_stops_before_the_server_if_its_file_is_missing(self):
        with mock.patch.object(server, "is_up", return_value=False), \
                mock.patch.object(server, "start_detached", side_effect=AssertionError("started the server")), \
                self.assertRaises(SystemExit) as stopped:
            self.capture(preflight.ensure_server, self.s, self.s.profile("fast", "qwen-35b"))
        self.assertEqual(stopped.exception.code, 1)


class VersionTests(unittest.TestCase):
    def test_every_form(self):
        for text, want in (("version: 12720 (33aeb17)\nbuilt with clang", (12720, "33aeb17")),
                           ("version: 1.1.1 (build 12977, commit 1579b0254)", (12977, "1579b0254")),      # Homebrew's
                           ("version: b12368 (build 12368, commit cefef7c9d)", (12368, "cefef7c9d")),     # PrismML's
                           ("version: 1 (33aeb17)", (None, "33aeb17")),       # a placeholder of some bundled builds
                           ("version: 0 (unknown)", (None, "")), ("llama-server: unknown flag", (None, ""))):
            self.assertEqual(server.parse_llama_version(text), want, text)


class LogTests(IsolatedTest):
    def test_log_is_trimmed_not_endless(self):
        log = self.tmp / "server.log"
        log.write_bytes(b"x" * 100)
        self.assertFalse(server.trim_log(log, limit=200))
        with open(log, "ab") as writer:                       # the server keeps appending
            writer.write(b"y" * 200)
            writer.flush()
            self.assertTrue(server.trim_log(log, limit=200))
            writer.write(b"after\n")
        self.assertEqual(log.read_bytes(), b"after\n")
        self.assertEqual(len((self.tmp / "server.log.1").read_bytes()), 300)
        log.write_bytes(b"z" * 300)
        server.trim_log(log, limit=200)                        # one old log is kept, not more
        self.assertEqual((self.tmp / "server.log.1").read_bytes(), b"z" * 300)
        self.assertEqual(sorted(p.name for p in self.tmp.glob("server.log*")), ["server.log", "server.log.1"])

    def test_log_tail_skips_the_repeats(self):
        server.log_file().parent.mkdir(parents=True, exist_ok=True)
        server.log_file().write_text(
            "srv load_model: failed to allocate 11.2 GiB on Metal\n"
            + "[WARN] non-200 response, recording partial metrics: status=500\n"
              "[WARN] group: starting bonsai-long failed: upstream command exited prematurely\n" * 5
            + "[INFO] performance: periodic check, checking which monitors are needed\n")
        self.assertEqual(server.log_tail(), [
            "srv load_model: failed to allocate 11.2 GiB on Metal",
            "[WARN] group: starting bonsai-long failed: upstream command exited prematurely"])


class StartStopTests(IsolatedTest):
    def setUp(self):
        super().setUp()
        self.s = Settings.load()

    def test_asking_the_server_makes_no_key(self):
        self.s.port = 1
        self.assertFalse(server.is_up(self.s, timeout=0.2))
        self.assertFalse(server.api_key_file().exists())

    def test_another_program_on_the_port_is_not_the_server(self):
        for answer, up in (({"data": []}, True), ({"error": "no"}, False), ("<html>", False), (None, False), ([1], False)):
            with mock.patch.object(server, "call", return_value=answer):
                self.assertIs(server.is_up(self.s), up, answer)

    def start(self, code: str, listening=()):
        with mock.patch.object(server, "prepare", return_value=[sys.executable, "-c", code]), \
                mock.patch.object(server, "is_up", return_value=False), \
                mock.patch.object(proc, "listening", return_value=list(listening)), \
                mock.patch.object(server, "process_name", return_value="node"), \
                self.assertRaises(server.ServerError) as caught:
            server.start_detached(self.s, wait=0.5 if "sleep" in code else 20)
        return str(caught.exception)

    def test_a_taken_port_is_named_with_its_program(self):
        self.assertIn("port 1235 is taken by node (pid 77)", self.start("raise SystemExit(1)", [77]))
        self.assertIn("exited with code 1; see", self.start("raise SystemExit(1)"))

    def test_a_server_that_never_answers_is_ended(self):
        children, popen = [], subprocess.Popen
        with mock.patch.object(server.subprocess, "Popen", side_effect=lambda *a, **kw: children.append(popen(*a, **kw)) or children[0]):
            self.assertIn("did not answer", self.start("import time; time.sleep(60)"))
        self.assertLess(children[0].wait(timeout=10), 0)            # or the next start would find its port taken

    def test_model_processes_are_found_by_bonsais_alias(self):
        ps = ("  111  12000000 /opt/homebrew/bin/llama-server -m /m.gguf --port 10002 --alias bonsai-long -c 98304\n"
              "  222    500000 /usr/bin/python3 something --alias bonsai-long\n"
              "  333   9000000 /opt/homebrew/bin/llama-server -m other.gguf --alias someone-else\n")
        with mock.patch.object(server.subprocess, "run", return_value=mock.Mock(stdout=ps, returncode=0)) as run:
            found = server.model_processes()
        self.assertEqual([(pid, round(gb, 1), name) for pid, gb, name in found], [(111, 11.4, "bonsai-long")])
        self.assertIn("ww", run.call_args.args[0][1])       # else macOS cuts the line before the alias

    def test_stop_signals_only_its_own_programs(self):
        names = {101: "llama-swap", 102: "llama-server", 103: "node", 105: "bash"}
        killed = []
        with mock.patch.object(server, "is_up", return_value=False), \
                mock.patch.object(proc, "listening", return_value=[101, 103]), \
                mock.patch.object(server, "model_processes", return_value=[(102, 11.4, "bonsai-long")]), \
                mock.patch.object(server, "_read_pidinfo", return_value={"pid": 105}), \
                mock.patch.object(proc, "pid_alive", side_effect=lambda pid, noted=0: not killed), \
                mock.patch.object(server, "process_name", side_effect=lambda p: names.get(p, "")), \
                mock.patch.object(server.os, "kill", side_effect=lambda p, sig: killed.append(p)):
            self.assertTrue(server.stop(self.s, timeout=0))
        self.assertEqual(sorted(set(killed)), [101, 102])   # not node on its port, nor the pid file's reused 105


class ReinstallTests(IsolatedTest):
    """Reinstalling bonsai deleted the chat template the running server's config pointed at."""

    def test_the_server_uses_a_copy_of_the_template(self):
        s, model = Settings.load(), self.tmp / "m.gguf"
        exe = self.tmp / "llama-server"
        for f in (model, exe):
            f.write_text("#!/bin/sh\n")
            f.chmod(0o755)
        s.llama_server = s.llama_swap = s.prismml_server = str(exe)
        with mock.patch.object(cfg, "find_model", return_value=model):
            server.prepare(s)
        copy = server.template_copy("bonsai")
        self.assertIn(f"--chat-template-file {copy}", server.swap_config_file().read_text())
        self.assertEqual(copy.read_bytes(), cfg.package_data("chat_template.jinja").read_bytes())
        self.assertEqual(server.missing_files(), [])
        copy.unlink()                                          # e.g. bonsai reinstalled the old way
        model.unlink()
        self.assertEqual(server.missing_files(), [str(model), str(copy)])

    def test_a_running_server_with_missing_files_is_restarted(self):
        s = Settings.load()
        with mock.patch.object(server, "is_up", return_value=True), \
                mock.patch.object(server, "current_mode", return_value="all"), \
                mock.patch.object(server, "missing_files", return_value=["/gone/chat_template.jinja"]), \
                mock.patch.object(server, "unavailable", return_value=""), \
                mock.patch.object(server, "served_models", return_value=[]), \
                mock.patch.object(runners, "running_tasks", return_value=[]), \
                mock.patch.object(server, "stop") as stop, mock.patch.object(server, "start_detached") as start:
            rc, out = self.capture(preflight.ensure_server, s, s.profile("long"), load=False)
        stop.assert_called_once()
        start.assert_called_once()
        self.assertIn("with the current files", out)
        with mock.patch.object(server, "is_up", return_value=True), \
                mock.patch.object(server, "current_mode", return_value="all"), \
                mock.patch.object(server, "missing_files", return_value=["/gone/chat_template.jinja"]), \
                mock.patch.object(runners, "running_tasks", return_value=[{"project": "/p", "local": True}]), \
                mock.patch.object(server, "unavailable", return_value=""), \
                mock.patch.object(server, "stop") as stop:
            with self.assertRaises(SystemExit):
                self.capture(preflight.ensure_server, s, s.profile("long"), load=False)
        stop.assert_not_called()                               # a run depends on it: only say so


class SecretScanTests(unittest.TestCase):
    def test_patterns(self):
        from bonsai.secretscan import scan_text
        text = "\n".join([
            "nothing here",
            "-----BEGIN RSA " + "PRIVATE KEY-----",
            "aws AKIA" + "ABCDEFGHIJKLMNOP",
            "token gh" + "p_" + "a" * 36,
            "the word sk-learn is fine",
        ])
        kinds = {kind for _, kind in scan_text(text)}
        self.assertEqual(kinds, {"private key", "AWS access key", "GitHub token"})

    def test_more_formats(self):
        from bonsai.secretscan import scan_text
        samples = {
            "PGP private key": "-----BEGIN PGP " + "PRIVATE KEY BLOCK-----",
            "AWS secret key": "aws_secret_access_key = " + "wJalrXUtnFEMI/K7MDENG/bPxRfiCY" + "EXAMPLEKEY",
            "GitLab token": "glpat-" + "x" * 20,
            "Stripe live key": "sk_live_" + "4" * 24,
            "Slack webhook": "https://hooks.slack.com/services/" + "T000/B000/" + "x" * 24,
        }
        for kind, line in samples.items():
            self.assertEqual([k for _, k in scan_text(line)], [kind], line)
        self.assertEqual(scan_text("sk_test_" + "4" * 24 + " and glpat- short"), [])
