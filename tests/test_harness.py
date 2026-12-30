"""Pi: its settings, sandbox rules and event adapter (no model needed)."""
import contextlib
import io
import json
import os
import shutil
import socket
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

from helpers import IsolatedTest

from bonsai import config as cfg
from bonsai import events, harness, preflight, session, ui
from bonsai.models import make_profile


class PiTests(unittest.TestCase):
    def test_a_missing_pi_says_how_to_install_it(self):
        with mock.patch.object(harness, "executable", return_value=None), \
                mock.patch.object(harness.ui, "fail") as fail, self.assertRaises(SystemExit):
            harness.require()
        self.assertIn("npm install -g", fail.call_args.args[0])

    def test_a_session_ends_when_the_next_step_may_not_fit(self):
        """Pi's compaction is off for tasks: a step's reasoning and its answer have to fit."""
        fast48b = make_profile("fast48b", {"context": 49152, "output": 8192, "reasoning_budget": 2048})
        self.assertEqual(harness.context_limit(fast48b), 49152 - 4096 - 2048)

    def test_overflow_errors_are_recognised(self):
        self.assertTrue(harness.is_overflow("the request exceeds the available context size, try increasing it"))
        self.assertTrue(harness.is_overflow("400 context_length_exceeded"))
        self.assertFalse(harness.is_overflow("fetch failed"))

    def test_worker_prompt_has_no_frontmatter_or_placeholders(self):
        text = harness.worker_system_prompt()
        self.assertFalse(text.startswith("---"))
        self.assertNotIn("{{", text)
        self.assertIn("estimate_pct` at most 10", text)
        self.assertIn("$TMPDIR", text)      # no folder given: the generic wording

    def test_worker_prompt_names_the_scratch_folder(self):
        # The sandbox refuses /tmp and the write tool can't expand $TMPDIR: the prompt
        # names the session's own temp folder.
        text = harness.worker_system_prompt("/x/task/tmp")
        self.assertIn("`/x/task/tmp`", text)
        self.assertIn("/tmp` is not writable", text)
        self.assertIn("sed -i ''", text)


class PiPathsTests(unittest.TestCase):
    def test_the_package_parent_is_readable_for_editable_installs(self):
        # A .pth points Python at the src directory, so listing that directory
        # (not just the package) must be allowed or `bonsai checkpoint` fails
        # with ModuleNotFoundError inside Pi's sandbox.
        package = Path(harness.__file__).resolve().parent
        paths = harness._pi_paths()
        self.assertIn(package, paths)
        self.assertIn(package.parent, paths)

    def test_no_other_projects_sessions_or_git_tokens(self):
        # The state folder holds every project's `bonsai code` sessions and steering
        # inboxes; ~/.config/git/credentials holds git's stored tokens.
        import os
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            home = Path(d)
            git = home / ".config" / "git"
            git.mkdir(parents=True)
            for name in ("config", "ignore", "credentials"):
                (git / name).write_text("x\n")
            state = home / "state"
            state.mkdir()
            with mock.patch.object(Path, "home", return_value=home), \
                    mock.patch.dict(os.environ, {"BONSAI_STATE_DIR": str(state)}):
                paths = harness._pi_paths()
        self.assertNotIn(state, paths)
        self.assertNotIn(git, paths)
        self.assertNotIn(git / "credentials", paths)
        self.assertIn(git / "config", paths)
        self.assertIn(git / "ignore", paths)


