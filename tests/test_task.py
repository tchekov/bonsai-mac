"""The task loop, driven end to end by a fake `pi` (tests/fake_pi.py)."""
import json
import os
import subprocess
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

from helpers import FAKE_PI, IsolatedTest, flat, terminal, too_wide

from bonsai import cloud, cutoff, events, garden, harness, machine, models, preflight, proc, rules, runners, session, summary, task, ui
from bonsai.config import Settings
from bonsai.plan import Plan

SRC = Path(__file__).resolve().parents[1] / "src"

FORGETFUL_T0 = """import json
p = '.bonsai/state.json'
d = json.load(open(p))
d['tasks'][0]['status'] = 'done'          # marks T0 done ...
d['tasks'] += [{'id': 'T1', 'title': 'first', 'status': 'pending'},
               {'id': 'T2', 'title': 'second', 'status': 'pending'}]
d['next_task_id'] = 'T0'                  # ... but forgets to move next_task_id
d['status'] = 'pending'
json.dump(d, open(p, 'w'), indent=2)
"""


def step(*shell, exit=0, turns=None, **more):
    """One scripted session: commands the agent runs, then its steps (tests/fake_pi.py)."""
    return {"shell": list(shell), "exit": exit, **({"turns": turns} if turns else {}), **more}


# A whole plan in one session
ALL_DONE = ("add T1", "bonsai checkpoint --task T1 --status done", "bonsai checkpoint --task T0 --status done")
FULL = [{"total": 90000}]        # one step that ends past what the default profile holds


def pin_windows() -> None:
    """The windows these tests were written for, whatever the built-in profiles are now: fast,
    the default of a task, at 48K, and long at 96K."""
    path = Settings.path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"profiles": {"bonsai": {"long": {"context": 98304}, "fast": {"context": 49152}}}}))


