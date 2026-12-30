"""Suites (evals/suites.py, suiterun.py, listing.py, costs.py) and the pages about their runs."""
import json
import os
import re
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from helpers import IsolatedTest, flat, terminal, too_wide
from test_evals import _EvalBase

from bonsai import bench, cli, cloud, harness, runners
from bonsai.config import Settings
from bonsai_evals import (collection, costs, info, listing, report, run, suitereport, suiterun, suites, summary)
from bonsai_evals.collection import EvalError
from bonsai_evals.suites import Pass

REPO_EVALS = Path(__file__).resolve().parents[1] / "evals"


class _SuiteBase(_EvalBase):
    def setUp(self):
        super().setUp()
        (self.root / "suites").mkdir()

    def write(self, name, text):
        (self.root / "suites" / f"{name}.txt").write_text(text)

    def parse(self, name, p=None, model="bonsai"):
        return suites.parse(self.root, name, Settings.load().on(model), p)

    def start(self, name, model="bonsai", **kw):
        return self.capture(suiterun.run, self.root, name, Settings.load().on(model), **{"assume_yes": True, **kw})

    def eval(self, *argv):
        return self.capture(cli.main, ["eval", "--evals", str(self.root), *argv])

    def add_pass(self, pid, suite, **kw):
        p = Pass(pid, suite, **{"started": "2026-12-01T10:00:00", "status": "stopped", **kw})
        suites.write_pass(self.root, p)
        return p

    def add_run(self, rid, **kw):
        """A finished local run of `hello` with two sessions' token counts."""
        rdir = self.root / "runs" / rid
        (rdir / "logs").mkdir(parents=True)
        cost = kw.pop("cost", 0.0)
        recs = [{"n": 1, "input_tokens": 500_000, "cache_read_tokens": 100_000, "peak_context": 60_000,
                 "output_tokens": 30_000, "cost": cost / 2},
                {"n": 2, "input_tokens": 300_000, "cache_read_tokens": 100_000, "peak_context": 40_000,
                 "output_tokens": 20_000, "cost": cost / 2}]
        (rdir / "logs" / "iterations.jsonl").write_text("".join(json.dumps(r) + "\n" for r in recs))
        record = {"id": rid, "problem": "hello", "mode": "single", "model": "bonsai", "quant": "PTQ1_0", "profile": "long",
                  "local": True, "harness": "pi", "status": "complete", "metrics": report.metrics(rdir), **kw}
        (rdir / "run.json").write_text(json.dumps(record))
        return rdir

    def finishes(self, order=None):
        """In place of run.run: record a finished run for the line."""
        def made(root, problem, settings, **kw):
            n = len(list((self.root / "runs").iterdir())) + 1
            self.add_run(f"made-{n}", **{k: kw[k] for k in ("mode", "suite", "suite_run", "suite_entry")})
            if order is not None:
                order.append(kw["profile_name"])
            return 0
        return mock.patch.object(run, "run", side_effect=made)

    def service(self, **missing):
        """The cloud service knows every model but those in `missing`, and there is a key for it."""
        def look_up(settings, name):
            if name in missing:
                raise cloud.CloudError(f"openrouter.ai has no model `{name}`")
            return cloud.CloudModel(name, context=128_000)
        os.environ["BONSAI_CLOUD_KEY"] = "sk-test"
        return mock.patch.object(cloud, "look_up", side_effect=look_up)