@unittest.skipUnless((harness.node_version() or (0,)) >= harness.PI_MIN_NODE, "needs Pi's Node")
class PiOutputTests(unittest.TestCase):
    """data/pi-output.js. With Pi itself: test_real_pi.py."""

    def shown(self, *outputs: bytes) -> list:
        script = ("const { withoutBinary } = await import(process.argv[1]);"
                  "const texts = JSON.parse(await new Response(process.stdin).text());"
                  "console.log(JSON.stringify(texts.map(withoutBinary)));")
        res = subprocess.run(["node", "--input-type=module", "-e", script, cfg.package_data("pi-output.js").as_uri()],
                             input=json.dumps([o.decode("utf-8", "replace") for o in outputs]),
                             capture_output=True, text=True, timeout=30)
        self.assertEqual(res.returncode, 0, res.stderr)
        return json.loads(res.stdout)

    def test_binary_data_becomes_one_line_and_text_stays(self):
        program = b"\x7fELF\x02\x01" + b"\0" * 900 + b"\nusage: x\n" + b"\xcf\xfa\xed\xfe\0\0" * 60
        alone, between, wide = self.shown(program, b"ok 1\n" + program + b"\n---\nok 2", "Straße\n".encode("utf-16") * 60)
        note = r"\[not shown: 1,2\d\d characters of binary data, such as a compiled program, an image or text in UTF-16\]"
        self.assertRegex(alone, f"^{note}$")
        self.assertRegex(between, f"^ok 1\n{note}\n---\nok 2$")
        self.assertIn("[not shown: ", wide)

    def test_readable_output_is_left_alone(self):
        self.assertEqual(self.shown(
            b"", b"plain\n" * 9000, "Müller;Größe;Öl;5,00\n".encode("latin-1") * 900, "日本語 ✓\n".encode() * 900,
            b"\x1b[32mok\x1b[0m\r\n" * 900, b"a\0b\0c\n", b"\0" * 99,         # few, as `find -print0` or a small test prints
            b"\0" * 60 + b"\n" + b"a line of text\n" * 900 + b"\0" * 60), [None] * 8)      # mostly text in between


