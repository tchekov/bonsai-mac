"""The brief: what each session's first message says about the plan."""
import json

from helpers import IsolatedTest

from bonsai import brief
from bonsai.plan import Plan


class BriefTests(IsolatedTest):
    def setUp(self):
        super().setUp()
        self.goal = "# Tool\n\n## 1. Shows\n\n- `title`, 1 to 60\n  characters\n\n## Tasks\nStatus: none"
        self.plan = Plan(self.tmp / "proj")
        self.plan.create(self.goal + "\n")

    def text(self, tid):
        state = self.plan.load()
        return brief.brief(self.plan, state, next(t for t in Plan.tasks(state) if t.id == tid))

    def add(self, n, **more):
        state = self.plan.load()
        state["tasks"] += [{"id": f"T{i}", "title": f"part {i} " + "x" * 200, "status": "pending",
                            "verify": "make test", **more} for i in range(1, n + 1)]
        self.plan.state_path.write_text(json.dumps(state))

    def test_a_new_plan_has_the_goal_word_for_word_and_no_placeholders(self):
        text = self.text("T0")
        self.assertEqual(text.count(self.goal), 1)
        self.assertNotIn("Notes in PLAN.md", text)
        self.assertNotIn("Newest checkpoints", text)

    def test_a_task_with_its_checkpoint_and_the_notes(self):
        self.add(3, read_ranges=["a.c:1-40"])
        self.plan.checkpoint("T0", status="done", result="3 tasks")
        self.plan.checkpoint("T1", next_action="write g", done="f", files="a.c", command="make", result="1 failing")
        md = self.plan.plan_path.read_text()
        self.plan.plan_path.write_text(md.replace("- (T0: derive these from the goal)", "- `f` rejects 61 characters")
                                       .replace("- Open questions: (none)", "- Port 4171 is ours"))
        text = self.text("T1")
        for part in ("- verify: make test", "- read: a.c:1-40", "- done so far: f", "- its result: 1 failing",
                     "- next step: write g", "- T2 pending: part 2", "`f` rejects 61 characters",
                     "Port 4171 is ours", "- T0 done: 3 tasks"):
            self.assertIn(part, text)
        self.assertNotIn("One task per session", text)       # the policy is in the worker prompt
        self.assertNotIn("x" * 150, text.split("## All tasks")[1])

    def test_a_goal_check_that_goes_on_gets_its_open_points(self):
        self.add(2)
        state = self.plan.load()
        state["tasks"][2]["title"] = "goal check: all of it"
        self.plan.state_path.write_text(json.dumps(state))
        self.assertNotIn("Open points", self.text("T2"))
        self.plan.checks_path.write_text("- [x] a => `make`: ok\n- [ ] b fails with 409\n"
                                         + ("- [ ] " + "y" * 990 + "\n") * 10)
        text = self.text("T2")
        self.assertIn("## Open points of the goal check\n\n11 of 12 in .bonsai/CHECKS.md:\n"
                      "- [ ] b fails with 409\n", text)
        self.assertIn("… and 7 more", text)
        self.assertNotIn("Open points", self.text("T1"))

    def test_notes_are_kept_wherever_the_agent_wrote_them(self):
        text = self.plan.plan_path.read_text()
        text = text.replace("\nStatus:", "\nBuild parser.c first.\n\nStatus:", 1)
        text = text.replace("## Acceptance", "Then the tests.\n\n## Goal check\n- 61 characters\n\n## Acceptance", 1)
        text = text.replace("## Tasks", "## Tasks (build order)", 1)
        self.assertEqual(brief.notes(text), "### Goal check\n- 61 characters\n\n"
                                                  "### Other notes\nBuild parser.c first.\n\nThen the tests.")
        self.assertEqual(brief.notes(text.replace("Goal:\n>", "Goal:\nShorter:\n>", 1)),
                         "### Goal check\n- 61 characters\n\n### Other notes\nThen the tests.")
        self.assertEqual(brief.notes("Build parser.c first."), "### Other notes\nBuild parser.c first.")

    def test_a_reopened_plan_adds_no_empty_checkpoint(self):
        self.add(1)
        self.plan.set_aside("T1", "is stuck")
        self.plan.reopen_stuck()
        self.assertTrue(self.text("T1").endswith("- T1 blocked: is stuck"))

    def test_long_notes_and_journals_are_cut(self):
        self.add(1)
        for i in range(9):
            self.plan.checkpoint("T1", next_action=f"step {i}", result="r" * 3000)
        self.plan.plan_path.write_text(self.plan.plan_path.read_text() + "\n## Findings\n" + "- a finding\n" * 2000)
        with self.plan.journal_path.open("a") as fh:
            fh.write("not json\n[1]\n")
        text = self.text("T1")
        self.assertIn("the rest is in .bonsai/PLAN.md", text)
        self.assertNotIn("step 3", text.split("## Newest checkpoints")[1])
        self.assertLess(len(text), 12000)

    def test_whatever_the_agent_left_in_the_files(self):
        state = self.plan.load()
        state["tasks"].append({"id": "T1", "progress": "half", "files": "a.c", "read_ranges": 3, "title": None})
        self.plan.state_path.write_text(json.dumps(state))
        self.plan.plan_path.unlink()
        self.plan.journal_path.write_text('{"files_changed": 3, "result": ["x"]}\n')
        self.assertIn("- files: a.c", self.text("T1"))
