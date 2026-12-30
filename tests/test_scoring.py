"""Milestones, levels, requirements, guards, and the copies made during a run."""
import json
import os
import unittest
from unittest import mock

from helpers import IsolatedTest, flat, terminal, too_wide
from test_evals import _EvalBase

import bonsai_evals.authoring  # noqa: F401
import bonsai_evals.info  # noqa: F401
import bonsai_evals.listing  # noqa: F401
import bonsai_evals.report  # noqa: F401
import bonsai_evals.run  # noqa: F401
import bonsai_evals.runpage  # noqa: F401
import bonsai_evals as evals
from bonsai.config import Settings
from bonsai_evals import scoring, snapshots, summary


def check(name, passed=True, kind="", summary=""):
    return {"name": name, "passed": passed, "exit": 0 if passed else 1, "summary": summary,
            **({"kind": kind} if kind else {})}


class ScoringTests(unittest.TestCase):
    def test_the_result_in_words_and_in_points(self):
        done, broken = "3 passed, 0 failed", "1 passed, 2 failed"
        for checks, points, words, missing in (
                ([check("make test"), check("hidden", summary=done)], (3, 3), "3 of 3 hidden tests passed", []),
                ([check("make test", False), check("hidden", summary=done)], (3, 3),
                 "3 of 3 hidden tests passed, but make test failed", ["make test"]),
                ([check("node tests", summary=done), check("hidden", False, summary="FAIL: no link")], None,
                 "Failed: hidden", ["hidden"]),
                ([check("a", kind="milestone"), check("b", False, "milestone", broken), check("lint", False)], (1, 2),
                 "1 of 2 milestones", ["b"]),
                ([check("a", kind="requirement"), check("b", False, "requirement"), check("safe", kind="guard")], (1, 2),
                 "1 of 2 requirements met", ["b"]),
                ([check("a", kind="requirement"), check("safe", False, "guard")], (0, 1),
                 "0 of 1 requirements met, because this broke: safe", ["safe"]),
                ([check("size", kind="levels", summary="level 5 of 8: 2.04 bytes")], (5, 8), "Level 5 of 8", []),
                ([check("size", False, "levels")], None, "Not measured", [])):
            with self.subTest(words):
                self.assertEqual((scoring.points(checks), scoring.words(checks), [c["name"] for c in scoring.missing(checks)]),
                                 (points, words, missing))

    def test_without_kinds_every_check_counts(self):
        checks = [check("a"), check("b", False), check("c")]
        self.assertEqual(scoring.text(checks), "2/3 pass")
        self.assertFalse(scoring.full(checks))
        self.assertTrue(scoring.full(checks[:1]))
        self.assertFalse(scoring.full([]))

    def test_milestones_count_on_their_own_and_only_complete(self):
        checks = [check("a", False, "milestone", "11 passed, 1 failed"), check("b", True, "milestone", "8 passed, 0 failed"),
                  check("extra", False)]
        self.assertEqual(scoring.text(checks), "1/2 milestones")
        self.assertEqual(scoring.cases(checks[0]), (11, 12))
        checks[0]["passed"] = True
        self.assertTrue(scoring.full(checks))       # a check without a kind doesn't count

    def test_levels(self):
        measured = check("size", True, "levels", "level 5 of 8: 2.04 bytes per reading")
        self.assertEqual(scoring.text([measured, check("extra", False)]), "level 5/8")
        self.assertFalse(scoring.full([measured]))
        self.assertTrue(scoring.full([dict(measured, summary="level 8 of 8")]))
        broken = dict(measured, passed=False)
        self.assertEqual((scoring.text([broken]), scoring.full([broken])), ("not measured", False))

    def test_a_guard_gives_no_point_and_takes_all_when_it_breaks(self):
        """An untouched project passes its guards: that must not look like progress."""
        checks = [check("safe", kind="guard"), check("a", False, "requirement"), check("b", False, "requirement")]
        self.assertEqual((scoring.text(checks), scoring.kind(checks)), ("0/2 requirements", "requirement"))
        checks[1]["passed"] = checks[2]["passed"] = True
        self.assertEqual((scoring.text(checks), scoring.full(checks)), ("2/2 requirements", True))
        checks[0]["passed"] = False
        self.assertEqual((scoring.text(checks), scoring.full(checks)), ("0/2 requirements", False))
        size = [check("size", kind="levels", summary="level 8 of 8"), check("safe", False, "guard")]
        self.assertEqual((scoring.text(size), scoring.full(size)), ("level 0/8", False))

    def test_the_share_next_to_milestones(self):
        """Every milestone weighs the same, and tests that passed before any work are left out."""
        parts = [dict(check("a", kind="milestone", summary="4 passed, 0 failed"), free=0),
                 dict(check("b", False, "milestone", "25 passed, 15 failed"), free=20),
                 dict(check("c", False, "milestone", "3 passed, 2 failed"), free=3),
                 dict(check("d", False, "milestone", "timed out after 120s"), free=3)]
        self.assertEqual((scoring.share(parts), scoring.text(parts)), (31, "1/4 milestones, 31%"))      # 100, 25, 0 and 0
        self.assertEqual(scoring.words(parts), "1 of 4 milestones and 31% of the hidden tests")
        parts[2]["summary"] = "1 passed, 4 failed"          # fewer than before: not less than nothing
        self.assertEqual(scoring.share(parts), 31)
        self.assertEqual(scoring.share([*parts, check("old", False, "guard")]), 0)
        self.assertEqual(scoring.share([dict(p, passed=True) for p in parts]), 100)
        near = [dict(check("a", False, "milestone", "999 passed, 1 failed"), free=0)]
        self.assertEqual(scoring.share(near), 99)           # 100% only when it is all there
        del parts[0]["free"]                                # a result from before v2.1 of the problems
        self.assertEqual((scoring.share(parts), scoring.text(parts)), (None, "1/4 milestones"))
        self.assertIsNone(scoring.share([check("a", kind="requirement")]))

    def test_the_share_next_to_a_level(self):
        size = [check("size", kind="levels", summary="level 2 of 5: 2.270 bytes per reading, 48% of the way, 1 rule file failed")]
        self.assertEqual((scoring.text(size), scoring.words(size)), ("level 2/5, 48%", "Level 2 of 5, 48% of the way"))
        self.assertEqual(scoring.measured(size[0]), "2.270 bytes per reading, 1 rule file failed")

    def test_mistakes_in_problem_json(self):
        self.assertEqual(scoring.problems_with([{"name": "a"}, {"name": "b", "kind": "requirement"}, {"kind": "guard"}]), "")
        self.assertIn("guards alone", scoring.problems_with([{"kind": "guard"}, {"name": "a"}]))
        self.assertIn("unknown check kind bonus", scoring.problems_with([{"kind": "bonus"}]))
        self.assertIn("different kinds", scoring.problems_with([{"kind": "levels"}, {"kind": "milestone"}]))
        self.assertIn("two checks with levels", scoring.problems_with([{"kind": "levels"}, {"kind": "levels"}]))

    def test_the_level_line_is_the_summary(self):
        out = "12 passed, 1 failed\nlevel 4 of 8: 2.95 bytes per reading\nlevel up\n"
        self.assertEqual(evals.checks._check_summary(out, "levels"), "level 4 of 8: 2.95 bytes per reading")
        self.assertEqual(evals.checks._check_summary("crashed\n", "levels"), "")