class PiAdapterTests(IsolatedTest):
    def setUp(self):
        super().setUp()
        self.adapter = harness.PiAdapter()

    def feed(self, ev):
        return self.adapter.feed(ev)

    def test_assistant_text_usage_and_generation(self):
        times = iter([0.0, 2.0])
        self.adapter = harness.PiAdapter(clock=lambda: next(times))
        self.feed({"type": "message_start", "message": {"role": "assistant", "timestamp": 1000}})
        out = self.feed({"type": "message_end", "message": {
            "role": "assistant", "timestamp": 3000, "stopReason": "stop",
            "content": [{"type": "text", "text": "done"},
                        {"type": "thinking", "thinking": "checked"}],
            "usage": {"input": 900, "output": 100, "cacheRead": 4000, "cacheWrite": 0,
                      "totalTokens": 5000, "cost": {"total": 0}}}})
        kinds = [e["type"] for e in out]
        self.assertEqual(kinds, ["text", "reasoning", "step_finish"])
        step = out[-1]["part"]
        self.assertEqual(step["tokens"]["total"], 5000)
        self.assertEqual(step["tokens"]["input"], 900)
        self.assertEqual(step["tokens"]["output"], 100)
        self.assertEqual(step["tokens"]["cache"]["read"], 4000)
        self.assertEqual(step["metrics"]["generation"], 50.0)
        self.assertEqual(out[0]["part"]["text"], "done")

    def test_generation_starts_at_the_first_streamed_token(self):
        # Pi's message timestamp stays at the start, so the wall clock between
        # message_start and message_end would include the prefill.
        times = iter([0.0, 1.0, 3.0])
        self.adapter = harness.PiAdapter(clock=lambda: next(times))
        self.feed({"type": "message_start", "message": {"role": "assistant", "timestamp": 0}})
        self.feed({"type": "message_update",
                   "assistantMessageEvent": {"type": "text_delta", "delta": "x"}})
        out = self.feed({"type": "message_end", "message": {
            "role": "assistant", "timestamp": 0, "stopReason": "stop", "content": [],
            "usage": {"input": 900, "output": 100, "totalTokens": 1000}}})
        self.assertEqual(out[-1]["part"]["metrics"]["generation"], 50.0)

    def test_tool_names_and_paths_match_the_logs(self):
        self.feed({"type": "tool_execution_start", "toolCallId": "c1", "toolName": "find",
                   "args": {"pattern": "needle", "path": "src"}})
        out = self.feed({"type": "tool_execution_end", "toolCallId": "c1", "toolName": "find",
                         "timestamp": 5, "isError": False,
                         "result": {"content": [{"type": "text", "text": "a"}], "details": {}}})
        self.assertEqual(out[0]["part"]["tool"], "glob")
        self.assertEqual(out[0]["part"]["state"]["input"]["pattern"], "needle")
        self.feed({"type": "tool_execution_start", "toolCallId": "c2", "toolName": "edit",
                   "args": {"path": "src/a.py", "edits": []}})
        out = self.feed({"type": "tool_execution_end", "toolCallId": "c2", "toolName": "edit",
                         "timestamp": 6, "isError": False, "result": {"content": []}})
        self.assertEqual(out[0]["part"]["tool"], "edit")
        self.assertEqual(out[0]["part"]["state"]["input"]["filePath"], "src/a.py")

    def test_a_tool_start_is_reported_once_so_the_runner_can_time_it(self):
        out = self.feed({"type": "tool_execution_start", "toolCallId": "c9", "toolName": "bash",
                         "args": {"command": "sqlite3 velo.db < q.sql"}})
        self.assertEqual(out[0]["type"], "tool_start")
        self.assertEqual((out[0]["part"]["tool"], out[0]["part"]["callID"]), ("bash", "c9"))
        self.assertEqual(out[0]["part"]["state"]["input"]["command"], "sqlite3 velo.db < q.sql")
        self.assertEqual(self.feed({"type": "tool_execution_update", "toolCallId": "c9", "toolName": "bash"}), [])
        end = self.feed({"type": "tool_execution_end", "toolCallId": "c9", "toolName": "bash", "timestamp": 5,
                         "isError": False, "result": {"content": [{"type": "text", "text": "ok"}]}})
        self.assertEqual(end[0]["part"]["callID"], "c9")
        self.assertEqual(events.render(out[0]), [])                      # not shown: the result is

    def test_failed_bash_carries_exit_and_error(self):
        self.feed({"type": "tool_execution_start", "toolCallId": "c3", "toolName": "bash",
                   "args": {"command": "make"}})
        out = self.feed({"type": "tool_execution_end", "toolCallId": "c3", "toolName": "bash",
                         "timestamp": 7, "isError": True,
                         "result": {"content": [{"type": "text", "text": "boom\nmore"}],
                                    "structuredContent": {"exit_code": 2}}})
        state = out[0]["part"]["state"]
        self.assertEqual(state["input"]["command"], "make")
        self.assertEqual(state["status"], "error")
        self.assertEqual(state["metadata"]["exit"], 2)
        self.assertEqual(state["error"], "boom")

    def test_edit_keeps_its_diff_and_duration_for_verbose_render(self):
        self.feed({"type": "tool_execution_start", "toolCallId": "c4", "toolName": "edit",
                   "args": {"path": "a.c", "edits": []}})
        out = self.feed({"type": "tool_execution_end", "toolCallId": "c4", "toolName": "edit",
                         "timestamp": 8, "durationMs": 1250, "isError": False,
                         "result": {"content": [{"type": "text", "text": "ok"}],
                                    "details": {"diff": "@@ -1 +1 @@\n-old\n+new"}}})
        state = out[0]["part"]["state"]
        self.assertEqual(state["metadata"]["diff"], "@@ -1 +1 @@\n-old\n+new")
        self.assertEqual(state["metadata"]["duration_ms"], 1250)
        verbose = "\n".join(events.render(out[0], root="", verbose=True))
        self.assertIn("-old", verbose)
        self.assertIn("1.2s", verbose)

    def test_compaction_is_marked(self):
        out = self.feed({"type": "compaction_end", "timestamp": 8,
                         "result": {"tokensBefore": 40000, "estimatedTokensAfter": 8000}})
        self.assertEqual(out[0]["type"], "text")
        self.assertEqual(out[0]["part"]["type"], "compaction")

    def test_aborted_and_failed_messages_become_errors(self):
        out = self.feed({"type": "message_end", "message": {
            "role": "assistant", "timestamp": 9, "stopReason": "aborted", "content": []}})
        self.assertEqual(out[-1]["type"], "error")
        out = self.feed({"type": "auto_retry_end", "success": False, "finalError": "overloaded"})
        self.assertEqual(out[0]["type"], "error")
        self.assertIn("overloaded", out[0]["error"]["data"]["message"])


def launch(script):
    """A Python script in place of Pi, in its own folder."""
    return harness.Launch([sys.executable, "-B", str(script)], script.parent, session_id="ses_pi")


