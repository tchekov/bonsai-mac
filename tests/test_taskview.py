"""The live view of `bonsai task`: what it shows, and that a run is the same with and without it."""
import io
import json
import os
import re
import time
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from helpers import IsolatedTest, flat
from test_task import TaskLoopTests, step

from bonsai import cli, events, machine, session, task, taskview, ui
from bonsai.harness import PiAdapter
from bonsai.plan import Plan

GB = 2**30


def window(cols: int, rows: int):
    return mock.patch.dict(os.environ, {"COLUMNS": str(cols), "LINES": str(rows)})


def record(tid: str, seconds: float = 600, **more) -> dict:
    return {"task": tid, "seconds": seconds, "task_status": "done", **more}


class ScreenTests(IsolatedTest):
    """The lines of the view, without a terminal."""

    def view(self, tasks: list, records=(), current="", **session_args) -> taskview.TaskView:
        plan = Plan(self.home / "code" / "parson")
        plan.project.mkdir(parents=True, exist_ok=True)
        plan.create("goal")
        state = plan.load()
        state["tasks"] = [{"id": f"T{i}", "title": f"title {i}", "status": "pending", **t} for i, t in enumerate(tasks)]
        plan.state_path.write_text(json.dumps(state))
        plan.logs.mkdir(exist_ok=True)
        (plan.logs / "iterations.jsonl").write_text("".join(json.dumps(r) + "\n" for r in records))
        view = taskview.TaskView(plan, started=time.monotonic() - 3130, minutes=720, ends_at=43000, tool_limit=600)
        view.shown = True
        if current:
            view.session(next(t for t in Plan.tasks(state) if t.id == current), **session_args)
        return view

    def test_a_session_at_work(self):
        done = {"status": "done"}
        view = self.view([done, done, {"status": "in_progress"}, {}], [record("T0", 805), record("T1", 1153)], "T2")
        view.step({"type": "tool_use", "part": {"tool": "read", "state": {"input": {"filePath": "tests.c"}}}})
        view.step({"type": "reasoning", "part": {"text": "Now I see.\nLet me go on.\n"}})
        now = time.monotonic()
        view.update(events.Stats(context=19900, tok_per_s=12.8), ("thinking", now - 48, 610), None,
                    machine.Memory(wired=int(10.4 * GB), free=GB, pressure="normal"), 0)
        with window(80, 30):
            out = "\n".join(view.lines())
        self.assertIn("bonsai task  ~/code/parson · 2 of 4 tasks done · 52m10s of 12 h", out)
        self.assertRegex(out, r"✓ T0  title 0  13m25s\n +✓ T1  title 1  19m13s\n +● T2  title 2 +0s\n +○ T3  title 3\n")
        self.assertIn("19.9K of 43.0K · 12.8 t/s · 10.4 GB wired", out)
        self.assertRegex(out, r"→ read  tests.c\n +∴ Now I see. …\n +\S thinking · 48s · 610 tokens")
        self.assertIn("every step: `bonsai watch`", out)

    def test_trouble_stands_under_its_task(self):
        full = record("T2", task_status="in_progress", context_full=True)
        aside = {"why": "is still not done after 2 more sessions", "stuck": True, "tasks_done": 1}
        tasks = [{"status": "done"}, {"status": "blocked", "set_aside": aside}, {"status": "in_progress"}]
        with window(80, 30):
            out = "\n".join(self.view(tasks, [full, full], "T2").lines())
            again = "\n".join(self.view(tasks, [full, full], "T2", replan="filled its context 2 sessions in a row").lines())
        self.assertRegex(out, r"! T1  title 1\n +set aside for now: it is still not done after 2 more sessions\n")
        self.assertIn("session 3; the last one filled its context", out)
        self.assertIn("session 3 only re-plans it: it filled its context 2 sessions in a row", again)

    def test_a_nearly_full_context_and_a_slow_command_are_marked(self):
        view = self.view([{"status": "in_progress"}], current="T0")
        now = time.monotonic()
        call = {"tool": "bash", "state": {"input": {"command": "make test"}}}
        view.update(events.Stats(context=38900), ("reading", now, 0), (now - 362, call), None, 0)
        with window(80, 30):
            out = "\n".join(view.lines())
        self.assertIn("! 38.9K of 43.0K, then a new session", out)
        self.assertIn("bash `make test` · 6m02s · at 10m00s bonsai ends the session", out)

    def test_a_long_plan_folds_and_every_size_fits(self):
        aside = {"why": "made no progress in the plan, journal or files for two sessions", "stuck": True}
        tasks = [{"status": "done", "title": "a long title " * 9}] * 9 + [
            {"status": "blocked", "set_aside": aside}, {"status": "in_progress"}] + [{}] * 14
        view = self.view(tasks, [record(f"T{i}") for i in range(9)], "T10")
        view._steps = ["    " + "a step " * 30] * 3
        with window(80, 24):
            out = "\n".join(view.lines())
        self.assertRegex(out, r"✓ 9 tasks done +1h30m\n +! T9 ")
        self.assertRegex(out, r"○ T11 .*\n(.*\n)* +○ \d+ more tasks")
        for cols, rows in ((60, 16), (60, 24), (80, 24), (80, 60), (120, 40)):
            with window(cols, rows):
                lines = view.lines()
            self.assertLessEqual(len(lines), rows)
            self.assertEqual([line for line in lines if len(line) >= cols], [], (cols, rows))
            self.assertIn("reading the context", "\n".join(lines))
        with window(80, 60):
            self.assertNotIn("more tasks", "\n".join(view.lines()))

    def test_only_changed_rows_are_written(self):
        screen = ui.Screen()
        with window(80, 24):
            _, first = self.capture(screen.draw, ["one", "two", "three"])
            _, second = self.capture(screen.draw, ["one", "2"], whole=False)
            _, same = self.capture(screen.draw, ["one", "2"], whole=False)
        self.assertIn("three", first)
        self.assertEqual((second, same), ("\033[2;1H2\033[K\033[3;1H\033[K", ""))


