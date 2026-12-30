"""A suite's run that was interrupted goes on (evals/interrupted.py): real suites, loops and
sessions, with a stand-in for Pi that interrupts bonsai the way Ctrl-C does."""
import json
import os
import signal
import subprocess
import sys
import unittest
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from helpers import IsolatedTest, flat

from bonsai import cli, cutoff, harness, preflight, proc, task
from bonsai.config import Settings
from bonsai_evals import clean, collection, interrupted, listing, recheck, report, suites
from bonsai.plan import Plan
from bonsai.sandbox import Sandbox

# One scripted session per start: shell commands, then a step; "cut": Ctrl-C comes after them.
PI = f"""#!{sys.executable}
import json, os, signal, subprocess, sys, time
args, home = sys.argv[1:], os.path.join(os.environ["HOME"], ".fake-pi")
if args[:1] == ["--version"]:
    sys.exit(print("1.8.0"))
steps = json.load(open(home + "/script.json"))
step = steps.pop(0)
json.dump(steps, open(home + "/script.json", "w"))
sid = args[args.index("--session-id") + 1]
folder = args[args.index("--session-dir") + 1]
with open(home + "/sessions", "a") as fh:
    fh.write(json.dumps([sid, json.loads(sys.stdin.readline())["message"]]) + "\\n")
kept = [f for f in os.listdir(folder) if sid in f]
with open(os.path.join(folder, kept[0] if kept else "2026-12-23T06-00-00-000Z_" + sid + ".jsonl"), "a") as fh:
    fh.write(json.dumps({{"type": "session", "id": sid, "cwd": os.getcwd()}}) + "\\n")
def emit(ev):
    print(json.dumps(ev), flush=True)
emit({{"type": "message_end", "message": {{"role": "user", "content": []}}}})
for command in step.get("shell", []):
    subprocess.run(command, shell=True)
emit({{"type": "message_start", "message": {{"role": "assistant"}}}})
emit({{"type": "message_end", "message": {{"role": "assistant", "timestamp": int(time.time() * 1000),
     "stopReason": "toolUse" if step.get("cut") else "stop", "content": [{{"type": "text", "text": "ok"}}],
     "usage": {{"input": 100, "output": 50, "cacheRead": 0, "cacheWrite": 0, "totalTokens": 150}}}}}})
if step.get("cut"):
    time.sleep(0.3)
    os.kill(step["cut"], signal.SIGINT)
    time.sleep(30)
emit({{"type": "agent_settled", "aborted": False}})
sys.stdin.read()
"""


