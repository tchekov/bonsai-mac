"""The live view of `bonsai eval run` (suiteview.py), and what `bonsai watch -v` shows of a suite (replay.py)."""
import json
import os
import re
import shutil
import time
from unittest import mock

from helpers import flat
from test_suites import _SuiteBase
from test_taskview import window

from bonsai import bench, cli, machine, taskview, ui, watch
from bonsai.config import Settings
from bonsai.plan import Plan
from bonsai_evals import collection, replay, run, suiterun, suites, suiteview

SIZES = ((60, 16), (60, 24), (80, 24), (80, 60), (120, 40))


class _ViewBase(_SuiteBase):
    def setUp(self):
        super().setUp()
        p = mock.patch.object(machine, "memory", return_value=None)
        p.start()
        self.addCleanup(p.stop)

    def suite(self, n, done=0, failed=(), profiles=("long", "fast", "lite")):
        """A suite of `n` lines in the middle of a pass: the first `done` have ended."""
        shutil.rmtree(self.root / "runs", True)
        self.write("s", "".join(f"hello --mode {'single' if i % 2 else 'multi'} -p {profiles[i % len(profiles)]} "
                                f"--max-minutes {60 + i}\n" for i in range(n)))
        p = self.add_pass("p1", "s", status="running")
        for i, e in enumerate(self.parse("s", p).entries[:done]):
            self.add_run(f"2026-12-01-10{i:02d}-r", suite="s", suite_run="p1", suite_entry=e.key, mode=e.mode, seconds=60,
                         profile=e.profile, started=f"2026-12-01T10:{i:02d}:00",
                         checks=[{"name": "a", "passed": True}, {"name": "b", "passed": bool(i % 2)}],
                         status="failed" if i in failed else "complete")
        return self.parse("s", p)

    def view(self, n, done=0, failed=(), tasks=3, **kw):
        """The view at the line after the `done` ones, whose plan has `tasks` tasks (0: a single session)."""
        suite = self.suite(n, done, failed)
        view = suiteview.SuiteView(suite, **kw)
        view.line(suite.entries[done] if done < n else None)
        plan = Plan(self.home / "repo")
        if not plan.exists():
            plan.project.mkdir()
            plan.create("goal")
            plan.logs.mkdir(exist_ok=True)
        state = plan.load()
        state["tasks"] = [{"id": f"T{i}", "title": f"Task {i}", "status": "done" if i < tasks - 2 else "pending"}
                          for i in range(tasks)]
        plan.state_path.write_text(json.dumps(state))
        half = view.half(plan, started=time.monotonic() - 3600, minutes=720, ends_at=43000, tool_limit=600,
                         **({} if tasks else {"single": "hello"}))
        half.__enter__()
        for i in range(12):
            half._steps.append(f"    step {i}")
        return view

    def draw(self, view, size=(80, 24)):
        with window(*size):
            return [ui.strip_ansi(line) for line in view.lines()]


