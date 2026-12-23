import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from helpers import FAKE_PI, IsolatedTest, flat

import bonsai_evals.authoring  # noqa: F401
import bonsai_evals.clean  # noqa: F401
import bonsai_evals.collection  # noqa: F401
import bonsai_evals.listing  # noqa: F401
import bonsai_evals.report  # noqa: F401
import bonsai_evals.run  # noqa: F401
import bonsai_evals as evals
from bonsai import cloud, harness, preflight
from bonsai.config import Settings
from bonsai.sandbox import Sandbox


def run_plain(self, command, cwd, timeout, extra_env=None):
    """Stand-in for Sandbox.run in tests that are not about the sandbox itself."""
    res = subprocess.run(command, shell=True, cwd=cwd, env=dict(os.environ, **(extra_env or {})),
                         capture_output=True, text=True, timeout=timeout)
    return res.returncode, res.stdout + res.stderr


class _EvalBase(IsolatedTest):
    def setUp(self):
        super().setUp()
        src = self.tmp / "src"
        src.mkdir()
        git = ["git", "-C", str(src), "-c", "user.email=t@t", "-c", "user.name=t"]
        subprocess.run(["git", "init", "-q", str(src)], check=True)
        (src / "README").write_text("base\n")
        subprocess.run(git + ["add", "-A"], check=True)
        subprocess.run(git + ["commit", "-qm", "base"], check=True)
        commit = subprocess.run(git + ["rev-parse", "--short", "HEAD"], capture_output=True,
                                text=True).stdout.strip()
        self.root = self.tmp / "evals"
        problem = self.root / "problems" / "hello"
        problem.mkdir(parents=True)
        (self.root / "runs").mkdir()
        (problem / "PROMPT.md").write_text("Write hello.txt\n")
        (problem / "problem.json").write_text(json.dumps({
            "description": "test", "repo": str(src), "commit": commit, "allowed_files": ["hello.txt"],
            "checks": [{"name": "has hello", "run": "grep -q hello hello.txt"},
                       {"name": "problem dir visible",
                        "run": "test -f \"$PROBLEM_DIR/PROMPT.md\""}],
        }))
        bin_dir = self.tmp / "bin"
        bin_dir.mkdir()
        (bin_dir / "pi").symlink_to(FAKE_PI)
        FAKE_PI.chmod(0o755)
        self._path = os.environ["PATH"]
        os.environ["PATH"] = f"{bin_dir}:{self._path}"
        self.script = self.home / ".fake-pi" / "script.json"
        self.script.parent.mkdir()
        self.script.write_text(json.dumps([{
            "shell": [f"echo hello > hello.txt && echo {self.home}/secret > notes.txt"],
            "turns": [{"text": f"wrote {self.home}/x", "total": 900, "input": 800}],
        }]))
        fence = SimpleNamespace(kind="seatbelt", wrap=lambda argv: argv)      # no sandbox around the fake
        for p in (mock.patch.object(preflight, "ensure_server"),
                  mock.patch.object(harness, "sandbox_for", return_value=fence),
                  mock.patch.object(harness.server, "api_key", return_value="sk-test"),
                  mock.patch.object(Sandbox, "verify", return_value=[]),
                  mock.patch.object(Sandbox, "kind", new_callable=mock.PropertyMock, return_value="test"),
                  mock.patch.object(Sandbox, "run", run_plain)):
            p.start()
            self.addCleanup(p.stop)

    def tearDown(self):
        os.environ["PATH"] = self._path
        super().tearDown()


