import json
import re
import sys
import tempfile
import unittest
from collections import defaultdict
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "figures"))

import draw  # noqa: E402
import extract  # noqa: E402
import figures  # noqa: E402


def run(model, problem, mode, passed, total, unit="", **more):
    """A row of runs.csv."""
    row = defaultdict(str, run=f"{model}-{problem}-{mode}", model=model, problem=problem, mode=mode,
                      quant=figures.MODELS[model].quants[0], profile="fast", status="complete", suite="16g-defaults",
                      context="49152", kv="f16", hours="1.5", output_tokens="40000", avg_tok_per_s="12", started="2026-12-21T20:00:00", stretches="2026-12-21T20:00:00+5400",
                      score_passed=str(passed), score_total=str(total), score=str(passed / total), score_unit=unit, harness="pi")
    row.update(more)
    return row


def tables(*runs):
    t = figures.Tables.__new__(figures.Tables)
    for name in figures.TABLES:
        setattr(t, name, [])
    t.runs = list(runs)
    return t


class FigureTests(unittest.TestCase):
    """tools/figures: which models and problems a figure shows, on made-up runs."""

    def test_a_figure_has_only_the_chosen_models(self):
        t = tables(run("bonsai", "parson-json-pointer", "multi", 43, 44), run("qwen-35b", "parson-json-pointer", "multi", 44, 44),
                   run("glimmer", "parson-json-pointer", "multi", 44, 44))
        two = figures.scoreboard(figures.Data(t, ["bonsai", "qwen-35b"], "v1"))
        three = figures.scoreboard(figures.Data(t, ["bonsai", "qwen-35b", "glimmer"], "v1"))
        self.assertNotIn("Glimmer", two)
        self.assertIn("Glimmer", three)
        self.assertEqual((two.count('class="c"'), three.count('class="c"')), (2, 3))
        self.assertIn(">43<small>/44</small></b>", two)

    def test_a_page_per_round(self):
        t = tables(run("glimmer", "parson-json-pointer", "multi", 44, 44), run("glimmer", "airtime", "multi", 8, 8, "milestone", suite="16g-jobs"))
        self.assertEqual(set(figures.pages(t, ["glimmer"], "v1")), {""})           # a later round isn't published
        pages = figures.pages(t, ["glimmer"], "v2")
        self.assertEqual(set(pages), {"", "v1/"})
        for page, count in pages.values():
            self.assertIn('id="scoreboard"', page)
            self.assertNotIn('id="speed-or-tokens"', page)         # needs a second model
            self.assertEqual(page.count("<figure "), count)
            for target in re.findall(r'href="#([^"]+)"', page):    # the menus lead somewhere
                self.assertIn(f'id="{target}"', page)
        main, first = pages[""][0], pages["v1/"][0]
        self.assertIn('href="v1/index.html"', main)
        self.assertIn('href="../index.html"', first)
        self.assertIn('"hidden-tests": "v1/index.html#hidden-tests"', main)       # an old link finds its figure
        self.assertIn('id="calendar"', main)
        self.assertNotIn('id="calendar"', first)                                  # the same data only once
        self.assertIn('"calendar": "../index.html#calendar"', first)

    def test_a_run_at_the_time_limit_counts(self):
        d = figures.Data(tables(run("bonsai", "airtime", "multi", 1, 8, "milestone", suite="16g-jobs", hours="16", status="timeout")), ["bonsai"], "v2")
        self.assertIn("<em>limit</em>", figures.scoreboard(d))
        self.assertIsNotNone(d.latest("airtime", "bonsai"))

    def test_a_run_that_bonsai_broke_is_left_out(self):
        broken = run("qwen-35b", "uplink", "multi", 0, 8, "levels", suite="16g-jobs", run="2026-12-27-0939-m1pro")
        d = figures.Data(tables(broken, run("bonsai", "uplink", "multi", 2, 8, "levels", suite="16g-jobs")), ["bonsai", "qwen-35b"], "v2")
        self.assertEqual([r["model"] for r in d.samples], ["bonsai"])
        self.assertIn("<em>bug</em>", figures.scoreboard(d))
        d = figures.Data(tables(broken, run("qwen-35b", "uplink", "multi", 4, 8, "levels", suite="16g-jobs-second-try")), ["qwen-35b"], "v2")
        self.assertNotIn("<em>bug</em>", figures.scoreboard(d))       # there is a second try

    def test_milestones_climb_and_stop(self):
        t = tables(*(run(m, p, "multi", 2, 8, "milestone", suite="16g-jobs", hours=h, status=how) for p in ("airtime", "waterbook")
                     for m, h, how in (("bonsai", "16", "timeout"), ("qwen-35b", "8", "complete"))))
        t.milestones = [{"run": r["run"], "name": n, "at": at} for r in t.runs for n, at in (("shows", "1"), ("slots", "3"))]
        html = figures.milestones(figures.Data(t, ["bonsai", "qwen-35b"], "v2"))
        self.assertEqual(re.findall(r">([\d.]+ h)</b>", html), ["8.0 h", "4.0 h"])       # 32 and 16 hours for 4 milestones
        self.assertEqual(html.count('class="dot sq"'), 2)                              # only Qwen's runs finished
        self.assertEqual(figures.milestones(figures.Data(tables(run("bonsai", "orderdesk-refactor", "multi", 71, 71)), ["bonsai"], "v1")), "")

    def test_how_sessions_ended(self):
        t = tables(run("bonsai", "airtime", "multi", 1, 8, "milestone", suite="16g-jobs"))
        t.sessions = [{"run": t.runs[0]["run"], "task_status": status, "context_full": full, "ended_early": why} for status, full, why in (
            ("done", "False", ""), ("in_progress", "True", "the context is nearly full (43.1K)"), ("in_progress", "False", ""),
            ("in_progress", "True", "the context is full (the model server refused the next request)"))]
        html = figures.session_ends(figures.Data(t, ["bonsai"], "v2"))
        self.assertIn(">4.0</b>", html)
        self.assertEqual(html.count("1 of 4"), 4)

    def test_a_model_is_ahead_only_with_every_run(self):
        t = tables(run("bonsai", "semver-tests", "multi", 47, 50, hours="2"), run("bonsai", "semver-tests", "multi", 50, 50, hours="3"),
                   run("qwen-35b", "semver-tests", "multi", 48, 50, hours="1"),
                   run("bonsai", "sales-report", "single", 0, 25, hours="0.1", status="stopped"), run("qwen-35b", "sales-report", "single", 25, 25))
        html = figures.which_model(figures.Data(t, ["bonsai", "qwen-35b"], "v1"))
        counts = re.findall(r"<b style=[^>]*>(\d+)</b>", html)
        self.assertEqual(counts, ["0", "1", "1", "0", "0", "1"])       # tests, then time without the stopped run
        self.assertEqual(html.count("<i "), 3)

    def test_averages_compare_the_same_jobs(self):
        t = tables(run("bonsai", "semver-tests", "multi", 50, 50, hours="2"), run("qwen-35b", "semver-tests", "multi", 50, 50, hours="1"),
                   run("bonsai", "sales-report", "multi", 25, 25, hours="8"))
        d = figures.Data(t, ["bonsai", "qwen-35b", "glimmer"], "v1")               # Glimmer has no runs in this round
        self.assertEqual(list(d.shared()), [("semver-tests", "multi")])
        self.assertIn(">2.0 h</b>Bonsai", figures.time_and_tokens(d))

    def test_milestones_are_drawn_like_tests(self):
        jobs = [run("bonsai", "airtime", "multi", 3, 8, "milestone", suite="16g-jobs", hours="15"),
                run("qwen-35b", "airtime", "multi", 8, 8, "milestone", suite="16g-jobs", hours="9")]
        d = figures.Data(tables(*jobs), ["bonsai", "qwen-35b"], "v2")
        self.assertIn("Milestones passed", figures.scoreboard(d))
        self.assertEqual(figures.time_and_tokens(d).count("dot hollow"), 2)       # one run, in both panels

    def test_every_kind_of_check_has_a_name(self):
        recorded = {c.get("kind", "") for p in ROOT.glob("evals/runs/*/run.json")
                    for c in json.loads(p.read_text(encoding="utf-8")).get("checks") or []}
        self.assertLessEqual((set(extract.scoring.KINDS) | recorded) - {"guard"}, set(figures.UNITS))

    def test_every_program_is_named_or_in_other(self):
        t = tables(run("bonsai", "parson-json-pointer", "multi", 44, 44))
        step = defaultdict(str, run=t.runs[0]["run"], tools="bash", commands=";".join(["make"] * 80 + ["ls"] * 19 + ["git"]))
        t.steps = [step]
        html = figures.tools(figures.Data(t, ["bonsai"], "v1"))
        bars = html.split("What bash ran")[1].split('<div class="from')[1:]
        named = [re.findall(r'<span class="from\d+">([^<]+)</span></b>', b) for b in bars]
        self.assertEqual(named[:2], [["make", "other"], ["make", "ls"]])      # the 1% git never has room, nor has its "other"
        for b in bars:
            self.assertAlmostEqual(sum(float(w) for w in re.findall(r"width:([\d.]+)%", b)), 100, places=0)

    def test_every_figure_has_its_own_number(self):
        self.assertEqual(set(figures.NUMBERS), set(figures.FIGURES))
        self.assertEqual(len(set(figures.NUMBERS.values())), len(figures.NUMBERS))
        self.assertFalse(set(figures.RETIRED) & set(figures.NUMBERS.values()))
        for old, new in figures.RETIRED.values():
            self.assertNotIn(old, figures.FIGURES)
            self.assertIn(new, figures.FIGURES)

    def test_tables_until_a_day(self):
        rows = {"runs": [{"run": "a", "started": "2026-12-23T23:00:00"}, {"run": "b", "started": "2026-12-24T01:00:00"}],
                "benches": [{"started": "2026-12-24T01:00:00"}], "steps": [{"run": "a"}, {"run": "b"}]}
        with mock.patch.object(figures, "load", lambda name: rows.get(name, [])):
            t = figures.Tables("2026-12-23")
        self.assertEqual(([r["run"] for r in t.runs], t.benches, t.steps), (["a"], [], [{"run": "a"}]))

    def test_when_levels_were_reached(self):
        info = {"checks": [{"name": "bytes", "kind": "levels", "passed": True, "summary": "level 3 of 8: 5 bytes",
                            "first": [[3600, 1], [7200, 3]]}]}
        self.assertEqual([(r["name"], r["at"]) for r in extract.milestone_rows("r", info)], [("level 1", 1), ("level 2", 2), ("level 3", 2)])
        lost = {"name": "closed", "kind": "milestone", "passed": False, "first": [[3600, 1]]}
        self.assertEqual(list(extract.milestone_rows("r", {"checks": [lost]})), [])

    def test_text_is_escaped(self):
        self.assertEqual(draw.words(5, "a<b"), '<span class="w " style="left:5%">a&lt;b</span>')
        self.assertIn("&quot;a&lt;b&quot;", draw.tip("a<b"))


