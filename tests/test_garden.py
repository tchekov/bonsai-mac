"""`bonsai garden` and `bonsai eval garden`: what is noted, who turns it on, and the shelves."""
import json
import os
import pty
import select
import sys
import termios
import time
import unittest
from datetime import datetime
from unittest import mock

from helpers import REPO, IsolatedTest, flat
from test_taskview import window

from bonsai import cli, garden, gardenview, tasktree, treeart, ui
from bonsai.config import Settings, read_config
from bonsai.plan import Plan
from bonsai_evals import garden as eval_garden


def plant(sessions: int = 5, day: int = 1, month: int = 12, name: str = "proj", state: str = "finished", hour: int = 0):
    return gardenview.Plant(datetime(2026, month, day, hour), name, "qwen-35b",
                            tasktree.Tree("cherry", sessions, f"{month}-{day}-{hour}", state), 3, 4)


class ShelfTests(unittest.TestCase):
    def test_a_stump_looks_the_same_for_every_species_and_like_no_tree(self):
        for name in treeart.SPECIES:
            grid = treeart.draw(name, 3, 14, 6, "seed", "stump")
            self.assertEqual(grid, treeart.draw("pine", 3, 14, 6, "seed", "stump"))
            self.assertNotEqual(grid, treeart.draw(name, 3, 14, 6, "seed", "stuck"))

    def test_trees_grow_with_the_sessions_and_the_largest_fits_the_narrowest_window(self):
        sizes = [gardenview.Look().size(plant(n)) for n in (1, 2, 7, 49, tasktree.MOST)]
        self.assertEqual((sizes, sizes[0]), (sorted(set(sizes)), (10, 4)))
        self.assertLess(sizes[-1][0], 40)

    def test_printed_it_shows_every_plant_week_by_week(self):
        # 29 and 30 November are a Sunday and a Monday
        plants = [plant(9, 29, 11), plant(1, 30, 11), *(plant(n, day) for day, n in ((1, 49), (2, 5), (3, 30), (7, 4)))]
        for cols in (58, 98):
            out = gardenview.printed(plants, cols)
            self.assertLessEqual(max(map(len, out)), cols)
            self.assertEqual([line.strip() for line in out if "Week" in line],
                             ["Week of 23 November 2026", "Week of 30 November 2026", "Week of 7 December 2026"])
            names = " ".join(line for line in out if "proj" in line).split()
            self.assertEqual(names, ["29", "proj", "30", "proj", "1", "proj", "2", "proj", "3", "proj", "7", "proj"])

    def test_a_long_name_is_cut_and_a_small_tree_leaves_room_for_a_short_one(self):
        out = gardenview.printed([plant(1, 5, name="waterbook"), plant(1, 6, name="a-very-long-folder-name")], 98)
        self.assertEqual(out[-1].split(), ["5", "waterbook", "6", "a-very-long-f…"])
        self.assertNotIn("\033", gardenview.printed([plant(name="a\033[2Jb")], 98)[-1])