class PassTests(_SuiteBase):
    def test_a_pass_runs_every_line_and_the_next_start_is_a_new_pass(self):
        self.script.write_text(json.dumps(json.loads(self.script.read_text()) * 2))
        self.write("nightly", "# A test suite\nhello --mode single -p long\n"
                              "hello --mode single -p long   # the same twice: two runs\n"
                              "hello --bogus\n")
        rc, out = self.start("nightly")
        self.assertEqual(rc, 0, out)
        runs = sorted((self.root / "runs").glob("2*"))
        self.assertEqual(len(runs), 2)                          # the invalid line is shown as written, and skipped
        self.assertIn("hello --bogus", out)
        self.assertIn("2/3 done", out)
        rc, out = self.start("nightly")                         # the pass waits for the line's mistake to be fixed
        self.assertIn("fix the invalid lines first", flat(out))
        self.assertEqual([p.status for p in suites.read_passes(self.root, "nightly")], ["stopped"])
        text = (self.root / "suites" / "nightly.txt").read_text()
        self.write("nightly", text.replace("hello --bogus\n", ""))
        self.start("nightly")
        first = json.loads((runs[0] / "run.json").read_text())
        self.assertEqual((first["suite"], first["suite_entry"]), ("nightly", "hello --mode single -p long"))
        with self.finishes() as fake:
            rc, out = self.start("nightly")
        self.assertEqual((rc, fake.call_count), (0, 2), out)
        new, old = suites.read_passes(self.root, "nightly")
        self.assertEqual((old.id, new.status, old.status), (first["suite_run"], "complete", "complete"))
        self.assertEqual([self.parse("nightly", p).done for p in (new, old)], [2, 2])

        rc, out = self.eval("list")
        self.assertRegex(out, r"nightly\s+bonsai\s+2/2 done\s+A test suite")
        rc, out = self.eval("list", "nightly")
        self.assertEqual(out.split("Passes")[1].count(" complete "), 2)
        rc, out = self.eval("list", "nightly", "--pass", old.id)
        self.assertIn(old.id, out.split("About")[0])

    def test_failed_and_killed_runs_end_their_line_for_the_pass(self):
        self.write("s", "hello --mode single -p long\nhello --mode single -p fast\nhello --mode single -p lite\n")
        p = self.add_pass("p1", "s", status="running")
        for n, (name, extra) in enumerate((("long", {"status": "failed", "metrics": {"context_full": 3}}),
                                           ("fast", {"status": "running"}))):          # its process is gone
            self.add_run(f"r{n}", suite="s", suite_run="p1", suite_entry=f"hello --mode single -p {name}", **extra)
        suite = self.parse("s", p)
        self.assertEqual([len(e.failed) for e in suite.entries], [1, 1, 0])
        self.assertEqual([e.line for e in suite.todo], [3])
        self.assertEqual(suites.pass_status(self.root, p), "stopped")
        rc, out = self.eval("list", "s")
        self.assertIn("context full ×3", out)
        self.assertNotIn("running", out)

    def test_ctrl_c_stops_the_suite_and_the_next_start_continues_the_pass(self):
        self.write("s", "hello --mode single -p long\nhello --mode single -p fast\n")
        with mock.patch.object(run, "run", return_value=130) as fake:
            rc, out = self.start("s")
        self.assertEqual((rc, fake.call_count), (130, 1))
        self.assertIn("`bonsai eval run s` continues it", out)
        p, = suites.read_passes(self.root, "s")
        self.add_run("r1", suite="s", suite_run=p.id, suite_entry="hello --mode single -p long", status="interrupted")
        entry = self.parse("s").entries[0]
        self.assertEqual((entry.runs, len(entry.attempts)), ([], 1))
        order = []
        with self.finishes(order):
            self.start("s")
        self.assertEqual(order, ["long", "fast"])
        self.assertEqual([(q.id, q.status) for q in suites.read_passes(self.root, "s")], [(p.id, "complete")])

    def test_two_quick_failures_stop_the_suite(self):
        self.write("s", "hello -p long\nhello -p lite\nhello -p fast\n")
        with mock.patch.object(run, "run", return_value=2) as fake:         # out of time: a result, not a failure
            self.assertEqual((self.start("s")[0], fake.call_count), (0, 3))
        with mock.patch.object(run, "run", return_value=1) as fake:
            rc, out = self.start("s")
        self.assertEqual((rc, fake.call_count), (1, 2))
        self.assertIn("two runs in a row failed", out)

    def test_one_broken_line_or_suite_does_not_end_the_night(self):
        self.write("two", "hello -p long\nhello -p fast\n")
        self.write("paid", "hello -m prov/x\n")                 # there is no key
        with mock.patch.object(run, "run", side_effect=[ValueError("a bug"), 0]) as fake, \
                mock.patch("traceback.print_exc"):
            rc, out = self.eval("run", "paid", "two", "-y")
        self.assertEqual((rc, fake.call_count), (1, 2), out)
        self.assertIn("no key for openrouter.ai", flat(out))
        self.assertIn("suite two: exit 1", out)

    def test_each_model_has_passes_of_its_own(self):
        self.write("m", "hello --mode single -p long\n")
        for model in ("bonsai", "qwen-35b"):
            with self.finishes():
                rc, out = self.start("m", model)
            self.assertEqual(rc, 0, out)
            p = suites.latest_pass(self.root, "m", Settings.load().on(model))
            self.assertTrue(p.id.endswith(f"-{model}"), p.id)
            self.assertEqual(self.parse("m", model=model).pass_.id, p.id)        # listing: the chosen model's
            # a pass is looked at with the model it ran on, whatever is chosen now
            self.assertEqual(self.parse("m", p, model="glimmer").settings.profile("long").tag, f"{model} · long")
        self.assertIsNone(suites.latest_pass(self.root, "m", Settings.load().on("glimmer")))
        self.write("own", 'profile mine {"context": 32768}\nhello -p mine\n')      # its lines name their model
        self.assertFalse(self.parse("own").follows_model)

    def test_a_retired_suite_keeps_its_results_and_starts_no_pass(self):
        self.write("old", "# Retired: now nightly.\nhello --mode single -p long\n")
        with self.finishes():
            self.start("old")
        before = self.parse("old")
        rid = before.entries[0].runs[0][0]
        for kind, name in (("suites", "old.txt"), ("problems", "hello"), ("runs", rid), ("passes", "old")):
            (self.root / kind / "legacy").mkdir()
            (self.root / kind / name).rename(self.root / kind / "legacy" / name)
        self.assertEqual((collection.problem_names(self.root), collection.run_dirs(self.root),
                          suites.names(self.root)), ([], [], []))
        after = self.parse("old")
        self.assertEqual((after.retired, after.done, after.pass_.id), (True, 1, before.pass_.id))
        for argv, said in ((["list", "old"], "retired"), (["list", "hello"], "1 runs in runs/ and runs/legacy/")):
            rc, out = self.eval(*argv)
            self.assertEqual(rc, 0, out)
            self.assertIn(said, flat(out))
        with self.assertRaisesRegex(EvalError, "no new pass starts .Retired: now nightly.;"):
            self.start("old")

    def test_lines_that_ran_on_kilo_count_but_cannot_run(self):
        self.write("h", "hello --mode single -p long --harness kilo\nhello --mode single -p lite --harness kilo\n")
        p = self.add_pass("p-old", "h")
        self.add_run("old-1", harness="kilo", suite="h", suite_run="p-old",
                     suite_entry="hello --mode single -p long --harness kilo")
        suite = self.parse("h", p)
        self.assertEqual([(len(e.runs), e.error) for e in suite.entries], [(1, ""), (0, suites.KILO_GONE)])

    def test_the_report_of_a_pass(self):
        self.write("small", "hello --mode single -p long\nhello --mode single -p lite\n")
        self.add_pass("2026-01-01-0800-x", "small")
        self.add_pass("2026-01-02-0800-x", "small")
        self.add_run("r1", suite="small", suite_entry="hello --mode single -p long", suite_run="2026-01-01-0800-x",
                     seconds=3600, checks=[{"name": "hidden", "passed": False,
                                            "summary": "/Users/someone/evals/problems/hello/check/run.sh: 2 failed"}])
        suitereport.update(self.root, {"suite": "small", "suite_run": "2026-01-01-0800-x"})
        self.assertIn("r1", (self.root / "runs" / "README.md").read_text())
        text = (self.root / "passes" / "small" / "2026-01-01-0800-x" / "report.md").read_text()
        self.assertIn("| 1 | hello | single | bonsai PTQ1_0 · long | hidden: ~/evals/problems/", text)
        self.assertNotIn("/Users/someone", text)
        self.assertIn("line 2 (hello, single, bonsai · lite): not run", text)

    def test_bench_lines(self):
        self.write("speed", "bench -p wide --sizes 32000,4000\nbench -p lite --sizes 100000\nbench --sizes 4000\n"
                            'hello --mode single -p long\nprofile wide {"context": 65536, "kv": "q8_0"}\n')

        def measure(settings, profile, sizes, max_tokens):
            self.assertEqual((profile.name, profile.kv, sizes, max_tokens), ("wide", "q8_0", [4000, 32000], 128))
            self.assertEqual(len(runners.live_projects()), 1)        # so nothing else loads its model meanwhile
            return [bench.Sample("wide", 65536, "q8_0", s, prompt_tokens=s, decode_tps=6.0 - s / 10000,
                                 peak_wired_gb=12.1) for s in sizes]
        with mock.patch.object(bench, "bench_profile", side_effect=measure), \
                mock.patch.object(suiterun, "ensure_server"), self.finishes() as runs:
            rc, out = self.start("speed")
        self.assertEqual((rc, runs.call_count), (0, 1), out)
        self.assertIn("no size fits in lite's window", out)
        self.assertIn("bench line: the following arguments are required: -p/--profile", flat(out))
        (path, record), = collection.read_benches(self.root)
        self.assertEqual((path.parent.name, record["suite_entry"], record["status"]),
                         ("speed", "bench -p wide --sizes 4000,32000 --max-tokens 128", "complete"))
        rc, out = self.eval("list", "speed")
        self.assertIn("4K–32K, 2 sizes", out)
        self.assertIn("5.6–2.8 t/s · wired ≤ 12.1 GB", out)


