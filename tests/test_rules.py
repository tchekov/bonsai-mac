"""The loop's rules: what ends a session (the guards), and what follows from it (rules.Progress,
fed with records as the loop writes them)."""
import json
import unittest

from helpers import IsolatedTest

from bonsai import cloud, events, harness
from bonsai.machine import Memory
from bonsai.models import make_profile
from bonsai.plan import Plan
from bonsai.rules import ContextGuard, ContextNudge, MemoryGuard, OneTaskGuard, Progress


def rec(tid, status="in_progress", **kw):
    return {"task": tid, "task_status": status, "rc": 0, "changed": True, **kw}


FULL = {"context_full": True, "rc": 143, "ended_early": "full"}
CUT = {"interrupted": True, "rc": 143, "task_status": None}


def after(*records):
    p = Progress()
    return p, [p.add(r) for r in records]


class ProgressTests(unittest.TestCase):
    def replan_due(self, *records):
        p, stuck = after(*records)
        self.assertEqual(set(stuck), {""})
        return p.replan

    def test_a_replan_is_due(self):
        filled = ("T1", "filled its context 2 sessions in a row")
        tried = ("T1", "is not done after 3 sessions")
        for due, records in (
                (filled, [rec("T1", **FULL)] * 2),
                (filled, [rec("T1", **FULL), rec("T1", **CUT), rec("T1", **FULL)]),     # doesn't break the streak
                (filled, [rec("T1", **FULL)] * 2 + [rec("T1", **CUT, replan=True)]),    # cut off: still due
                (tried, [rec("T1")] * 3),
                # Ornith's json-pointer run: sessions that ended by themselves, between full ones
                (tried, [rec("T1"), rec("T1", **FULL), rec("T1")]),
                (("", ""), [rec("T1")] * 2),
                (("", ""), [rec("T1")] * 2 + [rec("T1", "done")]),
                (("", ""), [rec("T1")] * 2 + [rec("T1", memory_full=True, ended_early="memory")]),  # it was the Mac
                (("", ""), [rec("T1", **FULL)] * 2 + [rec("T1", replan=True, **FULL)]),
                (("", ""), [rec("T0", **FULL)] * 2),                                    # a plan can't be re-planned
                (("", ""), [rec("T1")] * 3 + [rec("T1b", "done")])):                    # the plan moved on
            with self.subTest(due=due, records=records):
                self.assertEqual(self.replan_due(*records), due)

    def test_a_task_is_stuck(self):
        replanned = [rec("T1")] * 3 + [rec("T1", replan=True)]
        for why, records in (
                ("is still not done 2 sessions after it was re-planned", [*replanned, rec("T1", **FULL), rec("T1")]),
                ("filled the context 2 sessions in a row after it was re-planned", [*replanned] + [rec("T1", **FULL)] * 2),
                ("is not done after 3 sessions", [rec("T0")] * 3),
                ("is still not done after 2 more sessions", [*replanned, rec("T1"), rec("T1", retry=True), rec("T1", retry=True)]),
                ("is still not done after 2 more sessions", [rec("T1", retry=True)] * 2),   # never re-planned
                ("made no progress in the plan, journal or files for two sessions", [rec("T1", changed=False)] * 2)):
            with self.subTest(why):
                p, stuck = after(*records)
                self.assertEqual(stuck, [""] * (len(records) - 1) + [why])
                self.assertEqual((p.replan, p.resume), (("", ""), ("", "", "")))

    def test_a_goal_check_may_take_many_sessions(self):
        some, none = ({"goal_check": {"points": 40, "open": 20, "closed": n}} for n in (5, 0))
        self.assertEqual(self.replan_due(*[rec("T9", **some, **FULL)] * 8), ("", ""))
        self.assertEqual(self.replan_due(*[rec("T9", **none, **FULL)] * 2), ("", ""))       # nothing to split
        _, stuck = after(rec("T9", **none), rec("T9", **some), *[rec("T9", **none, **FULL)] * 3)
        self.assertEqual(stuck, ["", "", "", "", "is not done after 3 sessions"])

    def test_what_the_next_session_on_the_task_is_told(self):
        hung = {"hung_tool": "bash `x`", "ended_early": "ran 10m"}
        for resume, record in ((("T1", "context", ""), rec("T1", **FULL)),
                               (("T1", "memory", ""), rec("T1", memory_full=True, ended_early="memory")),
                               (("T1", "tool", "bash `x`"), rec("T1", **hung)),
                               (("T1", "context", "read `x`"), rec("T1", filled_by="read `x`", **FULL)),
                               (("T1", "interrupted", ""), rec("T1", **CUT)),
                               (("T0", "plan", ""), rec("T0")),
                               (("", "", ""), rec("T1")),
                               (("", "", ""), rec("T1", "done", **FULL)),
                               (("", "", ""), rec("T1", replan=True, **FULL))):
            with self.subTest(resume):
                self.assertEqual(after(record)[0].resume, resume)

    def test_counts_that_stop_the_run(self):
        p, _ = after(rec("T0", "done"), rec("T1", **CUT), rec("T1", rc=1), rec("T1", failed=True))
        self.assertEqual((p.sessions, p.cut_off, p.failed, p.tries), (4, 1, 2, {}))
        p.add(rec("T1", memory_full=True, ended_early="memory"))
        self.assertEqual((p.failed, p.memory_pauses), (0, 1))

    def test_records_of_an_earlier_version_count_as_changed(self):
        old = {k: v for k, v in rec("T1").items() if k != "changed"}
        self.assertEqual(after(old, old)[1], ["", ""])