class RunTests(TaskLoopTests):
    """Runs with the view, driven by the fake `pi`."""

    SCRIPT = (step("add T1 T2", "bonsai checkpoint --task T0 --status done", sleep=0.1),   # else its time is 0
              step(error="Connection refused"),
              step("bonsai checkpoint --task T1 --status done", sleep=0.1),
              step("bonsai checkpoint --task T2 --status done", sleep=0.5))

    def after(self, out: str) -> str:
        """What is in the terminal once the view has closed."""
        self.assertEqual((out.count("\033[?1049h"), out.count("\033[?1049l"), ui.Screen.active), (1, 1, None))
        return out.split("\033[?1049l")[1]

    def test_the_finished_list_stays_and_the_steps_do_not(self):
        self.script(*self.SCRIPT)
        rc, out = self.run_task("Build it", view=True)
        self.assertEqual(rc, 0, out)
        end = ui.strip_ansi(self.after(out))
        self.assertRegex(end, r"Tasks\n    ✓ T0  Break the goal into small tasks +\d+s\n    ✓ T1  task T1 +\d+s\n")
        self.assertRegex(flat(end), r"Messages ✗ T1 failed: Connection refused")
        self.assertIn("Sessions", end)
        self.assertIn("plan complete", end)
        self.assertNotIn("bonsai checkpoint", end)
        self.assertIn("reading the context", out)

    def test_the_agent_and_the_logs_are_the_same_without_it(self):
        def run(view: bool):
            self.script(*self.SCRIPT)
            for name in ("pi.log", "prompts.txt"):
                (self.fake / name).unlink(missing_ok=True)
            self.run_task("Build it", restart=True, view=view)
            logs = sorted((self.project / ".bonsai/logs").glob("iter-*.jsonl"))
            kinds = [[json.loads(line)["type"] for line in log.read_text().splitlines()] for log in logs]
            prompts = re.sub(r"\d{4}-\d\d-\d\dT[\d:+]+", "", "\n".join(self.prompts()))
            return kinds, prompts
        self.assertEqual(run(True), run(False))

    def test_ctrl_c_gives_the_terminal_back(self):
        self.script(step("add T1", "bonsai checkpoint --task T0 --status done"))
        with mock.patch.object(session.events.Stats, "add", side_effect=KeyboardInterrupt):
            rc, out = self.run_task("Build it", view=True)
        self.assertEqual(rc, 130)
        self.assertRegex(flat(self.after(out)), r"^Tasks . T0 .* interrupted after")

    def test_a_second_ctrl_c_while_the_view_closes(self):
        view = taskview.TaskView(Plan(self.project), started=time.monotonic(), minutes=1, ends_at=1)

        def twice():
            with view, mock.patch.object(view._thread, "join", side_effect=KeyboardInterrupt):
                view.close()
        out = io.StringIO()
        with redirect_stdout(out), self.assertRaises(KeyboardInterrupt):
            twice()
        self.after(out.getvalue())

    def test_a_mistake_in_the_view_does_not_cost_the_run(self):
        self.script(*self.SCRIPT)
        with mock.patch.object(taskview.TaskView, "_context_lines", side_effect=ZeroDivisionError):
            rc, out = self.run_task("Build it", view=True)
        self.assertEqual(rc, 0, out)
        end = self.after(out)
        self.assertIn("the live view stopped (ZeroDivisionError())", end)
        self.assertIn("── #03", end)          # from here on every step is printed

    def test_only_a_terminal_gets_it(self):
        def wanted(*args, tty=True, term="xterm"):
            with mock.patch.object(ui, "TTY", tty), mock.patch.dict(os.environ, {"TERM": term}), \
                    mock.patch.object(task, "run_task", return_value=0) as run:
                cli.main(["task", "Build it", *args])
            return run.call_args[0][0].view, run.call_args[0][0].verbose
        self.assertEqual(wanted(), (True, False))
        for printed in (wanted("-v"), wanted(tty=False), wanted(term="dumb")):
            self.assertEqual(printed, (False, False))
        self.assertEqual([wanted("-vv"), wanted("--verbose")], [(False, True)] * 2)
        self.assertFalse(task.TaskOptions(directory=Path(".")).view)      # bonsai eval


# The loop's own tests run in test_task.py
for name in [n for n in dir(TaskLoopTests) if n.startswith("test_")]:
    setattr(RunTests, name, None)
del TaskLoopTests


class NowTests(unittest.TestCase):
    def test_what_the_model_does_now(self):
        adapter = PiAdapter()

        def delta(kind, **more):
            adapter.feed({"type": "message_update", "assistantMessageEvent": {"type": kind}, **more})
            return adapter.now[0], adapter.now[2]
        self.assertEqual(adapter.now[0], "reading")
        self.assertEqual(delta("thinking_start"), ("reading", 0))
        self.assertEqual([delta("thinking_delta"), delta("thinking_delta")], [("thinking", 1), ("thinking", 2)])
        self.assertEqual(delta("toolcall_delta"), ("writing", 3))
        self.assertEqual(delta("text_delta", usage={"output": 40}), ("writing", 40))
        adapter.feed({"type": "message_end", "message": {"role": "assistant", "content": []}})
        self.assertEqual((adapter.now[0], adapter.now[2]), ("reading", 0))


if __name__ == "__main__":
    unittest.main()