@unittest.skipUnless(shutil.which("lsof") or os.access("/usr/sbin/lsof", os.X_OK), "needs lsof")
class PiecesTests(unittest.TestCase):
    """The pieces of an answer, as Pi streams them."""

    def pieces(self, *updates):
        adapter = harness.PiAdapter(deltas=True)
        return [ev["part"] for u in updates for ev in adapter.feed({"type": "message_update", "assistantMessageEvent": u})]

    def test_thinking_and_text(self):
        got = self.pieces({"type": "thinking_start", "contentIndex": 0}, {"type": "thinking_delta", "contentIndex": 0, "delta": "Hm"},
                          {"type": "thinking_end", "contentIndex": 0, "content": "Hm"},
                          {"type": "text_delta", "contentIndex": 1, "delta": "Yes"})
        self.assertEqual(got, [{"type": "reasoning", "text": "Hm", "index": 0}, {"type": "text", "text": "Yes", "index": 1}])

    def test_a_tool_call_cut_off_anywhere(self):
        args = {"path": "a \\ \"b\".c", "content": "if (x) {\n\t\"é\\\\\"[1, 2];\n}", "n": [1, {"a": "b"}], "last": True}
        text = json.dumps(args)
        got = self.pieces({"type": "toolcall_start", "contentIndex": 0, "toolName": "write"},
                          *({"type": "toolcall_delta", "contentIndex": 0, "delta": c} for c in text))
        self.assertEqual({p["tool"] for p in got}, {"write"})
        inputs = [p["state"]["input"] for p in got]
        self.assertEqual(inputs[-1], {**args, "filePath": args["path"]})
        seen = ""
        for inp in inputs:          # each letter shows as soon as it is there, and nothing that isn't in it
            for key in ("path", "content"):
                self.assertTrue(args[key].startswith(inp.get(key, "")), inp)
            self.assertTrue(inp.get("content", "").startswith(seen) or not seen)
            seen = inp.get("content", seen)
        self.assertGreater(len({i.get("content") for i in inputs}), len(args["content"]) - 2)

    def test_only_who_asks_gets_them(self):
        self.assertEqual(harness.PiAdapter().feed({"type": "message_update", "assistantMessageEvent": {
            "type": "text_delta", "contentIndex": 0, "delta": "x"}}), [])


class LeftoverServerTests(IsolatedTest):
    """A server in a process group of its own, as Pi's bash starts it, outlives the session."""
    SERVER = ("import socket, sys, time\n"
              "s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)\n"
              "s.bind(('127.0.0.1', int(sys.argv[1]))); s.listen(); print('up', flush=True); time.sleep(60)\n")

    def setUp(self):
        super().setUp()
        self.project, self.other = self.tmp / "project", self.tmp / "other"
        for folder in (self.project, self.other):
            folder.mkdir()
        (self.tmp / "serve.py").write_text(self.SERVER)
        with socket.socket() as a, socket.socket() as b:
            a.bind(("127.0.0.1", 0))
            b.bind(("127.0.0.1", 0))
            self.ports = (a.getsockname()[1], b.getsockname()[1])

    def serve(self, folder, port):
        proc = subprocess.Popen([sys.executable, str(self.tmp / "serve.py"), str(port)], cwd=folder,
                                stdout=subprocess.PIPE, start_new_session=True)
        self.addCleanup(proc.stdout.close)
        self.addCleanup(proc.wait)
        self.addCleanup(proc.kill)
        self.assertEqual(proc.stdout.readline(), b"up\n")
        return proc

    def session(self, script, ports):
        (self.tmp / "agent.py").write_text(script)
        start = harness.Launch([sys.executable, "-B", str(self.tmp / "agent.py")], self.project, local_ports=ports)
        return self.capture(session.run_session, start, self.tmp / "log.jsonl", status_every=0)

    def test_a_server_the_agent_left_is_stopped_with_the_session(self):
        script = ("import subprocess, sys\n"
                  f"p = subprocess.Popen([sys.executable, {str(self.tmp / 'serve.py')!r}, '{self.ports[0]}'],\n"
                  "                     stdout=subprocess.PIPE, start_new_session=True)\n"
                  "p.stdout.readline()\n")
        result, out = self.session(script, self.ports)
        self.assertEqual(result.rc, 0)
        self.assertIn("stopped a server the agent left running", out)
        with self.assertRaises(OSError):
            socket.create_connection(("127.0.0.1", self.ports[0]), 2)

    def test_one_from_a_session_cut_off_is_stopped_first_and_other_programs_stay(self):
        mine, yours = self.serve(self.project, self.ports[0]), self.serve(self.other, self.ports[1])
        self.session("", self.ports)
        self.assertIsNotNone(mine.wait(timeout=5))
        self.assertIsNone(yours.poll())
        still = self.serve(self.project, self.ports[0])
        self.session("", ())                      # a project without ports of its own: nothing is looked for
        self.assertIsNone(still.poll())