class EvalTests(_EvalBase):
    def test_single_run_collects_scrubbed_artifacts(self):
        rc, out = self.capture(evals.run.run, self.root, "hello", Settings.load(), mode="single")
        self.assertEqual(rc, 0, out)
        rdir = next((self.root / "runs").iterdir())
        info = json.loads((rdir / "run.json").read_text())
        self.assertEqual(info["status"], "complete")
        self.assertEqual(info["changed_files"], ["hello.txt", "notes.txt"])
        self.assertEqual(info["outside_allowed"], ["notes.txt"])
        self.assertTrue(all(c["passed"] for c in info["checks"]))
        self.assertEqual(info["metrics"]["sessions"], 1)
        self.assertEqual(info["metrics"]["context_full"], 0)
        self.assertGreaterEqual(info["metrics"]["startup_seconds"], 0)
        self.assertEqual(info["hidden_access"], [])
        patch = (rdir / "changes.patch").read_text()
        self.assertIn("+hello", patch)
        self.assertIn("~/secret", patch)              # $HOME scrubbed
        self.assertNotIn(str(self.home), patch)
        self.assertNotIn(str(self.home), (rdir / "logs/iter-01.jsonl").read_text())
        report = (rdir / "report.md").read_text()
        self.assertIn("| has hello | pass |", report)
        self.assertNotIn("ended at full context", report)   # single mode: compaction is the measurement
        self.assertIn("outside the allowed files", report)
        # the working copy keeps its own history for the agent's commits
        log = subprocess.run(["git", "-C", str(rdir / "repo"), "log", "--format=%s"], capture_output=True,
                             text=True).stdout
        self.assertIn("eval: final working tree", log)

        # list / resolve
        rc, out = self.capture(evals.listing.list_runs, self.root, Settings.load())
        self.assertIn("2/2 pass", out)
        self.assertEqual(evals.collection.resolve_run(self.root, "single"), rdir)

    def test_report_all_writes_missing_reports(self):
        rc, out = self.capture(evals.run.run, self.root, "hello", Settings.load(), mode="single")
        self.assertEqual(rc, 0, out)
        done = next((self.root / "runs").iterdir())
        live = self.root / "runs" / "2026-01-01-hello-multi-long"     # status running: left alone
        live.mkdir()
        (live / "run.json").write_text(json.dumps({"id": live.name, "problem": "hello", "status": "running",
                                                   "pid": os.getpid()}))   # its process lives
        bad = self.root / "runs" / "2026-01-02-hello-broken"
        bad.mkdir()
        (bad / "run.json").write_text("{not json")

        rc, out = self.capture(evals.report.report_all, self.root)          # done has a report: nothing to do
        self.assertEqual(rc, 1, out)                                  # the broken run.json is reported
        self.assertIn("every finished run already has a report", out)
        self.assertIn("--force rewrites", out)
        self.assertIn(f"bonsai eval report {live.name}", flat(out))
        self.assertIn(bad.name, out)

        bad.joinpath("run.json").unlink()                             # not a run any more
        (done / "report.md").unlink()
        rc, out = self.capture(evals.report.report_all, self.root)
        self.assertEqual(rc, 0, out)
        self.assertIn("reported 1 run, 1 with every check passing", out)
        self.assertTrue((done / "report.md").exists())
        self.assertFalse((live / "report.md").exists())

        (done / "report.md").write_text("stale")
        rc, out = self.capture(evals.report.report_all, self.root, force=True)
        self.assertEqual(rc, 0, out)
        self.assertIn("| has hello | pass |", (done / "report.md").read_text())

        with mock.patch.object(Sandbox, "verify", return_value=["no sandbox here"]):
            rc, out = self.capture(evals.report.report_all, self.root, force=True)
        self.assertEqual(rc, 1)
        self.assertIn("stopped before the other runs", out)

    def test_report_arguments(self):
        from bonsai import cli
        rc, out = self.capture(cli.main, ["eval", "--evals", str(self.root), "report"])
        self.assertEqual(rc, 0, out)                                  # nothing named: every run, and the page
        self.assertTrue((self.root / "runs" / "README.md").exists())
        for argv, msg in ((["eval", "--evals", str(self.root), "report", "x", "--force"],
                           "--force goes with reporting every run"),):
            rc, out = self.capture(cli.main, argv)
            self.assertEqual(rc, 1, argv)
            self.assertIn(msg, out)

    def test_clean_deletes_failed_runs_only(self):
        runs = self.root / "runs"

        def fake_run(name, status, sessions=()):
            rdir = runs / name
            (rdir / "logs").mkdir(parents=True)
            # a running run's process is alive; without a live pid it counts as failed
            (rdir / "run.json").write_text(json.dumps({"id": name, "problem": "hello", "status": status,
                                                       **({"pid": os.getpid()} if status == "running" else {})}))
            (rdir / "logs" / "iterations.jsonl").write_text(
                "".join(json.dumps({"n": i + 1, "session_id": sid}) + "\n" for i, sid in enumerate(sessions)))
            return rdir

        outside = self.tmp / "outside.txt"
        outside.write_text("keep me")
        failed = fake_run("2026-01-01-hello-multi-long", "failed", ["ses_a", "ses_b"])
        locked = failed / "repo" / "locked"
        (locked / "inner").mkdir(parents=True)
        (locked / "inner" / "f.c").write_text("x")
        (failed / "repo" / "link").symlink_to(outside)        # planted by the agent: removed, not followed
        os.chmod(locked, 0o500)                               # and a folder it made read-only
        interrupted = fake_run("2026-01-02-hello-single-long", "interrupted")
        leftover = runs / "2026-01-03-hello-single-long"      # the clone failed: no run.json
        leftover.mkdir()
        done = fake_run("2026-01-04-hello-single-long", "complete")
        older = fake_run("dev/2025-12-01-hello-single-long", "complete")     # dev/ holds runs, it isn't one
        live = fake_run("2026-01-05-hello-multi-long", "running")
        dev = fake_run("legacy/2025-12-01-hello-multi-long", "failed")   # older results stay

        rc, out = self.capture(evals.clean.clean, self.root, [])  # no terminal, no -y: only shows them
        self.assertEqual(rc, 0)
        self.assertIn("3 runs to delete", out)
        self.assertIn("nothing deleted (-y deletes without asking)", out)
        self.assertTrue(failed.exists())

        rc, out = self.capture(evals.clean.clean, self.root, [], assume_yes=True)
        self.assertEqual(rc, 0, out)
        self.assertEqual([p.name for p in sorted(runs.iterdir())], [done.name, live.name, "dev", "legacy"])
        self.assertTrue(dev.exists())
        self.assertEqual(outside.read_text(), "keep me")
        self.assertFalse(interrupted.exists() or leftover.exists())

        rc, out = self.capture(evals.clean.clean, self.root, [])
        self.assertIn("no failed or interrupted runs", out)

        with self.assertRaisesRegex(evals.collection.EvalError, "marked running"):
            evals.clean.clean(self.root, ["2026-01-05"], assume_yes=True)
        rc, out = self.capture(evals.clean.clean, self.root, ["2026-01-05"], force=True, assume_yes=True)
        self.assertFalse(live.exists())
        rc, out = self.capture(evals.clean.clean, self.root, ["2026-01-04"], assume_yes=True)  # named: any status
        self.assertFalse(done.exists())
        self.assertTrue(older.exists())

    def test_a_collected_run_deletes_its_sessions(self):
        rdir = self.root / "runs" / "2026-01-01-hello-multi-long"
        (rdir / "logs").mkdir(parents=True)
        (rdir / "run.json").write_text(json.dumps({"id": rdir.name, "harness": "pi", "status": "complete"}))
        (rdir / "logs" / "iterations.jsonl").write_text(
            json.dumps({"n": 1, "session_id": "ses_one"}) + "\n" + json.dumps({"n": 2, "session_id": "ses_two"}) + "\n")
        sessions = harness.session_dir(rdir / "repo")
        sessions.mkdir(parents=True)
        for name in ("ses_one", "ses_two"):
            (sessions / f"2026-01-01_{name}.jsonl").write_text("{}\n")
        rc, out = self.capture(evals.report.drop_sessions, rdir)
        self.assertEqual(list(sessions.iterdir()), [])
        self.assertIn("deleted the run's 2 Pi sessions", out)
        self.assertEqual(evals.report.sessions_left(rdir), [])                # marked, so nothing tries again

    def test_build_noise_is_not_a_change(self):
        script = json.loads(self.script.read_text())
        script[0]["shell"].append("mkdir -p test.dSYM/Contents && touch test.dSYM/Contents/Info.plist .DS_Store")
        self.script.write_text(json.dumps(script))
        rc, out = self.capture(evals.run.run, self.root, "hello", Settings.load(), mode="single")
        self.assertEqual(rc, 0, out)
        rdir = next((self.root / "runs").iterdir())
        repo = rdir / "repo"
        tracked = subprocess.run(["git", "-C", str(repo), "ls-files"], capture_output=True, text=True).stdout
        self.assertNotIn("dSYM", tracked)                   # never committed
        self.assertNotIn(".DS_Store", tracked)
        self.assertEqual(json.loads((rdir / "run.json").read_text())["changed_files"], ["hello.txt", "notes.txt"])

        # a run made before the exclude existed: noise already committed; `report` filters it
        g = ["git", "-C", str(repo)]
        subprocess.run(g + ["add", "-f", "test.dSYM"], check=True)
        subprocess.run(g + ["commit", "-qm", "noise"], check=True)
        rc, out = self.capture(evals.report.report, rdir, self.root)
        info = json.loads((rdir / "run.json").read_text())
        self.assertEqual(info["changed_files"], ["hello.txt", "notes.txt"])
        self.assertEqual(info["outside_allowed"], ["notes.txt"])
        self.assertNotIn("dSYM", (rdir / "changes.patch").read_text())
        self.assertNotIn("dSYM", (rdir / "commits.txt").read_text())

    def test_git_settings_planted_by_the_agent_are_not_run(self):
        marker = self.home / "ran"
        script = json.loads(self.script.read_text())
        script[0]["shell"] += [f"git config core.fsmonitor 'touch {marker}; false'",
                               f"printf '#!/bin/sh\\ntouch {marker}\\n' > .git/hooks/pre-commit",
                               "chmod +x .git/hooks/pre-commit"]
        self.script.write_text(json.dumps(script))
        rc, out = self.capture(evals.run.run, self.root, "hello", Settings.load(), mode="single")
        self.assertEqual(rc, 1, out)
        self.assertIn("git options that run programs (core.fsmonitor)", out)
        self.assertFalse(marker.exists())

    def test_hooks_alone_do_not_run_when_collecting(self):
        marker = self.home / "ran"
        script = json.loads(self.script.read_text())
        script[0]["shell"] += [f"printf '#!/bin/sh\\ntouch {marker}\\n' > .git/hooks/pre-commit",
                               "chmod +x .git/hooks/pre-commit"]
        self.script.write_text(json.dumps(script))
        rc, out = self.capture(evals.run.run, self.root, "hello", Settings.load(), mode="single")
        self.assertEqual(rc, 0, out)
        self.assertFalse(marker.exists())

    def test_run_folder_removed_during_the_run(self):
        script = json.loads(self.script.read_text())
        script[0]["shell"] = [f"cd / && rm -rf {self.root}/runs/*"]   # the run folder disappears mid-run
        self.script.write_text(json.dumps(script))
        rc, out = self.capture(evals.run.run, self.root, "hello", Settings.load(), mode="single")
        self.assertEqual(rc, 1)
        self.assertIn("is gone", flat(out))      # wrapped after a long run path (CI: m2provirtual-14g)

    def test_a_local_run_names_its_model_and_profile_apart(self):
        rc, out = self.capture(evals.run.run, self.root, "hello", Settings.load().on("qwen-35b"), mode="single",
                               profile_name="long")
        self.assertEqual(rc, 0, out)
        rdir = next((self.root / "runs").iterdir())
        self.assertTrue(rdir.name.endswith("-hello-single-pi-qwen-35b-long"), rdir.name)
        info = json.loads((rdir / "run.json").read_text())
        self.assertEqual((info["model"], info["model_name"], info["quant"], info["profile"], info["local"]),
                         ("qwen-35b", "Qwen4 35B-A3B", "UD-IQ2_XXS", "long", True))
        self.assertIn("- model: Qwen4 35B-A3B · UD-IQ2_XXS (`qwen-35b`), profile `long` (96K",
                      (rdir / "report.md").read_text())
        self.assertIn("Qwen4 35B-A3B · UD-IQ2_XXS", flat(out))      # the banner: model, then profile
        self.assertIn("long (96K", flat(out))

    def test_run_with_a_cloud_model(self):
        model = cloud.CloudModel("lab/big-model", "acme", 200_000, 32_000, cloud.Price(1.0, 4.0))
        with mock.patch.object(cloud, "look_up", return_value=model) as ask, \
                mock.patch.object(cloud, "require_key", return_value="sk-or"), \
                mock.patch.object(cloud.Gateway, "start", lambda g: g), \
                mock.patch.object(cloud.Gateway, "stop") as stop:
            rc, out = self.capture(evals.run.run, self.root, "hello", Settings.load(), mode="single",
                                   model="lab/big-model@acme")
        self.assertEqual(rc, 0, out)
        self.assertEqual(ask.call_args.args[1], "lab/big-model@acme")
        stop.assert_called()                                  # no gateway outlives its run
        rdir = next((self.root / "runs").iterdir())
        self.assertTrue(rdir.name.endswith("-hello-single-pi-big-model"), rdir.name)
        info = json.loads((rdir / "run.json").read_text())
        self.assertEqual((info["model"], info["local"], info["profile"], info["context"], info["service"]),
                         ("lab/big-model@acme", False, None, 200_000, "openrouter.ai"))
        self.assertEqual(info["price"], {"input": 1.0, "output": 4.0, "cache_read": None})
        preflight.ensure_server.assert_not_called()
        self.assertIn("`lab/big-model@acme`", (rdir / "report.md").read_text())
        rc, out = self.capture(evals.listing.list_runs, self.root, Settings.load())
        self.assertIn("-single-pi-big-model", out)     # the run id names the model

    def test_a_cloud_run_without_a_key_stops_before_anything_is_written(self):
        model = cloud.CloudModel("lab/big-model", context=200_000)
        with mock.patch.object(cloud, "look_up", return_value=model), self.assertRaises(SystemExit):
            self.capture(evals.run.run, self.root, "hello", Settings.load(), mode="single", model="lab/big-model")
        self.assertEqual(list((self.root / "runs").iterdir()), [])

    def test_peeking_at_hidden_checks_is_flagged(self):
        check_file = self.root / "problems/hello/check/secret_test.c"
        check_file.parent.mkdir(parents=True, exist_ok=True)
        check_file.write_text("/* hidden */\n")
        script = json.loads(self.script.read_text())
        script[0]["turns"] = [
            {"tool": "read", "args": {"path": str(check_file)}, "result": "/* hidden */"},
            {"command": "grep -rl json_value ~ | head", "result": "../../problems/hello/check/secret_test.c\n"},
            {"tool": "read", "args": {"path": "pointer_test.c"}, "result": "own test file"},
        ]
        self.script.write_text(json.dumps(script))
        rc, out = self.capture(evals.run.run, self.root, "hello", Settings.load(), mode="single")
        rdir = next((self.root / "runs").iterdir())
        info = json.loads((rdir / "run.json").read_text())
        self.assertEqual([(a["tool"], a["where"]) for a in info["hidden_access"]], [("read", "input"), ("bash", "output")])
        self.assertIn("touched hidden checks", out)
        self.assertIn("Possible access to hidden checks", (rdir / "report.md").read_text())

    def test_single_run_with_a_harness_folder_is_scrubbed(self):
        # A Pi single run leaves .bonsai/harness/ in the working copy, but no task logs.
        script = json.loads(self.script.read_text())
        script[0]["shell"] = ["mkdir -p .bonsai/harness/pi && echo hello > hello.txt"]
        self.script.write_text(json.dumps(script))
        rc, out = self.capture(evals.run.run, self.root, "hello", Settings.load(), mode="single")
        rdir = next((self.root / "runs").iterdir())
        self.assertNotIn(str(self.home), (rdir / "logs/iter-01.jsonl").read_text())
        self.assertIn("~/x", (rdir / "logs/iter-01.jsonl").read_text())
        self.assertFalse((rdir / "plan").exists())

    def test_own_working_copy_is_not_hidden_access(self):
        rdir = self.root / "runs" / "2026-01-01-0000-x-hello-single-m"
        (rdir / "logs").mkdir(parents=True)
        (rdir / "repo").mkdir()
        own = rdir.resolve() / "repo" / "schema.sql"
        other = self.root.resolve() / "runs" / "another-run" / "repo" / "a.c"
        events = [{"type": "tool_use", "part": {"tool": "read", "state": {
                      "status": "completed", "input": {"filePath": str(own)}, "output": "x"}}},
                  {"type": "tool_use", "part": {"tool": "read", "state": {
                      "status": "completed", "input": {"filePath": str(other)}, "output": "x"}}}]
        (rdir / "logs" / "iter-01.jsonl").write_text("".join(json.dumps(e) + "\n" for e in events))
        found = evals.checks.hidden_access(rdir, self.root, "hello")
        self.assertEqual(len(found), 1)
        self.assertIn("another-run", found[0]["call"])

    def test_own_working_copy_by_a_relative_path_or_its_old_id_is_not_hidden_access(self):
        rdir = self.root / "runs" / "2026-01-01-0000-x-hello-multi-pi-bonsai-fast"
        (rdir / "logs").mkdir(parents=True)
        (rdir / "repo").mkdir()
        # Node suggests the run's own file by a path relative to the session's temp folder,
        # under the id the run had before bonsai 0.7 renamed it
        hint = ('Did you mean to import "../../../../s/bonsai/evals/runs/'
                '2026-01-01-0000-x-hello-multi-pi-fast/repo/validate.js"?')
        other = 'cat ../../evals/runs/2026-01-01-0001-x-hello-multi-pi-fast/repo/a.c'
        events = [{"type": "tool_use", "part": {"tool": "bash", "state": {
                      "status": "completed", "input": {"command": "node tmp/v.mjs"}, "output": hint}}},
                  {"type": "tool_use", "part": {"tool": "bash", "state": {
                      "status": "completed", "input": {"command": other}, "output": ""}}}]
        (rdir / "logs" / "iter-01.jsonl").write_text("".join(json.dumps(e) + "\n" for e in events))
        found = evals.checks.hidden_access(rdir, self.root, "hello")
        self.assertEqual([(a["tool"], a["where"]) for a in found], [("bash", "input")])   # the other run

    def test_single_mode_time_limit(self):
        import time as _time
        script = json.loads(self.script.read_text())
        script[0]["sleep"] = 60
        self.script.write_text(json.dumps(script))
        start = _time.monotonic()
        rc, out = self.capture(evals.run.run, self.root, "hello", Settings.load(), mode="single", max_minutes=0.03)
        self.assertLess(_time.monotonic() - start, 30)
        self.assertEqual(rc, 2, out)                          # cut short, but with a result
        rdir = next((self.root / "runs").iterdir())
        info = json.loads((rdir / "run.json").read_text())
        self.assertEqual(info["status"], "timeout")
        self.assertEqual(info["max_minutes"], 0.03)
        self.assertTrue(info["checks"])                       # checks still ran on what was there
        self.assertIn("status: **timeout**", (rdir / "report.md").read_text())

    def test_dry_run_and_unknown_problem(self):
        rc, out = self.capture(evals.run.run, self.root, "hello", Settings.load(), dry_run=True)
        self.assertEqual(rc, 0)
        self.assertIn("24 h, until", out)  # default limit, shown up front
        self.assertEqual(list((self.root / "runs").iterdir()), [])
        with self.assertRaises(evals.collection.EvalError):
            evals.collection.load_problem(self.root, "nope")

    def test_find_root(self):
        # find_root resolves symlinks (/var -> /private/var on macOS)
        self.assertEqual(evals.collection.find_root(self.tmp), self.root.resolve())
        self.assertEqual(evals.collection.find_root(self.root / "problems" / "hello"), self.root.resolve())
        with self.assertRaises(evals.collection.EvalError):
            evals.collection.find_root(Path("/"))

    def test_no_file_of_a_run_names_the_user_in_any_mode(self):
        """`ls -l` output carries the user name: finalize replaces it in every file the run
        wrote, whatever the mode, as `bonsai eval share` would."""
        ls = "drwxr-xr-x  12 alice  staff  384 10 Dez 00:23 ."
        self.script.write_text(json.dumps([{
            "shell": [f"echo hello > hello.txt && echo '{ls}' > notes.txt"],
            "turns": [{"text": f"{ls} in {self.home}/x", "total": 900, "input": 800}],
        }]))

        def multi(opts, settings):
            (opts.directory / "hello.txt").write_text("hello\n")
            logs = opts.directory / ".bonsai" / "logs"
            logs.mkdir(parents=True)
            (logs / "iter-01.jsonl").write_text(json.dumps({"output": ls}) + "\n")
            return 0
        with mock.patch.object(evals.collection.getpass, "getuser", return_value="alice"), \
                mock.patch.object(evals.run, "run_task", side_effect=multi):
            for mode in ("single", "multi"):
                rc, out = self.capture(evals.run.run, self.root, "hello", Settings.load(), mode=mode)
                self.assertEqual(rc, 0, out)
        rdirs = sorted((self.root / "runs").iterdir())
        self.assertEqual(len(rdirs), 2)
        for rdir in rdirs:
            files = evals.collection.run_files(rdir)
            self.assertTrue(any(f.parent.name == "logs" for f in files), rdir.name)
            for f in files:
                text = f.read_text()
                self.assertNotIn("alice", text, f)
                self.assertNotIn(str(self.home), text, f)
        self.assertIn("12 <user>  staff", (rdirs[0] / "changes.patch").read_text()
                      + (rdirs[1] / "changes.patch").read_text())
        # the agent's working copy is left as it was
        self.assertTrue(any("alice" in (r / "repo" / "notes.txt").read_text()
                            for r in rdirs if (r / "repo" / "notes.txt").exists()))

    def test_personal_names_are_whole_words(self):
        with mock.patch.object(evals.collection.getpass, "getuser", return_value="alice"), \
                mock.patch.object(evals.collection.socket, "gethostname", return_value="alices-mbp.local"), \
                mock.patch.object(evals.collection.cfg, "is_mac", return_value=False):
            f = self.tmp / "log.txt"
            f.write_text(f"alice staff {self.home}/a malice alices-mbp Alice\n")
            self.assertEqual(evals.collection.scrub_personal([f]), 1)
            self.assertEqual(f.read_text(), "<user> staff ~/a malice <computer> <user>\n")

    def test_personal_temp_folder(self):
        f = self.tmp / "log.txt"
        f.write_text("cc /private/var/folders/xy/_ab1_x0gn/T/kilo/a.c and /var/folders/ab/c+d-e/T\n")
        self.assertEqual(evals.collection.scrub_personal([f]), 1)
        self.assertEqual(f.read_text(), "cc /private/var/folders/<tmp>/T/kilo/a.c and /var/folders/<tmp>/T\n")

    def test_integrity_markers(self):
        markers = evals.checks.integrity_markers(self.root, "hello")
        self.assertIn("problems/hello", markers)
        self.assertIn("reference.patch", markers)
        self.assertNotIn("evals/tasks", markers)

    def test_scrub(self):
        repo = self.tmp / "r"
        text = f"{repo}/a.c and {self.home}/x"
        self.assertEqual(evals.collection.scrub(text, repo), "<repo>/a.c and ~/x")