class ViewTests(unittest.TestCase):
    """Three weeks: 2 plants, 14 plants in 7 days, 3 plants in a day."""
    PLANTS = [plant(3, 1), plant(4, 2), *(plant(5, day, hour=h) for day in range(7, 14) for h in (8, 20)),
              *(plant(n, 14, hour=n) for n in (1, 7, 20))]

    def view(self, cols: int = 80, rows: int = 24):
        view = gardenview.View(self.PLANTS)
        self.look(view, cols, rows)
        return view

    def look(self, view, cols: int = 80, rows: int = 24) -> str:
        """The screen, on which the chosen plant's shelf has to be in view as a whole."""
        out = view.lines(cols, rows, seconds=0)
        self.assertEqual(len(out), rows)
        self.assertLessEqual(max(map(len, out)), cols)
        boards = [i for i, line in enumerate(out) if "█" * 10 in line and set(line) <= {"▀", "█"}]
        self.assertEqual(len(boards), 1, "\n".join(out))
        above = [i for i, line in enumerate(out[:boards[0]]) if "2026" in line]
        self.assertTrue(above, "\n".join(out))
        return "\n".join(out)

    def test_every_key_from_every_plant_in_every_window(self):
        for cols, rows in ((59, 18), (80, 24), (200, 60), (90, 160), (400, 30)):
            view = self.view(cols, rows)
            for key in ("left",) * 19 + ("right",) * 19 + ("up", "up", "up", "down", "switch") + ("up",) * 9 + ("down",) * 11:
                view.press(key)
                self.look(view, cols, rows)
            self.assertEqual(view.look.by, "day")
            self.assertEqual(view.chosen.when.day, 14)

    def test_it_starts_with_the_newest_and_goes_plant_by_plant_or_shelf_by_shelf(self):
        view, at = self.view(), self.PLANTS.index
        self.assertEqual(at(view.chosen), 18)
        for key, want in (("right", 18), ("left", 17), ("first", 0), ("left", 0), ("up", 0), ("right", 1), ("last", 18)):
            view.press(key)
            self.assertEqual(at(view.chosen), want, key)
        view.press("up")
        self.assertIn(at(view.chosen), range(2, 16))
        self.assertIn("Week of 7 December 2026  10 more →", self.look(view))
        view.press("up")
        self.assertIn(at(view.chosen), (0, 1))
        view.press("down")
        self.assertIn(at(view.chosen), range(2, 16))

    def test_a_long_shelf_scrolls_with_the_chosen_plant(self):
        view = self.view()
        view.chosen = self.PLANTS[2]
        self.look(view)
        for _ in range(4):
            view.press("right")
        self.assertIn("← 1 more · 9 more →", self.look(view))
        view.press("left")
        self.assertIn("← 1 more · 9 more →", self.look(view))               # no further than needed
        self.assertNotIn("more", self.look(view, 260, 40))                  # a wider window shows it all

    def test_a_large_window_has_larger_trees_and_not_ever_more_of_them(self):
        plants = [plant(8, day, hour=h) for day in range(1, 29) for h in range(24)]
        seen = []
        for cols, rows in ((80, 24), (110, 45), (165, 68), (220, 90), (330, 135), (550, 225)):
            view = gardenview.View(plants)
            boards = "\n".join(view.lines(cols, rows, seconds=0))
            seen.append((view.look.scale, boards.count(" proj")))
        self.assertEqual([scale for scale, _ in seen], [1, 1, 1.5, 2, 3, 5])
        counts = [n for _, n in seen]
        self.assertGreater(counts[1], counts[0])                            # first there are more of them
        self.assertLessEqual(max(counts[1:]), 1.5 * counts[1], counts)      # and then they grow
        for cols, rows in ((59, 400), (1000, 24), (120, 80), (200, 50)):
            widest, tallest = gardenview.Look(scale=gardenview.scale_for(cols, rows)).size(plant(tasktree.MOST))
            self.assertLessEqual(widest, max(30, cols / 2), (cols, rows))
            self.assertLessEqual(tallest, max(12, rows / 2 - 4), (cols, rows))

    def test_trees_that_take_too_long_come_with_the_next_call(self):
        view, whole = gardenview.View(self.PLANTS), gardenview.View(self.PLANTS).lines(200, 60)
        frames = [view.lines(200, 60, seconds=0)]
        while view.missing:
            frames.append(view.lines(200, 60, seconds=0))
            self.assertLessEqual(len(frames), len(self.PLANTS))
        self.assertGreater(len(frames), 5)
        self.assertEqual(frames[-1], whole)
        self.assertEqual([line for line in frames[0] if "proj" in line], [line for line in whole if "proj" in line])

    def test_switching_to_days_keeps_the_plant(self):
        view = self.view()
        view.chosen = self.PLANTS[5]
        view.press("switch")
        text = self.look(view, 100, 40)
        self.assertEqual(view.chosen, self.PLANTS[5])
        self.assertIn("Tuesday, 8 December 2026", text)
        self.assertIn("Tab weeks", text)
        self.assertIn("proj  5 sessions · 3 of 4 tasks · plan finished · qwen-35b · 8 December, 20:00", text)

    def test_keys(self):
        self.assertEqual(gardenview.keys_in("\033[A\033[A\033OB\tx\033[5~\033[1;2Cq\033"),
                         ["up", "up", "down", "switch", "quit", "quit"])

    def test_in_a_terminal(self):
        """The real loop in a terminal of its own: it moves, stops at q, and gives the terminal back."""
        code = (f"import sys; sys.path.insert(0, {str(REPO / 'src')!r})\n"
                "from datetime import datetime\nfrom bonsai import gardenview as g, tasktree\n"
                "g.show([g.Plant(datetime(2026, 12, n), 'proj', 'bonsai', tasktree.Tree('pine', n, str(n), 'growing'), 1, 2)"
                " for n in (7, 20)])\nprint('left')")
        pid, fd = pty.fork()
        if not pid:
            os.environ.update(NO_COLOR="1", COLUMNS="100", LINES="40", TERM="xterm")
            os.execv(sys.executable, [sys.executable, "-c", code])
        self.addCleanup(os.close, fd)
        out = b""

        def wait_for(text: bytes) -> None:
            nonlocal out
            end = time.monotonic() + 20
            while text not in out:
                self.assertTrue(select.select([fd], [], [], max(0, end - time.monotonic()))[0], out)
                out += os.read(fd, 65536)
        wait_for(b"20 sessions")
        before = termios.tcgetattr(fd)[3]
        self.assertFalse(before & termios.ICANON)
        os.write(fd, b"\033[D")
        wait_for(b"7 sessions")
        os.write(fd, b"\tq")
        wait_for(b"left")
        self.assertIn(b"\033[?1049l", out)
        self.assertEqual(os.waitpid(pid, 0)[1], 0)