class LineTests(_SuiteBase):
    def test_profiles_defined_in_the_suite_are_only_for_its_runs(self):
        self.write("window", "hello --mode single -p wide        # may come before its definition\n"
                             'profile wide {"context": 65536, "kv": "f16"}\n')
        with mock.patch.object(run, "run", return_value=0) as fake:
            rc, out = self.start("window")
        self.assertEqual(rc, 0, out)
        used = fake.call_args[0][2].profile("wide")
        self.assertEqual((used.context, used.kv), (65536, "f16"))
        self.assertNotIn("wide", Settings.load().profiles_of())

    def test_what_a_suite_file_cannot_say(self):
        for text, why in (
                ("hello -p nope", "unknown profile `nope`: bonsai has none; define it in the suite"),
                ("missing-problem", "unknown problem 'missing-problem'"),
                ("hello -p lite --no-compact", "--no-compact is for --mode single"),
                ("hello -m cloud/x -p fast", "-m cloud/x is a cloud model"),
                ("hello -p qwen-35b-fast", "the model goes in -m: `-m qwen-35b -p fast`"),
                ('profile q32 {"file": "qwen-35b", "context": 32768}\nhello -m bonsai -p q32',
                 "-m bonsai: `q32` is a profile of qwen-35b, defined in this suite"),
                ('profile long {"context": 32768}\nhello', "`long` is a built-in profile"),
                ('profile typo {"contxt": 1}\nhello', "unknown key `contxt`"),
                ('price prov/x {"input": 1}\nhello', "`output` is missing"),
                ("price prov/x 1.5\nhello", "write it as")):
            self.write("bad", text + "\n")
            suite = self.parse("bad")
            self.assertIn(why, " ".join([*suite.errors, *(e.error for e in suite.entries)]), text)

    def test_a_line_names_its_model_with_dash_m(self):
        self.write("fixed", 'profile q32 {"file": "qwen-35b", "context": 32768}\n'
                            "hello --mode single -m qwen-35b -p fast\nhello --mode single -p q32\n"
                            "bench -m qwen-35b -p long --sizes 4000\n")
        suite = self.parse("fixed")
        self.assertEqual([suite.profile(e).tag for e in suite.entries],
                         ["qwen-35b · fast", "qwen-35b · q32", "qwen-35b · long"])
        self.assertEqual([e.key for e in suite.entries],        # what runs record: changing it loses their lines
                         ["hello --mode single -m qwen-35b -p fast", "hello --mode single -p q32",
                          "bench -m qwen-35b -p long --sizes 4000 --max-tokens 128"])
        self.assertFalse(suite.follows_model)

    def test_headings_are_the_comments_above_the_lines(self):
        self.write("s", "# The suite.\n# More.\n\nprofile x {}\n# 1. First group. Details.\na\nb\n\n# 2) Second\n# group\nc\n")
        self.assertEqual(listing._sections(self.root / "suites" / "s.txt"),
                         {6: "First group.", 7: "First group.", 11: "Second group"})


