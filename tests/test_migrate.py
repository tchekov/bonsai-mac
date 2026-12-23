"""tools/migrate_evals.py: results that older versions of bonsai recorded, brought into today's form."""
import importlib.util
import json
from pathlib import Path
from unittest import mock

import helpers
from bonsai.config import Settings
from bonsai_evals import suites

SPEC = importlib.util.spec_from_file_location(
    "migrate_evals", Path(__file__).resolve().parents[1] / "tools" / "migrate_evals.py")
tool = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tool)

MAC = {"machine": "Apple M1 Pro · 16 GB"}


class MigrateTests(helpers.IsolatedTest):
    def setUp(self):
        super().setUp()
        self.root = self.tmp / "evals"
        self.write("problems/CHANGELOG.md", "# Problems\n\n## 2.0 (2027-01-01)\n\n## 1.1\n")
        self.write("suites/now.txt", "hello --mode single -m qwen-35b -p fast\n")
        self.write("suites/legacy/first.txt", "hello -p long\nbench -m qwen-35b -p lite --sizes 4000\n")
        self.write("suites/legacy/16g-muse.txt", "# Muse's trial\nprofile m48 {\"model\": \"muse\"}\n"
                                                 "hello -m muse -p m48 --harness pi --max-minutes 90\n")

    def write(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data if isinstance(data, str) else json.dumps(data))
        return path

    def read(self, name):
        return json.loads((self.root / name).read_text())

    def old_results(self, dev="dev", others=""):
        """Runs, benchmarks and passes from 0.3 on. `dev`, `others`: the folders they are in."""
        started = {"started": "2026-12-02T13:24:24", "status": "complete", **MAC}
        # On Kilo, before passes had ids and records a harness
        self.write(f"runs/{dev}/2026-12-02-1324-hello-multi-long/run.json", {
            "id": "2026-12-02-1324-hello-multi-long", "model": "bonsai/bonsai-long", "profile": "long", "suite": "first",
            "suite_entry": "hello --mode multi -p long --variant medium", **started})
        self.write(f"passes/{dev}/first/legacy.json", {"id": "legacy", "suite": "first", "status": "complete",
                                                       "harness": "kilo", "entries": 2})
        self.write(f"passes/{dev}/first/legacy/analysis.md", "# Pass `legacy` (passes/dev/first/legacy/)\n")
        self.write(f"benches/{dev}/first/2026-12-03-1300-qwen4-lite.json", {
            "profile": "qwen4-lite", "weights": "qwen4", "suite": "first", "suite_run": "legacy",
            "suite_entry": "bench -p qwen4-lite --sizes 4000 --max-tokens 128",
            "results": [{"profile": "qwen4-lite", "error": "loading bonsai-qwen4-lite failed"}],
            **started, "started": "2026-12-03T13:00:19"})
        rid, pid = "2026-12-22-0100-m1pro-16g-hello-multi-pi-muse-m48", "2026-12-22-0100-m1pro-16g-muse"
        run = self.root / "runs" / others / rid
        self.write(run / "run.json", {
            "id": rid, "model": "muse", "model_name": "Muse Glimmer 1.5 30B", "quant": "UD-IQ2_XXS", "profile": "m48",
            "local": True, "harness": "pi", "problems": "1.1", "machine_tag": "m1pro-16g", "suite": "16g-muse",
            "suite_run": pid, "suite_entry": "hello --mode multi -p muse:m48 --max-minutes 90 --harness pi",
            "checks": [{"name": "hidden", "summary": "muse wrote 3 files"}], **started})
        self.write(run / "report.md", f"# {rid}\n\n- model: Muse Glimmer 1.5 30B (`muse`)\n")
        self.write(run / "logs/iterations.jsonl",
                   '{"model": "muse", "memory_users_gb": {"llama-server": 9.1, "Mail": 0.5, "zen": 0.25}}\n{"cut o')
        self.write(run / "repo/hello.txt", "hello\n")
        # (no record of that pass: its run came from another Mac)

    def migrate(self, *args):
        return self.capture(tool.main, ["--evals", str(self.root), *args])

    def files(self):
        return {str(p.relative_to(self.root)): p.read_text() for p in self.root.rglob("*") if p.is_file()}

    def check_migrated(self):
        first = "2026-12-02-1324-m1pro-16g"
        info = self.read("runs/legacy/2026-12-02-1324-hello-multi-long/run.json")
        self.assertEqual({k: info[k] for k in ("model", "model_name", "quant", "profile", "local", "harness", "problems",
                                               "machine_tag", "suite_run", "suite_entry")},
                         {"model": "bonsai", "model_name": "Ternary Bonsai 2.5 27B", "quant": "Q2_0", "profile": "long",
                          "local": True, "harness": "kilo", "problems": "1.0", "machine_tag": "m1pro-16g",
                          "suite_run": first, "suite_entry": "hello --mode multi -p long --effort medium --harness kilo"})
        self.assertEqual(self.read(f"passes/legacy/first/{first}.json"),
                         {"id": first, "suite": "first", "status": "complete", "entries": 2, "model": "bonsai"})
        self.assertEqual((self.root / f"passes/legacy/first/{first}/analysis.md").read_text(),
                         f"# Pass `{first}` (passes/legacy/first/{first}/)\n")
        bench = self.read("benches/legacy/first/2026-12-03-1300-qwen-35b-lite.json")
        self.assertEqual((bench["model"], bench["quant"], bench["profile"], bench["suite_run"], bench["suite_entry"], bench["results"]),
                         ("qwen-35b", "UD-IQ2_XXS", "lite", first, "bench -m qwen-35b -p lite --sizes 4000 --max-tokens 128",
                          [{"profile": "lite", "error": "loading bonsai-qwen4-lite failed"}]))

        run = self.root / "runs/legacy/2026-12-22-0100-m1pro-16g-hello-multi-pi-glimmer-m48"
        info = json.loads((run / "run.json").read_text())
        pid = "2026-12-22-0100-m1pro-16g-glimmer"
        self.assertEqual((info["id"], info["model"], info["suite"], info["suite_run"], info["suite_entry"]),
                         (run.name, "glimmer", "16g-glimmer", pid, "hello --mode multi -m glimmer -p m48 --max-minutes 90"))
        self.assertEqual(info["checks"][0]["summary"], "muse wrote 3 files")            # not an id
        self.assertEqual((run / "report.md").read_text(), f"# {run.name}\n\n- model: Muse Glimmer 1.5 30B (`glimmer`)\n")
        self.assertEqual((run / "logs/iterations.jsonl").read_text(),
                         '{"model": "muse", "memory_users_gb": {"llama-server": 9.1, "other programs": 0.75}}\n{"cut o')
        self.assertTrue((run / "repo/hello.txt").exists())
        self.assertEqual(self.read(f"passes/legacy/16g-glimmer/{pid}.json")["status"], "complete")
        self.assertEqual((self.root / "suites/legacy/16g-glimmer.txt").read_text(),
                         "# Muse's trial\nprofile m48 {\"model\": \"glimmer\"}\nhello -m glimmer -p m48 --max-minutes 90\n")
        self.assertEqual(sorted(p.name for p in (self.root / "runs").iterdir() if p.is_dir()), ["legacy"])

    def test_every_old_form_becomes_todays_and_twice_changes_nothing(self):
        self.old_results()
        before = self.files()
        rc, out = self.migrate()
        self.assertEqual((rc, self.files()), (0, before))
        self.assertIn("nothing written", out)
        rc, out = self.migrate("--apply")
        self.assertEqual(rc, 0, out)
        self.check_migrated()
        rc, out = self.migrate()
        self.assertIn("0 to move or rename, 0 files to rewrite", out)

    def test_results_that_are_in_legacy_already(self):
        self.old_results("legacy", "legacy")
        self.assertEqual(self.migrate("--apply")[0], 0)
        self.check_migrated()

    def test_runs_on_the_current_problems_stay(self):
        rid = "2027-01-02-0100-m1pro-16g-hello-single-pi-qwen-35b-fast"
        info = {"id": rid, "model": "qwen-35b", "model_name": "Qwen4 35B-A3B", "quant": "UD-IQ2_XXS", "profile": "fast",
                "local": True, "harness": "pi", "problems": "2.0", "machine_tag": "m1pro-16g", "suite": "now",
                "suite_run": "2027-01-02-0100-m1pro-16g", "started": "2027-01-02T01:00:00", "status": "interrupted",
                "continue": {"prompt": "x"}, "suite_entry": "hello --mode single -m qwen-35b -p fast", **MAC}
        self.write(f"runs/{rid}/run.json", info)
        self.write("passes/now/2027-01-02-0100-m1pro-16g.json", {"id": "2027-01-02-0100-m1pro-16g", "suite": "now"})
        before = self.files()
        rc, out = self.migrate("--apply")
        self.assertEqual(rc, 0, out)
        after = self.files()
        self.assertEqual([name for name in before if after.get(name) != before[name]], ["suites/legacy/16g-muse.txt"])

    def test_a_renamed_problem_keeps_its_place_in_a_pass(self):
        """Its finished run still counts for the suite's line. One that can go on stays in its folder,
        which its agent's session belongs to, and is renamed once it has ended."""
        self.write("problems/ledger-import/problem.json", {"checks": []})
        self.write("suites/probes.txt", "ledger-import --mode single -p fast\n")
        pid, base = "2027-01-02-0100-m1pro-16g-bonsai", "2027-01-02-0%d00-m1pro-16g-ledger-import%s-single-pi-bonsai-fast"
        done, waits = base % (1, "-vague"), base % (2, "-vague")
        info = {"problem": "ledger-import-vague", "mode": "single", "model": "bonsai", "model_name": "x", "quant": "PTQ1_0",
                "profile": "fast", "local": True, "harness": "pi", "problems": "2.0", "machine_tag": "m1pro-16g",
                "suite": "probes", "suite_run": pid, "suite_entry": "ledger-import-vague --mode single -p fast",
                "started": "2027-01-02T01:00:00", **MAC}
        self.write(f"runs/{done}/run.json", {**info, "id": done, "status": "complete"})
        self.write(f"runs/{waits}/run.json", {**info, "id": waits, "status": "interrupted", "continue": {"prompt": "x"}})
        self.write(f"passes/probes/{pid}.json", {"id": pid, "suite": "probes", "model": "bonsai", "entries": 1})
        with self.assertRaisesRegex(tool.collection.EvalError, "migrate_evals.py --apply"):
            suites.require_migrated(self.root, "probes")

        rc, out = self.migrate("--apply")
        self.assertEqual(rc, 0, out)
        suites.require_migrated(self.root, "probes")
        entry = suites.parse(self.root, "probes", Settings.load()).entries[0]
        self.assertEqual([rid for rid, _ in entry.runs], [base % (1, "")])
        info = self.read(f"runs/{waits}/run.json")
        self.assertEqual((info["id"], info["problem"], info["suite_entry"], info["continue"]),
                         (waits, "ledger-import", "ledger-import --mode single -p fast", {"prompt": "x"}))
        self.assertIn("0 to move or rename, 0 files to rewrite", self.migrate()[1])

        self.write(f"runs/{waits}/run.json", {**info, "status": "complete", "continue": None})
        self.assertEqual(self.migrate("--apply")[0], 0)
        self.assertEqual(self.read(f"runs/{base % (2, '')}/run.json")["id"], base % (2, ""))

    def test_working_copies_follow_the_runs_that_git_moved(self):
        """`git am` moves and renames what git tracks: a run's repo/ stays behind in the old folder."""
        rid = "2026-12-22-0100-m1pro-16g-hello-multi-pi-%s-fast"
        info = {"id": rid % "glimmer", "local": True, "model_name": "x", "harness": "pi", "problems": "1.1",
                "machine_tag": "m1pro-16g"}
        self.write(f"runs/legacy/{rid % 'glimmer'}/run.json", info)
        self.write(f"runs/{rid % 'muse'}/repo/hello.txt", "hello\n")
        self.write(f"runs/{rid % 'muse'}/snapshots/000060/hello.txt", "hel\n")
        self.write("runs/2026-12-23-0100-m1pro-16g-hello-multi-pi-bonsai-fast/repo/hello.txt", "no run.json anywhere\n")
        rc, out = self.migrate("--apply")
        self.assertEqual(rc, 0, out)
        self.assertEqual(sorted(p.name for p in (self.root / f"runs/legacy/{rid % 'glimmer'}").iterdir()),
                         ["repo", "run.json", "snapshots"])
        self.assertEqual(sorted(p.name for p in (self.root / "runs").iterdir()),
                         ["2026-12-23-0100-m1pro-16g-hello-multi-pi-bonsai-fast", "README.md", "legacy"])

    def test_nothing_is_changed_when_something_is_in_the_way(self):
        self.old_results()
        rid = "2026-12-02-1324-hello-multi-long"
        run = json.loads((self.root / f"runs/dev/{rid}/run.json").read_text())
        waits = {**run, "status": "interrupted", "continue": {"prompt": "x"}}
        for name, data, why in ((f"runs/legacy/{rid}/run.json", run, "would replace"),
                                (f"runs/dev/{rid}/run.json", waits, f"bonsai eval check {rid}")):
            path = self.root / name
            old = path.read_text() if path.exists() else None
            self.write(name, data)
            before = self.files()
            rc, out = self.migrate("--apply")
            self.assertEqual((rc, self.files()), (1, before), out)
            self.assertIn(why, out)
            path.unlink() if old is None else path.write_text(old)
        with mock.patch.object(tool.runners, "live_projects", return_value={self.tmp}):
            rc, out = self.migrate("--apply")
        self.assertEqual(rc, 1)
        self.assertIn("let it finish first", out)