class NoteTests(IsolatedTest):
    def plan(self, *statuses, sessions: int = 3) -> Plan:
        plan = Plan(self.home / "proj")
        plan.create("a secret goal")
        state = plan.load()
        state["tasks"] = [{"id": f"T{i}", "title": "a secret title", "status": s} for i, s in enumerate(statuses)]
        plan.state_path.write_text(json.dumps(state))
        plan.logs.mkdir(exist_ok=True)
        (plan.logs / "iterations.jsonl").write_text((json.dumps({"task": "T0", "model": "glimmer"}) + "\n") * sessions)
        return plan

    def test_a_later_run_of_the_same_plan_replaces_the_earlier_one(self):
        plan = self.plan("done", "pending")
        garden.note(plan, "bonsai", interrupted=True)
        self.assertEqual([(p.name, p.tree.species, p.tree.sessions, p.tree.state) for p in garden.noted()],
                         [("proj", "fir", 3, "growing")])
        self.assertEqual([(p.model, p.done, p.tasks) for p in garden.noted()], [("glimmer", 1, 2)])
        plan.state_path.write_text(plan.state_path.read_text().replace("pending", "done"))
        garden.note(plan, "bonsai", interrupted=False)
        self.assertEqual([p.tree.state for p in garden.noted()], ["finished"])
        self.assertNotIn("secret", garden.path().read_text())
        self.assertEqual(garden.noted()[0].tree, tasktree.of_plan(plan.load(), [{"model": "glimmer"}] * 3, ""))

    def test_a_stump_only_if_you_did_not_end_it_yourself(self):
        plan = self.plan("pending")
        garden.note(plan, "bonsai", interrupted=True)
        self.assertEqual(garden.noted(), [])
        garden.note(plan, "bonsai", interrupted=False)
        self.assertEqual([p.tree.state for p in garden.noted()], ["stump"])
        garden.note(self.plan("done", sessions=0), "bonsai", interrupted=False)         # no session, no tree
        self.assertEqual(len(garden.noted()), 1)

    def test_broken_lines_are_passed_over(self):
        garden.note(self.plan("done"), "bonsai", interrupted=False)
        good = garden.path().read_text()
        bad = [{"plan": 5}, {"model": 7}, {"sessions": "many"}, {"project": ["a"]}, {"state": "odd"}, {"done": None}]
        garden.path().write_text("{\n[]\n" + "".join(json.dumps({**json.loads(good), **b}) + "\n" for b in bad) + good)
        self.assertEqual(len(garden.noted()), 1)


