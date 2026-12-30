"""The tree of a task: which one it is, what fits, and where it shows."""
import json
import re
import time
import unittest
from pathlib import Path
from unittest import mock

from helpers import IsolatedTest, flat
from test_taskview import window

from bonsai import cli, machine, taskview, tasktree, treeart, ui
from bonsai.models import MODELS
from bonsai.plan import Plan


def blocks(lines: list) -> int:
    """How many cells of the lines a tree covers. Bars and symbols in bonsai's text use other characters."""
    return sum(line.count(c) for line in lines for c in "▘▝▀▖▌▞▛▗▚▐▜▄▙▟█")


class DrawingTests(unittest.TestCase):
    def test_every_species_fills_its_size_in_every_state(self):
        for name in treeart.SPECIES:
            for cols, rows in (tasktree.SMALL, (41, 15)):
                seen = set()
                for state in ("growing", "finished", "stuck"):
                    grid = treeart.draw(name, 6, cols, rows, "seed", state)
                    self.assertEqual((len(grid), {len(row) for row in grid}), (rows, {cols}), name)
                    self.assertTrue(any(char != " " for char, _, _ in grid[-1]), name)      # the pot stands at the bottom
                    seen.add(str(grid))
                self.assertEqual(len(seen), 3, name)

    def test_it_grows_with_every_session_and_every_run_has_its_own(self):
        for name in treeart.SPECIES:
            trees = [str(treeart.draw(name, n, 40, 16, "a")) for n in range(1, 9)]
            self.assertEqual(len(set(trees)), 8, name)
            self.assertEqual(trees[3], str(treeart.draw(name, 4, 40, 16, "a")), name)       # and is the same again
            self.assertNotEqual(trees[3], str(treeart.draw(name, 4, 40, 16, "b")), name)

    def test_without_colour_it_is_a_silhouette(self):
        tree = tasktree.Tree("cherry", 5, "a", "growing")
        plain = tree.lines(*tasktree.SMALL)
        self.assertNotIn("\033", "".join(plain))
        with mock.patch.object(ui, "COLOR", True):
            coloured = tree.lines(*tasktree.SMALL)
        self.assertIn("\033[0;38;5;", "".join(coloured))
        for a, b in zip(plain, coloured):
            self.assertEqual((len(a), ui.visible_len(b)), (29, 29))
            self.assertEqual([c == " " for c in a], [c == " " for c in ui.strip_ansi(b)])

    def test_largest(self):
        for cols, rows, want in ((29, 10, (29, 10)), (28, 40, None), (200, 9, None), (56, 22, (56, 22)), (400, 40, (116, 40))):
            self.assertEqual(tasktree.largest(cols, rows), want)


class PlanTests(unittest.TestCase):
    def tree(self, *tasks, records=(), **more) -> tasktree.Tree:
        state = {"created": "2026-12-30T18:00:00", "tasks": [{"id": f"T{i}", "title": "t", **t} for i, t in enumerate(tasks)]}
        return tasktree.of_plan(state, list(records), "bonsai", **more)

    def test_state_and_sessions(self):
        done, todo, aside = {"status": "done"}, {"status": "pending"}, {"status": "blocked", "set_aside": {"why": "is hard", "stuck": True}}
        record = {"model": "qwen-35b"}
        self.assertEqual(self.tree(todo), tasktree.Tree("pine", 1, "2026-12-30T18:00:00", "growing"))
        self.assertEqual(self.tree(done, todo, records=[record] * 3, working=True).sessions, 4)
        self.assertEqual(self.tree(done, done, records=[record]).state, "finished")
        self.assertEqual(self.tree(done, aside).state, "stuck")
        self.assertEqual(self.tree(done, {"status": "blocked"}).state, "growing")       # it only waits for an answer
        self.assertEqual(self.tree(todo, records=[{"model": 5}, record, {"model": "bonsai"}]).species, "cherry")

    def test_species(self):
        self.assertEqual({key for key in MODELS} - set(tasktree.SPECIES), set())        # a new model needs its tree
        self.assertLessEqual({*tasktree.SPECIES.values(), *tasktree.OTHERS}, set(treeart.SPECIES))
        self.assertIn(tasktree.species("qwen/qwen4-coder"), tasktree.OTHERS)