class SnapshotTests(IsolatedTest):
    def setUp(self):
        super().setUp()
        self.rdir = self.tmp / "run"
        self.repo = self.rdir / "repo"
        (self.repo / "src").mkdir(parents=True)
        (self.rdir / snapshots.FOLDER).mkdir()
        (self.repo / "src" / "a.js").write_text("one\n")
        self.shots = snapshots.Snapshots(self.rdir)
        self.clock = 0

    def take(self):
        self.clock += 60
        self.shots.started = snapshots.time.monotonic() - self.clock
        self.shots.take()
        return snapshots.taken(self.rdir)

    def test_a_copy_only_when_something_changed(self):
        self.assertEqual([snapshots.seconds(c) for c in self.take()], [60])
        self.assertEqual(len(self.take()), 1)                       # unchanged: dropped
        (self.repo / "src" / "b.js").write_text("two\n")
        copies = self.take()
        self.assertEqual([c.name for c in copies], ["000060", "000180"])
        a = [os.stat(c / "src" / "a.js") for c in copies]
        self.assertEqual(a[0].st_ino, a[1].st_ino)                  # unchanged files share their space
        self.assertEqual(a[0].st_mtime_ns, os.stat(self.repo / "src" / "a.js").st_mtime_ns)
        (self.repo / "src" / "a.js").unlink()
        copies = self.take()
        self.assertEqual(os.listdir(copies[-1] / "src"), ["b.js"])
        self.assertEqual((copies[0] / "src" / "a.js").read_text(), "one\n")
        (self.repo / "src" / "b.js").chmod(0o755)
        self.assertEqual(len(self.take()), 4)

    def test_what_is_not_copied(self):
        secret = self.tmp / "secret"
        secret.write_text("x")
        (self.repo / ".git").mkdir()
        (self.repo / ".bonsai").mkdir()
        (self.repo / "link").symlink_to(secret)
        (self.repo / "empty").mkdir()
        os.mkfifo(self.repo / "pipe")                               # opening it would wait forever
        with mock.patch.object(snapshots, "MAX_FILE", 10):
            (self.repo / "big").write_text("x" * 11)
            copy = self.take()[0]
        self.assertEqual(sorted(os.listdir(copy)), ["empty", "link", "src"])
        self.assertTrue((copy / "link").is_symlink())               # the link, not what it points to

    def test_a_restored_copy_can_be_changed(self):
        copy = self.take()[0]
        state = self.tmp / "state"
        for _ in range(2):                                          # replaces what is there
            snapshots.restore(copy, state)
            (state / "src" / "a.js").write_text("changed\n")
        self.assertEqual((copy / "src" / "a.js").read_text(), "one\n")

    def test_the_thread_takes_copies_until_the_end(self):
        snapshots.remove(self.rdir / snapshots.FOLDER)
        with snapshots.Snapshots(self.rdir, every=0.02):
            for _ in range(200):
                if snapshots.taken(self.rdir):
                    break
                snapshots.time.sleep(0.02)
        self.assertEqual([c.name for c in snapshots.taken(self.rdir)], ["000000"])

    def test_a_continued_run_adds_to_its_copies(self):
        self.take()
        began = snapshots.time.monotonic() - 300                    # 300 s of work before the interruption
        with snapshots.Snapshots(self.rdir, every=60, started=began):
            pass                                                    # nothing changed since the last copy
        self.assertEqual([snapshots.seconds(c) for c in snapshots.taken(self.rdir)], [60])
        (self.repo / "src" / "b.js").write_text("two\n")
        with snapshots.Snapshots(self.rdir, every=60, started=began):
            pass
        first, second = snapshots.taken(self.rdir)
        self.assertIn(snapshots.seconds(second), range(300, 330))
        self.assertEqual(os.stat(first / "src" / "a.js").st_ino, os.stat(second / "src" / "a.js").st_ino)