class CloudTests(_SuiteBase):
    def test_cloud_runs_need_a_key_a_model_the_service_has_and_a_yes(self):
        self.write("paid", "hello -m prov/known\nhello -m prov/gone\n")
        with mock.patch.object(run, "run", return_value=0) as fake:
            with self.assertRaisesRegex(EvalError, "no key for openrouter.ai"):
                self.start("paid")
            with self.service(**{"prov/gone": 1}), self.assertRaisesRegex(EvalError, "has no model `prov/gone`"):
                self.start("paid")
            with self.service():
                rc, out = self.start("paid", assume_yes=False)
                self.assertEqual(rc, 1)
                self.assertIn("start it with -y", out)
                fake.assert_not_called()
                self.start("paid")
        self.assertEqual(fake.call_count, 2)

    def test_cost_estimate_from_earlier_runs(self):
        self.add_run("2026-01-01-hello-single-long")
        self.write("paid", 'price prov/cached {"input": 1.0, "output": 4.0, "cache_read": 0.1}\n'
                           'price prov/plain {"input": 1.0, "output": 4.0}\n'
                           "hello --mode single -m prov/cached\nhello --mode single -m prov/plain\n"
                           "hello -m prov/plain            # multi: no earlier run\n"
                           "hello --mode single -m prov/unpriced\nhello --mode single -p long    # local: free\n")
        suite = self.parse("paid")
        est = costs.estimates(self.root, suite)
        # 1M prompt tokens (100K of them new context), 50K out: 0.1 + 0.9 * 0.1 + 0.2, or 1.0 + 0.2
        self.assertEqual({line: x and (round(x.low, 2), round(x.high, 2)) for line, x in est.items()},
                         {3: (0.39, 1.2), 4: (1.2, 1.2), 5: None, 6: None})
        text = "\n".join(suiterun.plan_summary(suite, est))
        self.assertIn("5 runs to go, one after another (1 on this Mac, 4 on cloud models)", text)
        self.assertIn("estimated cost of 2 cloud runs: $1.59–$2.40; 2 more without an estimate", text)
        self.assertIn("no price for prov/unpriced yet", text)
        self.assertIn("no finished run to estimate from for: hello multi", text)
        # once the model itself has run, what it cost is the estimate
        self.add_run("2026-01-02-hello-single-plain", model="prov/plain", local=False, profile=None, cost=3.0)
        rc, out = self.eval("run", "paid", "--dry-run")
        self.assertIn("≈ $3.00", out)
        # the service's own price, once it was asked, wins over the suite's
        cloud._remember(Settings.load(), cloud.CloudModel("prov/plain", context=1000, price=cloud.Price(9, 9)))
        self.assertEqual(suite.price(suite.entries[1]), cloud.Price(9.0, 9.0))


