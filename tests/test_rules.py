"""What follows from a session: rules.Progress, fed with records as the loop writes them."""
import unittest

import helpers  # noqa: F401  (puts src/ on the path)

from bonsai.rules import Progress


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
                ("made no progress in the plan, journal or files for two sessions", [rec("T1", changed=False)] * 2)):
            with self.subTest(why):
                p, stuck = after(*records)
                self.assertEqual(stuck, [""] * (len(records) - 1) + [why])
                self.assertEqual((p.replan, p.resume), (("", ""), ("", "", "")))

    def test_what_the_next_session_on_the_task_is_told(self):
        hung = {"hung_tool": "bash `x`", "ended_early": "ran 10m"}
        for resume, record in ((("T1", "context", ""), rec("T1", **FULL)),
                               (("T1", "memory", ""), rec("T1", memory_full=True, ended_early="memory")),
                               (("T1", "tool", "bash `x`"), rec("T1", **hung)),
                               (("T1", "interrupted", ""), rec("T1", **CUT)),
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


if __name__ == "__main__":
    unittest.main()