class _Base(IsolatedTest):
    def setUp(self):
        super().setUp()
        self.root = self.tmp / "evals"
        self.problem = self.root / "problems" / "hello"
        (self.problem / "source").mkdir(parents=True)
        (self.problem / "source" / "README").write_text("base\n")
        for folder in ("runs", "suites"):
            (self.root / folder).mkdir()
        (self.problem / "PROMPT.md").write_text("Write hello.txt\n")
        from bonsai_evals.run import source_commit
        self.spec = {"description": "test", "repo": "source", "max_iter": 9, "max_minutes": 60,
                     "commit": source_commit(self.problem / "source", self.tmp / "pin")[:7],
                     "checks": [{"name": "has hello", "run": "grep -q hello hello.txt && echo x >> seen-by-checks"}]}
        (self.problem / "problem.json").write_text(json.dumps(self.spec))
        (self.root / "suites" / "loop.txt").write_text("hello -p fast\n")
        (self.root / "suites" / "one.txt").write_text("hello --mode single -p fast\n")
        self.fake = self.home / ".fake-pi"
        self.fake.mkdir()
        bin_dir = self.tmp / "bin"
        bin_dir.mkdir()
        (bin_dir / "pi").write_text(PI)
        (bin_dir / "pi").chmod(0o755)
        fence = SimpleNamespace(kind="seatbelt", wrap=lambda argv: argv)
        # As in a terminal: a test runner started in the background would ignore SIGINT.
        before = signal.signal(signal.SIGINT, signal.default_int_handler)
        self.addCleanup(signal.signal, signal.SIGINT, before)
        plain = lambda sb, command, cwd, timeout, env=None: (lambda r: (r.returncode, r.stdout + r.stderr))(
            subprocess.run(command, shell=True, cwd=cwd, env={**os.environ, **(env or {})}, capture_output=True, text=True))
        for p in (mock.patch.dict(os.environ, {"PATH": f"{bin_dir}:{os.environ['PATH']}"}),
                  mock.patch.object(preflight, "ensure_server"),
                  mock.patch.object(preflight.server, "is_up", return_value=True),
                  mock.patch.object(harness, "sandbox_for", return_value=fence),
                  mock.patch.object(harness.server, "api_key", return_value="sk-test"),
                  mock.patch.object(Sandbox, "verify", return_value=[]),
                  mock.patch.object(Sandbox, "kind", new_callable=mock.PropertyMock, return_value="test"),
                  mock.patch.object(Sandbox, "run", plain)):
            p.start()
            self.addCleanup(p.stop)

    def script(self, *steps):
        (self.fake / "script.json").write_text(json.dumps(steps))

    def state(self, **status):
        """A shell command that sets the plan's tasks: state(T0="done", T1="pending")."""
        tasks = [{"id": k, "title": f"title {k}", "status": v, "verify": "true"} for k, v in status.items()]
        code = ("import json; p='.bonsai/state.json'; s=json.load(open(p)); "
                f"s['tasks']=json.loads('{json.dumps(tasks)}'); json.dump(s, open(p,'w'))")
        return f"{sys.executable} -c \"{code.replace(chr(34), chr(92) + chr(34))}\""

    def start(self, suite, *options):
        return self.capture(cli.main, ["eval", "--evals", str(self.root), "run", suite, "-y", *options])

    def runs(self):
        return sorted((self.root / "runs").glob("2*"))

    def info(self, rdir=None):
        return json.loads(((rdir or self.runs()[0]) / "run.json").read_text())

    def sessions(self):
        return [json.loads(x) for x in (self.fake / "sessions").read_text().splitlines()]

    def interrupt_loop(self):
        """A loop that planned T1 and T2, finished T1 and was interrupted in T2."""
        self.script({"shell": [self.state(T0="done", T1="pending", T2="pending")]},
                    {"shell": ["echo one > one.txt", self.state(T0="done", T1="done", T2="pending")]},
                    {"shell": ["echo half > hello.txt"], "cut": os.getpid()})
        rc, out = self.start("loop")
        self.assertEqual(rc, 130, out)
        return self.runs()[0]

    def finish_loop(self):
        self.script({"shell": ["echo hello > hello.txt", self.state(T0="done", T1="done", T2="done")]})
        return self.start("loop")