class CommandTests(_SuiteBase):
    def setUp(self):
        super().setUp()
        self.write("nightly", "# A test suite\nhello --mode single -p long\n")
        self.write("later", "# Later\nhello -p long --max-minutes 30\n")

    def test_what_stops_a_suite_before_its_first_run(self):
        other = [{"project": str(self.tmp / "x"), "pid": 4242, "local": True, "profile": "max"}]
        with mock.patch("bonsai.runners.running_tasks", return_value=other), mock.patch.object(run, "run") as fake:
            rc, out = self.start("nightly")
        self.assertEqual(rc, 1)
        self.assertIn("perhaps an earlier start of this suite", flat(out))
        with mock.patch.object(harness, "require", side_effect=SystemExit(1)), \
                mock.patch.object(run, "run", fake), self.assertRaises(SystemExit):
            self.start("nightly")
        fake.assert_not_called()

    def test_runs_of_an_older_version_are_migrated_first_not_repeated(self):
        self.add_run("old", mode="single", suite="nightly", suite_run="p", suite_entry="hello --mode single -p bonsai:long")
        with mock.patch.object(run, "run") as fake:
            rc, out = self.eval("run", "nightly", "-y")
        self.assertEqual(rc, 1, out)
        self.assertIn("python3 tools/migrate_evals.py --apply", flat(out))
        fake.assert_not_called()

    def test_options_are_checked_before_anything_starts(self):
        with mock.patch.object(suiterun, "run", side_effect=AssertionError("started")), \
                mock.patch.object(run, "run", side_effect=AssertionError("started")):
            for argv, why in (
                    ("run nightly nope", "no problem or suite `nope`"),
                    ("run nightly -p long", "a suite's lines set these"),
                    ("run hello --new", "--new and --pass are for suites"),
                    ("run hello --lines 1", "--lines is for suites"),
                    ("run nightly --lines 0", "at least 1"),
                    ("run nightly later --pass x", "--pass names one suite's pass"),
                    ("list hello -m qwen-35b", "-m goes with"),
                    ("list hello --pass x", "--pass goes with a suite"),
                    ("check nope", "no run matches 'nope'"),
                    ("list nope", "no problem or suite `nope`")):
                rc, out = self.eval(*argv.split())
                self.assertEqual(rc, 1, argv)
                self.assertIn(why, flat(out), argv)
            self.write("hello", "hello\n")
            self.assertIn("both a problem and a suite", self.eval("list", "hello")[1])

    def test_dash_m_names_the_local_model_of_a_suite_or_problem(self):
        with mock.patch.object(suiterun, "run", return_value=0) as fake:
            rc, out = self.eval("run", "nightly", "-m", "qwen-35b", "-y")
        self.assertEqual((rc, fake.call_args.args[2].model, fake.call_args.kwargs["model_flag"]),
                         (0, "qwen-35b", "qwen-35b"), out)
        self.assertFalse(Settings.path().exists())              # for this command only (and its runs)
        os.environ.pop("BONSAI_MODEL")
        with mock.patch.object(run, "run", return_value=0) as fake:
            self.eval("run", "hello", "-m", "qwen-35b", "-p", "fast")
            self.assertEqual(fake.call_args.kwargs["model"], "")                  # not a cloud model
            self.assertEqual(fake.call_args.args[2].profile("fast").tag, "qwen-35b · fast")
            os.environ.pop("BONSAI_MODEL")
            self.eval("run", "hello", "-m", "anthropic/claude-x")
            self.assertEqual(fake.call_args.kwargs["model"], "anthropic/claude-x")

    def test_a_queue_runs_in_order_and_stops_at_ctrl_c(self):
        events, rcs = [], {"hello": 1}

        def go(root, name, *_, **kw):
            events.append(name)
            return rcs.get(name, 0)
        awake = mock.Mock(terminate=lambda: events.append("released"))
        with mock.patch.object(suiterun, "keep_awake", side_effect=lambda: events.append("held") or awake), \
                mock.patch.object(suiterun, "run", side_effect=go), mock.patch.object(run, "run", side_effect=go):
            rc, out = self.eval("run", "nightly", "hello", "later", "nightly", "-y")
            # one caffeinate for all: a Mac idle for hours slept between two suites. A repeated name runs once.
            self.assertEqual((rc, events), (1, ["held", "nightly", "hello", "later", "released"]))
            self.assertIn("problem hello: exit 1", out)
            self.assertIn("suite later: done", out)
            events.clear()
            rcs["nightly"] = 130
            rc, out = self.eval("run", "nightly", "hello", "-y")
            self.assertEqual((rc, events), (130, ["held", "nightly", "released"]))
            self.assertIn("not started: problem hello", out)

    def test_a_queue_skips_a_suite_whose_pass_is_complete(self):
        done = self.add_pass("2026-12-21-2234-x-bonsai", "nightly", status="complete", model="bonsai")
        with mock.patch.object(suiterun, "run", return_value=0) as fake:
            for argv, started in ((["nightly", "later"], ["later"]), (["nightly", "later", "--new"], ["nightly", "later"]),
                                  (["nightly"], ["nightly"])):        # alone: a new pass
                fake.reset_mock()
                rc, out = self.eval("run", *argv, "-y")
                self.assertEqual((rc, [c.args[1] for c in fake.call_args_list]), (0, started), out)
                self.assertEqual(f"pass {done.id} is complete, so nightly is skipped" in out, len(started) < len(argv) - ("--new" in argv))

    def test_lines_takes_a_pass_through_its_first_lines_only(self):
        self.write("q", "hello --mode single -p long\nhello --mode single -p fast\n")
        order = []
        with self.finishes(order):
            for lines, ran, said in (("1", ["long"], ""), ("1", ["long"], "nothing left to run in the first 1 line"),
                                     ("2", ["long", "fast"], ""), ("2", ["long", "fast"], "is complete")):
                rc, out = self.eval("run", "q", "-y", "--lines", lines)
                self.assertEqual((rc, order), (0, ran), out)
                self.assertIn(said, flat(out))
        self.assertEqual(len(suites.read_passes(self.root, "q")), 1)

    def test_lists_name_the_model_of_each_line_and_pass(self):
        self.write("mixed", "# lines on the chosen model, and one on Qwen4\nhello --mode single -p fast\n"
                            "hello --mode single -m qwen-35b -p lite\n")
        for pid, model in (("2026-12-20-2200-x-qwen-35b", "qwen-35b"), ("2026-12-21-2200-x-glimmer", "glimmer")):
            self.add_pass(pid, "mixed", model=model)
        rc, out = self.eval("list", "mixed", "-m", "qwen-35b")
        self.assertRegex(out, r"1\s+hello\s+single\s+qwen-35b\s+fast\s+pending")    # the pass's model
        self.assertRegex(out, r"2026-12-21-2200-x-glimmer\s+glimmer, qwen-35b\s")
        self.assertRegex(out, r"2026-12-20-2200-x-qwen-35b\s+qwen-35b\s")
        self.assertRegex(self.eval("list", "-m", "glimmer")[1], r"mixed\s+glimmer, qwen-35b\s+0/2 done")
        for cols in (60, 80):
            for argv in (["list", "mixed"], ["list"], []):
                with terminal(cols):
                    rc, out = self.eval(*argv)
                self.assertEqual((rc, too_wide(out, cols)), (0, []), out)

    def test_without_a_collection_eval_says_what_to_do(self):
        with tempfile.TemporaryDirectory() as empty:            # outside self.tmp, which holds evals/
            old = os.getcwd()
            os.chdir(empty)
            try:
                rc, out = self.capture(cli.main, ["eval"])
                self.assertEqual(rc, 0, out)
                self.assertIn("bonsai eval --evals <folder>", flat(out))
                self.assertEqual(self.capture(cli.main, ["eval", "list"])[0], 1)
            finally:
                os.chdir(old)