class ScoredRunTests(_EvalBase):
    """Whole runs of a problem with milestones, on the stand-in for Pi."""

    def problem(self, **changes):
        path = self.root / "problems" / "hello" / "problem.json"
        spec = json.loads(path.read_text())
        spec.pop("allowed_files", None)
        spec.update({"working": "test -f app", "checks": [
            {"name": "one", "kind": "milestone", "run": "grep -q one app && echo '3 passed, 0 failed'"},
            {"name": "two", "kind": "milestone", "free": 1, "run": "grep -q two app || { echo '1 passed, 2 failed'; exit 1; }"},
            {"name": "lint", "run": "true"}]}, **changes)
        path.write_text(json.dumps(spec))

    def run_it(self, shell):
        """One run whose agent runs `shell`; a copy is made at every `snap`."""
        self.script.write_text(json.dumps([{"shell": shell}]))
        ticks = iter(range(0, 100_000, 700))
        taken = snapshots.Snapshots.take

        def take(shots):            # every copy 700 s after the last, whatever the clock says
            shots.started = snapshots.time.monotonic() - next(ticks)
            taken(shots)
        with mock.patch.object(snapshots, "SNAPSHOT_SECS", 0.05), \
                mock.patch.object(snapshots.Snapshots, "take", take):
            rc, out = self.capture(evals.run.run, self.root, "hello", Settings.load(), mode="single")
        self.assertEqual(rc, 0, out)
        rdir = next(p for p in (self.root / "runs").iterdir() if p.is_dir())
        return rdir, json.loads((rdir / "run.json").read_text()), out

    def test_a_broken_end_is_scored_from_the_newest_copy_that_works(self):
        self.problem()
        rdir, info, out = self.run_it(["echo one > app", "sleep 0.5", "echo two >> app", "sleep 0.5", "rm app",
                                       "echo x > notes", "sleep 0.5"])
        self.assertFalse(info["scored"]["working"])
        self.assertGreater(info["scored"]["copy"], 0)
        self.assertEqual([c["passed"] for c in info["checks"]], [True, True, True])
        self.assertIn("Scored instead: the newest copy that does", flat(out))
        one, two = info["checks"][0]["first"][0], info["checks"][1]["first"][0]
        self.assertLess(one[0], two[0])                 # when each was first there
        report = (rdir / "report.md").read_text()
        self.assertIn("**2 of 2 milestones and 100% of the hidden tests in ", report)
        self.assertIn("The final state doesn't work. Scored instead", report)
        self.assertIn("| one | yes | 3/3 |", report)
        self.assertIn("| lint | pass |", report)
        self.assertFalse((rdir / "repo" / "app").exists())      # the run's own state stays as it was
        # reporting again gives the same result
        rc, _ = self.capture(evals.report.report, rdir, self.root)
        again = json.loads((rdir / "run.json").read_text())
        pick = lambda i: ([(c["name"], c["passed"], c.get("first")) for c in i["checks"]], i["scored"])  # noqa: E731
        self.assertEqual((rc, pick(again)), (0, pick(info)))
        # the copies go with the working copy, and are never shared
        self.assertFalse([p for p in evals.collection.run_files(rdir) if "snapshots" in p.parts])
        rc, out = self.capture(evals.clean.clean_repos, self.root, [], assume_yes=True)
        self.assertFalse((rdir / "repo").exists() or (rdir / "snapshots").exists(), out)

    def test_a_milestone_that_was_lost_doesnt_count(self):
        self.problem()
        rdir, info, _ = self.run_it(["printf 'one\\ntwo\\n' > app", "sleep 0.5", "echo one > app", "sleep 0.3"])
        self.assertEqual(info["scored"], {"working": True})
        self.assertEqual([c["passed"] for c in info["checks"]], [True, False, True])
        report = (rdir / "report.md").read_text()
        self.assertIn("**1 of 2 milestones and 50% of the hidden tests in ", report)
        self.assertIn("- missing: two (lost later, 1 of 3 tests)", report)
        self.assertRegex(report, r"\| two \| no \| 1/3 \| .*, lost later \|")
        _, out = self.capture(evals.listing.list_runs, self.root, Settings.load())
        self.assertIn("1/2 milestones, 50%", out)
        self.assertIn("| 1/2 milestones, 50% |", summary.render(self.root))

    def test_nothing_ever_worked(self):
        self.problem()
        _, info, out = self.run_it(["echo x > notes", "sleep 0.2"])
        self.assertEqual(info["scored"], {"working": False})
        self.assertEqual([c["passed"] for c in info["checks"]], [False, False, True])
        self.assertIn("nor does any copy made during the run", flat(out))

    def test_levels_over_the_run(self):
        self.problem(checks=[{"name": "size", "kind": "levels",
                              "run": "echo \"level $(wc -l < app | tr -d ' ') of 3: made up\""}])
        rdir, info, _ = self.run_it(["echo 1 > app", "sleep 0.5", "echo 2 >> app", "sleep 0.5"])
        self.assertEqual([level for _, level in info["checks"][0]["first"]], [1, 2])
        report = (rdir / "report.md").read_text()
        self.assertIn("**Level 2 of 3 in ", report)
        self.assertIn("- measured: made up", report)
        self.assertRegex(report, r"\| 1 \| .* \|\n\| 2 \| ")

    def test_how_far_a_long_run_was_after_three_hours(self):
        parts = [{"name": n, "kind": "milestone", "passed": True, "first": [[s, 1]]}
                 for n, s in (("a", 600), ("b", 10800), ("c", 20000))]
        parts.append({"name": "d", "kind": "milestone", "passed": False})
        self.assertEqual(scoring.reached_within(parts, 10800), 2)
        size = [{"name": "size", "kind": "levels", "passed": True, "summary": "level 5 of 8: x",
                 "first": [[600, 1], [9000, 4], [20000, 5]]}]
        self.assertEqual(scoring.reached_within(size, 10800), 4)
        info = {"id": "r", "problem": "hello", "repo": "source", "commit": "c", "status": "complete", "checks": parts}
        self.assertIn("- after the first 3 hours: 2 of 4\n", evals.runpage.render({**info, "seconds": 30000}, []))
        self.assertNotIn("after the first", evals.runpage.render({**info, "seconds": 9000}, []))
        self.assertIn("- after the first 3 hours: level 4\n", evals.runpage.render({**info, "seconds": 30000, "checks": size}, []))

    def test_the_result_after_three_hours_is_measured(self):
        """Not only which milestones were there by then, but the share too, as if the run had ended."""
        self.problem()
        rdir, info, _ = self.run_it(["echo one > app", "sleep 0.5", "echo two >> app", "sleep 0.5"])
        self.assertNotIn("early", info)
        copies = snapshots.taken(rdir)
        with mock.patch.object(scoring, "EARLY_SECS", info["checks"][1]["first"][0][0] - 1), \
                evals.checks.Checker(self.root, "hello", rdir / "repo") as final:
            evals.checks.early(self.root, info, copies, self.tmp / "state", final)
        self.assertEqual(scoring.text(info["early"]["checks"]), "1/2 milestones, 50%")
        parts = [dict(check("a", kind="milestone"), free=0, first=[[600, 1]])]
        info = {"id": "r", "problem": "hello", "repo": "source", "commit": "c", "status": "complete", "seconds": 30000,
                "checks": parts, "early": {"copy": 10700, "checks": [dict(parts[0], passed=False, summary="3 passed, 1 failed")]}}
        self.assertIn("- after the first 3 hours: 0/1 milestones, 75%\n", evals.runpage.render(info, []))
        self.assertNotIn("after the first", evals.runpage.render({**info, "max_minutes": 180}, []))

    def test_a_long_run_is_not_looked_at_more_often(self):
        self.assertEqual(evals.checks.progress_stretch(3 * 3600), 600)
        self.assertEqual(evals.checks.progress_stretch(16 * 3600), 1200)

    def test_without_working_no_copies_and_the_old_result(self):
        rdir, info, _ = self.run_it(["echo hello > hello.txt"])
        self.assertFalse((rdir / "snapshots").exists())
        self.assertNotIn("scored", info)
        self.assertNotIn("kind", info["checks"][0])
        self.assertIn("| has hello | pass |", (rdir / "report.md").read_text())

    def test_an_unknown_kind_stops_before_the_run(self):
        self.problem(checks=[{"name": "a", "kind": "bonus", "run": "true"}])
        with self.assertRaisesRegex(evals.collection.EvalError, "unknown check kind bonus"):
            evals.run.run(self.root, "hello", Settings.load(), mode="single")

    def test_eval_check(self):
        self.problem()
        reference = self.root / "problems" / "hello" / "check" / "reference.patch"
        reference.parent.mkdir()
        diff = "diff --git a/app b/app\nnew file mode 100644\n--- /dev/null\n+++ b/app\n@@ -0,0 +1,2 @@\n+one\n+two\n"
        reference.write_text(diff)
        rc, out = self.capture(evals.authoring.check_problem, self.root, "hello")
        self.assertEqual(rc, 0, out)
        self.assertIn("working: no", out)
        self.assertIn("2/2 milestones, 100%", out)
        path = self.root / "problems" / "hello" / "problem.json"
        path.write_text(path.read_text().replace('"free": 1', '"free": 2'))
        rc, out = self.capture(evals.authoring.check_problem, self.root, "hello")
        self.assertEqual(rc, 1)
        self.assertIn('two: tests passed before any work: 1, but problem.json says "free": 2', flat(out))
        self.problem()
        reference.write_text(diff.replace("b/app", "b/apple").replace("a/app ", "a/apple "))
        rc, out = self.capture(evals.authoring.check_problem, self.root, "hello")
        self.assertEqual(rc, 1)
        self.assertIn("the reference solution fails: working, one, two", flat(out))

    def test_eval_list_says_how_it_is_scored(self):
        self.problem()
        for cols in (60, 80):
            with terminal(cols):
                _, out = self.capture(evals.info.problem_info, self.root, "hello", Settings.load())
            self.assertIn("milestones reached", out)
            self.assertEqual(too_wide(out, cols), [])


if __name__ == "__main__":
    unittest.main()