class LayoutTests(_ViewBase):
    def test_every_size_of_suite_fits_every_window(self):
        for n, done in ((1, 0), (18, 0), (18, 9), (18, 17), (60, 0), (60, 30), (60, 59)):
            for tasks in (0, 3, 30):
                view = self.view(n, done, tasks=tasks)
                for cols, rows in SIZES:
                    with self.subTest(lines=n, done=done, tasks=tasks, size=(cols, rows)):
                        out = self.draw(view, (cols, rows))
                        self.assertLessEqual(len(out), rows)
                        self.assertEqual([line for line in out if len(line) >= cols], [])
                        self.assertEqual(sum("● hello" in line for line in out), 1, "\n".join(out))
                        self.assertTrue(any(line.startswith("  ── hello") for line in out))
                        self.assertTrue(any("step 11" in line for line in out))
                        if tasks:
                            self.assertTrue(any("Task" in line for line in out))

    def test_a_low_window_leaves_out_the_hint_then_steps_then_empty_rows(self):
        view = self.view(18, 9)
        high, low = "\n".join(self.draw(view, (80, 40))), "\n".join(self.draw(view, (80, 16)))
        self.assertIn("Ctrl-C stops, the same command goes on", high)
        self.assertIn("bonsai watch -v", high)
        self.assertNotIn("Ctrl-C", low)
        self.assertNotIn("step 9", low)
        self.assertNotIn("\n\n", low)

    def test_the_rows_go_where_they_are_needed(self):
        out = "\n".join(self.draw(self.view(18, 9), (80, 60)))
        self.assertNotIn("more line", out)                  # all fit
        self.assertEqual(len(re.findall(r"[✓●○] hello", out)), 18)
        half = self.draw(self.view(60, 30, tasks=30), (80, 40))
        rule = next(i for i, line in enumerate(half) if line.startswith("  ── hello"))
        self.assertAlmostEqual(rule, 20, delta=5)           # both are too long: each gets half

    def test_both_ends_of_a_long_suite_share_a_row(self):
        out = self.draw(self.view(60, 30, tasks=0), (80, 24))
        first = next(line for line in out if "lines done  " in line)
        n = int(re.search(r"(\d+) lines done", first)[1])
        self.assertIn(f"{n}m00s", first)                    # a minute each
        more = int(re.search(r"○ (\d+) more lines", "\n".join(out))[1])
        shown = [line for line in out if re.match(r"    [✓●○] hello", line)]
        self.assertEqual(n + more + len(shown), 60)
        now = next(i for i, line in enumerate(shown) if "●" in line)
        self.assertTrue(0 < now < len(shown) - 1)           # the last result and the next line stay

    def test_failed_lines_stay_longer(self):
        out = "\n".join(self.draw(self.view(60, 30, failed=(0, 4), tasks=0), (80, 24)))
        self.assertEqual(len(re.findall(r"✗ hello .* failed", out)), 2)
        self.assertIn("2 failed", out.splitlines()[1])
        self.assertRegex("\n".join(self.draw(self.view(60, 30, failed=range(30), tasks=0), (80, 24))),
                         r"✓ 30 lines done, 30 failed")

    def test_folds(self):
        self.assertEqual(suiteview.folds(10, 10, 0), (0, 0))
        self.assertEqual(suiteview.folds(10, 2, 3), (4, 0))
        self.assertEqual(suiteview.folds(0, 10, 3), (0, 4))
        a, b = suiteview.folds(30, 30, 40)
        self.assertGreaterEqual(a + b - 2, 40)
        self.assertLessEqual(abs(a - b), 2)
        self.assertEqual(suiteview.folds(2, 2, 50), (2, 2))

    def test_only_what_differs_has_a_column(self):
        self.write("s", "hello --mode single -p long\nhello --mode single -p long\n")
        view = suiteview.SuiteView(self.parse("s", self.add_pass("p1", "s")), place="1 of 2")
        out = "\n".join(self.draw(view))
        self.assertIn("s · suite 1 of 2 · bonsai · long · 0 of 2 lines done", out)
        self.assertNotIn("single", out)
        self.assertRegex("\n".join(self.draw(self.view(4))), r"○ hello +single +fast")


class SuiteTests(_ViewBase):
    """What the lines say."""

    def test_the_times_of_an_earlier_pass(self):
        suite = self.suite(4)
        for n, (e, secs) in enumerate(zip(suite.entries, (5580, 60, 120, 180))):
            self.add_run(f"2026-11-01-10{n:02d}-r", suite="s", suite_run="p0", suite_entry=e.key, seconds=secs, model="bonsai")
        self.add_run("2026-11-02-1000-r", suite="s", suite_run="p00", suite_entry=suite.entries[0].key, seconds=9,
                     model="qwen-35b")                      # another model's
        self.add_run("2026-11-02-1100-r", suite="s", suite_run="p00", suite_entry=suite.entries[0].key, seconds=9,
                     status="interrupted")
        self.assertEqual(suiteview.earlier_times(suite), {1: 5580, 2: 60, 3: 120, 4: 180})
        view = suiteview.SuiteView(suite)
        view.line(suite.entries[0])
        out = "\n".join(self.draw(view))
        self.assertRegex(out, r"● hello .* 0s  1h33m last time\n.* 1m00s last time")
        self.assertIn("○ 3 more lines · 6m00s last time", "\n".join(ui.strip_ansi(x) for x in view._line_rows(2)))

    def test_an_interrupted_line_says_how_far_it_was(self):
        self.write("s", "hello --mode single -p long\n" * 2)
        p = self.add_pass("p1", "s")
        rdir = self.add_run("r1", suite="s", suite_run="p1", suite_entry="hello --mode single -p long",
                            status="interrupted", seconds=125, **{"continue": {}})
        with mock.patch.object(suiteview.interrupted, "latest", return_value=rdir):
            view = suiteview.SuiteView(self.parse("s", p))
        self.assertEqual("\n".join(self.draw(view)).count("interrupted after 2m05s"), 1)    # not on the second one

    def test_a_suite_file_that_breaks_during_the_run(self):
        view = self.view(3, 1)
        (self.root / "suites" / "s.txt").unlink()
        view.line(view.suite.entries[1])
        self.assertIn("1 of 3 lines done", "\n".join(self.draw(view)))

    def test_the_checks_come_after_the_agent(self):
        view = self.view(3, 1)
        view.shows.__exit__()
        out = "\n".join(self.draw(view))
        self.assertIn("checking the result ──", out)
        self.assertIn("collecting the results", out)

    def test_kept_messages_name_the_problem(self):
        view = self.view(3, 1)
        self.assertEqual(ui.strip_ansi(view.kept_line(f"  {ui.WARN} out of memory", "problem")), f"  {ui.WARN} hello: out of memory")
        self.assertEqual(view.kept_line("  a note", "note"), "  a note")