class LoopTests(_Base):
    def test_ctrl_c_leaves_the_run_waiting_and_the_suite_goes_on_with_it(self):
        rdir = self.interrupt_loop()
        info = self.info()
        self.assertEqual(info["status"], "interrupted")
        self.assertNotIn("checks", info)                        # they could show the agent the tests
        self.assertFalse((rdir / "repo" / "seen-by-checks").exists())
        self.assertEqual((rdir / "repo" / "hello.txt").read_text(), "half\n")
        self.assertIn("It was interrupted, and its suite continues it.", (rdir / "report.md").read_text())
        self.assertNotIn(str(self.home), (rdir / "logs" / "iter-03.jsonl").read_text())
        rc, out = self.capture(listing.list_suite, self.root, "loop", Settings.load())
        self.assertIn("continues after", out)

        info["seconds"] = 1000                                  # the time before the pause counts
        (rdir / "run.json").write_text(json.dumps(info))
        rc, out = self.finish_loop()
        self.assertEqual(rc, 0, out)
        self.assertIn("goes on after 16m40s", flat(out))
        self.assertEqual(self.runs(), [rdir])
        done = self.info()
        self.assertEqual((done["status"], done["started"]), ("complete", info["started"]))
        self.assertNotIn(interrupted.KEY, done)
        self.assertNotIn("pid", done)
        self.assertGreaterEqual(done["seconds"], 1000)
        self.assertLess(done["seconds"], 1100)
        self.assertEqual([c["passed"] for c in done["checks"]], [True])
        self.assertEqual(done["metrics"]["sessions"], 4)
        self.assertEqual(done["metrics"]["output_tokens"], 200)
        self.assertEqual([g["after"] for g in done["continued"]], [1000])
        self.assertIn("interrupted after 16m40s", (rdir / "report.md").read_text())
        (_, planning), (_, first), (cut_off, _), (again, text) = self.sessions()
        self.assertEqual(again, cut_off)                        # Pi reopens the conversation
        self.assertTrue(text.startswith(cutoff.NOTE), text)
        self.assertIn("- T2 pending: title T2 (this task)", text)
        self.assertEqual([r.get("reopened") for r in report.session_records(rdir)], [False, False, False, True])
        self.assertTrue(all(r["session_deleted"] for r in report.session_records(rdir)))
        self.assertEqual(suites.read_passes(self.root, "loop")[0].status, "complete")

    def test_a_crash_is_an_interruption_too(self):
        rdir = self.interrupt_loop()
        # What a crash leaves: run.json as it was while the run went on, no record of the last session
        info = {k: v for k, v in self.info().items() if k not in ("seconds", "finished", "metrics")}
        ended = subprocess.Popen(["true"])
        ended.wait()
        (rdir / "run.json").write_text(json.dumps({**info, "status": "running", "pid": ended.pid,
                                                   "started": "2026-01-01T00:00:00"}))
        logs = rdir / "repo" / ".bonsai" / "logs"
        records = (logs / "iterations.jsonl").read_text().splitlines(keepends=True)
        (logs / "iterations.jsonl").write_text("".join(records[:-1]))
        for log in logs.glob("*.jsonl"):
            os.utime(log, (1_767_225_600 - 9e4, 1_767_225_600 - 9e4))
        began = datetime(2026, 1, 1).timestamp()
        os.utime(logs / "iter-03.jsonl", (began + 600, began + 600))
        self.assertEqual(collection.effective_info(rdir)["status"], "interrupted")
        self.assertEqual(interrupted.time_used(rdir), 600)
        rc, out = self.finish_loop()
        self.assertEqual(rc, 0, out)
        self.assertEqual(self.runs(), [rdir])
        done = self.info()
        self.assertEqual(done["continued"][0]["after"], 600)
        self.assertEqual(done["metrics"]["sessions"], 4)
        self.assertEqual(done["metrics"]["output_tokens"], 200)     # the lost session's are counted
        third = report.session_records(rdir)[2]
        self.assertEqual((third["n"], third["task"], third["interrupted"]), (3, "T2", True))

    def test_without_the_conversation_the_task_gets_a_new_session(self):
        rdir = self.interrupt_loop()
        for path in harness.session_dir(rdir / "repo").glob("*.jsonl"):
            path.unlink()
        rc, out = self.finish_loop()
        self.assertEqual(rc, 0, out)
        (cut_off, _), (new, text) = self.sessions()[-2:]
        self.assertNotEqual(new, cut_off)
        self.assertIn("This session's task: T2", text)
        self.assertIn("The previous session on T2 was cut off when the run was interrupted. Its file edits", text)

    def test_interrupted_before_there_was_a_plan_and_again_after(self):
        with mock.patch.object(task.preflight, "ensure_target", side_effect=KeyboardInterrupt):
            rc, out = self.start("loop")
        self.assertEqual(rc, 130, out)
        rdir = self.runs()[0]
        self.assertEqual(self.interrupt_loop(), rdir)
        rc, out = self.finish_loop()
        self.assertEqual(rc, 0, out)
        self.assertEqual(self.runs(), [rdir])
        self.assertEqual(len(self.info()["continued"]), 2)
        self.assertEqual(self.info()["metrics"]["sessions"], 4)

    def test_the_time_limit_counts_what_was_used(self):
        rdir = self.interrupt_loop()
        (rdir / "run.json").write_text(json.dumps({**self.info(), "seconds": 3600}))
        self.script()
        self.start("loop")
        self.assertEqual(self.info()["status"], "timeout")
        self.assertEqual(len(self.sessions()), 3)

    def test_changed_local_ports_are_a_changed_setup(self):
        target = SimpleNamespace(profile=None, name="some/model")
        plain = interrupted.setup("p", {"commit": "abc"}, target)
        some, more = (interrupted.setup("p", {"commit": "abc", "local_ports": ports}, target)
                      for ports in ([4171], [4171, 4172]))
        self.assertNotIn("local ports", plain)          # runs that wait already keep their setup
        self.assertNotEqual(some["local ports"], more["local ports"])

    def test_a_changed_problem_starts_over(self):
        first = self.interrupt_loop()
        (self.problem / "PROMPT.md").write_text("Write hello.txt, please\n")
        self.script({"shell": [self.state(T0="done", T1="pending")]},
                    {"shell": ["echo hello > hello.txt", self.state(T0="done", T1="done")]})
        rc, out = self.start("loop")
        self.assertEqual(rc, 0, out)
        self.assertIn("its prompt changed since: starting over", flat(out))
        self.assertEqual(len(self.runs()), 2)
        self.assertEqual(self.info(first)["status"], "interrupted")
        self.assertFalse(interrupted.waiting(self.info(first)))         # nothing goes on with it any more
        self.assertFalse((first / ".gitignore").exists())

    def test_checks_that_were_interrupted_run_at_the_next_start(self):
        self.script({"shell": ["echo hello > hello.txt"]})
        plain = Sandbox.run

        def stopped(sb, command, cwd, timeout, env=None):       # Ctrl-C once the check has written a file
            plain(sb, command, cwd, timeout, env)
            raise KeyboardInterrupt
        with mock.patch.object(Sandbox, "run", stopped):
            self.assertEqual(self.start("one")[0], 130)
        rdir, = self.runs()
        self.assertEqual(self.info()["status"], "complete")
        self.assertNotIn("checks", self.info())
        self.assertEqual(suites.live_pass(self.root, "one"), self.info()["suite_run"])     # this process checks it
        self.assertEqual(self.start("one")[0], 1)                                          # … so no second start does
        info = {**self.info(), "pid": 2 ** 22 + 1}
        (rdir / "run.json").write_text(json.dumps(info))                                   # its process has ended
        (rdir / "report.md").write_text("from before it was continued")
        self.capture(clean.clean_repos, self.root, [], assume_yes=True)
        self.assertTrue((rdir / "repo").is_dir())               # the checks still need it
        rc, out = self.start("one")
        self.assertEqual(rc, 0, out)
        self.assertEqual(self.runs(), [rdir])
        done = self.info()
        self.assertEqual([c["passed"] for c in done["checks"]], [True])
        self.assertEqual(done["changed_files"], ["hello.txt"])      # not what the checks left there
        self.assertNotIn("pid", done)

    def test_checks_run_although_the_first_lines_are_done(self):
        """A round with --lines comes back to a pass whose next lines are for later."""
        (self.root / "suites" / "two.txt").write_text("hello --mode single -p fast\nhello --mode single -p fast\n")
        self.script({"shell": ["echo hello > hello.txt"]})
        with mock.patch.object(Sandbox, "run", side_effect=KeyboardInterrupt):
            self.assertEqual(self.start("two", "--lines", "1")[0], 130)
        info = {**self.info(), "pid": 2 ** 22 + 1}
        (self.runs()[0] / "run.json").write_text(json.dumps(info))
        self.assertIn("nothing left to run in the first 1 line", self.start("two", "--lines", "1")[1])
        self.assertEqual([c["passed"] for c in self.info()["checks"]], [True])

    def test_clean_keeps_it_and_a_check_by_name_ends_it(self):
        rdir = self.interrupt_loop()
        rc, out = self.capture(clean.clean, self.root, [], assume_yes=True)
        self.assertIn("its suite continues it", flat(out))
        self.capture(clean.clean_repos, self.root, [], assume_yes=True)
        self.assertTrue((rdir / "repo" / ".git").is_dir())
        self.capture(recheck.check_ended, self.root)
        self.assertTrue(interrupted.waiting(collection.effective_info(rdir)))
        self.capture(recheck.recheck, self.root, rdir)
        self.assertEqual([c["passed"] for c in self.info()["checks"]], [False])
        self.assertIsNone(interrupted.latest(self.root, [(rdir.name, {})]))
        rc, out = self.capture(clean.clean, self.root, [], assume_yes=True)
        self.assertFalse(rdir.exists())


