import io
import json
import os
import re
import signal
import subprocess
import sys
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
from pathlib import Path
from unittest import mock

from helpers import IsolatedTest, flat, terminal, too_wide

from bonsai import cli, clihelp, machine, ui
from bonsai.plan import Plan


class CliTests(IsolatedTest):
    def test_help_lists_every_command_section(self):
        rc, out = self.capture(cli.main, [])
        self.assertEqual(rc, 0)
        for word in ("setup", "code", "task", "start", "stop", "status", "watch", "bench", "eval"):
            self.assertIn(word, out)

    def test_hints_and_docs_name_commands_that_exist(self):
        # 0.6.0 renamed and dropped commands; a hint naming an old one sends people nowhere.
        import re
        root = Path(__file__).resolve().parents[1]
        known = {n.split()[0] for _, rows in cli.command_sections() for n, _ in rows} | {"checkpoint", "version", "help"}
        gone = {"autostart"}            # named only to say what happened to it
        files = [*(root / "src").rglob("*.py"), *(root / "docs/src").glob("*.html"),
                 *(root / p for p in ("README.md", "evals/README.md", "evals/problems/README.md", "docs/measurements.md"))]
        wrong = [f"{f.relative_to(root)}: {m.group(0)}" for f in files
                 for m in re.finditer(r"(?:`|<code>)bonsai ([a-z][a-z-]*)", f.read_text())
                 if m.group(1) not in known | gone]
        self.assertEqual(wrong, [])

    def test_a_closed_pipe_ends_it_without_a_traceback(self):
        import os, subprocess, sys
        src = Path(__file__).resolve().parents[1] / "src"
        read, write = os.pipe()
        os.close(read)      # as when `head` has what it wants
        done = subprocess.run([sys.executable, "-m", "bonsai", "--help"], stdout=write, stderr=subprocess.PIPE,
                              env={**os.environ, "PYTHONPATH": str(src)})
        os.close(write)
        self.assertEqual((done.returncode, done.stderr), (141, b""))

    def test_an_example_can_be_copied_without_its_note(self):
        # A # comment is not a comment in an interactive zsh: it would become arguments.
        rc, out = self.capture(cli.main, [])
        for cmd, note in cli.EXAMPLES:
            self.assertIn(f"    {note}\n      {cmd}\n", out)
        out = "\n".join(clihelp.help_lines(self._parser(["task"])))
        self.assertIn("\n      bonsai task @goal.md\n", out)
        self.assertNotIn("# ", out)

    def test_every_command_help_looks_like_the_main_help(self):
        import argparse

        def walk(parser, words):
            yield words
            for a in parser._actions:
                if isinstance(a, argparse._SubParsersAction):
                    for name, sub in a.choices.items():
                        yield from walk(sub, words + [name])
        for words in list(walk(cli.build_parser(), []))[1:]:
            with self.assertRaises(SystemExit):
                rc, out = self.capture(cli.main, words + ["--help"])
            out = "\n".join(clihelp.help_lines(self._parser(words)))
            self.assertIn("Usage", out, words)
            self.assertNotIn("usage:", out, words)                  # not argparse's own layout
            self.assertNotIn("positional arguments", out, words)
            self.assertIn(f"bonsai {' '.join(words)}", out, words)
            undocumented = [a.option_strings or a.dest for a in self._parser(words)._actions
                            if not a.help and not isinstance(a, (argparse._HelpAction, argparse._SubParsersAction))]
            self.assertEqual(undocumented, [], words)                # every argument says what it does

    def _parser(self, words):
        import argparse
        parser = cli.build_parser()
        for w in words:
            parser = next(a for a in parser._actions if isinstance(a, argparse._SubParsersAction)).choices[w]
        return parser

    def test_code_takes_the_task_model_options(self):
        parser = self._parser(["code"])
        options = {o for a in parser._actions for o in a.option_strings}
        for option in ("--model", "--effort", "--unsafe-no-sandbox"):
            self.assertIn(option, options)

    def test_code_pi_uses_the_pi_tui_and_its_own_config(self):
        from types import SimpleNamespace as N
        from bonsai.harness import Launch
        target = N(profile=mock.Mock(), cloud=None, gateway=None, model_ref="bonsai/bonsai-lite")
        a = N(dir=".", profile=None, model="", variant="low",
              unsafe_no_sandbox=False, extra_args=[])
        cwd = Path(".").resolve()
        with mock.patch("bonsai.harness.require", return_value=Path("/bin/pi")), \
                mock.patch("bonsai.preflight.resolve_target", return_value=target), \
                mock.patch("bonsai.harness.check_sandbox", return_value=True) as sandbox, \
                mock.patch("bonsai.preflight.ensure_target") as ensure, \
                mock.patch("bonsai.harness.code_session", return_value=Launch(["/bin/pi"], cwd, {"X": "1"})) as code, \
                mock.patch.object(cli.os, "chdir") as chdir, \
                mock.patch.object(cli.os, "execve") as run:
            self.capture(cli.cmd_code, a, cli.Settings.load())
        code.assert_called_once()
        sandbox.assert_called_once_with(cwd, cli.Settings.load(), False, kind="code")
        ensure.assert_called_once()
        chdir.assert_called_once_with(cwd)
        self.assertEqual(run.call_args.args[0], "/bin/pi")

    def test_command_help(self):
        with self.assertRaises(SystemExit):
            self.capture(cli.main, ["eval", "check", "--help"])
        out = "\n".join(clihelp.help_lines(self._parser(["eval", "check"])))
        self.assertIn("With a run: run its checks again on what the agent left", out)
        self.assertIn("bonsai eval check [options] problem|run", out)
        self.assertIn("Examples", out)
        out = "\n".join(clihelp.help_lines(self._parser(["eval"])))
        self.assertIn("Commands", out)
        self.assertIn("clean", out)
        self.assertIn("--evals dir", out)
        out = "\n".join(clihelp.help_lines(self._parser(["eval", "run"])))
        self.assertLess(out.index("--dry-run"), out.index("Options for a problem"))
        self.assertLess(out.index("Options for a suite"), out.index("--lines N"))
        out = "\n".join(clihelp.help_lines(self._parser(["checkpoint"])))
        self.assertIn("--next text", out)                            # a placeholder, not the option again

    def test_help_word_for_a_command(self):
        with mock.patch.object(cli._Parser, "print_help") as shown:
            with self.assertRaises(SystemExit):
                self.capture(cli.main, ["help", "eval", "clean"])
        shown.assert_called_once()

    def test_stale_checkout_is_detected(self):
        import shutil
        running = Path(cli.__file__).resolve().parent
        checkout = self.tmp / "bonsai-mac"
        shutil.copytree(running, checkout / "src" / "bonsai", ignore=shutil.ignore_patterns("__pycache__"))
        (checkout / "pyproject.toml").write_text('[project]\nname = "bonsai-mac"\n')
        inner = checkout / "evals" / "runs" / "x"
        inner.mkdir(parents=True)
        self.assertIsNone(cli.stale_checkout(inner))                   # same code: nothing to say
        (checkout / "src" / "bonsai" / "suites.py").write_text("# newer\n")
        self.assertEqual(cli.stale_checkout(inner), checkout)
        (checkout / "pyproject.toml").write_text('[project]\nname = "something-else"\n')
        self.assertIsNone(cli.stale_checkout(inner))                   # not a bonsai-mac checkout
        self.assertIsNone(cli.stale_checkout(Path(cli.__file__).resolve().parents[2]))  # the running code

    def test_colours_follow_one_set_of_rules(self):
        from bonsai import ui
        with mock.patch.object(ui, "COLOR", True):
            for text, cmd, rest in (("retry with `bonsai eval check x` later", "bonsai eval check x", " later"),
                                    ("retry with `bonsai eval check x`", "bonsai eval check x", "")):
                rc, out = self.capture(ui.hint, text)
                self.assertIn(ui.accent(cmd), out, text)
                if rest:
                    self.assertIn(ui.muted(rest), out, text)
            rc, out = self.capture(ui.hint, "nothing to type here")
            self.assertEqual(out.strip(), ui.muted("nothing to type here"))
            rc, title = self.capture(ui.title, "bonsai eval")
            rc, section = self.capture(ui.heading, "Runs")
        self.assertIn(ui.PALETTE["leaf"], title)
        self.assertNotIn(ui.PALETTE["leaf"], section)
        rc, plain = self.capture(ui.fail, "no plan; start one with `bonsai task`")
        self.assertIn("`bonsai task`", plain)                   # without colour the backticks set it apart

    def test_a_missing_argument_shows_what_to_give(self):
        import json
        root = self.tmp / "evals"
        (root / "problems" / "demo").mkdir(parents=True)
        (root / "problems" / "demo" / "problem.json").write_text(json.dumps({"description": "a demo problem"}))
        for words, expect in ((["run"], ["Problems", "a demo problem", "bonsai eval run demo --dry-run", "eval run --help"]),
                              (["check"], ["Problems", "bonsai eval check demo"]),
                              ):
            with self.assertRaises(SystemExit):
                self.capture(cli.main, ["eval", "--evals", str(root), *words])
            out = "\n".join(clihelp.incomplete_lines(self._parser(["eval", *words])))
            for text in expect:
                self.assertIn(text, out, words)
            self.assertNotIn("required", out, words)
        with self.assertRaises(SystemExit) as stop:
            self.capture(cli.main, ["eval", "new"])
        self.assertEqual(stop.exception.code, 2)

    def test_profile_alone_lists_the_profiles(self):
        rc, out = self.capture(cli.main, ["profile"])
        self.assertEqual(rc, 0)
        self.assertIn("128K", out)                 # long
        self.assertNotIn("qwen-35b-fast", out)        # another model's
        from bonsai import ui
        for cols in (100, 70):                     # the "use" text wraps, or gets its own line
            with mock.patch.object(ui, "width", return_value=cols):
                rc, out = self.capture(cli.main, ["profile"])
            lines = [ui.strip_ansi(line) for line in out.splitlines()]
            self.assertLessEqual(max(map(len, lines)), cols, cols)
            self.assertIn("16 GB Mac", out)         # nothing cut off

    def test_a_mistyped_command_line_says_what_is_wrong(self):
        for argv, expect in ((["code", "-effort", "low"], ["unknown option `-effort`; did you mean `--effort`?"]),
                             (["tsk"], ["no command `tsk`; did you mean `task`?"]),
                             (["serve"], ["no command `serve`\n"]),
                             (["task", "x", "--comit"], ["`--comit`; did you mean `--commit`?", "`bonsai task --help`"]),
                             (["status", "now"], ["`bonsai status` doesn't take `now`"])):
            rc, out = self.capture(cli.main, argv)
            self.assertEqual(rc, 2, argv)
            for text in expect:
                self.assertIn(text, out)
        out = io.StringIO()
        with self.assertRaises(SystemExit), redirect_stderr(out):
            cli.main(["model", "quen-35b"])
        self.assertIn("did you mean `qwen-35b`?", out.getvalue())

    def test_task_with_a_command_word_is_not_a_goal(self):
        with mock.patch("bonsai.task.run_task") as run:
            rc, out = self.capture(cli.main, ["task", "list", "-d", str(self.tmp)])
        self.assertEqual(rc, 2)
        self.assertIn("looks like a command", out)
        self.assertIn("list the plans here: `bonsai task` ·", " ".join(out.split()))
        run.assert_not_called()
        self.assertFalse(Plan(self.tmp).exists())
        with mock.patch("bonsai.task.run_task") as run, mock.patch("bonsai.task.cancel_plan", return_value=0) as cancel:
            for argv in (["goal"], ["--resume"], ["--resume", "2"], ["--dry-run"]):
                self.assertEqual(self.capture(cli.main, ["task", "--cancel", *argv, "-d", str(self.tmp)])[0], 2)
            cancel.assert_not_called()
            self.assertEqual(self.capture(cli.main, ["task", "--cancel", "-d", str(self.tmp)])[0], 0)
            cancel.assert_called_once()
            run.assert_not_called()
        with mock.patch("bonsai.task.run_task", return_value=0) as run:
            for argv, code in (([], 1), (["-y"], 2), (["-p", "lite"], 2), (["-m", "qwen-35b"], 2), (["--fresh"], 2),
                               (["--dry-run"], 2), (["--resume", "2", "--dry-run"], 2), (["--resume", "2", "goal"], 2)):
                with mock.patch.dict(os.environ):       # -m sets BONSAI_MODEL
                    rc, out = self.capture(cli.main, ["task", *argv, "-d", str(self.tmp)])
                self.assertEqual(rc, code, (argv, out))
            run.assert_not_called()
            for argv, number in ((["2"], 2), ([], 0), (["-y"], 0), (["--fresh"], 0), (["--dry-run"], 0)):
                self.assertEqual(self.capture(cli.main, ["task", "-d", str(self.tmp), "--resume", *argv])[0], 0)
                self.assertEqual(run.call_args[0][0].resume, number)
        with mock.patch("bonsai.task.run_task", return_value=0) as run:
            rc, _ = self.capture(cli.main, ["task", "list", "the", "files", "-d", str(self.tmp)])
        self.assertEqual(rc, 0)
        self.assertEqual(run.call_args[0][0].goal, "list the files")

    def test_dash_m_takes_a_local_model_or_a_cloud_one(self):
        import os
        with mock.patch("bonsai.task.run_task", return_value=0) as run:
            rc, out = self.capture(cli.main, ["task", "add a test", "-m", "qwen-35b", "-d", str(self.tmp)])
        self.assertEqual(rc, 0, out)
        opts, settings = run.call_args[0]
        self.assertEqual((opts.model, settings.model), ("", "qwen-35b"))
        self.assertEqual(settings.profile("fast").tag, "qwen-35b · fast")
        self.assertEqual(os.environ.pop("BONSAI_MODEL"), "qwen-35b")   # what its sessions inherit
        with mock.patch("bonsai.task.run_task", return_value=0) as run:
            self.capture(cli.main, ["task", "add a test", "-m", "openai/gpt-x", "-d", str(self.tmp)])
        opts, settings = run.call_args[0]
        self.assertEqual((opts.model, settings.model), ("openai/gpt-x", "bonsai"))

    def test_refuses_to_run_in_the_trash(self):
        trashed = Path("/Users/me/.Trash/bonsai 23.59.01")
        with mock.patch.object(Path, "cwd", return_value=trashed):
            rc, out = self.capture(cli.main, ["eval", "list"])
        self.assertEqual(rc, 1)
        self.assertIn("moved to the Trash", out)

    def test_time_limit_defaults(self):
        from datetime import datetime
        from bonsai import cli, ui
        self.assertEqual(cli.build_parser().parse_args(["task"]).max_minutes, 720)
        self.assertIsNone(cli.build_parser().parse_args(["eval", "run", "x"]).max_minutes)
        now = datetime(2026, 12, 2, 19, 30)
        self.assertEqual(ui.time_limit(720, now), "12 h, until Thu 07:30")
        self.assertEqual(ui.time_limit(90, now), "1h30m, until 21:00")

    def test_without_the_eval_package(self):
        """What `uv tool install git+…` gives: bonsai alone (pyproject.toml leaves bonsai_evals out)."""
        with mock.patch.object(cli.importlib.util, "find_spec", return_value=None):
            rc, out = self.capture(cli.main, ["eval", "run", "16g-small", "--new"])
            _, overview = self.capture(cli.main, [])
            self.assertEqual(self.capture(cli.main, ["version"])[0], 0)
        self.assertEqual(rc, 1)
        self.assertIn("uv tool install --editable", out)
        self.assertNotIn("bonsai eval", overview)

    def test_version(self):
        rc, out = self.capture(cli.main, ["--version"])
        self.assertEqual(rc, 0)
        from bonsai import __version__
        self.assertIn(f"bonsai {__version__}", out)

    def test_checkpoint_command(self):
        proj = self.tmp / "p"
        plan = Plan(proj)
        plan.create("goal")
        done = ["checkpoint", "-d", str(proj), "--task", "T0", "--status", "done", "--result", "1 task"]
        rc, out = self.capture(cli.main, done)
        self.assertEqual(rc, 1)
        self.assertIn("T0 is not done", out)        # no tasks yet
        state = plan.load()
        state["tasks"].append({"id": "T1", "title": "a", "status": "pending"})
        plan.state_path.write_text(json.dumps(state))
        rc, out = self.capture(cli.main, done)
        self.assertEqual(rc, 0, out)
        self.assertIn("T0 is done", out)
        rc, out = self.capture(cli.main, ["checkpoint", "-d", str(proj), "--task", "T7", "--next", "x"])
        self.assertEqual(rc, 1)

    def test_task_without_plan(self):
        rc, out = self.capture(cli.main, ["task", "-d", str(self.tmp)])
        self.assertEqual(rc, 1)
        self.assertIn("no plan", out)

    def test_status_names_what_the_server_serves_by_model_and_profile(self):
        from bonsai import server
        with mock.patch.object(server, "is_up", return_value=True), \
                mock.patch.object(server, "current_mode", return_value="bonsai-qwen-35b-fast"), \
                mock.patch.object(server, "server_pid", return_value=5123), \
                mock.patch.object(server, "missing_files", return_value=[]), \
                mock.patch.object(server, "running_models", return_value=[
                    {"model": "bonsai-qwen-35b-fast", "state": "ready"}, {"model": "bonsai-lite", "state": "starting"}]), \
                mock.patch.object(machine, "memory", return_value=None):
            rc, out = self.capture(cli.main, ["status"])
            self.assertEqual(rc, 0, out)
            self.assertIn("pinned to qwen-35b · fast", out)
            self.assertIn("qwen-35b · fast (ready), bonsai · lite (starting)", out)
            self.assertNotIn("bonsai-qwen-35b-fast", out)
            for cols in (60, 80):
                with terminal(cols):
                    rc, out = self.capture(cli.main, ["status"])
                self.assertEqual(too_wide(out, cols), [], out)

    def test_status_of_a_run_elsewhere(self):
        from bonsai import runners, server
        proj = self.home / "s/bonsai/evals/runs/2026-12-04-1102-m1pro-16g-parson-json-pointer-multi-long/repo"
        Plan(proj).create("goal")
        mem = machine.Memory(wired=int(11.6 * 2**30), free=2**30, swap_used=3 * 2**30, total=2**34, pressure="warn")
        low, full = replace(mem, wired=int(14.2 * 2**30)), replace(mem, wired=int(14.6 * 2**30))
        for reading, video, said in (
                (mem, 3.9, ""), (low, 0.0, "getting full: stop videos, games and other local models, which use the GPU"),
                (low, 3.9, "getting full: macOS holds 3.9 GB for video; use a still wallpaper and stop videos"),
                (full, 3.9, "almost full: macOS holds 3.9 GB for video; use a still wallpaper and stop videos, or run "
                            "`bonsai stop`")):
            with mock.patch.object(server, "is_up", return_value=False), \
                    mock.patch.object(machine, "video_memory", return_value=video), \
                    mock.patch.object(machine, "memory", return_value=reading), terminal(60):
                rc, out = self.capture(cli.main, ["status"])
            self.assertEqual(too_wide(out, 60), [], out)
            self.assertEqual("! memory" in flat(out), bool(said), out)      # macOS's own "warn" says nothing
            self.assertIn(said, flat(out))
        with mock.patch.object(server, "is_up", return_value=False), \
                mock.patch.object(machine, "memory", return_value=low), \
                mock.patch.object(machine, "video_memory", return_value=0.0), \
                mock.patch.object(Plan, "lock_owner", return_value=5123), \
                mock.patch.object(runners, "running_tasks", return_value=[{"project": str(proj), "pid": 5123}]):
            for cols in (120, 100, 80, 60):
                with terminal(cols):
                    rc, out = self.capture(cli.main, ["status"])
                self.assertEqual(rc, 0)
                self.assertEqual("▀" in out, cols >= 100, out)      # the tree, where it has room
                self.assertEqual(too_wide(out, cols), [], out)
                for text in ("memory is getting full", "2026-12-04-11", "running", "0 of 1 tasks done", "T0 ",
                             "bonsai watch"):
                    self.assertIn(text, flat(out))              # nothing is cut off

    def test_status_shortens_to_the_room_there_is(self):
        """The title of a task and the name of an eval run take one line each and use all of it."""
        from bonsai import runners, server
        run = self.home / "bonsai/evals/runs/2026-12-30-2247-m1pro-16g-waterbook-multi-pi-glimmer-fast"
        plan = Plan(run / "repo")
        plan.create("goal")
        state = plan.load()
        state["tasks"][0]["title"] = "Implement the duties report with its effort, " + "and the rest of it " * 12
        plan._save(state)
        cut, seen = {}, {}
        with mock.patch.object(server, "is_up", return_value=False), \
                mock.patch.object(runners, "running_tasks", return_value=[{"project": str(plan.project), "pid": 1}]):
            for eval_run in (False, True):
                if eval_run:
                    (run / "run.json").write_text("{}")
                for cols, rows, flags in ((60, 24, []), (80, 24, []), (120, 24, []), (80, 50, ["--tree"]),
                                          (120, 30, ["--tree"]), (180, 34, ["--tree"])):
                    with mock.patch.dict(os.environ, {"COLUMNS": str(cols), "LINES": str(rows)}):
                        rc, out = self.capture(cli.main, ["status", *flags])
                    lines = out.splitlines()
                    self.assertEqual((rc, too_wide(out, cols - 1)), (0, []), out)      # the live view cuts at the last
                    title = next(line for line in lines if "T0 Implement" in line)
                    self.assertTrue(title.endswith("…"), out)
                    self.assertFalse(any("rest of it" in line for line in lines if line != title), out)
                    cut[cols, bool(flags)] = len(title[title.index("T0"):])
                    seen[eval_run, cols, bool(flags)] = next(x.split("task  ")[1].strip() for x in lines if "task  " in x)
        self.assertGreater(cut[180, True], 60)
        self.assertEqual(len(title), 179)
        self.assertEqual(seen[True, 60, False], "2026-12-30-2247…waterbook-multi-pi-glimmer-fast")
        self.assertEqual(seen[True, 80, False], run.name)
        self.assertEqual(seen[True, 180, True], run.name)
        self.assertRegex(seen[False, 60, False], r"^~/bonsai/evals/runs/2026.*…/repo$")

    def test_status_of_a_running_session(self):
        from bonsai import runners, server
        plan = Plan(self.home / "proj")
        plan.create("goal")
        plan.logs.mkdir(exist_ok=True)
        log = [{"type": "session_meta", "timestamp": 1000, "label": "T0 · plan", "context_limit": 49152},
               {"type": "step_finish", "timestamp": 9000,
                "part": {"tokens": {"total": 15300}, "metrics": {"generation": 19.4}}},
               {"type": "session_end", "timestamp": 9900}]
        with mock.patch.object(server, "is_up", return_value=False), \
                mock.patch.object(Plan, "lock_owner", return_value=5123), \
                mock.patch.object(runners, "running_tasks", return_value=[{"project": str(plan.project), "pid": 5123}]):
            for events, shown in ((0, "a session is starting"), (2, "step 2 · ctx 15.3K/48K (31%) · 19.4 t/s"),
                                  (3, "a session is starting")):
                if events:
                    (plan.logs / "iter-01.jsonl").write_text("".join(json.dumps(e) + "\n" for e in log[:events]))
                for cols in (60, 120):
                    with terminal(cols):
                        rc, out = self.capture(cli.main, ["status"])
                    self.assertEqual((rc, too_wide(out, cols - 1)), (0, []), out)
                    self.assertIn(shown, out)
                    texts = [re.search(r"(?:━|─|running|stopped)  +(?=\S)", line) for line in out.splitlines()]
                    self.assertEqual(len({m.end() for m in texts if m}), 1, out)        # one column for all
                    if cols == 120:
                        below = next(line for line in out.splitlines() if shown in line)
                        self.assertEqual(below.index(shown), next(m.end() for m in texts if m), out)
                    self.assertEqual(("ctx" in out, "a session" in out), (events == 2, events != 2), out)

    def test_status_says_how_busy_the_mac_is(self):
        from bonsai import server
        for gpu, cores, power, shown in (
                (98, 12, machine.Power(31.4), "━━━━━━━━━─  98% GPU · 12% CPU · 31 W"), (0, 3, None, "──────────  0% GPU · 3% CPU"),
                (None, 12, None, "load    12% CPU"), (None, None, None, "")):
            with mock.patch.object(server, "is_up", return_value=False), \
                    mock.patch.object(machine, "gpu_load", return_value=gpu), \
                    mock.patch.object(machine.CpuMeter, "percent", return_value=cores), \
                    mock.patch.object(machine, "power", return_value=power), terminal(60):
                rc, out = self.capture(cli.main, ["status"])
            self.assertEqual((rc, too_wide(out, 60)), (0, []), out)
            self.assertIn(shown, out)
            self.assertEqual("load " in out, bool(shown), out)

    def test_status_of_a_run_without_a_plan(self):
        """A single session or a benchmark goes on elsewhere, and a plan waits in this folder."""
        from bonsai import runners, server
        here = Plan(self.home / "proj")
        here.create("goal")
        run = self.home / "evals/runs/2026-12-23-1535-m1pro-16g-parson-array-find-single-pi-qwen-35b-lite"
        (run / "logs").mkdir(parents=True)
        (run / "run.json").write_text("{}")
        started = int((time.time() - 493) * 1000)
        log = [{"type": "session_meta", "timestamp": started, "label": "single session", "context_limit": 49152},
               {"type": "step_finish", "timestamp": started + 9000,
                "part": {"tokens": {"total": 15300}, "metrics": {"generation": 19.4}}}]
        mem = machine.Memory(wired=int(9.9 * 2**30), free=2 * 2**30, swap_used=0, total=2**34)
        live = [{"project": str(run / "repo"), "pid": 1, "kind": "single", "started": "2026-12-23T15:35:00"}]

        def status(cols=120):
            with terminal(cols):
                rc, out = self.capture(cli.main, ["status"])
            self.assertEqual((rc, too_wide(out, cols)), (0, []), out)
            return out
        with mock.patch.object(server, "is_up", return_value=False), \
                mock.patch.object(machine, "memory", return_value=mem), \
                mock.patch.object(Path, "cwd", return_value=here.project), \
                mock.patch.object(runners, "running_tasks", return_value=live):
            self.assertIn("● running   single session\n", status())        # no log yet: the model is loading
            (run / "logs/iter-01.jsonl").write_text("".join(json.dumps(e) + "\n" for e in log))
            for cols in (120, 80, 60):
                out = status(cols)
                for text in ("● running single session · 8m1", "step 2 · ctx 15.3K/48K (31%)",
                             "○ paused this folder's plan: 0 of 1 done",
                             "bonsai watch"):
                    self.assertIn(text, flat(out))
                self.assertLess(out.index("● running"), out.index("○ paused"))
                self.assertRegex(out, r"here +○")
                self.assertNotIn("go on with it", out)              # it would be refused while this runs
                self.assertIn("cancel the plan in this folder: `bonsai task --cancel`", flat(out))
                bars = [re.search("[━─]{10}", line) for line in out.splitlines()]
                self.assertEqual(len({m.start() for m in bars if m}), 1, out)      # memory and plan, aligned
            live[0].update(project=str(self.home / "evals/benches/16g-probes"), kind="bench")
            out = status()
            self.assertIn("● running   benchmark", out)
            self.assertNotIn("bonsai watch", out)
            live[0].update(project=str(here.project), kind="single")
            self.assertNotIn("paused", status())                    # it runs in this very folder

    def test_live_status_is_redrawn_until_ctrl_c(self):
        from bonsai import server
        out = io.StringIO()
        with mock.patch.object(server, "is_up", side_effect=[False, True]), \
                mock.patch.object(server, "running_models", return_value=[]), \
                mock.patch.object(ui, "time", mock.Mock(sleep=mock.Mock(side_effect=[None, KeyboardInterrupt]))), \
                mock.patch.object(ui, "TTY", True), redirect_stdout(out):
            self.assertEqual(cli.main(["status", "--live"]), 0)
        before, first, second = out.getvalue().split("\033[H")
        self.assertIn("stopped", first)
        self.assertIn("running", second)
        self.assertTrue(before.endswith("\033[?1049h\033[?25l") and second.endswith("\033[?25h\033[?1049l"))
        with mock.patch.object(server, "is_up", return_value=False):       # not a terminal: once
            rc, text = self.capture(cli.main, ["status", "--live"])
        self.assertEqual((rc, text.count("server")), (0, 1))

    def test_status_says_what_to_do_next(self):
        from bonsai import server
        plan = Plan(self.home / "proj")
        plan.create("goal")
        with mock.patch.object(server, "is_up", return_value=False), \
                mock.patch.object(Path, "cwd", return_value=plan.project):
            for status, expect in (("pending", ["paused", "go on with it: `bonsai task --resume`"]), ("done", ["complete"]),
                                   ("blocked", ["only blocked tasks are left", "answer the agent's question and go on: `bonsai task --resume`"])):
                state = plan.load()
                state["tasks"][0]["status"] = status
                plan._save(state)
                rc, out = self.capture(cli.main, ["status"])
                self.assertIn("not downloaded", out)
                self.assertEqual("cancel it: `bonsai task --cancel`" in out, status != "done", out)
                for text in expect:
                    self.assertIn(text, out, status)