class RoomTests(unittest.TestCase):
    """draw.py: what shows at which width."""

    def test_labels_that_fit_stay_when_the_plot_grows(self):
        first, close, far = draw.fitting([(0, 20), (5, 20), (50, 20)])
        self.assertLess(first, far)
        self.assertLess(far, close)
        self.assertGreaterEqual(close * 0.05, 20)

    def test_names_at_dots_or_a_legend(self):
        def plot(*dots):
            p = draw.Plot(draw.Scale(0, 100), draw.Scale(0, 100), [], [], 300)
            for x, y, model in dots:
                p.dot(x, y, "#ffffff", model=model)
            return p
        names = {"a": ("Bonsai", "#ffffff"), "b": ("Qwen4", "#ffffff")}
        self.assertTrue(plot((20, 20, "a"), (70, 70, "b")).name_dots(names))
        crowd = [(x, y, "b") for x in range(0, 101, 4) for y in range(0, 101, 4)]
        full = plot((50, 50, "a"), *crowd)
        self.assertFalse(full.name_dots(names))
        self.assertFalse([m for m in full.marks if "button" in m])


class ProgramTests(unittest.TestCase):
    def test_programs_of_a_command(self):
        commands = {"cd src && make test | tail -5": ["make", "tail"], "timeout 60 make": ["timeout", "make"],
                    "python3 - <<'EOF'\nimport os\nprint(1)\nEOF\nls": ["python3", "ls"],
                    'python3 -c "print(\\"a; b\\")\nfoo(1)" | head': ["python3", "head"], "grep a\\;b x.c": ["grep"]}
        for command, expected in commands.items():
            self.assertEqual(extract.programs(command), expected, command)