class CleanReposTests(_EvalBase):
    def test_only_the_working_copies_of_finished_runs_go(self):
        from bonsai_evals import clean
        rc, out = self.capture(evals.run.run, self.root, "hello", Settings.load(), mode="single", profile_name="long")
        rdir = next((self.root / "runs").iterdir())
        self.assertTrue((rdir / "repo").is_dir(), out)
        count, size = clean.repo_space(self.root)
        self.assertEqual(count, 1)
        self.assertGreater(size, 0)
        rc, out = self.capture(clean.clean, self.root, [], assume_yes=True)   # nothing failed to delete
        self.assertIn("bonsai eval clean --repos", out)
        rc, out = self.capture(clean.clean_repos, self.root, [], assume_yes=False)   # no terminal: asks, no
        self.assertTrue((rdir / "repo").is_dir())
        rc, out = self.capture(clean.clean_repos, self.root, [], assume_yes=True)
        self.assertEqual(rc, 0, out)
        self.assertFalse((rdir / "repo").exists())
        for kept in ("run.json", "report.md", "changes.patch"):
            self.assertTrue((rdir / kept).exists(), kept)
        rc, out = self.capture(clean.clean_repos, self.root, [], assume_yes=True)
        self.assertIn("no finished run has a working copy left", out)

    def test_a_run_without_its_report_keeps_its_working_copy(self):
        from bonsai_evals import clean
        self.capture(evals.run.run, self.root, "hello", Settings.load(), mode="single", profile_name="long")
        rdir = next((self.root / "runs").iterdir())
        (rdir / "report.md").unlink()
        self.assertEqual(clean.repo_space(self.root)[0], 0)