class _LiveBase(_ViewBase):
    def live(self, name, size=(80, 24), **kw):
        """A pass with the view: (exit code, what the terminal keeps)."""
        with mock.patch.object(ui, "TTY", True), mock.patch.dict(os.environ, {"TERM": "xterm"}), \
                mock.patch.object(taskview, "EVERY_SECS", 0.01), window(*size):
            rc, out = self.start(name, live=True, **kw)
        self.assertIsNone(ui.Screen.active)
        self.assertEqual((out.count("\033[?1049h"), out.count("\033[?1049l")), (1, 1), out)
        return rc, out, ui.strip_ansi(out.split("\033[?1049l")[1])

    def agent(self, n):
        self.script.write_text(json.dumps(json.loads(self.script.read_text()) * n))


class RunTests(_LiveBase):
    """Whole passes with the view."""

    def test_the_terminal_keeps_the_lines_with_their_results(self):
        self.agent(2)
        self.write("s", "hello --mode single -p long\nhello --mode single -p lite\n")
        rc, out, end = self.live("s")
        self.assertEqual(rc, 0, out)
        self.assertRegex(end, r"suite s  bonsai · 2 of 2 lines done")
        self.assertRegex(end, r"✓ hello  long +(\d+s)?  2/2 pass\n +✓ hello  lite +(\d+s)?  2/2 pass")
        self.assertIn("bonsai watch -v --dir", flat(end))
        for gone in ("time limit", "changed  ", "single session"):      # the banner, the report, the steps
            self.assertNotIn(gone, end)

    def test_logs_and_prompts_are_the_same_without_it(self):
        self.agent(2)
        kept = []
        for name, live in (("a", True), ("b", False)):
            self.write(name, "hello --mode single -p long\n")
            rc, out = self.live(name)[:2] if live else self.start(name)
            self.assertEqual(rc, 0, out)
            rdir, info = next((p, i) for p, i in collection.read_runs(self.root) if i["suite"] == name)
            log = [json.loads(line) for line in (rdir / "logs" / "iter-01.jsonl").read_text().splitlines()]
            kept.append(([(e["type"], (e.get("part") or {}).get("text")) for e in log], sorted(
                p.name for p in (rdir / "logs").iterdir()), info["checks"][0]["passed"], sorted(info)))
        self.assertEqual(*kept)
        prompts = (self.home / ".fake-pi" / "prompts.txt").read_text().splitlines()
        self.assertEqual(len(prompts), 2)
        self.assertEqual(*(re.sub(r"2026\S+", "", p) for p in prompts))

    def test_ctrl_c_and_two_failures_leave_the_list(self):
        self.write("s", "hello -p long\nhello -p lite\nhello -p fast\n")
        with mock.patch.object(run, "run", return_value=130):
            rc, _, end = self.live("s")
        self.assertEqual(rc, 130)
        self.assertIn("0 of 3 lines done", end)
        self.assertIn("`bonsai eval run s` continues it", flat(end))
        with mock.patch.object(run, "run", return_value=1):
            rc, _, end = self.live("s")
        self.assertEqual(rc, 1)
        self.assertIn("two runs in a row failed", flat(end))

    def test_a_mistake_in_the_view_does_not_cost_the_pass(self):
        self.agent(2)
        self.write("s", "hello --mode single -p long\nhello --mode single -p lite\n")
        with mock.patch.object(suiteview.SuiteView, "_head", side_effect=ZeroDivisionError):
            rc, _, end = self.live("s")
        self.assertEqual(rc, 0, end)
        self.assertIn("the live view stopped (ZeroDivisionError())", flat(end))
        self.assertIn("wrote ", end)                        # from here on every step is printed
        self.assertEqual(len(collection.read_runs(self.root)), 2)

    def test_a_benchmark(self):
        self.write("s", "bench -p fast --sizes 4000,16000\n")
        seen = []

        def measure(settings, profile, sizes, max_tokens):
            seen.extend(self.draw(ui.Screen.active))
            return [bench.Sample("fast", 49152, "f16", n, prompt_tokens=n, decode_tps=20 - n / 2000) for n in sizes]
        with mock.patch.object(bench, "bench_profile", side_effect=measure), mock.patch.object(suiterun, "ensure_server"):
            rc, _, end = self.live("s")
        self.assertEqual(rc, 0, end)
        self.assertRegex("\n".join(seen), r"── benchmark ─+ 4K–16K ──\n\n +\S measuring")
        self.assertRegex(end, r"✓ bench 4K–16K +(\d+s)?  18.0–12.0 t/s")

    def test_only_a_terminal_gets_it(self):
        self.write("s", "hello -p long\n")

        def wanted(name, *flags, tty=True):
            with mock.patch.object(ui, "TTY", tty), mock.patch.dict(os.environ, {"TERM": "xterm"}), \
                    mock.patch.object(run, "run", return_value=0) as one, \
                    mock.patch.object(suiterun, "run", return_value=0) as many:
                self.eval("run", *name.split(), "-y", *flags)
            return [bool(c.kwargs["view"]) for c in one.call_args_list] + [c.kwargs["live"] for c in many.call_args_list], [
                c.kwargs["verbose"] for c in one.call_args_list + many.call_args_list]
        self.assertEqual(wanted("s hello"), ([True, True], [False] * 2))
        self.assertEqual(wanted("s hello", "-v"), ([False, False], [False] * 2))
        self.assertEqual(wanted("s hello", tty=False), ([False, False], [False] * 2))
        for flag in ("-vv", "--verbose"):
            self.assertEqual(wanted("s hello", flag), ([False, False], [True] * 2))

    def test_a_question_gets_the_terminal(self):
        view = self.view(2)
        with mock.patch.object(ui, "TTY", True):
            out = self.capture(self._ask, view)[1]
        self.assertEqual((out.count("\033[?1049h"), out.count("\033[?1049l")), (2, 2))
        self.assertFalse(view.waiting)

    def _ask(self, view):
        with view, ui.Screen.aside():
            self.assertTrue(view.waiting)