class CollectionInRepoTests(IsolatedTest):
    """The repository's own evals/."""

    def test_every_run_and_benchmark_names_a_suite_that_exists(self):
        named = {info.get("suite") for _, info in collection.read_runs(REPO_EVALS) + collection.read_benches(REPO_EVALS)}
        missing = sorted(n for n in named - {None} if not suites.exists(REPO_EVALS, n))
        self.assertEqual(missing, [], "rename or remove a suite with runs by moving it to suites/legacy/")

    def test_prompts_say_what_to_deliver_not_how_to_work(self):
        self.assertRegex(collection.problems_version(REPO_EVALS), r"^\d+\.\d+$")
        how = re.compile(r"^(process|steps)\b.*:|before editing|write a plan|before moving on"
                         r"|\btests?\b[^.]* covering", re.I | re.M)
        for name in collection.problem_names(REPO_EVALS):
            text = (REPO_EVALS / "problems" / name / "PROMPT.md").read_text()
            self.assertIsNone(how.search(text), f"{name}: a prompt says what to deliver, not how to work")

    def test_every_suite_can_run_as_it_is(self):
        """Its lines are valid, and each local one names its time limit (without one: 24 hours) and is in
        no other suite, or a clean round would run it twice."""
        seen = {}
        for name in suites.names(REPO_EVALS):
            suite = suites.parse(REPO_EVALS, name, Settings.load())
            self.assertEqual((suite.errors, [e.error for e in suite.entries if e.error]), ([], []), name)
            for e in suite.entries:
                if e.kind == "run" and not e.cloud:
                    self.assertGreater(e.max_minutes, 0, f"{name}: {e.text}")
                    self.assertNotIn(e.key, seen, f"{name} and {seen.get(e.key)}: {e.text}")
                    seen[e.key] = name
        self.assertEqual(suites.names(REPO_EVALS)[0], suites.FIRST)
        for name in suites.retired_names(REPO_EVALS):
            suite = suites.parse(REPO_EVALS, name, Settings.load())
            self.assertEqual((suite.errors, [e.text for e in suite.entries if e.error and not e.harness]), ([], []), name)

    def test_a_problem_that_ships_its_source_pins_it(self):
        """Editing one of its files needs a new commit in problem.json."""
        for name in collection.problem_names(REPO_EVALS) + collection.problem_names(REPO_EVALS, legacy=True):
            pdir = collection.problem_dir(REPO_EVALS, name)
            spec = json.loads((pdir / "problem.json").read_text())
            source = pdir / spec["repo"]
            if "://" not in spec["repo"] and source.is_dir() and not (source / ".git").exists():
                sha = run.source_commit(source, self.tmp / pdir.name)
                self.assertTrue(sha.startswith(spec["commit"]), f"{pdir.name}: source is commit {sha[:7]}")

    def test_everything_can_be_listed(self):
        settings = Settings.load()
        rc, out = self.capture(listing.list_runs, REPO_EVALS, settings)
        self.assertIn(suites.FIRST, out)
        for name in collection.problem_names(REPO_EVALS) + collection.problem_names(REPO_EVALS, legacy=True):
            self.assertIn("The prompt", self.capture(info.problem_info, REPO_EVALS, name, settings)[1], name)
        for name in suites.names(REPO_EVALS) + suites.retired_names(REPO_EVALS):
            self.assertIn("About", self.capture(listing.list_suite, REPO_EVALS, name, settings)[1], name)