class SingleTests(_Base):
    def test_git_ignores_a_run_until_it_has_ended(self):
        def seen():
            return subprocess.run(["git", "-C", str(self.root), "ls-files", "-o", "--exclude-standard", "runs/*/*"],
                                  capture_output=True, text=True, check=True).stdout
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        during = self.tmp / "during"
        look = (f"git -C {self.root} ls-files -o --exclude-standard 'runs/*/*' > {during}; "
                f"ls {self.root}/runs/*/logs/iter-01.jsonl >> {during}")
        self.script({"shell": [look], "cut": os.getpid()})
        self.assertEqual(self.start("one")[0], 130)
        self.assertRegex(during.read_text(), r"\A/\S+/iter-01.jsonl\n\Z")       # there is a log, and git doesn't see it
        self.assertEqual(seen(), "")
        self.script({"shell": ["echo hello > hello.txt"]})
        self.assertEqual(self.start("one")[0], 0)
        self.assertIn("/logs/iter-01.jsonl", seen())
        self.assertFalse((self.runs()[0] / ".gitignore").exists())

    def test_pi_reopens_the_conversation(self):
        self.script({"shell": ["echo half > hello.txt"], "cut": os.getpid()})
        rc, out = self.start("one")
        self.assertEqual(rc, 130, out)
        rdir = self.runs()[0]
        self.script({"shell": ["echo hello > hello.txt"]})
        rc, out = self.start("one")
        self.assertEqual(rc, 0, out)
        self.assertEqual(self.runs(), [rdir])
        (first, prompt), (second, note) = self.sessions()
        self.assertEqual(first, second)
        self.assertEqual((prompt, note), ("Write hello.txt\n", cutoff.NOTE))
        log = (rdir / "logs" / "iter-01.jsonl").read_text()
        self.assertEqual(log.count('"session_meta"'), 2)        # one conversation, one log
        self.assertIn("This session was interrupted", log)
        done = self.info()
        self.assertEqual((done["status"], done["metrics"]["output_tokens"]), ("complete", 100))
        self.assertEqual([c["passed"] for c in done["checks"]], [True])
        self.assertEqual((rdir / "prompt.md").read_text(), "Write hello.txt\n")
        self.assertEqual(harness.saved_session(rdir / "repo"), "")     # deleted once the run ended

    def test_a_crash_keeps_the_first_part_of_the_log(self):
        self.script({"cut": os.getpid()})
        self.start("one")
        rdir = self.runs()[0]
        (rdir / "logs" / "iterations.jsonl").unlink()
        info = {k: v for k, v in self.info().items() if k not in ("seconds", "finished")}
        (rdir / "run.json").write_text(json.dumps({**info, "status": "running"}))
        self.script({"shell": ["echo hello > hello.txt"]})
        rc, out = self.start("one")
        self.assertEqual(rc, 0, out)
        records = report.session_records(rdir)
        self.assertEqual([(r["task"], r["interrupted"], r["output_tokens"]) for r in records],
                         [("single", True, 50), ("single", False, 50)])


class PidTests(IsolatedTest):
    def test_a_pid_from_before_a_restart_is_dead(self):
        self.assertTrue(proc.pid_alive(os.getpid()))
        with mock.patch.object(proc, "booted_at", return_value=1000.0):
            self.assertTrue(proc.pid_alive(os.getpid(), 2000))
            self.assertFalse(proc.pid_alive(os.getpid(), 500))
        self.assertGreater(proc.booted_at(), 0)
        plan = Plan(self.tmp)
        plan.create("goal")
        plan.acquire_lock()
        self.assertEqual(plan.lock_owner(), os.getpid())
        os.utime(Path(plan.lock_path), (1000, 1000))
        self.assertIsNone(plan.lock_owner())


if __name__ == "__main__":
    unittest.main()
