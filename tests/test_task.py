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

from bonsai import clean, cloud, events, harness, preflight, proc, runners, session, summary, task
from bonsai import config as cfg
from bonsai.config import Settings
from bonsai.plan import Plan

SRC = Path(__file__).resolve().parents[1] / "src"

ADD_TASKS = """import json, sys
p = '.bonsai/state.json'
d = json.load(open(p))
for tid in sys.argv[1:]:
    d['tasks'].append({'id': tid, 'title': 'task ' + tid, 'status': 'pending', 'effort': 'small',
                       'estimate_pct': 8, 'verify': 'true'})
if '--forget' not in sys.argv:
    pass
json.dump(d, open(p, 'w'), indent=2)
"""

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
        (self.tmp / "add_tasks.py").write_text(ADD_TASKS)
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
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        self.script(
            step(f"{add} T1 T2", "bonsai checkpoint --task T0 --status done --result '2 tasks'"),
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
        self.assertIn("T0 produced only 2 tasks", out)  # coarse plans are flagged
        records = self.records()
        self.assertEqual(len(records), 3)
        self.assertEqual([r["harness"] for r in records], ["pi"] * 3)
        self.assertEqual(records[0]["session_id"], self.runs()[0][self.runs()[0].index("--session-id") + 1])
        self.assertIsNone(Plan(self.project).lock_owner())

    def test_a_run_fits_a_narrow_terminal(self):
        """The live view, each session's summary, T0's note on its plan, a failed session
        and the end of the run, at the narrowest width bonsai lays out for."""
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        said = "a sentence the model wrote that goes on for longer than any terminal is wide " * 2
        talk = [{"thinking": said, "text": f"{said}\n- {said}", "command": "bonsai checkpoint"}]
        self.script(
            step(f"{add} T1 T2", "bonsai checkpoint --task T0 --status done --result '2 tasks'", turns=talk),
            step(error="Connection refused " * 8),
            step("bonsai checkpoint --task T1 --status done --command true --result ok"),
            step("bonsai checkpoint --task T2 --status done --command true --result ok"),
        )
        with terminal(60):
            rc, out = self.run_task("Build it, " * 20)
        self.assertEqual(rc, 0, out)
        self.assertIn("T0 produced only 2 tasks", out)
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
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        turns = [{}, {"command": "bonsai checkpoint --task T2 --next 'go on'"}, {}, {}]
        self.script(
            step(f"{add} T1 T2", "bonsai checkpoint --task T0 --status done"),
            # T1 is marked done, then the agent carries on into T2 in the same session
            step("bonsai checkpoint --task T1 --status done", turns=turns),
            step("bonsai checkpoint --task T2 --status done"),
        )
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 0, out)
        self.assertIn("ending the session: T1 is finished and the agent started T2", out)
        self.assertEqual([t.split(":")[0] for t in self.titles()], ["proj #01 T0", "proj #02 T1", "proj #03 T2"])

    def test_grace_steps_after_done(self):
        from bonsai.task import OneTaskGuard
        p = Plan(self.project)
        p.create("g")
        guard = OneTaskGuard(p, "T0", grace_steps=2)
        finish = {"type": "step_finish", "part": {}}
        self.assertEqual(guard(finish), "")          # still working
        p.checkpoint(task_id="T0", status="done")
        self.assertEqual(guard(finish), "")          # done noticed
        self.assertEqual(guard(finish), "")          # summary step
        self.assertIn("fresh session", guard(finish))

    def test_context_guard(self):
        from bonsai.task import ContextGuard
        pi = harness.current()
        long = self.settings.profile("long")                      # 96K, 2K reasoning and 2K answer reserved
        self.assertEqual(pi.context_limit(long), 98304 - (2048 + 2048) - 2048)
        # nothing caps a cloud model's reasoning: a whole answer has to fit
        self.assertEqual(pi.context_limit(cloud.CloudModel("a/b", context=128000, output=32000)),
                         128000 - 32000 - 2048)
        guard = ContextGuard(pi.context_limit(long))
        finish = lambda total: {"type": "step_finish", "part": {"tokens": {"total": total}}}
        self.assertEqual(guard(finish(60000)), "")
        self.assertFalse(guard.fired)
        self.assertIn("context is nearly full (92.2K)", guard(finish(92160)))
        self.assertTrue(guard.fired)
        # a single session has no next one to resume
        single = ContextGuard(pi.context_limit(long), resume=False)
        self.assertEqual(single(finish(92160)), "the context is nearly full (92.2K)")
        # a request the server refused as too long counts as full, another error doesn't
        refused = ContextGuard(pi.context_limit(long))
        self.assertEqual(refused({"type": "error", "error": {"data": {"message": "fetch failed"}}}), "")
        self.assertIn("the context is full", refused({"type": "error", "error": {"data": {"message":
                      "400 the request exceeds the available context size, try increasing it"}}}))
        self.assertTrue(refused.fired)

    def test_context_nudge_once_past_its_share_with_the_verify_command(self):
        from bonsai.task import ContextNudge
        p = Plan(self.project)
        p.create("g")
        d = json.loads(p.state_path.read_text())
        d["tasks"] += [{"id": "T1", "title": "a", "status": "in_progress", "verify": "make test"},
                       {"id": "T2", "title": "b", "status": "pending"}]
        p.state_path.write_text(json.dumps(d))
        finish = lambda total: {"type": "step_finish", "part": {"tokens": {"total": total}}}
        nudge = ContextNudge(40000, p, "T1")
        self.assertEqual(nudge(finish(31999)), "")
        self.assertEqual(nudge({"type": "tool_use", "part": {}}), "")
        note = nudge(finish(32000))
        self.assertTrue(note.startswith(events.RUNNER_NOTE))
        self.assertIn("`make test`", note)
        self.assertIn("If T1 is finished and `make test` passes, mark it done", note)
        self.assertNotIn("later tasks", note)
        self.assertIn("bonsai checkpoint --task T1 --next", note)
        self.assertEqual(nudge(finish(39000)), "")          # once per session
        # a finished task: nothing to say
        p.checkpoint(task_id="T1", status="done")
        done = ContextNudge(40000, p, "T1")
        self.assertEqual(done(finish(35000)), "")
        self.assertEqual(done.note, "")
        fresh = Plan(self.tmp / "fresh")
        fresh.create("g")
        self.assertIn("write the tasks to state.json and mark T0 done",
                      ContextNudge(40000, fresh, "T0")(finish(35000)))
        self.assertEqual(ContextNudge(0, p, "T1")(finish(10 ** 6)), "")   # window unknown

    def test_full_context_ends_the_session_and_resumes_the_task(self):
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        self.script(
            step(f"{add} T1", "bonsai checkpoint --task T0 --status done"),
            step("bonsai checkpoint --task T1 --next 'part 2'", turns=FULL),
            step("bonsai checkpoint --task T1 --status done"),
        )
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 0, out)
        self.assertIn("ending the session: the context is nearly full (90.0K)", out)
        self.assertIn("context full", out)
        runs = self.prompts()
        self.assertNotIn("filled its context", runs[1])
        self.assertIn("The previous session on T1 filled its context", runs[2])
        recs = self.records()
        self.assertEqual([r["context_full"] for r in recs], [False, True, False])
        self.assertGreater(recs[0]["first_step_s"], 0)

    def test_memory_guard_needs_strikes_in_a_row(self):
        from bonsai.server import Memory
        from bonsai.task import MemoryGuard
        gb = 2 ** 30
        guard = MemoryGuard()
        ok = Memory(wired=13 * gb, total=16 * gb, pressure="warn")
        tight = Memory(wired=int(15.1 * gb), total=16 * gb, pressure="warn")
        self.assertEqual(guard(tight), "")
        self.assertEqual(guard(ok), "")               # one high reading alone is not enough
        self.assertEqual(guard(tight), "")
        self.assertIn("wired memory is at 15.1 of 16 GB", guard(tight))
        self.assertTrue(guard.fired)
        critical = MemoryGuard(strikes=1)
        self.assertIn("pressure is critical", critical(Memory(wired=8 * gb, total=16 * gb, pressure="critical")))
        self.assertEqual(MemoryGuard(strikes=1)(None), "")
        self.assertEqual(MemoryGuard(strikes=1, resume=False)(Memory(wired=8 * gb, total=16 * gb,
                                                                     pressure="critical")),
                         "memory pressure is critical")
        self.assertEqual(MemoryGuard(strikes=1)(Memory(wired=15 * gb)), "")     # total unknown

    def test_memory_notes_name_the_wallpaper_and_the_profile_to_use_meanwhile(self):
        big = cfg.profile_override({}, "big", {"wired_gb": 13.3})     # at the cliff
        with mock.patch.object(task.server, "video_memory", return_value=3.9):
            _, out = self.capture(preflight.memory_notes, big)
        self.assertIn("moving wallpaper or screen saver holds 3.9 GB", out)
        self.assertIn("still wallpaper", out)
        self.assertIn("use `-p lite` while you work", out)
        with mock.patch.object(task.server, "video_memory", return_value=0.1):
            _, out = self.capture(preflight.memory_notes, big)
        self.assertNotIn("wallpaper", out)
        self.assertIn("close browsers", out)
        with mock.patch.object(task.server, "video_memory", return_value=0.0):
            _, out = self.capture(preflight.memory_notes, self.settings.profile("lite"))
        self.assertEqual(out.strip(), "")

    def test_running_out_of_memory_pauses_the_server_and_resumes_the_task(self):
        from bonsai import server, session
        from bonsai.server import Memory
        gb = 2 ** 30
        flag = self.tmp / "tight"
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        self.script(step(f"{add} T1", "bonsai checkpoint --task T0 --status done"),
                    step("bonsai checkpoint --task T1 --next 'go on'", f"touch {flag}", "sleep 2"),
                    step("bonsai checkpoint --task T1 --status done"))

        def reading():
            wired = 15.5 if flag.exists() else 12.5
            return Memory(wired=int(wired * gb), free=gb, total=16 * gb, pressure="warn")
        stops = []
        with mock.patch.object(server, "memory", side_effect=reading), \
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

    def test_task_that_never_fits_is_replanned_then_stops_the_run(self):
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        self.script(step(f"{add} T1", "bonsai checkpoint --task T0 --status done"),
                    *[step(f"bonsai checkpoint --task T1 --next 'try {i}'", turns=FULL) for i in range(7)])
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 2)                              # stopped, not failed
        runs = self.prompts()
        # T0, two full sessions, the re-plan (its own full context doesn't count), two more full ones
        self.assertEqual(len(runs), 6)
        self.assertIn("This session re-plans T1", runs[3])
        self.assertIn("Do not edit source files", runs[3])
        self.assertNotIn("re-plans", runs[4])
        self.assertNotIn("filled its context", runs[4])   # the re-plan left a fresh checkpoint
        self.assertIn("The previous session on T1 filled its context", runs[5])
        self.assertIn("T1 filled the context 2 sessions in a row after it was re-planned", out)
        recs = self.records()
        self.assertEqual([r["replan"] for r in recs], [False, False, False, True, False, False])

    def test_task_that_never_gets_done_stops_the_run_however_its_sessions_end(self):
        # Ornith's json-pointer run: sessions that ended by themselves, between
        # context-full ones, kept the streak from ever reaching the stop, for 7 sessions on T1.
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        self.script(step(f"{add} T1", "bonsai checkpoint --task T0 --status done"),
                    step("bonsai checkpoint --task T1 --next 'a'"),
                    step("bonsai checkpoint --task T1 --next 'b'", turns=FULL),
                    step("bonsai checkpoint --task T1 --next 'c'"),
                    step("bonsai checkpoint --task T1 --next 'still failing'"),   # the re-plan
                    step("bonsai checkpoint --task T1 --next 'd'", turns=FULL),
                    step("bonsai checkpoint --task T1 --next 'e'"),
                    *[step("bonsai checkpoint --task T1 --next 'more'") for _ in range(3)])
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 2, out)                         # stopped, not failed
        runs = self.prompts()
        self.assertEqual(len(runs), 7)                       # T0, three on T1, the re-plan, two more
        self.assertIn("T1 is not done after 3 sessions; their file edits are kept", runs[4])
        self.assertIn("T1 is not done after 3 sessions: this session only re-plans it", out)
        self.assertIn("T1 is still not done 2 sessions after it was re-planned", out)
        recs = self.records()
        self.assertEqual([r["replan"] for r in recs], [False, False, False, False, True, False, False])

    def stuck(self, tid, n=6):
        """The sessions of a task that never gets done: three, the re-plan, two more."""
        return [step(f"bonsai checkpoint --task {tid} --next 'try {i}'") for i in range(n)]

    def test_a_stuck_task_is_set_aside_and_gets_a_second_try_at_the_end(self):
        # Four Bonsai runs in December ended at their first stuck task, three with others not started.
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        self.script(step(f"{add} T1 T2", "bonsai checkpoint --task T0 --status done"), *self.stuck("T1"),
                    step("bonsai checkpoint --task T2 --status done"),
                    step("bonsai checkpoint --task T1 --status done"))
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 0, out)
        self.assertIn("T1 is still not done 2 sessions after it was re-planned; it is set aside", flat(out))
        self.assertIn("plan complete", out)
        self.assertEqual([r["task"] for r in self.records()], ["T0"] + ["T1"] * 6 + ["T2", "T1"])
        self.assertEqual([r["retry"] for r in self.records()], [False] * 8 + [True])
        self.assertIn("- T1 blocked: task T1", self.prompts()[7])
        self.assertIn("This is its second and last try", self.prompts()[8])
        self.assertIn("next step: try 5", self.prompts()[8])        # its last checkpoint is kept

    def test_a_second_try_that_fails_ends_the_run_with_the_tasks_names(self):
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        self.script(step(f"{add} T1 T2", "bonsai checkpoint --task T0 --status done"), *self.stuck("T1"),
                    step("bonsai checkpoint --task T2 --status done"), *self.stuck("T1", 5))
        opts = task.TaskOptions(directory=self.project, goal="Build it", unsafe_no_sandbox=True)
        rc, out = self.capture(task.run_task, opts, self.settings)
        self.assertEqual(rc, 2, out)
        self.assertEqual(len(self.runs()), 10)               # two sessions for the second try
        self.assertEqual(opts.stop_reason,
                         "only blocked tasks are left: T1 (is still not done after 2 more sessions)")
        # started again by the user, it gets a fresh start
        self.script(step("bonsai checkpoint --task T1 --status done"))
        rc, out = self.run_task()
        self.assertEqual(rc, 0, out)

    def test_an_interrupted_run_still_knows_what_was_set_aside(self):
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        self.script(step(f"{add} T1 T2", "bonsai checkpoint --task T0 --status done"), *self.stuck("T1"))
        self.run_task("Build it", max_iter=7)
        self.script(step("bonsai checkpoint --task T2 --status done"), *self.stuck("T1", 1))
        rc, out = self.run_task(resumed=True, max_iter=9)               # stops within the second try
        self.assertEqual([r["task"] for r in self.records()][7:], ["T2", "T1"])
        self.assertIn("--max-sessions 9", out)
        self.script(*self.stuck("T1", 3))
        rc, out = self.run_task(resumed=True)
        self.assertEqual((rc, len(self.runs())), (2, 10), out)          # one more session, not two
        self.assertIn("only blocked tasks are left: T1 (is still not done after 2 more sessions)", flat(out))

    def test_three_stuck_tasks_in_a_row_stop_the_run(self):
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        self.script(step(f"{add} T1 T2 T3 T4 T5", "bonsai checkpoint --task T0 --status done"),
                    *self.stuck("T1"), step("bonsai checkpoint --task T2 --status done"),
                    *self.stuck("T3"), *self.stuck("T4"), *self.stuck("T5"))
        rc, out = self.run_task("Build it", max_iter=60)
        self.assertEqual(rc, 2, out)
        self.assertEqual(len(self.runs()), 26)
        self.assertIn("T3, T4, T5 got stuck in a row. Blocked now: T1 (", flat(out))

    def test_a_task_the_agent_blocks_does_not_stop_the_others(self):
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        self.script(step(f"{add} T1 T2", "bonsai checkpoint --task T0 --status done"),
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
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        self.script(step(f"{add} T1 T2", "bonsai checkpoint --task T0 --status done"), step(), step(),
                    step("bonsai checkpoint --task T2 --status done"),
                    step("bonsai checkpoint --task T1 --status done"))
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 0, out)
        self.assertIn("T1 made no progress", flat(out))

    def test_t0_that_fills_its_context_keeps_the_tasks_it_wrote(self):
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        self.script(step(f"{add} T1", turns=FULL), step("echo a > a", turns=FULL), step("echo b > b", turns=FULL),
                    step("bonsai checkpoint --task T1 --status done"),
                    step("bonsai checkpoint --task T0 --status done"))
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 0, out)
        self.assertNotIn("re-plans", out)
        self.assertEqual([r["task"] for r in self.records()], ["T0", "T0", "T0", "T1", "T0"])
        self.assertIn("keep the tasks it wrote", self.prompts()[1])

    def test_every_session_gets_the_brief(self):
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        self.script(step(f"{add} T1", "bonsai checkpoint --task T0 --status done --result 'one task'"),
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
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        self.script(step(f"{add} T1 T1b T2", "bonsai checkpoint --task T0 --status done"),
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

    def test_a_task_done_in_its_third_session_needs_no_replan(self):
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        self.script(step(f"{add} T1 T2", "bonsai checkpoint --task T0 --status done"),
                    step("bonsai checkpoint --task T1 --next 'a'"),
                    step("bonsai checkpoint --task T1 --next 'b'"),
                    step("bonsai checkpoint --task T1 --status done"),
                    step("bonsai checkpoint --task T2 --status done"))
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 0, out)
        self.assertNotIn("re-plans", out)
        self.assertEqual(len(self.runs()), 5)

    def test_a_replan_that_finds_the_task_done_lets_the_run_go_on(self):
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        self.script(step(f"{add} T1 T2", "bonsai checkpoint --task T0 --status done"),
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

    def test_stall_detection(self):
        self.script(step(), step(), step())
        rc, out = self.run_task("Build it")
        self.assertEqual(rc, 2)         # T0 is set aside, and no other task is left
        self.assertEqual(len(self.runs()), 2)
        self.assertIn("no progress", out)

    def test_max_iter(self):
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        self.script(step(f"{add} T1 T2 T3", "bonsai checkpoint --task T0 --status done"),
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
        self.script(step("bonsai checkpoint --task T0 --status done"))
        with mock.patch.object(harness, "sandbox_for", return_value=None):
            rc, out = self.run_task("Build it", unsafe_no_sandbox=False)
            self.assertEqual(rc, 1)
            self.assertIn("Pi has no sandbox this system can use", out)
            self.assertEqual(self.runs(), [])
            self.assertFalse(Plan(self.project).exists())         # nothing created before the check
            rc, out = self.run_task("Build it", unsafe_no_sandbox=True)
        self.assertEqual(rc, 0, out)
        self.assertIn("running anyway (--unsafe-no-sandbox)", out)

    def test_a_custom_profile_needs_no_setup(self):
        path = Settings.path()
        data = json.loads(path.read_text())
        data["profiles"] = {"bonsai": {"fast36": {"context": 36864, "kv": "f16", "wired_gb": 12.5}}}
        path.write_text(json.dumps(data))
        self.settings = Settings.load()
        self.script(step("bonsai checkpoint --task T0 --status done"))
        rc, out = self.run_task("Build it", profile="fast36")
        self.assertEqual(rc, 0, out)
        run = self.runs()[0]
        self.assertEqual(run[run.index("--model") + 1], "bonsai/bonsai-fast36")
        models = json.loads((harness.agent_dir(self.project) / "models.json").read_text())
        self.assertIn(36864, [m["contextWindow"] for m in models["providers"]["bonsai"]["models"]])

    def test_local_model_id_maps_back_to_its_profile(self):
        self.script(step("bonsai checkpoint --task T0 --status done"))
        rc, out = self.run_task("Build it", model="bonsai/bonsai-lite")
        self.assertEqual(rc, 0, out)
        preflight.ensure_server.assert_called()

    def test_time_limit_stops_a_running_session(self):
        import time as _time
        self.script(step("bonsai checkpoint --task T0 --next 'keep going'", sleep=60))
        start = _time.monotonic()
        rc, out = self.run_task("Build it", max_minutes=0.03)  # 1.8 s
        self.assertLess(_time.monotonic() - start, 20)
        self.assertEqual(rc, 2, out)
        self.assertIn("ending the session: the time limit was reached", out)
        self.assertIn("reached --max-minutes 0.03 during T0", out)
        self.assertIn("limit   1s, until", out)  # announced in the banner
        self.assertTrue(self.records()[-1]["timed_out"])

    def test_goal_with_existing_plan_is_refused(self):
        Plan(self.project).create("old goal")
        rc, out = self.run_task("new goal")
        self.assertEqual(rc, 1)
        self.assertIn("already has a plan", out)
        self.assertEqual(self.runs(), [])

    def test_restart_archives_old_plan(self):
        Plan(self.project).create("old goal")
        self.script(step("bonsai checkpoint --task T0 --status done"))
        rc, out = self.run_task("new goal", restart=True)
        self.assertEqual(rc, 0, out)
        self.assertEqual(Plan(self.project).load()["goal"], "new goal")
        self.assertTrue(any((self.project / ".bonsai/archive").iterdir()))

    def test_resume_without_plan(self):
        rc, out = self.run_task()
        self.assertEqual(rc, 1)
        self.assertIn("no plan", out)

    def test_blocked_plan_stops_without_running(self):
        p = Plan(self.project)
        p.create("goal")
        p.checkpoint(task_id="T0", status="blocked", result="need an API key")
        rc, out = self.run_task()
        self.assertEqual(rc, 2)
        self.assertEqual(self.runs(), [])

    def test_commit_after_each_session(self):
        subprocess.run(["git", "init", "-q", str(self.project)], check=True)
        subprocess.run(["git", "-C", str(self.project), "config", "user.email", "t@t"], check=True)
        subprocess.run(["git", "-C", str(self.project), "config", "user.name", "t"], check=True)
        self.script(step("echo hi > a.txt", "bonsai checkpoint --task T0 --status done"))
        rc, out = self.run_task("Build it", commit=True)
        self.assertEqual(rc, 0, out)
        log = subprocess.run(["git", "-C", str(self.project), "log", "--format=%s"], capture_output=True,
                             text=True).stdout
        self.assertIn("bonsai: #01 T0", log)
        files = subprocess.run(["git", "-C", str(self.project), "ls-files"], capture_output=True,
                               text=True).stdout.split()
        self.assertIn(".bonsai/state.json", files)
        self.assertFalse(any(f.startswith(".bonsai/logs") for f in files))


    # -- the agent can write anything in the project; the runner must not trust it --

    def _git_init(self):
        subprocess.run(["git", "init", "-q", str(self.project)], check=True)
        subprocess.run(["git", "-C", str(self.project), "config", "user.email", "t@t"], check=True)
        subprocess.run(["git", "-C", str(self.project), "config", "user.name", "t"], check=True)

    def test_commit_does_not_run_hooks_the_agent_wrote(self):
        self._git_init()
        marker = self.home / "hook-ran"
        hook = (f"printf '#!/bin/sh\\ntouch {marker}\\n' > .git/hooks/pre-commit && "
                "chmod +x .git/hooks/pre-commit")
        self.script(step("echo hi > a.txt", hook, "bonsai checkpoint --task T0 --status done"))
        rc, out = self.run_task("Build it", commit=True)
        self.assertEqual(rc, 0, out)
        self.assertFalse(marker.exists(), "a hook from .git/hooks ran outside the sandbox")
        log = subprocess.run(["git", "-C", str(self.project), "log", "--format=%s"], capture_output=True,
                             text=True).stdout
        self.assertIn("bonsai: #01 T0", log)

    def test_git_config_that_runs_programs_stops_the_run(self):
        self._git_init()
        marker = self.home / "fsmonitor-ran"
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        self.script(step(f"{add} T1", f"git config core.fsmonitor 'touch {marker}; false'",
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

    def test_existing_git_settings_of_the_user_are_fine(self):
        self._git_init()
        subprocess.run(["git", "-C", str(self.project), "config", "core.hooksPath", ".husky"], check=True)
        self.script(step("echo hi > a.txt", "bonsai checkpoint --task T0 --status done"))
        rc, out = self.run_task("Build it", commit=True)
        self.assertEqual(rc, 0, out)

    def test_symlinked_logs_are_not_written_through(self):
        victim = self.home / ".zshrc"
        victim.write_text("# mine\n")
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        self.script(step(f"{add} T1", f"ln -s {victim} .bonsai/logs/iterations.jsonl",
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
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        self.script(step(f"{add} T1", f"rm -rf .bonsai/logs && ln -s {elsewhere} .bonsai/logs",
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
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        self.script(step(f"{add} T1", "bonsai checkpoint --task T0 --status done"),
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
            {"shell": [f"{sys.executable} {self.tmp / 'add_tasks.py'} T1",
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
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        self.script(
            {"shell": [f"{add} T1", "bonsai checkpoint --task T0 --status done"]},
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
        self.assertEqual(records[1]["tool_errors"], 0)                    # the runner's abort is no failure
        log = [json.loads(l) for l in (self.project / ".bonsai/logs/iter-02.jsonl").read_text().splitlines()]
        self.assertIn("tool_start", [e["type"] for e in log])            # the log shows what was running

    def test_a_nearly_full_context_tells_the_agent_to_wrap_up(self):
        add = f"{sys.executable} {self.tmp / 'add_tasks.py'}"
        self.script(
            {"shell": [f"{add} T1", "bonsai checkpoint --task T0 --status done"]},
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
        from bonsai import server
        gb = 2**30
        readings = iter([server.Memory(wired=11 * gb, free=3 * gb, swap_used=1 * gb, pressure="normal")]
                        + [server.Memory(wired=int(12.6 * gb), free=int(0.8 * gb), swap_used=int(1.5 * gb),
                                         pressure="warn")] * 1000)
        return mock.patch.object(server, "memory", side_effect=lambda: next(readings))

    def test_status_lines_and_session_stats(self):
        os.environ["BONSAI_HEARTBEAT_SECS"] = "1"
        self.addCleanup(os.environ.pop, "BONSAI_HEARTBEAT_SECS", None)
        self.script(step("bonsai checkpoint --task T0 --status done", sleep=2.5, turns=[
            {"total": 30000, "input": 29000, "output": 900}, {"total": 41000, "input": 40000, "output": 1000}]))
        from bonsai import server
        with self.fake_memory(), mock.patch.object(session, "MEMORY_SAMPLE_SECS", 0.5), \
                mock.patch.object(server, "power", return_value=server.Power(31.5, "adapter")):
            rc, out = self.run_task("Build it", profile="long")
        self.assertEqual(rc, 0, out)
        self.assertIn("⏱", out)                                       # periodic line, also without a TTY
        self.assertIn("wired 12.6 GB, 0.8 GB free", out)                # the short form fits 120 columns
        self.assertIn("ctx 41.0K/90K (44%)", out)    # against where the session ends (long: 96K less 6K)
        self.assertIn("pressure warn", out)
        self.assertIn("t/s average", out)                              # after the session
        self.assertIn("wired peak 12.6 GB", out)
        self.assertIn("swap +0.5 GB", out)
        memlog = [json.loads(l) for l in (self.project / ".bonsai/logs/memory-01.jsonl").read_text().splitlines()]
        self.assertGreaterEqual(len(memlog), 1)                         # a reading a minute, the first at once
        self.assertEqual((memlog[0]["s"], memlog[0]["wired_gb"]), (0, 11.0))
        self.assertEqual((memlog[0]["power_w"], memlog[0]["power_from"]), (31.5, "adapter"))
        rec = self.records()[-1]
        self.assertEqual((rec["peak_wired_gb"], rec["min_available_gb"], rec["swap_growth_gb"],
                          rec["memory_pressure"]), (12.6, 0.8, 0.5, "warn"))
        self.assertIn("memory", out)                                   # run totals at the end
        self.assertIn("wired peak 12.6 GB", out.split("tasks done")[-1])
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
        start = next(i for i, line in enumerate(lines) if "trends" in line)
        ends = {len(line.rstrip()) for line in lines[start + 1:] if line.strip()}
        self.assertEqual(len(ends), 1, out)                       # the right edge lines up
        rc, out = self.capture(summary.print_run_report, recs, 98304)
        self.assertIn("trends, oldest first (one bar per session)", out)
        rc, out = self.capture(summary.print_run_report, recs[:1], 98304)
        self.assertEqual(out.strip(), "")                     # one session: the totals say it all

    def test_trend_lines_fit_the_terminal(self):
        recs = [dict(seconds=300 + 97 * i, peak_context=20000 + 331 * i, avg_tok_per_s=5 + (i % 7) / 10,
                     peak_wired_gb=11.5 + (i % 5) / 10, swap_growth_gb=(i % 4) * 0.8) for i in range(120)]
        for columns in (60, 80, 100, 120, 200):
            rc, out = self.capture(summary.print_run_report, recs, 98304, columns)
            lines = out.splitlines()
            start = next(i for i, line in enumerate(lines) if "trends" in line)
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
        self.assertEqual(rows["this run"], "2 sessions in 36m40s · 1 done, 1 context full")
        self.assertEqual(rows["work"], "18 steps · 14 tool calls, 1 failed · start-up 44s–53s")
        self.assertEqual(rows["tokens"], "context peak 60.0K of 96K (61%) · 1.2M in (1.2M from cache) · 8.0K out")
        self.assertEqual(rows["speed"], "5.7 t/s average · 5.4–6.0 per session")
        self.assertEqual(rows["memory"], "wired peak 12.2 GB · available ≥ 0.7 GB · swap +3.3 GB · pressure warn")
        self.assertNotIn("cost", rows)
        self.assertEqual(summary.run_summary([], 98304), [])
        paid = [dict(recs[0], cost=0.0246), dict(recs[1], cost=0.31)]
        self.assertEqual(dict(summary.run_summary(paid, 98304))["cost"], "$0.33")
        self.assertEqual(dict(summary.run_summary(paid[:1], 98304))["cost"], "$0.0246")
        # recorded by an earlier version, which ended long cloud sessions at midnight
        self.assertEqual(summary.session_result({"rc": -15, "date_changed": True, "ended_early": "x"}), "midnight")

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
        self.assertEqual(summary.memory_bits(st), [])
        self.assertNotIn("memory", [k for k, _ in summary.session_details(st, 98304)])


class TaskHeaderTests(IsolatedTest):
    """estimate_pct caps the agent's task size; it is no forecast, so it is not shown."""

    def make(self, title="Parse the pointer", effort="small", est=8):
        from bonsai.plan import Task
        return Task(id="T3", title=title, status="pending", effort=effort, estimate_pct=est,
                    read_files=[], raw={})

    def test_header_is_terminal_wide_without_the_estimate(self):
        from bonsai import ui
        for title in ("Parse the pointer", "word " * 40):
            line = ui.strip_ansi(task.task_header(self.make(title), 4))
            self.assertEqual(len(line), 120, line)
            self.assertNotIn("%", line)
            self.assertIn("small", line)
        self.assertEqual(len(ui.strip_ansi(task.task_header(self.make(effort=""), 4))), 120)

    def test_an_oversized_task_is_noted_without_a_number(self):
        plan = Plan(self.tmp)
        notes = task.preflight_notes(self.make(est=30), plan,
                                     mock.Mock(window=cloud.CloudModel("a/b", context=128_000)))
        self.assertEqual(len(notes), 1)
        self.assertIn("split it first", notes[0])
        self.assertNotIn("%", notes[0])


class ReadNoteTests(IsolatedTest):
    """The read-size note counts files the task lists without line ranges, not whole files."""

    def note(self, ranges):
        from bonsai.plan import Task
        (self.tmp / "parson.c").write_text("x" * 90_000)        # ≈30K tokens
        tk = Task(id="T2", title="t", status="pending", effort="small", estimate_pct=8,
                  read_files=["parson.c"], raw={"read_ranges": ranges})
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

    def test_second_concurrent_run_asks_first(self):
        other = Plan(self.tmp / "other")
        other.create("g")
        other.acquire_lock()                 # held by this (live) process
        runners.register(other.project, local=True)
        try:
            with mock.patch.object(harness.PI, "require", return_value=Path("/bin/false")):
                rc, out = self.capture(task.run_task, task.TaskOptions(directory=self.tmp / "p", goal="g"),
                                       Settings.load())
            # a run on another model doesn't use the local server: it doesn't count
            runners.register(other.project, local=False)
            self.assertIsNone(runners.active_project(local_only=True))
            self.assertIsNotNone(runners.active_project())
        finally:
            other.release_lock()
            runners.unregister()
        self.assertEqual(rc, 1)              # not a TTY: the answer defaults to no
        self.assertIn("another task is already running", out)
        self.assertFalse(Plan(self.tmp / "p").exists())

    def test_registry_is_cleared_after_a_run(self):
        with mock.patch.object(harness.PI, "require", return_value=Path("/bin/false")), \
                mock.patch.object(harness.PI, "check_sandbox", return_value=True), \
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
        with mock.patch.object(harness.PI, "delete_session", return_value=True) as delete:
            self.assertEqual(clean.tidy(p), 2)
            self.assertEqual(clean.tidy(p), 0)                        # recorded: not asked again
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
        with mock.patch.object(runners, "running_tasks", return_value=other):
            rc, out = self.capture(runners.local_model_free, long_, False)
            self.assertFalse(rc)                                   # max there, long here: they'd swap
            self.assertIn("load the two models in turn", out)
            self.assertIn("kill 4242", out)
            rc, out = self.capture(runners.local_model_free, max_, False)
            self.assertTrue(rc)                                    # the same model: shared, slower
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
                mock.patch.object(server, "memory_hogs", return_value=[("Safari", 3.2), ("node", 1.1)]):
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

    def test_verbose_shows_full_thinking_tool_output_and_raw_lines(self):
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
            + json.dumps(end) + "\n"
            + "warning: a raw harness line\n")
        rc, out = self.capture(watch.watch, project, Settings.load(), verbose=True, replay=200)
        self.assertEqual(rc, 0, out)
        self.assertIn("thought 5", out)
        self.assertIn("10m00s", out)
        self.assertIn("make testcpp", out)
        self.assertIn("Tests passed: 427", out)
        self.assertIn("T0 done", out)
        self.assertIn("16 steps", out)
        self.assertIn("committed", out)
        self.assertIn("warning: a raw harness line", out)
        rc, out = self.capture(watch.watch, project, Settings.load(), replay=200)
        self.assertNotIn("thought 5", out)
        self.assertIn("more lines", out)
        self.assertIn("10m00s", out)                  # as in `bonsai task`
        self.assertNotIn("Tests passed: 427", out)
        self.assertIn("T0 done", out)                 # the session summary is in both views
        self.assertIn("16 steps", out)
        self.assertNotIn("warning: a raw harness line", out)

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