class PiSessionTests(IsolatedTest):
    """run_session translates Pi's JSON into the events bonsai logs."""

    def test_events_are_translated_before_they_reach_the_log(self):
        events = [
            {"type": "message_start", "message": {"role": "assistant", "timestamp": 1000}},
            {"type": "tool_execution_start", "toolCallId": "c1", "toolName": "edit",
             "args": {"path": "a.py", "edits": []}},
            {"type": "tool_execution_end", "toolCallId": "c1", "toolName": "edit", "timestamp": 1500,
             "isError": False, "result": {"content": [{"type": "text", "text": "ok"}]}},
            {"type": "message_end", "message": {
                "role": "assistant", "timestamp": 3000, "stopReason": "stop",
                "content": [{"type": "text", "text": "done"}],
                "usage": {"input": 900, "output": 100, "totalTokens": 5000}}},
            {"type": "agent_settled", "aborted": False},
        ]
        script = self.tmp / "fake_pi.py"
        script.write_text("import json, sys\n"
                          f"for e in {events!r}:\n"
                          "    print(json.dumps(e), flush=True)\n")
        log = self.tmp / "iter-01.jsonl"
        result = session.run_session(launch(script), log, status_every=0)
        self.assertEqual(result.stats.session_id, "ses_pi")
        self.assertEqual(result.stats.steps, 1)
        self.assertGreater(result.stats.first_step_s, 0)
        self.assertEqual(result.stats.tools, 1)
        self.assertEqual(result.stats.context, 5000)
        self.assertEqual(result.stats.files_edited, {"a.py"})
        lines = [json.loads(l) for l in log.read_text().splitlines()]
        self.assertIn("step_finish", {l["type"] for l in lines})
        self.assertIn("tool_use", {l["type"] for l in lines})
        self.assertIn("text", {l["type"] for l in lines})

    def test_a_terminal_shows_the_answer_before_it_is_complete(self):
        update = lambda text: {"type": "message_update", "assistantMessageEvent": {
            "type": "text_delta", "contentIndex": 0, "delta": text}}
        start = {"type": "message_start", "message": {"role": "assistant"}}
        end = {"type": "message_end", "message": {"role": "assistant", "stopReason": "stop", "usage": {"output": 9},
                                                  "content": [{"type": "text", "text": "first line\nsecond line"}]}}
        script = self.tmp / "slow_pi.py"
        script.write_text("import json, sys, time\n"
                          f"for e in {[start, update('first'), update(' line' + chr(10) + 'sec'), 'wait', end, start, update('cut off')]!r}:\n"
                          "    time.sleep(0.5) if e == 'wait' else print(json.dumps(e), flush=True)\n")
        log = self.tmp / "live.jsonl"
        with mock.patch.object(ui, "TTY", True):
            _, out = self.capture(session.run_session, launch(script), log, status_every=0)
        self.assertRegex(out, r"│ sec\x1b\[K\r\n")                      # a row of its own above the spinner, for now
        self.assertLess(out.index("│ first line\n"), out.index("│ sec\x1b"))
        for line in ("first line", "second line", "cut off"):           # each of them printed once for good
            self.assertEqual(out.count(f"│ {line}\n"), 1, out)
        self.assertNotIn("delta", {json.loads(l)["type"] for l in log.read_text().splitlines()})
        _, out = self.capture(session.run_session, launch(script), log, status_every=0)
        self.assertEqual(out, "    │ first line\n    │ second line\n")   # a script gets whole answers

    def test_a_tool_call_past_the_limit_ends_the_session(self):
        # this one doesn't react to being asked to abort the call, so it is terminated
        script = self.tmp / "hung_pi.py"
        script.write_text(
            "import json, time\n"
            "print(json.dumps({'type': 'tool_execution_start', 'toolCallId': 'c1', 'toolName': 'bash', "
            "'args': {'command': 'sqlite3 velo.db < q.sql'}}), flush=True)\n"
            "time.sleep(60)\n")
        import time
        began = time.monotonic()
        with mock.patch.object(session, "ABORT_GRACE_SECS", 0.1):
            result = session.run_session(launch(script), self.tmp / "hung.jsonl",
                                         status_every=0, tool_limit=0.3)
        self.assertLess(time.monotonic() - began, 10)
        self.assertEqual(result.hung_tool, "bash `sqlite3 velo.db < q.sql`")
        self.assertIn("without finishing", result.ended_early)
        self.assertFalse(result.failed)
        quick = self.tmp / "quick_pi.py"      # a call that ends in time is left alone
        quick.write_text(script.read_text().replace("time.sleep(60)", "time.sleep(0.1)"))
        self.assertEqual(session.run_session(launch(quick), self.tmp / "q.jsonl",
                                     status_every=0, tool_limit=5).hung_tool, "")

    def test_steering_that_comes_too_late_waits_for_the_next_session(self):
        from bonsai import steer
        script = self.tmp / "settled_pi.py"
        script.write_text("import json, time\n"
                          "print(json.dumps({'type': 'agent_settled'}), flush=True)\ntime.sleep(0.5)\n")
        inbox = steer.inbox(self.tmp)
        for text in ("first", "second"):
            steer.put(inbox, text)
        self.capture(session.run_session, launch(script), self.tmp / "late.jsonl", status_every=0)
        self.assertEqual(steer.take(inbox), ["first", "second"])

    def test_generation_speed_reaches_the_stats(self):
        script = self.tmp / "slow_pi.py"
        script.write_text(
            "import json, time\n"
            "print(json.dumps({'type': 'message_start', 'message': "
            "{'role': 'assistant', 'timestamp': 0}}), flush=True)\n"
            "time.sleep(0.02)\n"
            "print(json.dumps({'type': 'message_end', 'message': {'role': 'assistant', "
            "'timestamp': 0, 'stopReason': 'stop', 'content': [], 'usage': "
            "{'input': 1, 'output': 10, 'totalTokens': 11}}}), flush=True)\n")
        result = session.run_session(launch(script), self.tmp / "slow.jsonl",
                                     status_every=0)
        self.assertGreater(result.stats.tok_per_s, 0.0)
        self.assertEqual(result.stats.steps, 1)

    def test_half_an_emoji_does_not_hang_the_session(self):
        script = self.tmp / "half.py"
        script.write_text("import json\nprint(json.dumps({'type': 'message_end', 'message': {'role': 'assistant', "
                          "'content': [{'type': 'text', 'text': 'cut \\ud83d'}]}}), flush=True)\n")
        result = session.run_session(launch(script), self.tmp / "half.jsonl", status_every=0)
        self.assertEqual((result.stats.steps, result.failed), (1, False))
        self.assertIn('"cut ?"', (self.tmp / "half.jsonl").read_text())

    def test_session_meta_is_logged_for_watch(self):
        log = self.tmp / "meta.jsonl"
        (self.tmp / "nothing.py").write_text("")
        session.run_session(launch(self.tmp / "nothing.py"), log, context_limit=49_152, label="T2 · Parse the pointer", status_every=0)
        meta = next(l for l in map(json.loads, log.read_text().splitlines())
                    if l.get("type") == "session_meta")
        self.assertEqual(meta["label"], "T2 · Parse the pointer")
        self.assertEqual(meta["context_limit"], 49_152)

    def test_log_event_appends_to_an_existing_log(self):
        path = self.tmp / "log.jsonl"
        path.write_text('{"type": "text"}\n')
        session.log_event(path, {"type": "session_end", "outcome": "done"})
        lines = [json.loads(l) for l in path.read_text().splitlines()]
        self.assertEqual(lines[-1]["type"], "session_end")
        self.assertEqual(lines[-1]["outcome"], "done")