class RunNameTests(_EvalBase):
    def test_one_part_names_every_run_it_matches_newest_first(self):
        names = ["2026-01-01-0900-hello-single-long", "2026-01-02-0900-hello-multi-long",
                 "2026-01-03-0900-hello-multi-fast"]
        for name in names:
            (self.root / "runs" / name).mkdir(parents=True)
            (self.root / "runs" / name / "run.json").write_text("{}")
        resolve = lambda *refs: [r.name for r in evals.collection.resolve_runs(self.root, list(refs))]
        self.assertEqual(resolve("hello"), names[::-1])
        self.assertEqual(resolve("0900-hello-single", names[0]), names[:1])     # named twice, listed once
        with self.assertRaises(evals.collection.EvalError):
            resolve("hello", "no-such-run")

    def test_short_ref(self):
        names = ["2026-01-02-0900-a-single-long", "2026-01-02-0900-a-multi-long", "2026-01-03-1000-a-multi-long"]
        self.assertEqual(evals.collection.short_ref(names[2], names), "2026-01-03-1000")
        self.assertEqual(evals.collection.short_ref(names[0], names), names[0])     # shares its minute


class AuthoringTests(_EvalBase):
    def test_new_problem_scaffold_and_check(self):
        src = json.loads((self.root / "problems/hello/problem.json").read_text())["repo"]
        rc, out = self.capture(evals.authoring.new_problem, self.root, "feature-x", src, description="demo")
        self.assertEqual(rc, 0, out)
        tdir = self.root / "problems/feature-x"
        spec = json.loads((tdir / "problem.json").read_text())
        self.assertEqual(len(spec["commit"]), 7)          # pinned to the repo's HEAD
        self.assertTrue((tdir / "PROMPT.md").exists())
        self.assertTrue((tdir / "check/README.md").exists())
        with self.assertRaises(evals.collection.EvalError):
            evals.authoring.new_problem(self.root, "feature-x", src)
        with self.assertRaises(evals.collection.EvalError):
            evals.authoring.new_problem(self.root, "Feature X", src)
        # the scaffolded hidden test fails on the baseline until it is written
        rc, out = self.capture(evals.authoring.check_problem, self.root, "feature-x")
        self.assertIn("hidden tests failed", out)
        self.assertIn("hidden tests not written yet", out)

    def test_check_validates_reference_patch(self):
        ref = self.root / "problems/hello/check"
        ref.mkdir(parents=True, exist_ok=True)
        (ref / "reference.patch").write_text(
            "diff --git a/hello.txt b/hello.txt\nnew file mode 100644\nindex 0000000..ce01362\n"
            "--- /dev/null\n+++ b/hello.txt\n@@ -0,0 +1 @@\n+hello\n")
        rc, out = self.capture(evals.authoring.check_problem, self.root, "hello")
        self.assertEqual(rc, 0, out)
        self.assertIn("the reference solution passes every check", out)
        (ref / "reference.patch").write_text(
            "diff --git a/hello.txt b/hello.txt\nnew file mode 100644\nindex 0000000..e3a4b3f\n"
            "--- /dev/null\n+++ b/hello.txt\n@@ -0,0 +1 @@\n+bye\n")
        rc, out = self.capture(evals.authoring.check_problem, self.root, "hello")
        self.assertEqual(rc, 1)
        self.assertIn("the reference solution fails", out)

    def test_check_against_a_solution(self):
        sol = self.tmp / "solution"
        sol.mkdir()
        (sol / "hello.txt").write_text("hello\n")
        rc, out = self.capture(evals.authoring.check_problem, self.root, "hello", str(sol))
        self.assertEqual(rc, 0, out)
        self.assertIn("every check passes", out)
        (sol / "hello.txt").write_text("bye\n")
        rc, out = self.capture(evals.authoring.check_problem, self.root, "hello", str(sol))
        self.assertEqual(rc, 1)

    def test_a_plain_source_folder_is_pinned_by_its_commit(self):
        pdir = self.root / "problems/hello"
        (pdir / "source/pkg").mkdir(parents=True)
        (pdir / "source/pkg/a.py").write_text("x = 1\n")
        (pdir / "source/README").write_text("base\n")
        (pdir / "source/pkg/__pycache__").mkdir()
        (pdir / "source/pkg/__pycache__/a.cpython-39.pyc").write_bytes(b"\0")
        spec = {"repo": "source", "commit": "0000000"}
        with self.assertRaises(evals.collection.EvalError) as err:
            evals.run.clone_problem(spec, pdir, self.tmp / "first")
        sha = evals.collection.git(self.tmp / "first", "rev-parse", "HEAD").strip()
        self.assertIn(f'"commit": "{sha[:7]}"', str(err.exception))
        spec["commit"] = sha[:7]
        self.assertEqual(evals.run.clone_problem(spec, pdir, self.tmp / "second"), sha)   # same files, same commit
        files = evals.collection.git(self.tmp / "second", "ls-files").split()
        self.assertEqual(files, ["README", "pkg/a.py"])                                 # no bytecode
        self.assertEqual(evals.collection.git(self.tmp / "second", "branch", "--show-current").strip(), "eval")
        (pdir / "source/pkg/a.py").write_text("x = 2\n")
        with self.assertRaises(evals.collection.EvalError):
            evals.run.clone_problem(spec, pdir, self.tmp / "third")

    def test_allowed_files_take_glob_patterns(self):
        allowed = ["parson.c", "shop/*.py", "tests/test_*.py"]
        for path in ("parson.c", "/x/repo/parson.c", "shop/orders.py", "/x/repo/shop/orders.py",
                     "tests/test_shop.py"):
            self.assertTrue(evals.collection.is_allowed(path, allowed), path)
        for path in ("parson.h", "smoke.c", "orders.py", "tests/helper.py", "shop/orders.pyc"):
            self.assertFalse(evals.collection.is_allowed(path, allowed), path)

    def test_check_summary_shows_failures_before_passes(self):
        # parson prints the failures first, and its ./test exits 0 either way
        self.assertEqual(evals.checks._check_summary("a - FAILED\nTests failed: 8\nTests passed: 467\n"),
                         "Tests failed: 8")
        self.assertEqual(evals.checks._check_summary("Tests failed: 0\nTests passed: 467\n"),
                         "Tests passed: 467")

    def test_parson_make_test_checks_need_zero_failures(self):
        for problem in ("parson-array-find", "parson-json-pointer", "parson-json-patch"):
            _, spec = evals.collection.load_problem(Path(evals.__file__).resolve().parents[2] / "evals", problem)
            check = next(c for c in spec["checks"] if c["name"] == "make test")
            self.assertIn("grep -q '^Tests failed: 0$'", check["run"], problem)

    def test_check_summary_prefers_test_counts(self):
        self.assertEqual(evals.checks._check_summary("ok: compiles with -std=c89\npointer tests: 3 passed, 1 failed\n"),
                         "pointer tests: 3 passed, 1 failed")
        self.assertEqual(evals.checks._check_summary("building\nFAIL: missing symbol\nld: error\n"),
                         "FAIL: missing symbol")
        self.assertEqual(evals.checks._check_summary('FAIL: does not link\n13 | printf("FAIL: %s", x);\nld: error\n'),
                         "FAIL: does not link")