class SummaryTests(_SuiteBase):
    M1, M4 = "Apple M1 Pro · 16 GB", "Apple M4 · 24 GB"

    def setUp(self):
        super().setUp()
        for rid, machine, hidden, extra in (("2026-12-01-0900-m4", self.M4, 3, {}), ("2026-12-02-0900-m1", self.M1, 2, {"seconds": 7200}),
                                            ("2026-12-03-0900-m1", self.M1, 3, {}),
                                            ("2026-12-04-0900-m1", self.M1, None, {"status": "interrupted"})):
            self.add(rid, machine, hidden, **extra)
        folder = self.root / "benches" / "16g-profiles"
        folder.mkdir(parents=True)
        (folder / "b.json").write_text(json.dumps({
            "kind": "bench", "model": "bonsai", "quant": "PTQ1_0", "profile": "fast", "context": 49152, "kv": "f16",
            "machine": self.M1, "machine_tag": "m1pro-16g", "results": [
                {"target_tokens": 4000, "decode_tps": 8.9, "prefill_tps": 64.8, "peak_wired_gb": 12.3},
                {"target_tokens": 32000, "decode_tps": 7.6, "prefill_tps": 56.0, "peak_wired_gb": 12.7}]}))

    def add(self, rid, machine, hidden, seconds=3600, **extra):
        checks = [{"name": "make test", "passed": True, "summary": "Tests passed: 10"}]
        if hidden is not None:
            checks.append({"name": "hidden tests", "passed": hidden == 3, "summary": f"{hidden} passed, {3 - hidden} failed"})
        rdir = self.add_run(rid, profile="fast", machine=machine, checks=checks,
                            machine_tag="m1pro-16g" if machine == self.M1 else "m4-24g",
                            metrics={"seconds": seconds, "sessions": 4, "avg_tok_per_s": 8.0, "peak_wired_gb": 12.5}, **extra)
        (rdir / "report.md").write_text("# report\n")

    def test_grouped_by_machine_m1_pro_first_then_every_run(self):
        text = summary.render(self.root)
        self.assertLess(text.index("### Apple M1 Pro · 16 GB (`m1pro-16g`)"), text.index("### Apple M4 · 24 GB"))
        # two finished runs on the M1 Pro, one interrupted
        self.assertIn("| hello | single · fast | tests | 2–3/3 · 1.0–2.0\u00a0h · 2 runs |", text)
        self.assertIn("| bonsai PTQ1_0 · fast | 48K | f16 | 1 | 8.9 | 7.6 | 65 | 12.7 |", text)
        self.assertIn("| bonsai PTQ1_0 |  | – | interrupted | 1.0\u00a0h | 4 | 8.0 | 12.5 |", text)
        all_runs = text[text.index("## All runs"):]
        self.assertLess(all_runs.index("2026-12-04"), all_runs.index("[2026-12-01-0900](2026-12-01-0900-m4/report.md)"))
        self.capture(summary.write, self.root)
        self.assertEqual(summary.path(self.root).read_text(), text)       # no date in it: the same files, the same page

    def test_older_runs_have_their_own_page_and_are_found_last(self):
        rid = "2026-11-20-0900-m1"
        self.add(rid, self.M1, 3)
        (self.root / "runs" / "legacy").mkdir()
        (self.root / "runs" / rid).rename(self.root / "runs" / "legacy" / rid)
        self.assertEqual(collection.resolve_run(self.root, "2026-11-20").parent.name, "legacy")
        with self.assertRaises(EvalError):              # three in runs/ match: the older run doesn't count
            collection.resolve_run(self.root, "-m1")
        main, old = summary.render(self.root), summary.render(self.root, legacy=True)
        self.assertIn("[runs/legacy/README.md](legacy/README.md)", main)
        self.assertNotIn(rid, main)
        self.assertIn(f"[{rid[:15]}]({rid}/report.md)", old)
        self.assertIn("1 runs and 0 benchmarks", old)

    def test_runs_on_another_version_of_the_problems_stay_apart(self):
        (self.root / "problems" / "CHANGELOG.md").write_text("# Problems\n\n## 1.2 (2027-01-01)\n\n## 1.1\n")
        self.assertEqual(collection.problems_version(self.root), "1.2")
        self.add("2026-12-05-0900-m1", self.M1, 3, problems="1.2")
        text = summary.render(self.root)
        self.assertIn("| hello | single · fast · problems v1.2 | tests | [3/3](2026-12-05-0900-m1/report.md) · 1.0\u00a0h |", text)
        self.assertIn("| hello | single · fast · problems v1.0 | tests | 2–3/3", text)

    def test_models_stand_side_by_side_in_the_order_of_the_suites(self):
        for problem in ("large", "aside"):
            shutil.copytree(self.root / "problems" / "hello", self.root / "problems" / problem)
        self.write("16g-small", "bench -p fast\nhello --mode single -p fast\n")
        self.write("16g-medium", "large -p fast\n")
        parts = [{"name": n, "kind": "milestone", "passed": n == "a"} for n in "ab"]
        for rid, extra in (("2026-12-06-0900-q", {"model": "qwen-35b", "quant": "UD-IQ2_XXS"}),
                           ("2026-12-06-1000-c", {"model": "lab/big", "quant": None, "local": False, "status": "timeout"})):
            self.add(rid, self.M1, 3, **extra)
            (self.root / "runs" / rid / "run.json").write_text(json.dumps(
                {**collection.read_info(self.root / "runs" / rid), "problem": "large", "mode": "multi", "checks": parts,
                 **({"profile": None} if extra["quant"] is None else {})}))
        self.add("2026-12-06-1100-a", self.M1, 3, problem="aside")
        text = summary.render(self.root)
        self.assertIn("| problem | how | scored by | bonsai PTQ1_0 | qwen-35b UD-IQ2_XXS | lab/big |", text)
        self.assertIn("| large | multi · fast | milestones |  | [1/2](2026-12-06-0900-q/report.md) · 1.0\u00a0h | "
                      "[1/2](2026-12-06-1000-c/report.md) · 1.0\u00a0h · time limit |", text)
        self.assertLess(text.index("| hello |"), text.index("| large |"))
        self.assertLess(text.index("| large |"), text.index("| aside |"))

    def test_every_page_is_written_again_from_saved_data(self):
        done, going_on, broken = (self.root / "runs" / rid for rid in
                                  ("2026-12-02-0900-m1", "2026-12-04-0900-m1", "2026-12-03-0900-m1"))
        for rdir, change in ((done, {}), (going_on, {"status": "running", "pid": os.getpid()}), (broken, {"checks": [{}]})):
            (rdir / "run.json").write_text(json.dumps({**collection.read_info(rdir), "repo": "source", "commit": "c", **change}))
        before = (done / "run.json").read_text()
        _, out = self.capture(suitereport.write_all, self.root)
        self.assertIn("**2 of 3 hidden tests passed after 2.0 h.**", (done / "report.md").read_text())
        self.assertEqual((done / "run.json").read_text(), before)
        self.assertEqual((going_on / "report.md").read_text(), "# report\n")
        self.assertIn("the page of 2026-12-03-0900-m1 is not up to date", flat(out))


if __name__ == "__main__":
    unittest.main()