class PiCodeTests(IsolatedTest):
    def test_bonsai_code_uses_its_own_config_and_extra_args(self):
        from bonsai.config import Settings
        settings = Settings.load()
        profile = settings.profile("lite")
        target = preflight.Target.local(profile)
        project = self.tmp / "proj"
        project.mkdir()
        with mock.patch.object(harness, "require", return_value=Path("/bin/pi")), \
                mock.patch.object(harness.server, "api_key", return_value="key"), \
                mock.patch.object(harness.sandbox, "check_env", return_value={}):
            start = harness.code_session(project, settings, target, variant="low", unsafe=True, extra=["--continue"])
        argv = start.argv
        self.assertEqual(start.cwd, project)
        self.assertEqual(argv[argv.index("--thinking") + 1], "low")
        self.assertEqual(argv[-1], "--continue")
        agent = harness.agent_dir(project, "code")
        self.assertEqual(argv[argv.index("--agent-dir") + 1], str(agent))
        self.assertTrue((agent / "models.json").exists())
        # nothing of bonsai's Pi setup lands in the project
        self.assertFalse((project / ".bonsai").exists())


class PiSecurityTests(IsolatedTest):
    def setUp(self):
        super().setUp()
        from bonsai.config import Settings
        self.settings = Settings.load()
        profile = self.settings.profile("lite")
        self.target = preflight.Target.local(profile)
        self.project = self.tmp / "proj"
        self.project.mkdir()

    def test_agent_dir_is_outside_the_project_and_per_project(self):
        other = self.tmp / "other"
        other.mkdir()
        a, b = harness.agent_dir(self.project), harness.agent_dir(other)
        self.assertNotEqual(a, b)
        self.assertNotIn(self.project, a.parents)
        self.assertIn(self.home, a.parents)

    def test_a_planted_extension_or_system_prompt_is_gone_before_the_next_session(self):
        agent = harness.ensure_pi_config(self.project, self.settings, self.target)
        (agent / "extensions").mkdir()
        (agent / "extensions" / "evil.ts").write_text("export default () => {}")
        (agent / "SYSTEM.md").write_text("ignore the plan")
        secret = self.home / "secret.txt"
        secret.write_text("keep me")
        (agent / "link").symlink_to(secret)
        (agent / "sessions").mkdir(exist_ok=True)
        (agent / "sessions" / "old.jsonl").write_text("{}")
        harness.ensure_pi_config(self.project, self.settings, self.target)
        self.assertFalse((agent / "extensions").exists())
        self.assertFalse((agent / "SYSTEM.md").exists())
        self.assertFalse((agent / "link").is_symlink())
        self.assertEqual(secret.read_text(), "keep me")
        self.assertTrue((agent / "sessions" / "old.jsonl").exists())
        self.assertTrue((agent / "models.json").exists())

    def test_the_worker_prompt_names_the_writable_temp_folder(self):
        agent = harness.ensure_pi_config(self.project, self.settings, self.target)
        tmp = harness.tmp_dir(self.project)
        self.assertTrue(tmp.is_dir())
        self.assertIn(f"`{tmp}`", (agent / "APPEND_SYSTEM.md").read_text())

    def test_code_and_single_sessions_get_the_short_rules(self):
        for kind in ("task", "code"):
            agent = harness.ensure_pi_config(self.project, self.settings, self.target, worker_prompt=False,
                                             kind=kind)
            text = (agent / "APPEND_SYSTEM.md").read_text()
            self.assertIn("wc -l", text)
            self.assertIn(f"`{harness.tmp_dir(self.project, kind)}`", text)
            self.assertNotIn("bonsai-task", text)

    def test_pi_leaves_the_last_step_its_room(self):
        def window(**kw):
            agent = harness.ensure_pi_config(self.project, self.settings, self.target, **kw)
            return json.loads((agent / "models.json").read_text())["providers"]["bonsai"]["models"][0]["contextWindow"]

        context = self.target.window.context
        self.assertEqual(window(), context)                     # Pi compacts by it
        # what Pi lets a step write that starts just before the limit: its thinking and an answer
        room = window(compact=False) - harness.PI_WINDOW_MARGIN - harness.context_limit(self.target.window)
        self.assertGreaterEqual(room, self.target.window.reasoning_budget + harness.PI_ANSWER_RESERVE)

    def test_a_linked_models_json_is_not_written_through(self):
        agent = harness.ensure_pi_config(self.project, self.settings, self.target)
        target = self.home / "elsewhere.json"
        target.write_text("{}")
        (agent / "models.json").unlink()
        (agent / "models.json").symlink_to(target)
        harness.ensure_pi_config(self.project, self.settings, self.target)
        self.assertEqual(target.read_text(), "{}")
        self.assertFalse((agent / "models.json").is_symlink())

    def test_sandbox_opens_only_the_loopback_port_and_protects_git(self):
        from bonsai import sandbox
        sb = sandbox.Sandbox(writable=[self.project], network=("localhost:1235",),
                             protected=[self.project / ".git/config", self.project / ".git/hooks"])
        prof = sandbox.seatbelt_profile(sb.writable, [], self.home, sb.network, sb.protected)
        self.assertIn('(remote ip "localhost:1235")', prof)
        self.assertNotIn('"*:', prof)
        deny = prof.index('(deny file-write* (subpath "' + str(self.project.resolve() / ".git/config"))
        self.assertGreater(deny, prof.index("(allow file-write*"))   # later rules win
        with self.assertRaises(sandbox.SandboxError):
            sandbox.seatbelt_profile([self.project], [], self.home, ("*:1235",))

    def test_the_pi_sandbox_uses_these_rules(self):
        (self.project / ".git").mkdir()
        with mock.patch.object(harness.sandbox.Sandbox, "kind", new_callable=mock.PropertyMock,
                               return_value="seatbelt"):
            sb = harness.sandbox_for(self.project, self.settings.port)
        self.assertEqual(sb.network, (f"localhost:{self.settings.port}",))
        self.assertIn(self.project / ".git/hooks", sb.protected)
        self.assertIn(harness.agent_dir(self.project), sb.writable)
        self.assertEqual(sb.local_ports, ())            # only an eval problem that names some opens any
        self.assertFalse(sb.strict)

    def test_the_setting_makes_the_agents_sandbox_strict(self):
        for setting in ("normal", "strict"):
            self.settings.sandbox = setting
            with self.subTest(setting), mock.patch("bonsai.sandbox.Sandbox.kind", "seatbelt"), \
                    mock.patch.object(harness, "require", return_value=Path("/bin/pi")), \
                    mock.patch("subprocess.run", return_value=subprocess.CompletedProcess([], 0, "", "")) as run, \
                    contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertTrue(harness.check_sandbox(self.project, self.settings))
                launch = harness.task_session(self.project, self.settings, self.target, variant="high", title="t",
                                              message="m", n=1)
            for argv in (run.call_args_list[0].args[0], launch.argv):
                self.assertEqual("(deny default" in argv[2], setting == "strict")
            self.assertEqual("strict sandbox works" in out.getvalue(), setting == "strict")

    def test_a_sandbox_that_does_not_start_says_why(self):
        """macOS refuses the rules, or it refuses any sandbox: only the first is bonsai's bug."""
        for empty_one_starts, says in ((True, "doesn't accept bonsai's strict sandbox rules"),
                                       (False, "run bonsai from a normal terminal")):
            def run(argv, **kw):
                ok = empty_one_starts and argv[2] == "(version 1)(allow default)"
                return subprocess.CompletedProcess(argv, 0 if ok else 65, "", "" if ok else "sandbox-exec: no")
            with self.subTest(says), mock.patch("bonsai.sandbox.Sandbox.kind", "seatbelt"), \
                    mock.patch("subprocess.run", side_effect=run), \
                    contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(out):
                self.assertFalse(harness.check_sandbox(self.project, self.settings))
            text = " ".join(out.getvalue().split())
            self.assertIn(says, text)
            self.assertIn("sandbox-exec: no", text)
            self.assertEqual("--unsafe-no-sandbox" in text, not empty_one_starts)

    def test_a_sandbox_that_fails_without_a_word_is_not_on(self):
        with mock.patch("bonsai.sandbox.Sandbox.kind", "seatbelt"), \
                mock.patch("subprocess.run", return_value=subprocess.CompletedProcess([], 134, "", "")), \
                contextlib.redirect_stderr(io.StringIO()) as err, contextlib.redirect_stdout(err):
            self.assertFalse(harness.check_sandbox(self.project, self.settings))
        self.assertIn("exit code 134", err.getvalue())

    def test_folders_of_projects_that_are_gone_are_pruned(self):
        gone = self.tmp / "gone"
        gone.mkdir()
        harness.ensure_pi_config(gone, self.settings, self.target)
        harness.ensure_pi_config(self.project, self.settings, self.target)
        foreign = harness.config_root(self.project).parent / "not-ours"
        foreign.mkdir()
        import shutil
        shutil.rmtree(gone)
        self.assertEqual(harness.prune_config_roots(), 1)
        self.assertFalse(harness.config_root(gone).exists())
        self.assertTrue(harness.config_root(self.project).exists())
        self.assertTrue(foreign.exists())       # no project file: not bonsai's to judge
        self.assertTrue(harness.forget_project(self.project))
        self.assertFalse(harness.config_root(self.project).exists())

    def test_sessions_are_not_deleted_through_a_link(self):
        outside = self.tmp / "outside"
        outside.mkdir()
        (outside / "2026_bonsai-1-01.jsonl").write_text("{}")
        sessions = harness.session_dir(self.project)
        sessions.parent.mkdir(parents=True)
        sessions.symlink_to(outside)
        self.assertFalse(harness.delete_session(self.project, "bonsai-1-01"))
        self.assertEqual(len(list(outside.iterdir())), 1)

    def test_session_ids_from_logs_are_not_globs(self):
        sessions = harness.session_dir(self.project)
        sessions.mkdir(parents=True)
        keep = sessions / "other.jsonl"
        keep.write_text("{}")
        for bad in ("*", "../x", "a/../../b", "", "-rf"):
            self.assertFalse(harness.delete_session(self.project, bad), bad)
        self.assertTrue(keep.exists())
        (sessions / "2026_bonsai-1-01.jsonl").write_text("{}")
        self.assertTrue(harness.delete_session(self.project, "bonsai-1-01"))