class GuardTests(IsolatedTest):
    """What ends or nudges a running session."""

    def test_grace_steps_after_done(self):
        p = Plan(self.tmp / "proj")
        p.create("g")
        guard = OneTaskGuard(p, "T0", grace_steps=2)
        finish = {"type": "step_finish", "part": {}}
        self.assertEqual(guard(finish), "")          # still working
        state = p.load()
        state["tasks"][0]["status"] = "done"
        p.state_path.write_text(json.dumps(state))
        for _ in range(4):
            self.assertEqual(guard(finish), "")      # not done: it has to write the tasks first
        state["tasks"].append({"id": "T1", "title": "a", "status": "pending"})
        p.state_path.write_text(json.dumps(state))
        self.assertEqual(guard(finish), "")          # done noticed
        self.assertEqual(guard(finish), "")          # summary step
        self.assertIn("fresh session", guard(finish))

    def test_context_guard(self):
        long = make_profile("test", {"context": 98304})     # 2K reasoning and 2K answer reserved
        self.assertEqual(harness.context_limit(long), 98304 - (2048 + 2048) - 2048)
        # nothing caps a cloud model's reasoning: a whole answer has to fit
        self.assertEqual(harness.context_limit(cloud.CloudModel("a/b", context=128000, output=32000)),
                         128000 - 32000 - 2048)
        guard = ContextGuard(harness.context_limit(long))
        finish = lambda total: {"type": "step_finish", "part": {"tokens": {"total": total}}}
        self.assertEqual(guard(finish(60000)), "")
        self.assertFalse(guard.fired)
        self.assertIn("context is nearly full (92.2K)", guard(finish(92160)))
        self.assertTrue(guard.fired)
        # a single session has no next one to resume
        single = ContextGuard(harness.context_limit(long), resume=False)
        self.assertEqual(single(finish(92160)), "the context is nearly full (92.2K)")
        # a request the server refused as too long counts as full, another error doesn't
        refused = ContextGuard(harness.context_limit(long))
        self.assertEqual(refused({"type": "error", "error": {"data": {"message": "fetch failed"}}}), "")
        self.assertIn("the context is full", refused({"type": "error", "error": {"data": {"message":
                      "400 the request exceeds the available context size, try increasing it"}}}))
        self.assertTrue(refused.fired)
        self.assertIsNone(refused.filled_by)

    def test_context_guard_names_the_output_that_filled_the_context(self):
        finish = lambda total: {"type": "step_finish", "part": {"tokens": {"total": total}}}
        read = lambda path, size: {"type": "tool_use", "part": {"tool": "read", "state": {
            "input": {"filePath": path}, "output": "x" * size}}}
        refused = {"type": "error", "error": {"data": {"message": "the request exceeds the available context size"}}}
        for named, events_ in (
                ("b", [finish(9000), read("a", 100), read("b", 30000), read("c", 200), refused]),
                ("b", [finish(9000), read("b", 30000), finish(44000)]),         # it still fitted, but only just
                (None, [read("b", 30000), finish(20000), read("a", 100), finish(44000)]),     # long ago
                (None, [finish(38000), read("a", 12000), finish(44000)])):      # a normal read, late in the session
            with self.subTest(named=named, n=len(events_)):
                guard = ContextGuard(43000)
                self.assertEqual([bool(guard(e)) for e in events_], [False] * (len(events_) - 1) + [True])
                self.assertEqual(guard.filled_by and guard.filled_by[0]["state"]["input"]["filePath"], named)

    def test_context_nudge_once_past_its_share_with_the_verify_command(self):
        p = Plan(self.tmp / "proj")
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
        note = ContextNudge(40000, fresh, "T0")(finish(35000))
        self.assertIn("write the tasks to state.json and mark T0 done", note)
        self.assertIn("a few tasks per call", note)
        self.assertEqual(ContextNudge(0, p, "T1")(finish(10 ** 6)), "")   # window unknown

    def test_memory_guard_needs_strikes_in_a_row(self):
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


if __name__ == "__main__":
    unittest.main()