class TaskLoopTests(IsolatedTest):
    """No sandbox: Linux has none for Pi, and the fake needs none."""

    def setUp(self):
        super().setUp()
        pin_windows()
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        FAKE_PI.chmod(0o755)
        (self.bin / "pi").symlink_to(FAKE_PI)
        (self.bin / "bonsai").write_text(
            f"#!/bin/sh\nPYTHONPATH={SRC} exec {sys.executable} -m bonsai \"$@\"\n")
        (self.bin / "bonsai").chmod(0o755)
        (self.tmp / "forgetful.py").write_text(FORGETFUL_T0)
        self._path = os.environ["PATH"]
        os.environ["PATH"] = f"{self.bin}:{self._path}"
        self.fake = self.home / ".fake-pi"
        self.fake.mkdir()
        self.project = self.tmp / "proj"
        self.project.mkdir()
        self.settings = Settings.load()
        for p in (mock.patch.object(preflight, "ensure_server"),
                  mock.patch.object(task.server, "is_up", return_value=True),
                  mock.patch.object(task.server, "api_key", return_value="sk-test"),
                  mock.patch.object(proc, "keep_awake", return_value=None)):
            p.start()
            self.addCleanup(p.stop)

    def tearDown(self):
        os.environ["PATH"] = self._path
        super().tearDown()

    def script(self, *steps):
        (self.fake / "script.json").write_text(json.dumps(list(steps)))
        (self.fake / "script.json.n").unlink(missing_ok=True)

    def run_task(self, goal="", unsafe_no_sandbox=True, **kw):
        opts = task.TaskOptions(directory=self.project, goal=goal, unsafe_no_sandbox=unsafe_no_sandbox, **kw)
        return self.capture(task.run_task, opts, self.settings)

    def runs(self):
        """The arguments of every session."""
        try:
            calls = [json.loads(l) for l in (self.fake / "pi.log").read_text().splitlines()]
        except FileNotFoundError:
            return []
        return [c for c in calls if "--mode" in c]

    def prompts(self):
        """The message every session started with, on one line each."""
        return (self.fake / "prompts.txt").read_text().splitlines()

    def titles(self):
        return [c[c.index("--name") + 1] for c in self.runs()]

    def records(self):
        path = self.project / ".bonsai/logs/iterations.jsonl"
        return [json.loads(l) for l in path.read_text().splitlines()]

    def test_happy_path(self):
        self.script(
            step("add T1 T2", "bonsai checkpoint --task T0 --status done --result '2 tasks'", cli=True),
            step("bonsai checkpoint --task T1 --status done --command true --result ok"),
            step("bonsai checkpoint --task T2 --status done --command true --result ok"),
        )
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 0, out)
        self.assertEqual(self.titles(), ["proj #01 T0: Break the goal into small tasks",
                                         "proj #02 T1: task T1", "proj #03 T2: task T2"])
        run = self.runs()[1]
        self.assertEqual(run[:2], ["--mode", "rpc"])      # the prompt goes in on stdin
        for flag in ("--no-extensions", "--no-mcp", "--no-skills", "--no-context-files", "--offline"):
            self.assertIn(flag, run)
        self.assertEqual(run[-2:], ["--thinking", "high"])
        self.assertEqual(run[run.index("--model") + 1], "bonsai/bonsai-fast")
        agent = Path(run[run.index("--agent-dir") + 1])
        self.assertNotIn(self.project.resolve(), agent.parents)          # Pi's config is outside the project
        self.assertIn("This session's task: T1", self.prompts()[1])
        self.assertIn("plan complete", out)
        records = self.records()
        self.assertEqual(len(records), 3)
        self.assertEqual([r["harness"] for r in records], ["pi"] * 3)
        self.assertEqual(records[0]["session_id"], self.runs()[0][self.runs()[0].index("--session-id") + 1])
        self.assertIsNone(Plan(self.project).lock_owner())

    def files(self):
        return {str(p.relative_to(self.tmp)): p.read_bytes() for p in self.tmp.rglob("*") if p.is_file()}

    def dry_run(self, goal="", **kw):
        """`bonsai task --dry-run`: it must start nothing and write nothing anywhere."""
        before = self.files()
        with mock.patch.object(task.server, "unavailable", return_value=""), \
                mock.patch.object(preflight, "ensure_target") as ensure:
            rc, out = self.run_task(goal, dry_run=True, **kw)
        ensure.assert_not_called()
        self.assertEqual(self.files(), before)
        return rc, flat(out)

    def test_dry_run_of_a_new_goal(self):
        with mock.patch.object(task.server, "is_up", return_value=False), \
                mock.patch.object(task.server.cfg, "find_llama_swap", return_value=Path("/bin/llama-swap")):
            rc, out = self.dry_run("Build it; make test must pass")
        self.assertEqual(rc, 0, out)
        for text in ("Build it; make test must pass", "fast (48K", "made in the first session", "or 30 sessions",
                     "the model server is stopped; a run would start it and load bonsai · fast",
                     "nothing was started"):
            self.assertIn(text, out)
        self.assertNotIn("bonsai watch", out)
        self.assertEqual(self.runs(), [])

    def test_dry_run_of_a_plan_names_the_task_that_the_run_then_starts_with(self):
        plan = Plan(self.project)
        plan.create("Build it")
        state = plan.load()
        state["tasks"][0]["status"] = "done"
        state["tasks"] += [{"id": f"T{n}", "title": f"task {n}", "status": "pending"} for n in (1, 2)]
        plan.state_path.write_text(json.dumps(state))
        plan.set_aside("T1", "changed nothing twice")
        rc, out = self.dry_run()
        self.assertEqual(rc, 0, out)
        self.assertIn("1 of 3 tasks done", out)
        self.assertIn("the first session would work on T1, task 1, which gets a fresh start", out)
        self.assertIn("with 1 of 3 tasks done, would be archived; a run would ask first", self.dry_run("Another")[1])
        self.script(step("bonsai checkpoint --task T1 --status done"), step("bonsai checkpoint --task T2 --status done"))
        self.assertEqual(self.run_task()[0], 0)
        self.assertEqual(self.titles()[0], "proj #01 T1: task 1")
        self.assertIn("the plan is complete, so a run would do nothing", self.dry_run()[1])

    def test_dry_run_when_only_the_agents_blocked_tasks_are_left(self):
        plan = Plan(self.project)
        plan.create("Build it")
        plan.checkpoint("T0", status="blocked", result="which database?")
        rc, out = self.dry_run()
        self.assertIn("a run would stop at once: T0 (which database?)", out)

    def test_dry_run_says_what_would_stop_the_run(self):
        with mock.patch.object(task.server, "unavailable", return_value="the model is missing; run `bonsai setup`"):
            rc, out = self.run_task("Build it", dry_run=True)
        self.assertEqual(rc, 1)
        self.assertIn("the model is missing", out)
        with mock.patch.object(task.server, "is_up", return_value=False), \
                mock.patch.object(task.server.cfg, "find_llama_swap", return_value=None):
            rc, out = self.dry_run("Build it")
        self.assertEqual(rc, 1)
        self.assertIn("llama-swap not found; run `bonsai setup`", out)
        subprocess.run(["git", "init", "-q", str(self.project)], check=True)
        task.trust_git_config(self.project.resolve(), task.gitsafe.snapshot(self.project))
        subprocess.run(["git", "-C", str(self.project), "config", "core.fsmonitor", "/tmp/x"], check=True)
        rc, out = self.dry_run("Build it")
        self.assertIn("a run would first ask if you trust a new git setting that runs a program: core.fsmonitor", out)

    def test_dry_run_fits_a_narrow_terminal(self):
        plan = Plan(self.project)
        plan.create("a goal that goes on for longer than any terminal is wide " * 9)
        for cols in (60, 80):
            with terminal(cols), mock.patch.object(task.server, "unavailable", return_value=""):
                _, out = self.run_task(dry_run=True)
            self.assertEqual(too_wide(out, cols), [])

    def test_a_run_fits_a_narrow_terminal(self):
        """The live view, each session's summary, a failed session and the end of the run, at the
        narrowest width bonsai lays out for."""
        said = "a sentence the model wrote that goes on for longer than any terminal is wide " * 2
        talk = [{"thinking": said, "text": f"{said}\n- {said}", "command": "bonsai checkpoint"}]
        self.script(
            step("add T1 T2", "bonsai checkpoint --task T0 --status done --result '2 tasks'", turns=talk),
            step(error="Connection refused " * 8),
            step("bonsai checkpoint --task T1 --status done --command true --result ok"),
            step("bonsai checkpoint --task T2 --status done --command true --result ok"),
        )
        with terminal(60):
            rc, out = self.run_task("Build it, " * 20)
        self.assertEqual(rc, 0, out)
        self.assertIn("Connection refused", out)
        self.assertEqual(too_wide(out, 60), [], out)

    def test_next_session_is_named_after_the_real_next_task(self):
        self.script(step(f"{sys.executable} {self.tmp / 'forgetful.py'}"),
                    step("bonsai checkpoint --task T1 --status done"),
                    step("bonsai checkpoint --task T2 --status done"))
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 0, out)
        self.assertEqual([t.split(":")[0] for t in self.titles()],
                         ["proj #01 T0", "proj #02 T1", "proj #03 T2"])

    def test_session_is_ended_when_the_agent_keeps_going(self):
        turns = [{}, {"command": "bonsai checkpoint --task T2 --next 'go on'"}, {}, {}]
        self.script(
            step("add T1 T2", "bonsai checkpoint --task T0 --status done"),
            # T1 is marked done, then the agent carries on into T2 in the same session
            step("bonsai checkpoint --task T1 --status done", turns=turns),
            step("bonsai checkpoint --task T2 --status done"),
        )
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 0, out)
        self.assertIn("ending the session: T1 is finished and the agent started T2", out)
        self.assertEqual([t.split(":")[0] for t in self.titles()], ["proj #01 T0", "proj #02 T1", "proj #03 T2"])

    def test_memory_notes_name_the_wallpaper_and_the_profile_to_use_meanwhile(self):
        big = models.make_profile("big", {"wired_gb": 13.3})     # at the cliff
        with mock.patch.object(machine, "video_memory", return_value=3.9):
            _, out = self.capture(preflight.memory_notes, big)
        self.assertIn("moving wallpaper or screen saver holds 3.9 GB", out)
        self.assertIn("still wallpaper", out)
        self.assertIn("use `-p lite` while you work", out)
        with mock.patch.object(machine, "video_memory", return_value=0.1):
            _, out = self.capture(preflight.memory_notes, big)
        self.assertNotIn("wallpaper", out)
        self.assertIn("close browsers", out)
        with mock.patch.object(machine, "video_memory", return_value=0.0):
            _, out = self.capture(preflight.memory_notes, self.settings.profile("lite"))
        self.assertEqual(out.strip(), "")

    def test_running_out_of_memory_pauses_the_server_and_resumes_the_task(self):
        from bonsai import server, session
        from bonsai.machine import Memory
        gb = 2 ** 30
        flag = self.tmp / "tight"
        self.script(step("add T1", "bonsai checkpoint --task T0 --status done"),
                    step("bonsai checkpoint --task T1 --next 'go on'", f"touch {flag}", "sleep 0.5"),
                    step("bonsai checkpoint --task T1 --status done"))

        def reading():
            wired = 15.5 if flag.exists() else 12.5
            return Memory(wired=int(wired * gb), free=gb, total=16 * gb, pressure="warn")
        stops = []
        with mock.patch.object(machine, "memory", side_effect=reading), \
                mock.patch.object(server, "stop", side_effect=lambda s: (stops.append(1), flag.unlink())), \
                mock.patch.object(session, "MEMORY_SAMPLE_SECS", 0), \
                mock.patch.object(task, "MEMORY_PAUSE_SECS", 0):
            rc, out = self.run_task("Build it")
        self.assertEqual(rc, 0, out)
        self.assertEqual(stops, [1])
        self.assertIn("ending the session: wired memory is at 15.5 of 16 GB", out)
        self.assertIn("the Mac is running out of memory (pause 1 of 3)", out)
        runs = self.prompts()
        self.assertEqual(len(runs), 3)
        self.assertIn("was ended because the Mac ran out of memory", runs[2])
        recs = self.records()
        self.assertEqual([r["memory_full"] for r in recs], [False, True, False])

    def test_the_next_session_is_told_which_output_filled_the_last_one(self):
        read = {"total": 9000, "command": f"cd {self.project} && cat big.csv", "result": "x,y\n" * 8000}
        full = [step(f"bonsai checkpoint --task T1 --next 'try {i}'", turns=[read, *FULL]) for i in range(2)]
        self.script(step("add T1", "bonsai checkpoint --task T0 --status done"), *full,
                    step("bonsai checkpoint --task T1 --next 'try 3'"), step("bonsai checkpoint --task T1 --status done"))
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 0, out)
        again, replan, fresh = self.prompts()[2:]
        big = "One output filled much of its context: bash `cat big.csv` (32,000 characters). Don't print all of that"
        self.assertIn(big, again)
        self.assertIn("The previous session on T1 filled its context and was ended. " + big, replan)
        self.assertNotIn("The previous session", fresh)

    def test_a_goal_check_goes_on_until_no_point_is_open(self):
        """More sessions than any other task gets, because each one gets a point done."""
        def write(ticked):
            lines = [f"'- [x] point {i} => `make`: ok'" if i < ticked else f"'- [ ] point {i}'" for i in range(5)]
            return f"printf '%s\\n' {' '.join(lines)} > .bonsai/CHECKS.md"
        rename = "sed -i.bak 's/task T1/goal check: all of it/' .bonsai/state.json"
        done = "bonsai checkpoint --task T1 --status done"
        self.script(step("add T1", rename, "bonsai checkpoint --task T0 --status done"),
                    *[step(write(n), done + " || true", cli=True) for n in range(6)])
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 0, out)
        self.assertEqual([r["goal_check"] for r in self.records()], [None] + [
            {"points": 5, "open": 5 - n, "closed": 1} for n in range(6)])
        self.assertIn("5 of 5 in .bonsai/CHECKS.md: - [ ] point 0", self.prompts()[2])
        self.assertIn("1 of 5 in .bonsai/CHECKS.md: - [ ] point 4", self.prompts()[6])

    def test_task_that_never_fits_is_replanned_then_stops_the_run(self):
        self.script(step("add T1", "bonsai checkpoint --task T0 --status done"),
                    *[step(f"bonsai checkpoint --task T1 --next 'try {i}'", turns=FULL) for i in range(7)])
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 2)                              # stopped, not failed
        runs = self.prompts()
        # T0, two full sessions, the re-plan (its own full context doesn't count), two more full ones
        self.assertEqual(len(runs), 6)
        self.assertIn("ending the session: the context is nearly full (90.0K)", out)
        self.assertNotIn("filled its context", runs[1])
        self.assertIn("The previous session on T1 filled its context", runs[2])
        self.assertIn("This session re-plans T1", runs[3])
        self.assertIn("Do not edit source files", runs[3])
        self.assertNotIn("re-plans", runs[4])
        self.assertNotIn("filled its context", runs[4])   # the re-plan left a fresh checkpoint
        self.assertIn("The previous session on T1 filled its context", runs[5])
        self.assertIn("T1 filled the context 2 sessions in a row after it was re-planned", out)
        recs = self.records()
        self.assertEqual([r["replan"] for r in recs], [False, False, False, True, False, False])
        self.assertEqual([r["context_full"] for r in recs], [False] + [True] * 5)

    def stuck(self, tid, n=6):
        """The sessions of a task that never gets done: three, the re-plan, two more. They end by
        themselves; test_rules has the other ways, and how they mix."""
        return [step(f"bonsai checkpoint --task {tid} --next 'try {i}'") for i in range(n)]

    def test_a_stuck_task_is_set_aside_and_gets_a_second_try_at_the_end(self):
        # Four Bonsai runs in December ended at their first stuck task, three with others not started.
        self.script(step("add T1 T2", "bonsai checkpoint --task T0 --status done"), *self.stuck("T1"),
                    step("bonsai checkpoint --task T2 --status done"),
                    step("bonsai checkpoint --task T1 --status done"))
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 0, out)
        self.assertIn("T1 is still not done 2 sessions after it was re-planned; it is set aside", flat(out))
        self.assertIn("plan complete", out)
        self.assertEqual([r["task"] for r in self.records()], ["T0"] + ["T1"] * 6 + ["T2", "T1"])
        self.assertEqual([r["retry"] for r in self.records()], [False] * 8 + [True])
        self.assertIn("T1 is not done after 3 sessions: this session only re-plans it", out)
        self.assertIn("T1 is not done after 3 sessions; their file edits are kept", self.prompts()[4])
        self.assertIn("- T1 blocked: task T1", self.prompts()[7])
        self.assertIn("This is its second and last try", self.prompts()[8])
        self.assertIn("next step: try 5", self.prompts()[8])        # its last checkpoint is kept

    def test_an_interrupted_second_try_goes_on_and_ends_the_run_when_it_fails(self):
        self.script(step("add T1 T2", "bonsai checkpoint --task T0 --status done"), *self.stuck("T1"))
        self.run_task("Build it", max_iter=7)
        self.script(step("bonsai checkpoint --task T2 --status done"), *self.stuck("T1", 1))
        rc, out = self.run_task(resumed=True, max_iter=9)               # stops within the second try
        self.assertEqual([r["task"] for r in self.records()][7:], ["T2", "T1"])
        self.assertIn("--max-sessions 9", out)
        self.script(*self.stuck("T1", 3))
        opts = task.TaskOptions(directory=self.project, resumed=True, unsafe_no_sandbox=True)
        rc, out = self.capture(task.run_task, opts, self.settings)
        self.assertEqual((rc, len(self.runs())), (2, 10), out)          # one more session, not two
        self.assertEqual(opts.stop_reason,
                         "only blocked tasks are left: T1 (is still not done after 2 more sessions)")
        # started again by the user, it gets a fresh start
        self.script(step("bonsai checkpoint --task T1 --status done"))
        rc, out = self.run_task()
        self.assertEqual(rc, 0, out)

    def test_a_crash_in_the_first_session_of_a_second_try_does_not_shorten_it(self):
        self.script(step("add T1 T2", "bonsai checkpoint --task T0 --status done"), *self.stuck("T1"),
                    step("bonsai checkpoint --task T2 --status done"))
        real = session.run_session

        def crash(launch, *args, **kw):
            if "second and last try" in launch.prompt:
                raise SystemExit("the Mac restarted")
            return real(launch, *args, **kw)
        with mock.patch.object(session, "run_session", crash), self.assertRaises(SystemExit):
            self.run_task("Build it")
        self.assertEqual([r["task"] for r in self.records()], ["T0"] + ["T1"] * 6 + ["T2"])     # no record of it
        self.script(*self.stuck("T1", 3))
        opts = task.TaskOptions(directory=self.project, resumed=True, unsafe_no_sandbox=True)
        rc, out = self.capture(task.run_task, opts, self.settings)
        self.assertEqual((rc, [r["task"] for r in self.records()][8:]), (2, ["T1", "T1"]), out)
        self.assertEqual(opts.stop_reason,
                         "only blocked tasks are left: T1 (is still not done after 2 more sessions)")

    def test_three_stuck_tasks_in_a_row_stop_the_run(self):
        self.script(step("add T1 T2 T3 T4 T5", "bonsai checkpoint --task T0 --status done"),
                    *self.stuck("T1", 3), step("bonsai checkpoint --task T2 --status done"),
                    *self.stuck("T3", 3), *self.stuck("T4", 3), *self.stuck("T5", 3))
        with mock.patch.multiple(rules, TASK_SESSIONS_REPLAN=1, TASK_SESSIONS_AFTER_REPLAN=1):
            rc, out = self.run_task("Build it")
        self.assertEqual(rc, 2, out)
        self.assertEqual([r["task"] for r in self.records()],
                         ["T0", "T1", "T1", "T1", "T2"] + ["T3"] * 3 + ["T4"] * 3 + ["T5"] * 3)
        self.assertIn("T3, T4, T5 got stuck in a row. Blocked now: T1 (", flat(out))

    def test_a_task_the_agent_blocks_does_not_stop_the_others(self):
        self.script(step("add T1 T2", "bonsai checkpoint --task T0 --status done"),
                    step("bonsai checkpoint --task T1 --status blocked --result 'needs T2'"),
                    step("bonsai checkpoint --task T2 --status done"),
                    step("bonsai checkpoint --task T1 --status blocked --result 'which port?'"))
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 2, out)
        self.assertEqual([r["task"] for r in self.records()], ["T0", "T1", "T2", "T1"])
        self.assertIn("only blocked tasks are left: T1 (which port?)", flat(out))
        rc, out = self.run_task()                            # it asked something: only an answer helps
        self.assertEqual((rc, len(self.runs())), (2, 4))

    def test_a_session_without_progress_twice_sets_the_task_aside(self):
        self.script(step("add T1 T2", "bonsai checkpoint --task T0 --status done"), step(), step(),
                    step("bonsai checkpoint --task T2 --status done"),
                    step("bonsai checkpoint --task T1 --status done"))
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 0, out)
        self.assertIn("T1 made no progress", flat(out))

    def test_t0_that_fills_its_context_keeps_the_tasks_it_wrote(self):
        self.script(step("add T1", turns=FULL), step("echo a > a", turns=FULL), step("echo b > b", turns=FULL),
                    step("bonsai checkpoint --task T1 --status done"),
                    step("bonsai checkpoint --task T0 --status done"))
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 0, out)
        self.assertNotIn("re-plans", out)
        self.assertEqual([r["task"] for r in self.records()], ["T0", "T0", "T0", "T1", "T0"])
        self.assertIn("keep the tasks it wrote", self.prompts()[1])

    def test_every_session_gets_the_brief(self):
        self.script(step("add T1", "bonsai checkpoint --task T0 --status done --result 'one task'"),
                    step("bonsai checkpoint --task T1 --status done"))
        rc, out = self.run_task("Build it: exactly `f(a, b=1)`")
        self.assertEqual(rc, 0, out)
        for prompt in self.prompts():
            self.assertIn("<goal> Build it: exactly `f(a, b=1)` </goal>", prompt)
            self.assertNotIn("Read state.json", prompt)
        self.assertIn("- T0 done: one task", self.prompts()[1])

    def test_a_task_that_hands_over_to_its_split_runs_it_first(self):
        # json-patch 2026-12-18-0234: the re-plan moved T1's failing tests to T1b and left T1
        # "next: T1b …"; the run went to T1 twice more and stopped.
        self.script(step("add T1 T1b T2", "bonsai checkpoint --task T0 --status done"),
                    step("bonsai checkpoint --task T1 --next 'T1b: fix the tests, then make test'"),
                    step("bonsai checkpoint --task T1b --status done"),
                    step("bonsai checkpoint --task T1 --status done"),
                    step("bonsai checkpoint --task T2 --status done"))
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 0, out)
        runs = self.prompts()
        self.assertEqual(len(runs), 5)
        self.assertIn("This session's task: T1b", runs[2])
        self.assertIn("This session's task: T1 ", runs[3])

    def test_a_replan_that_finds_the_task_done_lets_the_run_go_on(self):
        self.script(step("add T1 T2", "bonsai checkpoint --task T0 --status done"),
                    step("bonsai checkpoint --task T1 --next 'a'", turns=FULL),
                    step("bonsai checkpoint --task T1 --next 'b'", turns=FULL),
                    step("bonsai checkpoint --task T1 --status done"),       # the re-plan: verify passes
                    step("bonsai checkpoint --task T2 --status done"))
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 0, out)
        self.assertIn("this session only re-plans it", out)
        self.assertIn("plan complete", out)

    def test_two_failures_stop_and_clean_up_sessions(self):
        self.script(*[step(error="Connection refused")] * 2)
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 1)
        self.assertIn("two failed sessions in a row", out)
        self.assertIn("Connection refused", out)
        self.assertEqual(list(harness.session_dir(self.project).rglob("*.jsonl")), [])

    def test_colour_codes_in_errors_are_not_printed(self):
        self.script(*[step(error="\x1b[91m\x1b[1mError: \x1b[0mbroken")] * 2)
        rc, out = self.run_task("Build it")
        self.assertIn("failed: Error: broken", out)

    def test_a_dead_model_process_is_explained(self):
        self.script(*[step(error="unspecific error: upstream command exited prematurely")] * 2)
        with mock.patch.object(preflight, "explain_server_failure") as explain:
            rc, out = self.run_task("Build it")
        self.assertEqual(rc, 1)
        self.assertEqual(explain.call_count, 2)

    def test_a_plan_without_tasks_is_not_done(self):
        """Neither for `bonsai checkpoint` nor when the agent writes it into state.json."""
        by_hand = "sed -i.bak 's/\"status\": \"in_progress\"/\"status\": \"done\"/' .bonsai/state.json"
        self.script(step("bonsai checkpoint --task T0 --status done --result '2 tasks' || echo refused > said",
                         "bonsai checkpoint --task T0 --next 'write the tasks'", cli=True),
                    step(by_hand), step(*ALL_DONE))
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 0, out)
        self.assertEqual((self.project / "said").read_text(), "refused\n")
        self.assertEqual([(r["task"], r["task_status"]) for r in self.records()],
                         [("T0", "in_progress"), ("T0", "pending"), ("T0", "done")])
        self.assertIn("An earlier session on T0 ended before it was done", self.prompts()[1])

    def test_stall_detection(self):
        self.script(step(), step(), step())
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 2)         # T0 is set aside, and no other task is left
        self.assertEqual(len(self.runs()), 2)
        self.assertIn("no progress", out)

    def test_max_iter(self):
        self.script(step("add T1 T2 T3", "bonsai checkpoint --task T0 --status done"),
                    step("bonsai checkpoint --task T1 --status done"))
        rc, out = self.run_task("Build it", max_iter=2)
        self.assertEqual(rc, 2)
        self.assertIn("--max-sessions 2", out)
        recs = self.records()
        self.assertEqual([bool(r.get("session_deleted")) for r in recs], [True, False])   # the newest stays
        # resuming continues the numbering and the plan
        self.script(step("bonsai checkpoint --task T2 --status done"),
                    step("bonsai checkpoint --task T3 --status done"))
        rc, out = self.run_task()
        self.assertEqual(rc, 0, out)
        self.assertEqual(self.titles()[-2:], ["proj #03 T2: task T2", "proj #04 T3: task T3"])
        self.assertIn("all runs", out)            # resumed: the total across calls is shown
        self.assertIn("4 sessions", out)

    def test_project_folder_replaced_mid_run(self):
        # The folder is moved away and a fresh copy put in its place during a session.
        moved = self.tmp / "moved"
        swap = f"cd / && mv {self.project} {moved} && mkdir {self.project}"
        self.script(step(swap))
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 1)
        self.assertIn("was moved, replaced or deleted", flat(out))
        self.assertNotIn("invalid state.json", out)

    def test_refuses_to_auto_approve_without_the_sandbox(self):
        self.script(step(*ALL_DONE))
        with mock.patch.object(harness, "sandbox_for", return_value=None):
            rc, out = self.run_task("Build it", unsafe_no_sandbox=False)
            self.assertEqual(rc, 1)
            self.assertIn("no sandbox for the agent on this system", out)
            self.assertEqual(self.runs(), [])
            self.assertFalse(Plan(self.project).exists())         # nothing created before the check
            rc, out = self.run_task("Build it", unsafe_no_sandbox=True)
        self.assertEqual(rc, 0, out)
        self.assertIn("running without one (--unsafe-no-sandbox)", out)

    def test_a_custom_profile_needs_no_setup(self):
        path = Settings.path()
        data = json.loads(path.read_text())
        data["profiles"] = {"bonsai": {"fast36": {"context": 36864, "kv": "f16", "wired_gb": 12.5}}}
        path.write_text(json.dumps(data))
        self.settings = Settings.load()
        self.script(step(*ALL_DONE))
        rc, out = self.run_task("Build it", profile="fast36")
        self.assertEqual(rc, 0, out)
        run = self.runs()[0]
        self.assertEqual(run[run.index("--model") + 1], "bonsai/bonsai-fast36")
        models = json.loads((harness.agent_dir(self.project) / "models.json").read_text())
        self.assertIn(36864 + harness.PI_WINDOW_MARGIN, [m["contextWindow"] for m in models["providers"]["bonsai"]["models"]])

    def test_local_model_id_maps_back_to_its_profile(self):
        self.script(step(*ALL_DONE))
        rc, out = self.run_task("Build it", model="bonsai/bonsai-lite")
        self.assertEqual(rc, 0, out)
        preflight.ensure_server.assert_called()

    def test_time_limit_stops_a_running_session(self):
        import time as _time
        self.script(step("bonsai checkpoint --task T0 --next 'keep going'", sleep=60))
        start = _time.monotonic()
        rc, out = self.run_task("Build it", max_minutes=0.02)  # 1.2 s
        self.assertLess(_time.monotonic() - start, 20)
        self.assertEqual(rc, 2, out)
        self.assertIn("ending the session: the time limit was reached", out)
        self.assertIn("reached --max-minutes 0.02 during T0", out)
        self.assertIn("limit    1s, until", out)  # announced in the banner
        self.assertTrue(self.records()[-1]["timed_out"])

    def ctrl_c(self, *steps, goal=""):
        """A run with these sessions and one more, in which Ctrl-C comes after its first step."""
        self.script(*steps, step(sleep=60))
        last = self.project / f".bonsai/logs/iter-{len(self.runs()) + len(steps) + 1:02d}.jsonl"

        def press(agent, *_):
            if last.exists() and '"step_finish"' in last.read_text() and agent.events.empty():
                raise KeyboardInterrupt
        with mock.patch.object(session, "_steer", press):
            rc, out = self.run_task(goal)
        self.assertEqual((rc, self.records()[-1]["interrupted"]), (130, True), out)
        self.assertIn("with a new one: `bonsai task --resume --fresh`", out)

    def test_a_run_is_noted_for_the_garden_only_if_it_is_on(self):
        self.settings.garden = True
        self.ctrl_c(goal="Build it")                            # before its first task was done
        for on, more in ((False, {}), (True, {"label": "an eval run"})):
            self.settings.garden = on
            self.script(step(*ALL_DONE))
            self.assertEqual(self.run_task("Build it", assume_yes=True, **more)[0], 0)
        self.assertFalse(garden.path().exists())
        self.script(step(*ALL_DONE))
        self.run_task("Build more", assume_yes=True)
        self.assertEqual([(p.name, p.tree.species, p.tree.sessions, p.tree.state) for p in garden.noted()],
                         [("proj", "pine", 1, "finished")])

    def cut_off(self):
        self.ctrl_c(step("add T1 T2", "bonsai checkpoint --task T0 --status done"), goal="Build it")

    def ids(self):
        return [c[c.index("--session-id") + 1] for c in self.runs()]

    def finish(self, **kw):
        self.script(step("bonsai checkpoint --task T1 --status done"), step("bonsai checkpoint --task T2 --status done"))
        rc, out = self.run_task(**kw)
        self.assertEqual(rc, 0, out)
        return out

    def test_a_session_that_was_cut_off_goes_on(self):
        self.cut_off()
        self.assertIn("a run would reopen the session on T1 that was cut off, task T1", self.dry_run()[1])
        scratch = harness.tmp_dir(self.project) / "note.txt"
        scratch.write_text("half")
        out = self.finish()
        self.assertIn("T1 goes on in the session that was cut off", out)
        _, cut, again, then = self.ids()
        self.assertEqual(again, cut)
        self.assertNotEqual(then, cut)
        prompt = self.prompts()[2]
        self.assertTrue(prompt.startswith(cutoff.NOTE + cutoff.PLAN_NOW), prompt)
        self.assertIn("## This task", prompt)
        self.assertNotIn("This session's task", prompt)         # the conversation has that already
        self.assertIn("This session's task: T2", self.prompts()[3])
        self.assertEqual([r["reopened"] for r in self.records()], [False, False, True, False])
        self.assertIn(cutoff.NOTE, (self.project / ".bonsai/logs/iter-03.jsonl").read_text())

    def test_fresh_begins_a_new_session_that_knows_of_the_last_one(self):
        self.cut_off()
        self.assertIn("the first session would work on T1", self.dry_run(fresh=True)[1])
        out = self.finish(fresh=True)
        self.assertNotIn("goes on in the session", out)
        self.assertEqual(len(set(self.ids())), 4)
        self.assertIn("The previous session on T1 was cut off", self.prompts()[2])
        self.assertNotIn("The previous session", self.prompts()[3])

    def test_a_session_that_pi_cannot_reopen_is_followed_by_a_new_one(self):
        self.cut_off()
        self.script(step(error="broken session"), step("bonsai checkpoint --task T1 --status done"),
                    step("bonsai checkpoint --task T2 --status done"))
        rc, out = self.run_task()
        self.assertEqual(rc, 0, out)
        _, cut, again, new, _ = self.ids()
        self.assertEqual((again, new == cut), (cut, False))
        self.assertIn("The previous session on T1 was cut off", self.prompts()[3])

    def test_cut_off_twice_the_session_stays_until_it_is_done(self):
        self.cut_off()
        self.ctrl_c()
        self.finish()
        self.assertEqual(len(set(self.ids()[1:4])), 1)

    def test_ctrl_c_before_the_first_step_does_not_lose_the_conversation(self):
        self.cut_off()
        for _ in range(2):
            with mock.patch.object(session, "_steer", side_effect=KeyboardInterrupt):
                self.assertEqual(self.run_task()[0], 130)
        self.assertEqual([r["steps"] for r in self.records()], [1, 1, 0, 0])
        self.finish()
        self.assertEqual(len({r["session_id"] for r in self.records()[1:5]}), 1)

    def answer(self, yes: bool):
        """Someone at the terminal, who answers a yes/no question."""
        return mock.patch.object(ui, "confirm", side_effect=lambda q, default=False, assume_yes=False: assume_yes or yes)

    def test_a_new_goal_asks_before_it_replaces_an_unfinished_plan(self):
        Plan(self.project).create("old goal")
        for kw in ({}, {"assume_yes": True}):
            self.script(step(*ALL_DONE))
            rc, out = self.run_task("new goal", **kw)
            self.assertIn("isn't finished, 0 of 1 tasks are done: old goal", flat(out))
            if not kw:                              # nobody is there to answer
                self.assertEqual((rc, self.runs()), (1, []))
                self.assertIn("not started (`-y` starts it without asking)", flat(out))
                self.assertEqual(Plan(self.project).load()["goal"], "old goal")
        self.assertEqual(rc, 0, out)
        self.assertEqual({p.load()["goal"] for p in Plan(self.project).every()}, {"old goal", "new goal"})
        self.assertEqual(Plan(self.project).load()["goal"], "new goal")

        self.script(step(*ALL_DONE))     # "new goal" is finished by now
        rc, out = self.run_task("third goal")
        self.assertEqual(rc, 0, out)
        self.assertNotIn("isn't finished", out)
        self.assertEqual(len(Plan(self.project).every()), 3)

    def test_a_new_goal_asks_when_the_plan_cannot_be_read(self):
        Plan(self.project).create("old goal")
        Plan(self.project).state_path.write_text("{")
        rc, out = self.run_task("new goal")
        self.assertEqual(rc, 1)
        self.assertIn("is not valid JSON", flat(out))

    def older_plan(self):
        """Plan 1 has T0 and T1 done and T2 left, plan 2 is the current one, both without commits of their own."""
        self.git("init", "-q")
        self.git("commit", "-q", "--allow-empty", "-m", "start")
        self.script(step("add T1 T2", "bonsai checkpoint --task T0 --status done"),
                    step("bonsai checkpoint --task T1 --status done"))
        self.run_task("Add JSON Pointer", max_iter=2)
        plan = Plan(self.project)
        self.date(plan, 2)
        self.script(step("add T1", "bonsai checkpoint --task T0 --status done"))
        self.run_task("Add JSON Patch", max_iter=1, assume_yes=True)
        self.script(step("bonsai checkpoint --task T2 --status done"))
        (self.fake / "pi.log").unlink()
        (self.fake / "prompts.txt").unlink()

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.project), "-c", "user.name=t", "-c", "user.email=t@t", *args],
                       check=True, capture_output=True)

    def date(self, plan, hours: int):
        """As if the plan had been made and worked on `hours` ago."""
        then = time.time() - hours * 3600
        state = plan.load()
        state["created"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(then))
        plan.state_path.write_text(json.dumps(state))
        for p in (plan.state_path, *plan.logs.glob("iter*")):
            os.utime(p, (then, then))

    def test_resume_n_goes_on_with_an_older_plan(self):
        self.older_plan()
        rc, out = self.run_task(resume=1)
        self.assertEqual(rc, 0, out)
        self.assertNotIn("the code may have changed", out)      # no commit, and only .bonsai/ isn't committed
        self.assertEqual(self.titles(), ["proj #03 T2: task T2"])       # its third session, on what was left
        self.assertNotIn("The code may have changed", self.prompts()[0])
        one, two = Plan(self.project).every()
        self.assertEqual((one.dir, one.load()["goal"], Plan.counts(one.load())),
                         (self.project / ".bonsai", "Add JSON Pointer", (3, 3)))
        self.assertEqual((two.load()["goal"], Plan.counts(two.load())), ("Add JSON Patch", (1, 2)))
        self.assertEqual(two.dir.parent, self.project / ".bonsai/archive")
        self.assertTrue((two.logs / "iter-01.jsonl").exists())
        self.assertFalse(Plan(self.project).lock_path.exists())

        self.run_task(resume=2, max_iter=0)         # and back
        self.assertEqual(Plan(self.project).load()["goal"], "Add JSON Patch")
        self.assertEqual(len(list((self.project / ".bonsai/archive").iterdir())), 1)
        rc, out = self.run_task(resume=1)
        self.assertEqual(rc, 1)
        self.assertIn("plan 1 is complete", out)
        self.assertIn("there is no plan 3", self.run_task(resume=3)[1])

    def test_resume_n_warns_when_the_code_may_have_changed(self):
        self.older_plan()
        (self.project / "a.c").write_text("1")
        self.git("add", "a.c")
        self.git("commit", "-q", "-m", "someone else's work")
        (self.project / "b.c").write_text("2")
        with mock.patch.object(preflight, "ensure_target") as ensure:
            rc, out = self.run_task(resume=1)
        ensure.assert_not_called()
        self.assertEqual(rc, 1)
        self.assertIn("plan 1 was last worked on: 1 commit, 1 uncommitted file", flat(out))
        self.assertIn("not started (`-y`", flat(out))
        self.assertEqual(Plan(self.project).load()["goal"], "Add JSON Patch")
        with self.answer(True):
            rc, out = self.run_task(resume=1)
        self.assertEqual(rc, 0, out)
        self.assertIn("switched to plan 1: Add JSON Pointer", out)
        self.assertIn(task.CODE_CHANGED.format(task="T2"), self.prompts()[0])

    def test_only_the_first_session_after_a_switch_hears_that_the_code_changed(self):
        self.older_plan()
        (self.project / "b.c").write_text("2")
        self.run_task(resume=1, assume_yes=True, max_iter=0)        # ends before it has a session
        self.assertTrue(Plan(self.project).load()["code_changed"])
        self.script(step(error="Connection refused"), step(), step("bonsai checkpoint --task T2 --status done"))
        rc, out = self.run_task()
        self.assertEqual(rc, 0, out)
        self.assertEqual(["The code may have changed" in p for p in self.prompts()], [True, True, False])
        self.assertEqual([r["changed"] for r in self.records()][-2:], [False, True])    # the note is no progress
        self.assertNotIn("code_changed", Plan(self.project).load())

    def test_resume_n_warns_without_git(self):
        Plan(self.project).create("one")
        self.date(Plan(self.project), 2)
        Plan(self.project).archive()
        Plan(self.project).create("two")
        rc, out = self.run_task(resume=1)
        self.assertEqual(rc, 1)
        self.assertIn("without git, bonsai can't tell", flat(out))

    def test_the_list_of_plans(self):
        self.assertEqual(self.capture(task.list_plans, Plan(self.project))[0], 1)
        self.older_plan()
        broken = self.project / ".bonsai/archive/broken"
        broken.mkdir()
        (broken / "state.json").write_text("{")
        for columns in (60, 80):
            with mock.patch.dict(os.environ, COLUMNS=str(columns)):
                rc, out = self.capture(task.list_plans, Plan(self.project))
            self.assertEqual(rc, 0)
            self.assertLessEqual(max(map(len, out.splitlines())), columns)
            self.assertRegex(out, r"(?m)^ +1  Add JSON Pointer +2 of 3  \d\d \w{3} \d\d:\d\d$")
            self.assertRegex(out, r"(?m)^  ●  2  Add JSON Patch +1 of 2 ")
            self.assertNotIn("broken", out)

    def test_cancel_puts_the_plan_away(self):
        plan = Plan(self.project)
        self.assertEqual(self.capture(task.cancel_plan, plan)[0], 1)        # nothing here
        self.assertFalse(plan.dir.exists())
        self.older_plan()
        self.assertIn("go on with ●: `bonsai task --resume` · cancel it", flat(self.capture(task.list_plans, plan)[1]))
        plan.lock_path.write_text(str(os.getppid()))        # a run that goes on
        rc, out = self.capture(task.cancel_plan, plan)
        self.assertEqual((rc, plan.exists(), plan.lock_path.exists()), (1, True, True), out)
        self.assertIn("Ctrl-C", out)
        plan.lock_path.unlink()
        rc, out = self.capture(task.cancel_plan, plan)
        self.assertEqual((rc, plan.exists(), plan.lock_owner()), (0, False, None), out)
        self.assertIn("cancelled: Add JSON Patch", out)
        self.assertIn("`bonsai task --resume 2`", out)
        self.assertEqual([p.load()["goal"] for p in plan.every()], ["Add JSON Pointer", "Add JSON Patch"])
        rc, out = self.run_task()
        self.assertEqual((rc, "list the older ones: `bonsai task`" in out), (1, True), out)
        rc, out = self.capture(task.list_plans, plan)
        self.assertEqual((rc, "●" in out, "`bonsai task --resume <number>`" in flat(out)), (0, False, True), out)
        self.assertTrue(self.capture(task.switch_plan, plan, 2, True)[0])
        self.assertEqual(plan.load()["goal"], "Add JSON Patch")
        plan.state_path.write_text("{")
        rc, out = self.capture(task.cancel_plan, plan)
        self.assertEqual((rc, plan.exists()), (0, False))
        self.assertIn("could not read", out)

    def test_resume_without_plan(self):
        rc, out = self.run_task()
        self.assertEqual(rc, 1)
        self.assertIn("no plan", out)

    def test_blocked_plan_stops_without_running(self):
        p = Plan(self.project)
        p.create("goal")
        p.checkpoint(task_id="T0", status="blocked", result="need an API key")
        with mock.patch.object(preflight, "ensure_target") as ensure:
            rc, out = self.run_task()               # nobody is there to answer
        self.assertEqual(rc, 2)
        self.assertEqual(self.runs(), [])
        ensure.assert_not_called()                  # so the model isn't loaded for nothing
        self.assertIn("only blocked tasks are left: T0 (need an API key)", flat(out))
        self.assertIn("`bonsai task --resume` in a terminal, without `-y`, asks you", flat(out))

    def blocked(self):
        """T1 is done, T2 waits for an answer, T3 got stuck."""
        plan = Plan(self.project)
        plan.create("goal")
        state = plan.load()
        state["tasks"] = [{"id": f"T{n}", "title": f"task {n}", "status": "pending"} for n in (1, 2, 3)]
        plan._save(state)
        plan.checkpoint("T1", status="done")
        plan.checkpoint("T2", status="blocked", result="which port may \x07the server use?")
        plan.set_aside("T2", "which port may \x07the server use?")
        plan.set_aside("T3", "changed nothing twice")
        return plan

    def test_the_answer_to_a_blocked_task_reaches_its_session(self):
        plan = self.blocked()
        self.script(step("bonsai checkpoint --task T2 --status done"), step("bonsai checkpoint --task T3 --status done"))
        with mock.patch.object(sys.stdin, "isatty", return_value=True), \
                mock.patch("builtins.input", return_value=" 8080, never below 1024 ") as asked:
            rc, out = self.run_task()
        self.assertEqual(rc, 0, out)
        self.assertEqual(asked.call_count, 1)                   # not about T3, which only got stuck
        self.assertIn("the agent says: which port may the server use?", flat(out))
        self.assertNotIn("\x07", out)
        self.assertIn("T2 goes on with your answer", out)
        self.assertEqual([t.split()[2] for t in self.titles()], ["T2:", "T3:"])
        self.assertIn("the user's answer: 8080, never below 1024 (you had asked: which port may", self.prompts()[0])
        self.assertNotIn("(you had asked", self.prompts()[1])
        self.assertEqual(Plan.tasks(plan.load())[1].answers[0]["answer"], "8080, never below 1024")

    def test_without_an_answer_it_stays_blocked(self):
        for answer, tty, yes in (("", True, False), ("8080", True, True), ("8080", False, False)):
            with self.subTest(answer=answer, tty=tty, yes=yes):
                plan = self.blocked()
                self.script(step("bonsai checkpoint --task T3 --status done"),
                            step("bonsai checkpoint --task T2 --status blocked --result 'which port?'"))
                with mock.patch.object(sys.stdin, "isatty", return_value=tty), \
                        mock.patch("builtins.input", return_value=answer):
                    rc, out = self.run_task(assume_yes=yes)
                self.assertEqual(rc, 2, out)
                self.assertEqual(Plan.tasks(plan.load())[1].answers, [])

    def test_dry_run_names_the_question_that_a_run_would_ask(self):
        self.blocked()
        with mock.patch.object(sys.stdin, "isatty", return_value=True):
            self.assertIn("a run would first ask you what the agent should know about T2 (which port may the server",
                          self.dry_run()[1])
        self.assertIn("the first session would work on T3", self.dry_run()[1])


    # -- the agent can write anything in the project; the runner must not trust it --

    def _git_init(self):
        subprocess.run(["git", "init", "-q", str(self.project)], check=True)
        subprocess.run(["git", "-C", str(self.project), "config", "user.email", "t@t"], check=True)
        subprocess.run(["git", "-C", str(self.project), "config", "user.name", "t"], check=True)

    def test_commit_after_each_session(self):
        self._git_init()
        subprocess.run(["git", "-C", str(self.project), "config", "core.hooksPath", ".husky"], check=True)
        self.script(step("echo hi > a.txt", *ALL_DONE))
        rc, out = self.run_task("Build it", commit=True)
        self.assertEqual(rc, 0, out)                    # settings the user made before are fine
        log = subprocess.run(["git", "-C", str(self.project), "log", "--format=%s"], capture_output=True,
                             text=True).stdout
        self.assertIn("bonsai: #01 T0", log)
        files = subprocess.run(["git", "-C", str(self.project), "ls-files"], capture_output=True,
                               text=True).stdout.split()
        self.assertIn(".bonsai/state.json", files)
        self.assertFalse(any(f.startswith(".bonsai/logs") for f in files))

    def test_commit_does_not_run_hooks_the_agent_wrote(self):
        self._git_init()
        marker = self.home / "hook-ran"
        hook = (f"printf '#!/bin/sh\\ntouch {marker}\\n' > .git/hooks/pre-commit && "
                "chmod +x .git/hooks/pre-commit")
        self.script(step("echo hi > a.txt", hook, *ALL_DONE))
        rc, out = self.run_task("Build it", commit=True)
        self.assertEqual(rc, 0, out)
        self.assertFalse(marker.exists(), "a hook from .git/hooks ran outside the sandbox")
        log = subprocess.run(["git", "-C", str(self.project), "log", "--format=%s"], capture_output=True,
                             text=True).stdout
        self.assertIn("bonsai: #01 T0", log)

    def test_git_config_that_runs_programs_stops_the_run(self):
        self._git_init()
        marker = self.home / "fsmonitor-ran"
        self.script(step("add T1", f"git config core.fsmonitor 'touch {marker}; false'",
                         "git config filter.x.clean 'touch {marker}'",
                         "bonsai checkpoint --task T0 --status done"),
                    step("bonsai checkpoint --task T1 --status done"))
        rc, out = self.run_task("Build it", commit=True)
        self.assertEqual(rc, 1, out)
        self.assertIn("core.fsmonitor, filter.x.clean", out)
        self.assertIn("the agent changed the project's git configuration", out)
        self.assertFalse(marker.exists())
        self.assertEqual(len(self.runs()), 1)  # no further session
        # resuming does not quietly accept what the agent planted
        rc, out = self.run_task()
        self.assertEqual(rc, 1, out)
        self.assertIn("appeared in this project since bonsai last ran here", out)
        self.assertEqual(len(self.runs()), 1)
        self.assertFalse(marker.exists())

    def test_symlinked_logs_are_not_written_through(self):
        victim = self.home / ".zshrc"
        victim.write_text("# mine\n")
        self.script(step("add T1", f"ln -s {victim} .bonsai/logs/iterations.jsonl",
                         f"ln -s {victim} .bonsai/logs/iter-02.jsonl",
                         "bonsai checkpoint --task T0 --status done"),
                    step("bonsai checkpoint --task T1 --status done"))
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 1, out)
        self.assertIn("symbolic link", out)
        self.assertEqual(victim.read_text(), "# mine\n")

    def test_symlinked_bonsai_folder_is_refused(self):
        elsewhere = self.home / "elsewhere"
        elsewhere.mkdir()
        self.script(step("add T1", f"rm -rf .bonsai/logs && ln -s {elsewhere} .bonsai/logs",
                         "bonsai checkpoint --task T0 --status done"),
                    step("bonsai checkpoint --task T1 --status done"))
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 1, out)
        self.assertEqual(list(elsewhere.iterdir()), [])

    def test_hard_linked_log_is_refused(self):
        victim = self.home / "notes.txt"
        victim.write_text("keep\n")
        self.script(step(f"ln {victim} .bonsai/logs/iterations.jsonl",
                         "bonsai checkpoint --task T0 --next 'more'"))
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 1, out)
        self.assertIn("hard link", out)
        self.assertEqual(victim.read_text(), "keep\n")

    def test_an_overflow_resumes_the_task(self):
        self.script(step("add T1", "bonsai checkpoint --task T0 --status done"),
                    step("bonsai checkpoint --task T1 --next 'part 2'",
                         error="400 the request exceeds the available context size, try increasing it"),
                    step("bonsai checkpoint --task T1 --status done"))
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 0, out)
        self.assertEqual(len(self.runs()), 3)
        self.assertIn("context is full", out)                             # the overflow ended the session ...
        self.assertNotIn("T1 failed", out)                                # ... and it was not a failure
        self.assertTrue(self.records()[1]["context_full"])

    def test_a_steering_message_reaches_the_running_session(self):
        from bonsai import steer
        self.script(
            {"shell": ["add T1",
                       "bonsai checkpoint --task T0 --status done"]},
            {"shell": ["bonsai checkpoint --task T1 --status done"], "await_steer": True},
        )
        steer.send(self.project, "left over from an earlier run")     # dropped when the run starts

        def typed_meanwhile():       # `bonsai steer` from another terminal while T1 works
            for _ in range(200):
                if (self.fake / "waiting").exists():
                    steer.send(self.project, "the tests are in tests/")
                    return
                time.sleep(0.05)
        import threading
        threading.Thread(target=typed_meanwhile, daemon=True).start()
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 0, out)
        self.assertEqual((self.fake / "steered.txt").read_text().strip(), "the tests are in tests/")
        self.assertIn("↪ you:", out)
        self.assertIn("the tests are in tests/", out)
        self.assertIn('bonsai steer "…"', out)

    def test_a_tool_call_that_never_ends_ends_the_session_and_resumes_the_task(self):
        # sqlite-reports, 2026-12-17: a recursive CTE that never ended held the session for
        # 8 minutes until Ctrl-C, with the run's limit at 480. Pi's bash has no default timeout.
        self.script(
            {"shell": ["add T1", "bonsai checkpoint --task T0 --status done"]},
            {"shell": ["bonsai checkpoint --task T1 --next 'run the report'"], "hang": True},
            {"shell": ["bonsai checkpoint --task T1 --status done"]},
        )
        with mock.patch.object(task.session, "tool_limit", return_value=1.0):
            rc, out = self.run_task("Build it")
        self.assertEqual(rc, 0, out)
        self.assertIn("ending the session: bash `sqlite3 velo.db < reports/03_revenue_by_month.sql` ran 1s "
                      "without finishing", " ".join(out.split()))
        self.assertEqual(json.loads((self.fake / "commands.txt").read_text())["type"], "abort")
        pid = int((self.fake / "hung.pid").read_text())
        from bonsai.proc import pid_alive
        self.assertFalse(pid_alive(pid))                                  # the hung command is gone
        prompts = self.prompts()
        self.assertEqual(len(prompts), 3)
        self.assertIn("was ended because a command ran 1s without finishing: bash `sqlite3 velo.db < "
                      "reports/03_revenue_by_month.sql`", prompts[2])     # the next session is told
        self.assertIn("give a command that could hang a timeout", prompts[2])
        self.assertNotIn("without finishing", prompts[1])
        records = self.records()
        self.assertIn("without finishing", records[1]["ended_early"])
        self.assertIn("1 session hung on `sqlite3 velo.db < reports/03_revenue_by_month.sql`", " ".join(out.split()))
        self.assertEqual(records[1]["tool_errors"], 0)                    # the runner's abort is no failure
        log = [json.loads(l) for l in (self.project / ".bonsai/logs/iter-02.jsonl").read_text().splitlines()]
        self.assertIn("tool_start", [e["type"] for e in log])            # the log shows what was running

    def test_a_nearly_full_context_tells_the_agent_to_wrap_up(self):
        self.script(
            {"shell": ["add T1", "bonsai checkpoint --task T0 --status done"]},
            # past 80% of fast's limit (~43K for Pi), while T1 is still in progress
            {"shell": ["bonsai checkpoint --task T1 --next 'tests'"], "total": 36000, "await_steer": True},
            {"shell": ["bonsai checkpoint --task T1 --status done"]},
        )
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 0, out)
        steered = (self.fake / "steered.txt").read_text()
        self.assertTrue(steered.startswith("[bonsai] Your context holds 36.0K tokens"), steered)
        self.assertIn("If T1 is finished", steered)
        self.assertIn("↪ bonsai:", out)
        records = self.records()
        self.assertEqual([r["nudged"] for r in records], [False, True, False])

    # -- status lines during sessions, stats after them --

    def fake_memory(self):
        gb = 2**30
        readings = iter([machine.Memory(wired=11 * gb, free=3 * gb, swap_used=1 * gb, pressure="normal")]
                        + [machine.Memory(wired=int(14.2 * gb), free=int(0.8 * gb), swap_used=int(1.5 * gb),
                                         total=16 * gb, pressure="warn")] * 1000)
        return mock.patch.object(machine, "memory", side_effect=lambda: next(readings))

    def test_status_lines_and_session_stats(self):
        self.script(step(*ALL_DONE, sleep=0.8, turns=[
            {"total": 30000, "input": 29000, "output": 900}, {"total": 41000, "input": 40000, "output": 1000}]))
        with self.fake_memory(), mock.patch.object(session, "MEMORY_SAMPLE_SECS", 0.1), \
                mock.patch.object(session, "status_interval", return_value=0.3), \
                mock.patch.object(machine, "power", return_value=machine.Power(31.5, "adapter")):
            rc, out = self.run_task("Build it", profile="long")
        self.assertEqual(rc, 0, out)
        self.assertIn("⏱", out)                                       # periodic line, also without a TTY
        self.assertIn("14.2 GB wired, 0.8 GB free", out)
        self.assertIn("ctx 41.0K/90K (44%)", out)    # against where the session ends (long: 96K less 6K)
        self.assertIn("memory low", out)
        self.assertRegex(flat(out), r"41\.0K of 96K context · 1\.9K written · .* t/s · 0 tool calls · 14\.2 GB wired · "
                              r"swap \+0\.5 GB · memory low")         # after the session
        memlog = [json.loads(l) for l in (self.project / ".bonsai/logs/memory-01.jsonl").read_text().splitlines()]
        self.assertGreaterEqual(len(memlog), 1)                         # a reading a minute, the first at once
        self.assertEqual((memlog[0]["s"], memlog[0]["wired_gb"]), (0, 11.0))
        self.assertEqual((memlog[0]["power_w"], memlog[0]["power_from"]), (31.5, "adapter"))
        rec = self.records()[-1]
        self.assertEqual((rec["peak_wired_gb"], rec["min_available_gb"], rec["swap_growth_gb"],
                          rec["memory_pressure"], rec["memory_level"]), (14.2, 0.8, 0.5, "warn", "low"))
        self.assertIn("memory", out)                                   # run totals at the end
        self.assertIn("wired peak 14.2 GB", out.split("tasks done")[-1])
        self.assertEqual((rec["peak_power_w"], rec["avg_power_w"]), (31.5, 31.5))
        self.assertGreater(rec["energy_wh"], 0)
        self.assertIn("peak 32 W · average 32 W", out.split("tasks done")[-1])      # run totals too

    def test_status_lines_can_be_turned_off(self):
        from bonsai.config import Settings
        (self.home / ".config" / "bonsai").mkdir(parents=True, exist_ok=True)
        (self.home / ".config" / "bonsai" / "config.json").write_text('{"status_minutes": 0}')
        self.assertEqual(session.status_interval(Settings.load()), 0)
        (self.home / ".config" / "bonsai" / "config.json").write_text('{"status_minutes": 3}')
        self.assertEqual(session.status_interval(Settings.load()), 180)
        self.assertEqual(session.status_interval(None), 600)

    def test_run_report_table_and_trends(self):
        from bonsai import ui
        starts = ["2026-12-02T20:20:03", "2026-12-02T23:10:00", "2026-12-03T00:02:00", "2026-12-03T00:08:00"]
        recs = [dict(n=i + 1, started=starts[i], task=f"T{i}", seconds=sec, tools=5, tool_errors=err, peak_context=pc,
                     avg_tok_per_s=sp, peak_wired_gb=12.0, swap_growth_gb=sw, first_step_s=44, task_status=st,
                     rc=rc, ended_early=early, context_full=full)
                for i, (sec, err, pc, sp, sw, st, rc, early, full) in enumerate([
                    (600, 0, 30000, 6.0, 0.0, "done", -15, "T0 is finished", False),
                    (2400, 1, 80000, 5.0, 2.0, "in_progress", -15, "context full", True),
                    (300, 0, 20000, 6.2, 0.0, "in_progress", 1, "", False),
                    (900, 0, 40000, 5.8, 0.5, "done", 0, "", False)])]
        head, rows = summary.session_table(recs, 98304)
        self.assertEqual(head[:4], ["#", "started", "task", "result"])
        self.assertEqual([r[1] for r in rows], ["Wed 20:20", "Wed 23:10", "Thu 00:02", "Thu 00:08"])  # two days
        self.assertEqual([r[1] for r in summary.session_table(recs[:2], 98304)[1]], ["20:20", "23:10"])
        self.assertEqual([r[3] for r in rows], ["done", "context full", "failed", "done"])
        self.assertEqual(rows[1][5], "5 (1✗)")
        self.assertEqual(rows[1][6], "80.0K  81%")
        rows, bars = summary.trend_rows(recs, columns=100)
        trends = {ui.strip_ansi(r[0]): r[1:] for r in rows}
        self.assertEqual(bars, 4)
        self.assertEqual(trends["peak ctx"], ["▂█▁▃", "20.0K", "42.5K", "80.0K"])
        self.assertEqual(trends["speed"][1:], ["5.0 t/s", "5.8 t/s", "6.2 t/s"])
        self.assertEqual(trends["swap"][1:], ["+0.0 GB", "+0.6 GB", "+2.0 GB"])
        rc, out = self.capture(summary.print_run_report, recs, 98304)
        lines = out.splitlines()
        start = next(i for i, line in enumerate(lines) if "Trends" in line)
        ends = {len(line.rstrip()) for line in lines[start + 1:] if line.strip()}
        self.assertEqual(len(ends), 1, out)                       # the right edge lines up
        rc, out = self.capture(summary.print_run_report, recs, 98304)
        self.assertIn("Trends  oldest first, one bar per session", out)
        rc, out = self.capture(summary.print_run_report, recs[:1], 98304)
        self.assertEqual(out.strip(), "")                     # one session: the totals say it all

    def test_trend_lines_fit_the_terminal(self):
        recs = [dict(seconds=300 + 97 * i, peak_context=20000 + 331 * i, avg_tok_per_s=5 + (i % 7) / 10,
                     peak_wired_gb=11.5 + (i % 5) / 10, swap_growth_gb=(i % 4) * 0.8) for i in range(120)]
        for columns in (60, 80, 100, 120, 200):
            rc, out = self.capture(summary.print_run_report, recs, 98304, columns)
            lines = out.splitlines()
            start = next(i for i, line in enumerate(lines) if "Trends" in line)
            longest = max(len(line) for line in lines[start:])
            _, bars = summary.trend_rows(recs, columns=columns)
            self.assertLessEqual(bars, summary.TREND_MAX_BARS)
            if bars > summary.TREND_MIN_BARS:
                self.assertLess(longest, columns, (columns, out))
            if columns >= 80:
                self.assertGreater(bars, summary.TREND_MIN_BARS, columns)
        self.assertEqual(summary.trend_rows(recs[:9], columns=200)[1], 9)     # never more bars than sessions
        rc, out = self.capture(summary.print_run_report, recs, 98304, 100)
        self.assertIn("120 sessions in", out)

    def test_run_summary(self):
        from bonsai import ui
        recs = [dict(seconds=600, steps=6, tools=5, tool_errors=1, first_step_s=44, peak_context=30000,
                     input_tokens=20000, cache_read_tokens=800000, output_tokens=3000, avg_tok_per_s=6.0,
                     peak_wired_gb=11.9, min_available_gb=1.1, swap_growth_gb=0.0, memory_pressure="normal",
                     task_status="done", rc=-15, ended_early="T1 is finished"),
                dict(seconds=1500, steps=12, tools=9, first_step_s=53, peak_context=60000, input_tokens=30000,
                     cache_read_tokens=400000, output_tokens=5000, avg_tok_per_s=5.4, peak_wired_gb=12.2,
                     min_available_gb=0.7, swap_growth_gb=3.3, memory_pressure="warn", task_status="in_progress",
                     rc=-15, ended_early="context full", context_full=True)]
        rows = {k: ui.strip_ansi(v) for k, v in summary.run_summary(recs, 98304, 2200)}
        self.assertEqual(rows["this run"], "2 sessions in 36m40s · 1 done, 1 ended early")
        self.assertEqual(rows["ended early"], "1 session filled its context")
        self.assertEqual(rows["work"], "18 steps · 14 tool calls, 1 failed · start-up 44s–53s")
        self.assertEqual(rows["tokens"], "context peak 60.0K of 96K (61%) · 1.2M in (1.2M from cache) · 8.0K out")
        self.assertEqual(rows["speed"], "5.7 t/s average · 5.4–6.0 per session")
        self.assertEqual(rows["memory"], "wired peak 12.2 GB · free ≥ 0.7 GB · swap +3.3 GB")
        for levels, said in ((("low", None), "· memory low"), (("critical", "low"), "· memory critical")):
            tight = [dict(r, memory_level=level) for r, level in zip(recs, levels)]
            self.assertTrue(ui.strip_ansi(dict(summary.run_summary(tight, 98304))["memory"]).endswith(said))
        self.assertNotIn("cost", rows)
        self.assertEqual(summary.run_summary([], 98304), [])
        paid = [dict(recs[0], cost=0.0246), dict(recs[1], cost=0.31)]
        self.assertEqual(dict(summary.run_summary(paid, 98304))["cost"], "$0.33")
        self.assertEqual(dict(summary.run_summary(paid[:1], 98304))["cost"], "$0.0246")
        # recorded by an earlier version, which ended long cloud sessions at midnight
        self.assertEqual(summary.session_result({"rc": -15, "date_changed": True, "ended_early": "x"}), "midnight")

    def test_the_summary_says_why_sessions_ended_early(self):
        from bonsai import ui
        done, going = dict(seconds=60, task_status="done"), dict(seconds=60, task_status="in_progress")
        full, hung = dict(going, context_full=True), dict(going, hung_tool="bash `node test.js`")
        self.assertNotIn("ended early", dict(summary.run_summary([done, dict(done, task_status="split")], 0)))
        recs = [done, full, full, hung, hung, dict(hung, hung_tool="bash `make test`"), dict(going, memory_full=True),
                dict(going, nudged=True), going, dict(going, failed=True), dict(going, timed_out=True)]
        rows = {k: ui.strip_ansi(v) for k, v in summary.run_summary(recs, 0)}
        self.assertEqual(rows["this run"], "11 sessions in 11m00s · 1 done, 10 ended early")
        self.assertEqual(rows["ended early"], (
            "2 sessions filled their context, 1 wrapped up with its context nearly full, 3 hung on `node test.js` and "
            "`make test`, 1 ended because the Mac ran out of memory, 1 stopped before its task was done, 1 failed, "
            "1 reached the time limit"))
        for columns in (60, 80):
            with mock.patch.dict(os.environ, {"COLUMNS": str(columns)}):
                _, out = self.capture(ui.kv, summary.run_summary(recs, 0))
            self.assertLessEqual(max(map(len, ui.strip_ansi(out).splitlines())), columns, out)
        self.assertEqual([row[3] for row in summary.session_table([hung, dict(going, memory_full=True)], 0)[1]],
                         ["hung", "memory full"])

    def test_our_own_abort_is_not_an_error(self):
        st = events.Stats()
        aborted = {"type": "error", "error": {"name": "MessageAbortedError", "data": {"message": "Aborted"}}}
        cut = {"type": "tool_use", "part": {"tool": "bash", "state": {"status": "error", "input": {}}}}
        st.add(cut, after_end=True)
        st.add(aborted, after_end=True)
        self.assertEqual((st.errors, st.tool_errors, st.tools), ([], 0, 1))
        st.add(aborted)                                         # an abort nobody asked for still counts
        self.assertEqual(st.errors, ["Aborted"])

    def test_cached_input_is_counted_and_labelled(self):
        st = events.Stats()
        st.add({"type": "step_finish", "part": {"tokens": {"total": 28000, "input": 1200, "output": 300,
                                                          "cache": {"read": 26500, "write": 0}}}})
        tokens = dict(summary.session_details(st, 98304))["tokens"]
        self.assertIn("27.7K in (26.5K from cache)", tokens)
        self.assertEqual(st.as_dict()["cache_read_tokens"], 26500)

    def test_no_memory_lines_off_macos(self):
        st = events.Stats()
        self.assertNotIn("memory", [k for k, _ in summary.session_details(st, 98304)])