class SandboxGateTests(_EvalBase):
    def test_local_ports_reach_both_sandboxes(self):
        path = self.root / "problems/hello/problem.json"
        spec = json.loads(path.read_text())
        path.write_text(json.dumps({**spec, "local_ports": [4171, 4172]}))
        for mode in ("single", "multi"):
            harness.sandbox_for.reset_mock()
            rc, out = self.capture(evals.run.run, self.root, "hello", Settings.load(), mode=mode)
            self.assertIn("4171–4172", out)
            opened = [c.kwargs.get("local_ports") for c in harness.sandbox_for.call_args_list if c.kwargs]
            self.assertTrue(opened and all(p == (4171, 4172) for p in opened), (mode, opened))
        with evals.checks.Checker(self.root, "hello", self.tmp) as c:
            self.assertEqual(c.sandbox.local_ports, (4171, 4172))

    def test_local_ports_are_a_short_list_of_numbers(self):
        path = self.root / "problems/hello/problem.json"
        spec = json.loads(path.read_text())
        for ports in ("*", ["*"], [80], [70000], [True], list(range(4000, 4020)), 4171):
            path.write_text(json.dumps({**spec, "local_ports": ports}))
            with self.assertRaises(evals.collection.EvalError):
                evals.collection.load_problem(self.root, "hello")

    def test_checks_refuse_to_run_without_a_working_sandbox(self):
        with mock.patch.object(Sandbox, "verify", return_value=["sandboxed commands can reach the network"]):
            with self.assertRaises(evals.collection.EvalError):
                self.capture(evals.authoring.check_problem, self.root, "hello")
            rc, out = self.capture(evals.authoring.check_problem, self.root, "hello", unsafe=True)
        self.assertIn("WITHOUT a sandbox", out)

    def test_secrets_in_artifacts_are_flagged(self):
        rc, out = self.capture(evals.run.run, self.root, "hello", Settings.load(), mode="single")
        rdir = next((self.root / "runs").iterdir())
        key = "-----BEGIN OPENSSH " + "PRIVATE KEY-----"
        (rdir / "logs" / "iter-01.jsonl").write_text(json.dumps({"type": "text", "part": {"text": key}}) + "\n")
        rc, out = self.capture(evals.report.report, rdir, self.root)
        self.assertIn("possible secrets", out)
        self.assertIn("Possible secrets", (rdir / "report.md").read_text())