class ShownTests(IsolatedTest):
    def plan(self, tasks: int = 8, done: int = 3) -> Plan:
        plan = Plan(self.home / "proj")
        plan.create("goal")
        state = plan.load()
        state["tasks"] = [{"id": f"T{i}", "title": f"title {i}", "status": "done" if i < done else "pending"} for i in range(tasks)]
        plan.state_path.write_text(json.dumps(state))
        plan.logs.mkdir(exist_ok=True)
        (plan.logs / "iterations.jsonl").write_text(json.dumps({"task": "T0", "model": "glimmer", "seconds": 60}) + "\n")
        return plan

    def test_the_live_view_shows_it_where_medium_fits(self):
        plan = self.plan()
        view = taskview.TaskView(plan, started=time.monotonic(), minutes=60, ends_at=43000)
        view.shown = True
        view.opening()
        view.session(Plan.next_task(plan.load()))
        self.assertEqual((view.tree().species, view.tree().sessions), ("fir", 2))
        for cols, rows, place in ((80, 24, ""), (117, 24, ""), (118, 22, ""), (118, 24, "right"), (200, 24, "right"),
                                  (200, 60, "right"), (80, 43, ""), (80, 44, "above"), (60, 60, "above")):
            with window(cols, rows):
                lines = view.lines()
            self.assertLessEqual(len(lines), rows)
            self.assertLess(max(map(len, lines)), cols)
            first = next((i for i, line in enumerate(lines) if "T0 " in line), None)
            beside = blocks(lines[first:first + 8])
            self.assertEqual("right" if beside else "above" if blocks(lines) else "", place, (cols, rows, "\n".join(lines)))
            if place:
                self.assertGreater(blocks(lines), 100)
                self.assertNotIn("more tasks", "\n".join(lines))
                self.assertIn("reading the context", "\n".join(lines))

    def test_status_shows_it_as_large_as_it_fits(self):
        from bonsai import server
        plan = self.plan()
        mem = machine.Memory(wired=int(9.9 * 2**30), free=2 * 2**30, swap_used=0, total=2**34)

        def status(*flags):
            with mock.patch.object(server, "is_up", return_value=False), \
                    mock.patch.object(machine, "memory", return_value=mem), \
                    mock.patch.object(Path, "cwd", return_value=plan.project):
                rc, out = self.capture(cli.main, ["status", *flags])
            self.assertEqual(rc, 0, out)
            return out
        sizes = []
        for cols, rows in ((60, 16), (80, 24), (80, 40), (120, 40), (200, 50)):
            with window(cols, rows):
                out = status("--tree")
                self.assertNotEqual(out, status())
            lines = out.splitlines()
            self.assertLessEqual(max(map(len, lines)), cols)
            for text in ("bonsai 0", "9.9 GB wired", "3 of 8 tasks done", "paused T3 title 3", "go on with it: `bonsai task --resume`"):
                self.assertIn(text, flat(re.sub("[▘▝▀▖▌▞▛▗▚▐▜▄▙▟█]", " ", out)))
            tall = sum(blocks([line]) > 0 for line in lines)
            sizes.append(tall)
            self.assertTrue(tall >= 7 and (rows < 24 or len(lines) < rows), (cols, rows, out))
        self.assertEqual(sizes, sorted(sizes))
        self.assertGreater(sizes[-1], 25)
        plan.archive()
        with window(80, 24):
            self.assertIn("none yet: it grows with `bonsai task \"goal\"`", status("--tree"))
            self.assertNotIn("none yet", status())

    def test_status_shows_the_running_task_and_the_plan_here_otherwise(self):
        from bonsai.config import Settings
        self.plan()
        there = Plan(self.home / "there")
        there.create("goal")
        here = (self.home / "proj").resolve()
        run = {"project": str(there.project), "pid": 1, "model": "qwen-35b", "started": "2026-12-30T18:00:00"}
        for runs, species, sessions in (([], "fir", 1), ([run], "cherry", 1), ([{**run, "kind": "bench"}], "fir", 1),
                                        ([run, {**run, "project": str(here)}], "fir", 2)):
            tree = cli._task_tree(Settings.load(), here, runs)
            self.assertEqual((tree.species, tree.sessions), (species, sessions), runs)


if __name__ == "__main__":
    unittest.main()