class TaskHeaderTests(IsolatedTest):
    def test_header_is_as_wide_as_the_terminal(self):
        from bonsai import ui
        from bonsai.plan import Task
        for columns in (60, 80, 120):
            for title in ("Parse the pointer", "word " * 40):
                with self.subTest(columns=columns, title=title), terminal(columns):
                    header = task.task_header(Task(id="T3", title=title, status="pending", raw={}), 4)
                    self.assertEqual(ui.visible_len(header), columns)


class ReadNoteTests(IsolatedTest):
    """The read-size note counts files the task lists without line ranges, not whole files."""

    def note(self, ranges):
        from bonsai.plan import Task
        (self.tmp / "parson.c").write_text("x" * 90_000)        # ≈30K tokens
        tk = Task(id="T2", title="t", status="pending",
                  raw={"read_files": ["parson.c"], "read_ranges": ranges})
        target = mock.Mock(window=cloud.CloudModel("a/b", context=128_000))      # room for 90K
        return task.preflight_notes(tk, Plan(self.tmp), target)

    def test_a_big_file_read_in_ranges_is_fine(self):
        self.assertEqual(self.note(["parson.c:150-205", "parson.c:163"]), [])

    def test_a_big_file_without_ranges_is_noted(self):
        notes = self.note([])
        self.assertEqual(len(notes), 1)
        self.assertIn("parson.c", notes[0])
        self.assertIn("without line ranges", notes[0])
        self.assertEqual(self.note(["tests.c:1-40"]), notes)   # ranges of another file


