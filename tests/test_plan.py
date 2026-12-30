import json
import os
import subprocess
import time
import unittest
from unittest import mock

from helpers import IsolatedTest

from bonsai.brief import brief
from bonsai.plan import Plan, PlanError
from bonsai.task import planned_reads


def add_tasks(plan, *tasks, t0_status="done"):
    state = plan.load()
    state["tasks"][0]["status"] = t0_status
    for tid, status in tasks:
        state["tasks"].append({"id": tid, "title": f"task {tid}", "status": status,
                               "estimate_pct": 8, "verify": "true"})
    plan.state_path.write_text(json.dumps(state))
    return state


class PlanTests(IsolatedTest):
    def setUp(self):
        super().setUp()
        self.plan = Plan(self.tmp / "proj")
        self.plan.create("Build the thing.\nVerify with make test.")

    def test_create_writes_state_plan_journal_and_gitignore(self):
        state = self.plan.load()
        self.assertEqual(state["next_task_id"], "T0")
        self.assertEqual([t["id"] for t in state["tasks"]], ["T0"])
        self.assertIn("Verify with make test.", self.plan.plan_path.read_text())
        self.assertEqual(self.plan.journal_path.read_text(), "")
        self.assertIn("logs/", (self.plan.dir / ".gitignore").read_text())

    def test_next_task_prefers_in_progress_then_first_pending(self):
        state = add_tasks(self.plan, ("T1", "done"), ("T2", "pending"), ("T3", "in_progress"))
        self.assertEqual(Plan.next_task(state).id, "T3")
        state["tasks"][3]["status"] = "done"
        self.assertEqual(Plan.next_task(state).id, "T2")

    def test_a_task_that_hands_over_waits_for_that_task(self):
        # json-patch 2026-12-18-0234: T4 stayed in progress with "T4b: fix the tests" as its
        # next step, and every session went to T4 again, which would not do T4b's work.
        state = add_tasks(self.plan, ("T4", "in_progress"), ("T4b", "pending"), ("T5", "pending"))
        state["tasks"][1]["next_action"] = "T4b: fix the broken add-op assertions, then make test"
        self.assertEqual(Plan.next_task(state).id, "T4b")
        state["tasks"][2]["status"] = "in_progress"      # T4b filled its context: still T4b
        self.assertEqual(Plan.next_task(state).id, "T4b")
        state["tasks"][2]["status"] = "done"             # T4b done: back to T4 for its verify
        self.assertEqual(Plan.next_task(state).id, "T4")
        for own in ("T4: rerun make test", "rerun make test after T4b", "Tidy up"):
            state["tasks"][2]["status"] = "pending"
            state["tasks"][1]["next_action"] = own
            self.assertEqual(Plan.next_task(state).id, "T4", own)

    def test_normalize_fixes_stale_next_task_id(self):
        # A bug in earlier versions: T0 finished but next_task_id still said T0,
        # so the next session was named after T0 again.
        add_tasks(self.plan, ("T1", "pending"), ("T2", "pending"))
        state = self.plan.load()
        state["next_task_id"] = "T0"
        state["status"] = "pending"
        self.plan.state_path.write_text(json.dumps(state))
        fixed = self.plan.normalize()
        self.assertEqual(fixed["next_task_id"], "T1")
        self.assertEqual(fixed["status"], "in_progress")
        self.assertEqual(self.plan.load()["next_task_id"], "T1")

    def test_a_status_bonsai_does_not_know_means_pending(self):
        self.plan.create("g")
        d = self.plan.load()
        d["tasks"] += [{"id": "T1", "title": "a", "status": 8}, {"id": "T2", "title": "b", "status": ["x"]}]
        self.plan.state_path.write_text(json.dumps(d))
        self.assertIn("starts T1", self.plan.checkpoint(task_id="T0", status="done"))
        state = self.plan.normalize()
        self.assertEqual((state["next_task_id"], state["status"]), ("T1", "in_progress"))
        self.assertEqual([t.status for t in Plan.tasks(state)], ["done", "pending", "pending"])

    def test_overall_status(self):
        state = add_tasks(self.plan, ("T1", "done"))
        self.assertEqual(Plan.overall_status(state), "done")
        state["tasks"][1]["status"] = "blocked"
        self.assertEqual(Plan.overall_status(state), "blocked")
        state["tasks"][1]["status"] = "pending"
        self.assertEqual(Plan.overall_status(state), "in_progress")

    def test_checkpoint_progress_then_done(self):
        add_tasks(self.plan, ("T1", "pending"), ("T2", "pending"))
        msg = self.plan.checkpoint(task_id="T1", next_action="write helper", files="a.c,b.c",
                                   read_ranges="a.c:1-40")
        self.assertIn("T1", msg)
        t1 = self.plan.load()["tasks"][1]
        self.assertEqual(t1["status"], "in_progress")
        self.assertEqual(t1["progress"]["files_changed"], ["a.c", "b.c"])
        self.assertEqual(t1["read_ranges"], ["a.c:1-40"])

        msg = self.plan.checkpoint(task_id="T1", status="done", command="make", result="ok")
        state = self.plan.load()
        self.assertEqual(state["tasks"][1]["status"], "done")
        self.assertIsNone(state["tasks"][1]["progress"])
        self.assertEqual(state["next_task_id"], "T2")
        self.assertIn("starts T2 in a fresh session", msg)
        self.assertIn("STOP NOW", msg)
        events = [json.loads(line) for line in self.plan.journal_path.read_text().splitlines()]
        self.assertEqual([e["event"] for e in events], ["progress", "task_done"])

    def test_checkpoint_drops_placeholder_items(self):
        add_tasks(self.plan, ("T1", "pending"))
        self.plan.checkpoint(task_id="T1", next_action="run make", done="[]", files="none",
                             remaining="full test run; n/a")
        last = json.loads(self.plan.journal_path.read_text().splitlines()[-1])
        self.assertEqual(last["done"], [])
        self.assertEqual(last["files_changed"], [])
        self.assertEqual(last["remaining"], ["full test run"])

    def test_checkpoint_defaults_to_current_task_and_requires_next(self):
        add_tasks(self.plan, ("T1", "in_progress"))
        with self.assertRaises(PlanError):
            self.plan.checkpoint()
        self.plan.checkpoint(next_action="run tests")
        self.assertEqual(self.plan.load()["tasks"][1]["next_action"], "run tests")

    def test_odd_values_in_a_task_do_not_stop_the_loop(self):
        # orderdesk-refactor 2026-12-19-1100 had a sentence as a task's progress
        for odd in ({"progress": "half done"}, {"read_files": 3}, {"read_files": [{"path": "a.c"}]},
                    {"read_files": ["a.c"], "read_ranges": 3}, {"next_action": "add \ud83d"}):
            with self.subTest(odd):
                state = self.plan.load()
                state["tasks"] = [{"id": "T1", "title": "x", "status": "in_progress", **odd}]
                self.plan.state_path.write_text(json.dumps(state))
                state = self.plan.normalize()
                current = Plan.next_task(state)
                self.assertEqual(current.id, "T1")
                self.assertEqual(planned_reads(current, self.plan.project), [])
                self.assertIn("T1", brief(self.plan, state, current))
        # one file as a string is meant as a list; a note about being set aside that isn't ours is none
        state["tasks"][0].update(read_files="parson.c", status="blocked")
        self.assertEqual(Plan.tasks(state)[0].read_files, ["parson.c"])
        for noted in ("x", [], {"tasks_done": "2"}, None):
            state["tasks"][0]["set_aside"] = noted
            self.assertIsNone(Plan.to_retry(state))
            self.assertEqual(Plan.why_blocked(state), "T1")

    def test_checkpoint_blocked_stops_the_plan(self):
        add_tasks(self.plan, ("T1", "pending"))
        self.plan.checkpoint(task_id="T1", status="blocked", result="which API version?")
        state = self.plan.load()
        self.assertEqual(state["status"], "blocked")
        self.assertEqual(Plan.overall_status(state), "blocked")

    def test_last_checkpoint_completes_plan_and_updates_plan_md(self):
        add_tasks(self.plan, ("T1", "done"), t0_status="in_progress")
        self.plan.checkpoint(task_id="T0", status="done", result="1 task")
        state = self.plan.load()
        self.assertEqual(state["status"], "done")
        text = self.plan.plan_path.read_text()
        self.assertIn("Status: done", text)
        self.assertIn("- [x] T0", text)

    def test_planning_is_not_done_without_a_task(self):
        with self.assertRaisesRegex(PlanError, "T0 is not done: .bonsai/state.json has no other task yet"):
            self.plan.checkpoint(task_id="T0", status="done", result="planned 10 tasks T1..T10")
        self.assertEqual(self.plan.load()["tasks"][0]["status"], "pending")
        self.assertEqual(self.plan.journal_path.read_text(), "")
        add_tasks(self.plan)                    # done in state.json itself
        state = self.plan.normalize()
        self.assertEqual((state["status"], state["next_task_id"]), ("pending", "T0"))
        self.assertEqual(self.plan.load(), state)

    def test_a_blocked_task_blocks_the_plan_only_when_nothing_else_is_left(self):
        add_tasks(self.plan, ("T1", "pending"), ("T2", "pending"))
        self.plan.checkpoint(task_id="T1", next_action="write it", result="half done")
        self.plan.set_aside("T1", "is stuck")
        state = self.plan.load()
        self.assertEqual((state["status"], state["next_task_id"]), ("in_progress", "T2"))
        self.assertEqual(state["tasks"][1]["progress"]["result"], "half done")
        self.assertEqual(self.plan.stuck_in_a_row(), ["T1"])
        self.assertIsNone(Plan.to_retry(state))             # nothing was finished since
        self.plan.checkpoint(task_id="T2", status="done")
        self.assertEqual(self.plan.stuck_in_a_row(), [])
        state = self.plan.load()
        self.assertEqual(state["status"], "blocked")
        self.assertEqual(Plan.to_retry(state).id, "T1")
        self.plan.retry("T1")
        self.assertEqual(self.plan.load()["status"], "in_progress")
        self.plan.set_aside("T1", "is stuck again")
        state = self.plan.load()
        self.assertIsNone(Plan.to_retry(state))              # one second try
        self.assertEqual(Plan.why_blocked(state), "T1 (is stuck again)")

    def test_plan_md_gets_the_task_list_and_leaves_the_goal_alone(self):
        self.plan.create("Build it.\n\n## Tasks\nStatus: open\n")
        add_tasks(self.plan, ("T1", "pending"))
        self.plan.checkpoint(task_id="T0", status="done")
        text = self.plan.plan_path.read_text()
        self.assertIn("> ## Tasks\n> Status: open\n", text)
        self.assertIn("## Tasks\n- [x] T0 - Break the goal into small tasks (verify: `true`)\n"
                      "- [ ] T1 - task T1 (verify: `true`)\n\n## Policy", text)

    def test_unknown_task(self):
        with self.assertRaises(PlanError):
            self.plan.checkpoint(task_id="T9", next_action="x")

    def test_invalid_json_is_reported(self):
        self.plan.state_path.write_text("{oops")
        with self.assertRaises(PlanError):
            self.plan.load()

    def test_lock_detects_stale_owner(self):
        self.plan.acquire_lock()
        self.assertEqual(self.plan.lock_owner(), os.getpid())
        self.plan.release_lock()
        self.assertIsNone(self.plan.lock_owner())
        # a lock left by a dead process is ignored and replaced
        dead = subprocess.Popen(["true"])
        dead.wait()
        self.plan.lock_path.write_text(str(dead.pid))
        self.assertIsNone(self.plan.lock_owner())
        self.plan.acquire_lock()
        self.assertEqual(self.plan.lock_owner(), os.getpid())

    def test_lock_held_by_live_process(self):
        sleeper = subprocess.Popen(["sleep", "30"])
        try:
            self.plan.lock_path.write_text(str(sleeper.pid))
            with self.assertRaises(PlanError):
                self.plan.acquire_lock()
        finally:
            sleeper.kill()
            sleeper.wait()

    def goal_check(self, checks=None, title="Goal check: every name", status="in_progress"):
        state = add_tasks(self.plan, ("T1", status))
        state["tasks"][1:] = [{**state["tasks"][-1], "title": title}]
        self.plan.state_path.write_text(json.dumps(state))
        if checks is not None:
            self.plan.checks_path.write_text(checks)

    def test_a_goal_check_is_done_once_no_point_is_open(self):
        for checks, why in ((None, "has no points yet"), ("# Points\n", "has no points yet"),
                            ("- [x] a => `make`: ok\n- [ ] set `b`, \"c\"\n", "1 of 2 points.*the first is: set `b`"),
                            ("- [x] a\n", "1 of 1 points"), ("- [x] a => looks fine\n", "1 of 1 points")):
            with self.subTest(checks):
                self.goal_check(checks)
                with self.assertRaisesRegex(PlanError, why):
                    self.plan.checkpoint("T1", status="done", result="ok")
                self.assertEqual(self.plan.load()["tasks"][1]["status"], "in_progress")
        self.goal_check("# Points\n* [x] a => `make`: ok\n  - [X] b => wrong: T1b\n")
        self.assertIn("T1 is done", self.plan.checkpoint("T1", status="done"))
        self.goal_check("- [ ] a\n", title="fix what the goal check found")      # doesn't wait for the list
        self.assertIn("T1 is done", self.plan.checkpoint("T1", status="done"))

    def test_a_goal_check_marked_done_by_hand_goes_on(self):
        self.goal_check("- [x] a => `make`: ok\n- [ ] b\n", status="done")
        state = self.plan.normalize()
        self.assertEqual((state["status"], state["next_task_id"]), ("in_progress", "T1"))
        self.assertEqual(self.plan.load(), state)
        self.plan.checks_path.unlink()          # an older plan, finished without a list
        self.goal_check(status="done")
        self.assertEqual(self.plan.normalize()["status"], "done")

    def test_a_second_goal_check_with_open_points_doesnt_reopen_the_first(self):
        self.goal_check("- [ ] a\n", status="done")
        state = self.plan.load()
        state["tasks"].append({**state["tasks"][1], "id": "T2", "status": "in_progress"})
        self.plan.state_path.write_text(json.dumps(state))
        self.assertEqual(self.plan.normalize()["next_task_id"], "T2")
        self.assertEqual(self.plan.load()["tasks"][1]["status"], "done")

    def test_archive_moves_plan_aside(self):
        self.plan.checks_path.write_text("- [ ] a\n")
        dest = self.plan.archive()
        self.assertFalse(self.plan.exists())
        self.assertTrue((dest / "state.json").exists())
        self.assertTrue((dest / "CHECKS.md").exists())
        self.assertFalse(self.plan.checks_path.exists())
        self.plan.create("another")                 # in the same second, too
        self.assertNotEqual(self.plan.archive(), dest)

    def test_commits_since_a_plan_was_worked_on_count_whatever_their_date(self):
        def git(folder, *args, **env):
            subprocess.run(["git", "-C", str(folder), "-c", "user.name=t", "-c", "user.email=t@t", *args],
                           check=True, capture_output=True, env={**os.environ, **env})
        project, other = self.plan.project, self.tmp / "other"
        git(project, "init", "-q", "-b", "main")
        git(project, "commit", "-q", "--allow-empty", "-m", "start")
        self.assertEqual(self.plan.changes_since(), (0, 0))
        git(self.tmp, "clone", "-q", str(project), str(other))
        git(other, "commit", "-q", "--allow-empty", "-m", "old", GIT_COMMITTER_DATE="2020-01-01T00:00:00")
        with mock.patch.object(Plan, "last_worked_on", return_value=time.time() - 1):
            time.sleep(1.1)                         # the reflog counts in seconds
            git(project, "pull", "-q", "--ff-only", str(other), "main")
            (project / "new.c").write_text("")
            self.assertEqual(self.plan.changes_since(), (1, 1))

    def test_fingerprint_changes_with_files(self):
        before = self.plan.fingerprint()
        self.plan.journal_path.write_text('{"event":"progress"}\n')
        self.assertNotEqual(before, self.plan.fingerprint())

    def test_fingerprint_sees_work_the_runner_committed(self):
        # bonsai task --commit (every eval run) commits after each session, before the stall
        # check: a session that only changed code must still count as progress.
        from bonsai.task import git_commit
        proj = self.plan.project
        for args in (["init", "-q"], ["config", "user.email", "t@t"], ["config", "user.name", "t"]):
            subprocess.run(["git", "-C", str(proj), *args], check=True)
        (proj / "lib.c").write_text("int f(void);\n")
        self.assertEqual(git_commit(proj, "start"), "ok")
        before = self.plan.fingerprint()
        (proj / "lib.c").write_text("int f(void) { return 1; }\n")
        self.assertEqual(git_commit(proj, "session 2"), "ok")
        self.assertNotEqual(before, self.plan.fingerprint())
        # without --commit, a file that was changed before and is changed again
        (proj / "lib.c").write_text("int f(void) { return 2; }\n")
        before = self.plan.fingerprint()
        self.assertEqual(before, self.plan.fingerprint())
        (proj / "lib.c").write_text("int f(void) { return 23; }\n")
        self.assertNotEqual(before, self.plan.fingerprint())


if __name__ == "__main__":
    unittest.main()