if __name__ == "__main__":
    unittest.main()


class SignalTests(IsolatedTest):
    def test_a_closed_terminal_window_stops_bonsai_like_ctrl_c(self):
        code = ("import pathlib, sys, time\n"
                "from bonsai.cli import install_signal_handlers\n"
                "install_signal_handlers()\n"
                "try:\n    print('up', flush=True); time.sleep(20)\n"
                "except KeyboardInterrupt:\n    print('to nobody', flush=True); pathlib.Path(sys.argv[1]).touch()\n")
        proc = subprocess.Popen([sys.executable, "-c", code, str(self.tmp / "stopped")], stdout=subprocess.PIPE,
                                env={**os.environ, "PYTHONPATH": str(Path(cli.__file__).parents[1])})
        proc.stdout.readline()
        proc.stdout.close()                 # writing there fails from now on, as in a closed window
        proc.send_signal(signal.SIGHUP)
        self.assertEqual(proc.wait(timeout=10), 0)
        self.assertTrue((self.tmp / "stopped").exists())


class SteerTests(IsolatedTest):
    def run_steer(self, *argv):
        return self.capture(cli.main, ["steer", *argv])

    def test_no_run_here(self):
        rc, out = self.run_steer("-d", str(self.tmp), "hello")
        self.assertEqual(rc, 1)
        self.assertIn("no task or eval run is going on", out)

    def test_a_run_gets_the_message(self):
        from bonsai import steer
        project = self.tmp / "proj"
        project.mkdir()
        run = {"project": str(project), "pid": 1, "kind": "task"}
        with mock.patch("bonsai.watch.runner_of", return_value=run):
            rc, out = self.run_steer("-d", str(project), "use", "util.c")
        self.assertEqual(rc, 0, out)
        inbox = steer.inbox(project)
        self.assertNotIn(project, inbox.parents)           # the agent can't write it
        self.assertEqual(steer.take(inbox), ["use util.c"])
        self.assertEqual(steer.take(inbox), [])