class ActiveRunTests(IsolatedTest):
    def test_watch_finds_the_running_task_from_anywhere(self):
        project = self.tmp / "proj"
        plan = Plan(project)
        plan.create("g")
        plan.acquire_lock()
        runners.register(plan.project, local=True)
        elsewhere = self.tmp / "elsewhere"
        elsewhere.mkdir()
        old = os.getcwd()
        os.chdir(elsewhere)
        try:
            self.assertEqual(runners.active_project(), project.resolve())
            self.assertEqual(runners.resolve_task_dir(None), project.resolve())
            self.assertEqual(runners.resolve_task_dir(str(elsewhere)), elsewhere)  # --dir wins
            plan.release_lock()
            self.assertIsNone(runners.active_project())                           # stale entry ignored
            self.assertEqual(runners.resolve_task_dir(None), elsewhere.resolve())
            runners.unregister()
            self.assertEqual(list(runners.runners_dir().iterdir()), [])
        finally:
            os.chdir(old)

    def test_registry_is_cleared_after_a_run(self):
        with mock.patch.object(harness, "require", return_value=Path("/bin/false")), \
                mock.patch.object(harness, "check_sandbox", return_value=True), \
                mock.patch.object(preflight, "ensure_server"), mock.patch.object(proc, "keep_awake"), \
                mock.patch.object(task, "_loop", side_effect=lambda *a: (self.assertIsNotNone(runners.active_project()), 0)[1]):
            rc, out = self.capture(task.run_task, task.TaskOptions(directory=self.tmp / "p", goal="g"),
                                   Settings.load())
        self.assertEqual(rc, 0, out)
        self.assertIsNone(runners.active_project())
        self.assertEqual(list(runners.runners_dir().iterdir()), [])


