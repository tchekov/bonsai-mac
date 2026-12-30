"""Which sessions that were cut off go on (cutoff.py). The runs are in test_task.py, test_interrupted.py and, with the
real Pi, test_real_pi.py."""
import json
import os
import unittest

from helpers import IsolatedTest

from bonsai import cutoff, harness
from bonsai.plan import Plan

LIMIT = 40_000


class CutOffTest(IsolatedTest):
    def setUp(self):
        super().setUp()
        self.project = self.tmp / "proj"
        self.project.mkdir()
        self.plan = Plan(self.project)
        self.plan.create("Build it")
        self.plan.logs.mkdir(parents=True)
        harness.session_dir(self.project).mkdir(parents=True)
        self.pi_file = harness.session_dir(self.project) / "2026-12-30T10-00-00-000Z_bonsai-1.jsonl"
        self.header()
        self.log()

    def header(self, **changes):
        self.pi_file.write_text(json.dumps({"type": "session", "id": "bonsai-1", "cwd": str(self.project), **changes}) + "\n")

    def log(self, *reasons, n=1, total=12_000):
        rows = [{"type": "session_meta", "timestamp": 1000, "label": "T0 · Break the goal · up", "model": "bonsai",
                 "profile": "fast"}, {"type": "session", "sessionID": "bonsai-1"}]
        rows += [{"type": "step_finish", "timestamp": 61_000, "part": {"reason": r, "tokens": {"total": total, "output": 50}}}
                 for r in reasons or ("toolUse",)]
        (self.plan.logs / f"iter-{n:02d}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))

    def goes_on(self, model="bonsai", limit=LIMIT, **state):
        now = {**self.plan.load(), **state}
        return cutoff.goes_on(self.plan, now, Plan.next_task(now), cutoff.last_session(self.plan), model, limit)


class RecordTests(CutOffTest):
    def test_a_crash_leaves_a_log_that_gives_the_record(self):
        record = cutoff.lost_record(self.plan.logs)
        self.assertEqual({k: record[k] for k in ("n", "task", "title", "model", "profile", "seconds", "interrupted",
                                                 "session_id", "context", "output_tokens")},
                         {"n": 1, "task": "T0", "title": "Break the goal · up", "model": "bonsai", "profile": "fast",
                          "seconds": 60.0, "interrupted": True, "session_id": "bonsai-1", "context": 12_000,
                          "output_tokens": 50})
        (self.plan.logs / "iterations.jsonl").write_text(json.dumps(record) + "\n")
        self.assertIsNone(cutoff.lost_record(self.plan.logs))
        self.assertEqual(cutoff.last_session(self.plan), record)

    def test_no_logs(self):
        (self.plan.logs / "iter-01.jsonl").unlink()
        self.assertIsNone(cutoff.lost_record(self.plan.logs))
        self.assertIsNone(cutoff.last_session(self.plan))

    def test_only_sessions_that_were_cut_off_count(self):
        for record, expected in (({"interrupted": True}, True), ({"timed_out": True}, True), ({"context_full": True}, False),
                                 ({"failed": True}, False), ({"task_status": "done"}, False)):
            (self.plan.logs / "iterations.jsonl").write_text(json.dumps({"n": 1, **record}) + "\n")
            self.assertEqual(cutoff.last_session(self.plan) is not None, expected, record)


    def test_sessions_without_a_step_are_passed_over(self):
        def last(*records):
            (self.plan.logs / "iterations.jsonl").write_text("".join(json.dumps(
                {"n": n, "interrupted": True, **r}) + "\n" for n, r in enumerate(records, 1)))
            return cutoff.last_session(self.plan)["n"]
        self.assertEqual(last({"steps": 3}, {"steps": 0}, {"steps": 0}), 1)
        self.assertEqual(last({"steps": 3}, {"steps": 1}, {"steps": 0}), 2)
        self.assertEqual(last({"steps": 3}, {"steps": 0, "fresh": True}), 2)        # `--fresh` gave the old one up
        self.assertEqual(last({"steps": 3, "interrupted": False}, {"steps": 0}), 2)


class GoesOnTests(CutOffTest):
    def test_it_does(self):
        self.assertTrue(self.goes_on())

    def test_not_with_another_model_or_task_or_changed_code(self):
        self.assertFalse(self.goes_on(model="qwen-35b"))
        self.assertFalse(self.goes_on(code_changed=True))
        self.plan.checkpoint("T0", status="blocked", result="which one?")
        state = self.plan.load()
        state["tasks"].append({"id": "T1", "title": "first", "status": "pending"})
        self.assertFalse(self.goes_on(tasks=state["tasks"]))

    def test_not_before_its_first_step_or_when_little_room_is_left(self):
        self.assertFalse(self.goes_on(limit=15_000))
        self.assertTrue(self.goes_on(limit=15_001))
        self.log(total=0)
        self.assertFalse(self.goes_on())

    def test_not_when_the_agent_had_finished(self):
        self.log("toolUse", "stop")
        self.assertFalse(self.goes_on())
        self.log("stop", "toolUse")
        self.assertTrue(self.goes_on())

    def test_not_without_pis_file_of_this_folder(self):
        self.header(cwd=str(self.tmp / "before it was moved"))
        self.assertFalse(self.goes_on())
        self.pi_file.write_text("[]\n")
        self.assertFalse(self.goes_on())
        self.header()
        secret = self.tmp / "elsewhere.jsonl"
        os.replace(self.pi_file, secret)
        self.pi_file.symlink_to(secret)
        self.assertFalse(self.goes_on())
        self.pi_file.unlink()
        self.assertFalse(self.goes_on())
        self.assertFalse(harness.can_reopen(self.project, "../bonsai-1"))
        self.assertFalse(harness.can_reopen(self.project, "*"))


if __name__ == "__main__":
    unittest.main()