class ReplayTests(_LiveBase):
    """`bonsai watch -v` during a suite, and of a pass that is over."""

    def finished(self, rid, minute, text, **kw):
        rdir = self.add_run(rid, suite="s", suite_run="p1", suite_entry="x", started=f"2026-12-01T10:{minute:02d}:00",
                            seconds=60, checks=[{"name": "a", "passed": True}], **kw)
        self.log(rdir / "logs", text)
        return rdir

    def log(self, logs, text):
        logs.mkdir(parents=True, exist_ok=True)
        with open(logs / "iter-01.jsonl", "a") as fh:
            for ev in ({"type": "session_meta", "timestamp": 1, "label": "single session"},
                       {"type": "text", "timestamp": 2, "part": {"text": text}}):
                fh.write(json.dumps(ev) + "\n")

    def bench(self):
        folder = self.root / "benches" / "s"
        folder.mkdir(parents=True)
        (folder / "b.json").write_text(json.dumps({
            "kind": "bench", "suite": "s", "suite_run": "p1", "suite_entry": "b", "status": "complete", "model": "bonsai",
            "profile": "fast", "started": "2026-12-01T10:05:00", "seconds": 60,
            "results": [{"prompt_tokens": 4000, "prefill_tps": 200.0, "decode_tps": 20.0}]}))

    def test_earlier_problems_come_first_and_only_once(self):
        self.add_pass("p1", "s", status="running")
        self.finished("r2", 10, "second one", problem="other")
        self.finished("r1", 1, "first one")
        self.bench()
        now = self.finished("r3", 20, "third one", status="running")
        self.log(self.add_run("elsewhere", suite="s", suite_run="p0") / "logs", "another pass")
        repo = now / "repo"
        repo.mkdir()
        live = {"project": str(repo), "kind": "single", "pid": os.getpid()}
        after = self.root / "runs" / "r4" / "repo"

        def next_run(suite, verbose):
            """The third run's checks are done, and the fourth begins; after that one, no other does."""
            if after.exists():
                return None
            info = json.loads((now / "run.json").read_text())
            (now / "run.json").write_text(json.dumps({**info, "status": "complete"}))
            self.finished("r4", 30, "fourth one", status="running")
            after.mkdir()
            suite.catch_up(verbose)
            return after
        with mock.patch.object(watch, "runner_of", side_effect=[live, None, {**live, "project": str(after)}, None]), \
                mock.patch.object(watch.time, "sleep"), mock.patch.object(watch, "wait_for_next_run", side_effect=next_run), \
                mock.patch.object(collection, "is_live", return_value=True):
            rc, out = self.capture(watch.watch, repo, Settings.load(), steps=True, follow=True)
        self.assertEqual(rc, 0, out)
        found = re.findall(r"(\w+) one|(20\.0 decode)|\b(1/1 pass)", out)
        self.assertEqual([next(filter(None, f)) for f in found], [
            "first", "1/1 pass", "20.0 decode", "second", "1/1 pass", "third", "1/1 pass", "fourth"], out)
        self.assertNotIn("another pass", out)
        self.assertRegex(out, r"── other  bonsai · long ─+ 2026-12-01 10:10 ──")

    def test_a_number_of_lines_leaves_the_earlier_ones_out(self):
        self.add_pass("p1", "s", status="running")
        self.finished("r1", 1, "first one")
        now = self.finished("r2", 10, "second one", status="running")
        (now / "repo").mkdir()
        live = {"project": str(now / "repo"), "kind": "single", "pid": os.getpid()}
        with mock.patch.object(watch, "runner_of", side_effect=[live, None]), mock.patch.object(watch.time, "sleep"):
            out = self.capture(watch.watch, now / "repo", Settings.load(), replay=5)[1]
        self.assertIn("second one", out)
        self.assertNotIn("first one", out)

    def test_a_pass_that_is_over(self):
        self.agent(2)
        self.write("s", "hello --mode single -p long\nhello --mode single -p lite\n")
        self.start("s")
        p, = suites.read_passes(self.root, "s")
        folder = str(self.root / "passes" / "s" / p.id)
        rc, out = self.capture(cli.main, ["watch", "-v", "--dir", folder])
        self.assertEqual((rc, out.count("wrote "), len(re.findall(r"hello  2/2 pass", out))), (0, 2, 2), out)
        self.assertNotIn("<repo>", out)
        with mock.patch.object(taskview, "possible", return_value=True):
            rc, out = self.capture(cli.main, ["watch", "--dir", folder])
        self.assertEqual((rc, out.count("wrote ")), (0, 0), out)
        self.assertRegex(out, r"2/2 done")
        self.assertIn("the same command with `-v`", out)

    def test_a_result_waits_for_its_checks(self):
        self.finished("r1", 1, "first one", pid=os.getpid())
        self.assertEqual(self.capture(replay.Replay(self.root, "s", "p1").catch_up, False)[1], "")

    def test_what_belongs_to_a_pass(self):
        self.add_pass("p1", "s")
        path = self.root / "passes" / "s" / "p1"
        self.assertEqual(replay.of_folder(path), replay.Replay(self.root, "s", "p1"))
        self.assertEqual(replay.of_run({"project": "x", "pass": str(path)}), replay.of_folder(path))
        self.assertIsNone(replay.of_folder(self.root))
        rdir = self.add_run("alone")
        self.assertIsNone(replay.of_run({"project": str(rdir / "repo")}))
        self.assertIsNone(replay.of_run({"project": str(self.tmp)}))
        old = self.root / "passes" / "legacy" / "t"
        old.mkdir(parents=True)
        (old / "p2.json").write_text(json.dumps({"id": "p2", "suite": "t"}))
        self.assertEqual(replay.of_folder(old / "p2"), replay.Replay(self.root, "t", "p2"))