class CleanTests(IsolatedTest):
    def test_a_run_keeps_only_its_newest_session(self):
        p = Plan(self.tmp / "proj")
        p.create("g")
        p.logs.mkdir(parents=True)
        recs = [{"n": i, "task": f"T{i}", "title": "t", "session_id": f"ses_{i}"} for i in range(3)]
        (p.logs / "iterations.jsonl").write_text("".join(json.dumps(r) + "\n" for r in recs))
        with mock.patch.object(harness, "delete_session", return_value=True) as delete:
            task.delete_old_sessions(p)
            task.delete_old_sessions(p)                               # recorded: not asked again
        self.assertEqual([c.args[1] for c in delete.call_args_list], ["ses_0", "ses_1"])
        kept = [json.loads(x) for x in (p.logs / "iterations.jsonl").read_text().splitlines()]
        self.assertEqual([r.get("session_deleted", False) for r in kept], [True, True, False])



class RunnerRegisterTests(IsolatedTest):
    """Several runs can go at once; what would cut their sessions off must know about all of them."""

    def _runner(self, name, pid, **info):
        project = self.tmp / name
        Plan(project).create("g")
        runners.runners_dir().mkdir(parents=True, exist_ok=True)
        (runners.runners_dir() / f"{pid}.json").write_text(json.dumps({"project": str(project), "pid": pid, **info}))
        return project

    def test_a_run_whose_process_is_gone_is_dropped(self):
        live = self._runner("a", 4242, local=False)
        self._runner("b", 4343)
        with mock.patch.object(Plan, "lock_owner", lambda plan: 4242 if plan.project == live.resolve() else None):
            self.assertEqual([r["project"] for r in runners.running_tasks()], [str(live)])
        self.assertFalse((runners.runners_dir() / "4343.json").exists())

    def test_single_eval_runs_count_while_their_process_lives(self):
        runners.runners_dir().mkdir(parents=True, exist_ok=True)
        for pid in (os.getppid(), 999_999_999):
            (runners.runners_dir() / f"{pid}.json").write_text(json.dumps(
                {"project": str(self.tmp), "pid": pid, "kind": "single", "local": True, "profile": "max"}))
        self.assertEqual([r["pid"] for r in runners.running_tasks()], [os.getppid()])
        self.assertFalse((runners.runners_dir() / "999999999.json").exists())

    def test_one_local_model_at_a_time(self):
        from bonsai.config import Settings
        settings = Settings.load()
        long_, max_ = preflight.Target.local(settings.profile("long")), preflight.Target.local(settings.profile("max"))
        other = [{"project": str(self.tmp / "a"), "pid": 4242, "local": True, "profile": "bonsai · max"}]
        with mock.patch.object(runners, "running_tasks", return_value=[{**other[0], "local": False}]):
            self.assertTrue(runners.local_model_free(long_, True))      # a run on a cloud model isn't in the way
        with mock.patch.object(runners, "running_tasks", return_value=other):
            rc, out = self.capture(runners.local_model_free, long_, False)
            self.assertFalse(rc)                                   # max there, long here: they'd swap
            self.assertIn("load the two models in turn", out)
            self.assertIn("kill 4242", out)
            rc, out = self.capture(runners.local_model_free, max_, False)
            self.assertFalse(rc)                                   # the same model: it asks, and nobody is there
            self.assertIn("not started (`-y`", out)
            self.assertTrue(self.capture(runners.local_model_free, max_, False, assume_yes=True)[0])
            rc, out = self.capture(runners.local_model_free, max_, True)
            self.assertFalse(rc)                                   # an eval run wants it alone
            self.assertTrue(runners.local_model_free(preflight.Target.of_cloud(cloud.CloudModel("a/b", context=1), settings), True))
            qwen4_max = preflight.Target.local(settings.profile("max", "qwen-35b"))
            self.assertFalse(self.capture(runners.local_model_free, qwen4_max, False)[0])   # same name, another model

    def test_why_the_model_server_failed(self):
        from bonsai import server
        server.log_file().parent.mkdir(parents=True, exist_ok=True)
        server.log_file().write_text("starting\n\x1b[31msrv  load_model: failed to allocate buffer\x1b[0m\n"
                                     "[llama-swap] upstream command exited prematurely\n")
        other = [{"project": str(self.tmp / "a"), "pid": 4242, "local": True, "profile": "max"}]
        with mock.patch.object(runners, "running_tasks", return_value=other), \
                mock.patch.object(machine, "memory_hogs", return_value=[("Safari", 3.2), ("node", 1.1)]):
            rc, out = self.capture(preflight.explain_server_failure)
        self.assertIn("another run uses the model server", out)
        self.assertIn("failed to allocate buffer", out)
        self.assertNotIn("\x1b[31m", out)
        self.assertIn("most memory now: Safari 3.2 GB, node 1.1 GB", out)

    def test_stop_asks_while_a_local_run_uses_the_server(self):
        from bonsai import cli
        with mock.patch("bonsai.runners.running_tasks", return_value=[{"project": str(self.tmp), "local": True}]), \
                mock.patch.object(cli.server, "is_up", return_value=True), \
                mock.patch.object(cli.server, "stop") as stop:
            rc, out = self.capture(cli.main, ["stop"])
            self.assertEqual(rc, 1)
            stop.assert_not_called()
            self.assertIn("`-y` does it without asking", out)
            rc, out = self.capture(cli.main, ["stop", "-y"])
            stop.assert_called_once()