class OptInTests(IsolatedTest):
    def typed(self, answer: str):
        """Someone at a terminal who answers every question like this."""
        stdin = mock.patch.object(garden.sys, "stdin", mock.Mock(isatty=lambda: True))
        ask = mock.patch("builtins.input", return_value=answer)
        for p in (stdin, ask):
            p.start()
            self.addCleanup(p.stop)
        return ask

    def offer(self, assume_yes: bool = False) -> str:
        return flat(self.capture(garden.offer, Settings.load(), assume_yes)[1])

    def test_setup_turns_it_on_only_after_a_typed_yes(self):
        self.assertIn("off", self.offer(assume_yes=True))
        self.assertIn("off", self.offer())                      # nobody there to answer
        self.assertNotIn("garden", read_config())               # so the next setup asks
        for answer, on in (("", False), ("y", True)):
            Settings.path().unlink(missing_ok=True)
            self.typed(answer)
            self.assertIn("notes the date, the folder's name", self.offer())
            self.assertEqual((read_config()["garden"], Settings.load().garden), (on, on))
            self.assertEqual(self.offer(), "")                  # it asks once

    def test_on_and_off_and_the_notes(self):
        def run(*flags):
            rc, out = self.capture(cli.main, ["garden", *flags])
            self.assertEqual(rc, 0, out)
            return flat(out)
        self.assertIn("to turn it on: `bonsai garden --on`", run())
        self.assertFalse(Settings.load().garden)
        run("--on")
        self.assertTrue(Settings.load().garden)
        self.assertIn("nothing grows here yet", run())
        garden.path().parent.mkdir(parents=True, exist_ok=True)
        garden.path().write_text(json.dumps({"plan": "2026-12-30T12:00:00Z", "project": "proj", "model": "bonsai",
                                             "sessions": 4, "done": 3, "tasks": 3, "state": "finished"}) + "\n")
        self.assertIn("December 2026", run())
        self.assertIn("the notes about the 1 tree stay in", run("--off"))
        self.assertIn("the garden is off, so new tasks", run())
        self.typed("y")
        self.assertIn("deleted", run("--off"))
        self.assertFalse(garden.path().exists())


class EvalGardenTests(IsolatedTest):
    def run_folder(self, name: str, status: str, tasks_done, sessions: int = 4, tasks=("done", "done"), legacy=False) -> None:
        rdir = self.tmp / "evals/runs" / ("legacy" if legacy else "") / name
        (rdir / "plan").mkdir(parents=True)
        (rdir / "run.json").write_text(json.dumps({
            "id": name, "problem": name[16:], "status": status, "model": "glimmer", "started": f"{name[:10]}T10:00:00",
            "metrics": {"sessions": sessions, "tasks_done": tasks_done}}))
        if tasks_done:
            (rdir / "plan/state.json").write_text(json.dumps({"created": f"{name[:10]}T09:00:00Z", "tasks": [
                {"id": f"T{i}", "title": "t", "status": s} for i, s in enumerate(tasks)]}))

    def test_which_runs_have_a_tree(self):
        root = self.tmp / "evals"
        (root / "problems").mkdir(parents=True)
        self.assertIn("nothing grows here yet", self.capture(cli.main, ["eval", "--evals", str(root), "garden"])[1])
        self.run_folder("2026-11-30-1000-old", "complete", "2/2", legacy=True)
        self.run_folder("2026-12-01-1000-half", "timeout", "1/2", tasks=("done", "pending"))
        self.run_folder("2026-12-02-1000-none", "stopped", "0/2", tasks=("pending", "pending"))
        self.run_folder("2026-12-03-1000-ctrl-c", "interrupted", "0/1", tasks=("pending",))
        self.run_folder("2026-12-04-1000-single", "complete", None)
        self.assertEqual([(p.name, p.tree.species, p.tree.state) for p in eval_garden.plants(root)],
                         [("old", "fir", "finished"), ("half", "fir", "growing"), ("none", "fir", "stump")])
        with window(60, 24):
            rc, out = self.capture(cli.main, ["eval", "--evals", str(root), "garden"])
        self.assertEqual(rc, 0)
        self.assertLess(max(map(ui.visible_len, out.splitlines())), 60)
        self.assertIn("November 2026", out)


if __name__ == "__main__":
    unittest.main()