class ScoreTests(unittest.TestCase):
    def test_score_of_a_run(self):
        hidden = {"name": "hidden tests", "summary": "43 passed, 1 failed", "passed": False}
        crashed = {"name": "hidden tests", "summary": "FAIL: does not link", "passed": False}
        milestones = [{"name": n, "kind": "milestone", "passed": n != "c"} for n in "abc"] + [{"name": "extra", "passed": False}]
        level = {"name": "size", "kind": "levels", "passed": True, "summary": "level 5 of 8: 2.04 bytes per reading"}
        self.assertEqual(extract.score({"checks": [hidden]}), (43, 44, ""))
        self.assertEqual(extract.score({"checks": [crashed]}), (0, None, ""))
        self.assertEqual(extract.score({"checks": milestones}), (2, 3, "milestone"))
        self.assertEqual(extract.score({"checks": [level]}), (5, 8, "levels"))
        self.assertEqual(extract.score({}), (None, None, ""))


class PauseTests(unittest.TestCase):
    """An interrupted run that went on the next evening."""

    def test_a_pause_is_no_work(self):
        info = {"started": "2026-12-22T23:00:00", "seconds": 3 * 3600,
                "continued": [{"after": 2 * 3600, "at": "2026-12-23T20:00:00"}]}
        self.assertEqual(extract.worked("2026-12-22T23:30:00", info), 1800)
        self.assertEqual(extract.worked("2026-12-23T20:10:00", info), 2 * 3600 + 600)
        row = figures.by_day(";".join(f"{at}+{secs}" for at, secs in extract.stretches(info)))
        self.assertEqual(list(row), [("2026-12-22", 23, 24), ("2026-12-23", 0, 1), ("2026-12-23", 20, 21)])

    def test_older_runs_are_found_in_their_folder(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(extract, "ROOT", Path(tmp)):
            for run_id in ("2026-12-22-0100-a", "legacy/2026-12-01-0100-b"):
                folder = Path(tmp, "evals", "runs", run_id)
                (folder / "repo" / "evals").mkdir(parents=True)
                (folder / "run.json").write_text("{}")
            self.assertEqual([d.name for d in extract.run_dirs()], ["2026-12-22-0100-a", "2026-12-01-0100-b"])


class PhaseTests(unittest.TestCase):
    """extract.phase_rows: how far a task's session had got at each step."""

    @staticmethod
    def call(tool, status="completed", exit=0, **args):
        return {"type": "tool_use", "part": {"tool": tool, "state": {"input": args, "status": status, "metadata": {"exit": exit}}}}

    def test_phases_of_a_session(self):
        step = {"type": "step_finish", "part": {"tokens": {"input": 100, "output": 20}}}
        events = [step, self.call("read", path="a.c"),
                  step, self.call("edit", path="a.c"),
                  step, self.call("bash", command="make  test", exit=1),
                  step, self.call("bash", command="make test | tail -3"),
                  step, self.call("bash", command="bonsai checkpoint --status done"),
                  step]
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = Path(tmp)
            (run_dir / "logs").mkdir()
            (run_dir / "plan").mkdir()
            (run_dir / "plan" / "state.json").write_text(json.dumps({"tasks": [{"id": "T1", "verify": "make test"}]}))
            (run_dir / "logs" / "iterations.jsonl").write_text('{"n": 1, "task": "T1"}\n')
            info = {"metrics": {"prefill_tokens": 1000, "prefill_seconds": 10, "avg_tok_per_s": 10}}
            rows = {r["phase"]: (r["reading"], r["writing"]) for r in extract.phase_rows("run", run_dir, info, [(1, events)])}
        self.assertEqual(rows, {"before": (1, 2), "work": (3, 6), "after": (1, 2), "done": (1, 2)})

    def test_before_the_first_edit(self):
        def step(output):
            return {"type": "step_finish", "part": {"tokens": {"output": output, "reasoning": 5}}}
        events = [step(10), self.call("read", path="a.c"), self.call("read", path=".bonsai/plan.md"),
                  step(20), self.call("write", path=".bonsai/notes.md"), self.call("bash", command="make test"),
                  step(30), self.call("edit", path="a.c"), step(40), self.call("read", path="b.c")]
        self.assertEqual(extract.before_first_edit([(1, events)]), {"tokens_before_edit": 75, "looks_before_edit": 2})

    def test_edits(self):
        edits = {"sed -i s/a/b/ x.c": True, "cat > src/x.py <<'E'\n1\nE": True, "make test 2>&1 | tail": False,
                 "echo 1 > /tmp/x.txt": False, "ls > /dev/null": False, "wc -l <repo>/a.c <repo>/b.c": False,
                 "python3 - <<'E'\nprint(2 >1.5)\nE": False, 'grep "a >b.c" x.c': False, "echo 1 >> <repo>/x.txt": True}
        for command, expected in edits.items():
            self.assertEqual(extract.is_edit(self.call("bash", command=command)["part"]), expected, command)
        self.assertFalse(extract.is_edit(self.call("write", path=".bonsai/notes.md")["part"]))


if __name__ == "__main__":
    unittest.main()