class ServeNewProfileTests(IsolatedTest):
    """A profile added after llama-swap started (config.json or a suite) needs a restart."""

    def setUp(self):
        super().setUp()
        from bonsai import task, server
        from bonsai.config import Settings
        self.task, self.server = task, server
        self.settings = Settings.load()
        self.profile = self.settings.profile("lite")

    def run_ensure(self, served, mode, other=None):
        with mock.patch.object(self.server, "is_up", return_value=True), \
                mock.patch.object(self.server, "served_models", return_value=served), \
                mock.patch.object(self.server, "current_mode", return_value=mode), \
                mock.patch.object(runners, "running_tasks",
                                  return_value=[{"project": str(other), "local": True}] if other else []), \
                mock.patch.object(self.server, "unavailable", return_value=""), \
                mock.patch.object(self.server, "stop") as stop, \
                mock.patch.object(self.server, "start_detached") as start:
            try:
                rc, out = 0, self.capture(preflight.ensure_server, self.settings, self.profile, load=False)[1]
            except SystemExit as exc:
                rc, out = exc.code, ""
        return rc, out, stop.called and start.called

    def test_restarts_when_nothing_depends_on_it(self):
        rc, out, restarted = self.run_ensure(["bonsai-long"], "all")
        self.assertEqual(rc, 0)
        self.assertTrue(restarted)

    def test_already_served_needs_nothing(self):
        rc, _, restarted = self.run_ensure(["bonsai-lite", "bonsai-long"], "all")
        self.assertFalse(restarted)

    def test_pinned_other_run_or_foreign_server_is_left_alone(self):
        for mode, other in (("bonsai-long", None), ("all", self.tmp), (None, None)):
            rc, _, restarted = self.run_ensure(["bonsai-long"], mode, other)
            self.assertEqual(rc, 1, (mode, other))
            self.assertFalse(restarted)