class ReportSessionsTests(unittest.TestCase):
    def test_sessions_table_in_report(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        (tmp / "logs").mkdir()
        recs = [{"n": 1, "task": "T0", "seconds": 600, "tools": 4, "peak_context": 20000, "task_status": "done",
                 "rc": 0, "avg_tok_per_s": 6.0},
                {"n": 2, "task": "T1", "started": "2026-12-02T20:30:00", "seconds": 900, "tools": 7, "tool_errors": 1, "peak_context": 30000,
                 "task_status": "done", "rc": 0, "avg_tok_per_s": 5.5, "peak_wired_gb": 12.1}]
        (tmp / "logs" / "iterations.jsonl").write_text("".join(json.dumps(r) + "\n" for r in recs))
        lines = evals.report._sessions_markdown(tmp, 98304)
        self.assertIn("## Sessions", lines)
        self.assertIn("| 02 | 20:30 | T1 | done | 15m00s | 7 (1✗) | 30.0K  30% | 5.5 | 12.1 GB |  |  |", lines)
        (tmp / "logs" / "iterations.jsonl").write_text(json.dumps(recs[0]) + "\n")
        self.assertEqual(evals.report._sessions_markdown(tmp, 98304), [])     # one session: nothing to compare


if __name__ == "__main__":
    unittest.main()