class WatchTests(IsolatedTest):
    def _log(self, logs: Path, n: int = 1, session: str = "ses_abc"):
        logs.mkdir(parents=True, exist_ok=True)
        lines = [{"type": "step_start", "sessionID": session, "part": {}},
                 {"type": "text", "sessionID": session, "part": {"type": "text", "text": "Reading parson.c"}},
                 {"type": "step_finish", "sessionID": session, "part": {"tokens": {"total": 10}}}]
        path = logs / f"iter-{n:02d}.jsonl"
        path.write_text("".join(json.dumps(l) + "\n" for l in lines))
        return path

    def test_nothing_running_shows_where_the_last_session_stopped(self):
        from bonsai import watch
        project = self.tmp / "proj"
        Plan(project).create("g")
        self._log(project / ".bonsai" / "logs")
        (project / ".bonsai" / "logs" / "iterations.jsonl").write_text(
            json.dumps({"n": 1, "task": "T0", "title": "Plan the work"}) + "\n")
        rc, out = self.capture(watch.watch, project, Settings.load())
        self.assertEqual(rc, 0, out)
        self.assertIn("no bonsai task is running", out)
        self.assertIn("session 1 · T0 Plan the work", out)
        self.assertIn("Reading parson.c", out)
        self.assertIn("ended", out)
        self.assertIn("bonsai task", out)

    def test_verbose_shows_full_thinking_and_tool_output(self):
        from bonsai import watch
        project = self.tmp / "proj"
        Plan(project).create("g")
        logs = project / ".bonsai" / "logs"
        logs.mkdir(parents=True)
        thought = "\n".join(f"thought {i}" for i in range(10))
        tool = {"type": "tool_use", "part": {"tool": "bash", "state": {
            "status": "completed", "input": {"command": "make test\nmake testcpp"},
            "output": "Tests passed: 427\nsecond line", "metadata": {"exit": 0},
            "time": {"start": 0, "end": 1000}}}}
        status = {"type": "status", "text": "    ⏱ 10m00s  step 3 · ctx 25.2K/96K (26%)"}
        end = {"type": "session_end", "outcome": "✓ T0 done  41m43s · next T1 · 1/11 done",
               "rows": [["work", "16 steps · 17 tool calls"]], "lines": ["committed"]}
        (logs / "iter-01.jsonl").write_text(
            json.dumps({"type": "reasoning", "part": {"text": thought}}) + "\n"
            + json.dumps(status) + "\n"
            + json.dumps(tool) + "\n"
            + json.dumps(end) + "\n")
        rc, out = self.capture(watch.watch, project, Settings.load(), verbose=True, replay=200)
        self.assertEqual(rc, 0, out)
        self.assertIn("thought 5", out)
        self.assertIn("10m00s", out)
        self.assertIn("make testcpp", out)
        self.assertIn("Tests passed: 427", out)
        self.assertIn("T0 done", out)
        self.assertIn("16 steps", out)
        self.assertIn("committed", out)
        rc, out = self.capture(watch.watch, project, Settings.load(), replay=200)
        self.assertNotIn("thought 5", out)
        self.assertIn("more lines", out)
        self.assertIn("10m00s", out)                  # as in `bonsai task`
        self.assertNotIn("Tests passed: 427", out)
        self.assertIn("T0 done", out)                 # the session summary is in both views
        self.assertIn("16 steps", out)

    def test_shows_every_session_or_the_last_lines_of_them(self):
        import re
        from bonsai import watch
        project = self.tmp / "proj"
        Plan(project).create("g")
        logs = project / ".bonsai" / "logs"
        logs.mkdir(parents=True)
        for n in (2, 1, 10):            # by number, whatever the files' times
            (logs / f"iter-{n:02d}.jsonl").write_text("".join(json.dumps({"type": "tool_use", "part": {
                "tool": "bash", "state": {"status": "completed", "input": {"command": f"make s{n}-{i}"},
                                          "output": "words\n" * 5}}}) + "\n" for i in range(4)))

        def shown(**kw):
            rc, out = self.capture(watch.watch, project, Settings.load(), **kw)
            self.assertEqual(rc, 0, out)
            return re.findall(r"make (s\d+-\d)", out), "left out" in out

        every = [f"s{n}-{i}" for n in (1, 2, 10) for i in range(4)]
        for verbose in (False, True):       # both views start at the same place
            self.assertEqual(shown(verbose=verbose), (every, False))
            self.assertEqual(shown(verbose=verbose, replay=6), (every[-6:], True))
            self.assertEqual(shown(verbose=verbose, replay=8), (every[-8:], True))
            self.assertEqual(shown(verbose=verbose, replay=99), (every, False))
            self.assertEqual(shown(verbose=verbose, replay=0), ([], True))

    def test_finds_a_single_session_eval_run(self):
        from bonsai import watch
        rdir = self.tmp / "evals" / "runs" / "2026-01-02-0304-demo-single-long"
        (rdir / "repo").mkdir(parents=True)
        (rdir / "run.json").write_text("{}")
        log = self._log(rdir / "logs")
        self.assertEqual(watch.session_logs(rdir / "repo"), [log])      # the log is next to repo/
        self.assertEqual(watch.session_logs(rdir), [log])               # or the run folder itself
        live = [{"project": str(rdir / "repo"), "pid": 1, "kind": "single", "started": "2026-01-02T03:04:00"}]
        old = os.getcwd()
        os.chdir(self.tmp)
        try:
            with mock.patch.object(runners, "running_tasks", return_value=live):
                self.assertEqual(watch.watch_target(None), rdir / "repo")
                self.assertIsNotNone(watch.runner_of(rdir))
            self.assertEqual(watch.watch_target(str(rdir)), rdir.resolve())          # --dir wins
        finally:
            os.chdir(old)
        self.assertEqual(watch.session_label(log, rdir / "repo", True), "single session")


if __name__ == "__main__":
    unittest.main()
