"""The unfinished answer that a run keeps for `bonsai watch -v` (livetext.py)."""
import json
import os
import sys
import unittest
from unittest import mock

from helpers import IsolatedTest

from bonsai import events, harness, livetext, runners, session, ui, watch
from bonsai.config import Settings

THOUGHT = "\n".join(f"thought {i}" for i in range(9))
START = {"type": "message_start", "message": {"role": "assistant"}}


def piece(kind, text, index=0, **more):
    return {"type": "message_update", "assistantMessageEvent": {
        "type": kind, "contentIndex": index, "delta": text, **more}, "message": {"content": "all of it so far"}}


def end(thinking="", text=""):
    return {"type": "message_end", "message": {"role": "assistant", "stopReason": "stop", "usage": {"output": 9}, "content": [
        *([{"type": "thinking", "thinking": thinking}] if thinking else []),
        *([{"type": "text", "text": text}] if text else [])]}}


class LiveTextTest(IsolatedTest):
    """A run of this process, whose events are fed by hand."""

    def setUp(self):
        super().setUp()
        self.project = self.tmp / "project"
        self.log = self.project / ".bonsai/logs/iter-01.jsonl"
        self.log.parent.mkdir(parents=True)
        self.addCleanup(runners.unregister)
        self.run_ = runners.register(self.project, local=False)
        patch = mock.patch.object(livetext, "WRITE_SECS", 0)
        patch.start()
        self.addCleanup(patch.stop)
        self.adapter, self.writer = harness.PiAdapter(), livetext.Writer(self.log)
        self.addCleanup(self.writer.clear)
        self.record({"type": "session_meta", "label": "T1 · Parse it"})

    def record(self, *evs):
        with open(self.log, "a") as fh:
            fh.writelines(json.dumps(ev) + "\n" for ev in evs)

    def feed(self, *evs):
        for ev in evs:
            self.record(*self.adapter.feed(ev))
            self.writer.feed(ev)

    def size(self):
        return self.log.stat().st_size


class FileTests(LiveTextTest):
    def new(self, reader, pos=None):
        return "".join(ev["part"]["text"] for ev in reader.new(os.getpid(), self.size() if pos is None else pos))

    def test_it_is_there_while_the_model_writes_and_never_in_the_project(self):
        path = runners.text_file()
        self.feed(START, piece("thinking_delta", "Hm"))
        self.assertTrue(path.exists())
        self.assertNotIn(self.project, path.parents)
        self.assertNotIn("all of it so far", path.read_text())      # Pi repeats the whole message with each piece
        self.feed(end("Hm"))
        self.assertFalse(path.exists())
        self.feed(START, piece("text_delta", "Yes"))
        runners.unregister()
        self.assertEqual(list(runners.runners_dir().iterdir()), [])

    def test_a_reader_from_the_start_and_one_that_joins(self):
        first = livetext.Reader(self.log)
        self.feed(START, piece("thinking_delta", "one "))
        self.assertEqual(self.new(first), "one ")
        self.record({"type": "status", "text": "⏱ 10m00s"})         # comes in the middle
        self.feed(piece("thinking_delta", "two \ud83c\udf33 "), piece("thinking_delta", "three"))
        self.assertEqual(self.new(first), "two 🌳 three")
        self.assertEqual(self.new(first), "")
        self.assertEqual(self.new(livetext.Reader(self.log)), "one two 🌳 three")
        self.feed(end("one two three"), START, piece("thinking_delta", "next"))
        self.assertEqual(self.new(first), "next")

    def test_only_what_comes_next(self):
        self.feed(START, piece("thinking_delta", "old"))
        kept = runners.text_file().read_text()
        before = self.size()
        self.feed(end("old"))
        runners.text_file().write_text(kept)                        # the run was about to delete it
        self.assertEqual(self.new(livetext.Reader(self.log)), "")
        self.feed(START, piece("text_delta", "new"))
        reader = livetext.Reader(self.log)
        self.assertEqual(self.new(reader, before), "")              # the thought before it wasn't shown yet
        self.assertEqual(self.new(reader), "new")
        self.assertEqual(self.new(livetext.Reader(self.log.with_name("iter-02.jsonl"))), "")
        for broken in ("", "{", "[]\n", '{"log": 1}\n', "\x00\n", '{"log": "iter-01.jsonl", "after": "x"}\n'):
            runners.text_file().write_text(broken)
            self.assertEqual(self.new(livetext.Reader(self.log)), "")

    def test_pieces_are_written_together(self):
        with mock.patch.object(livetext, "WRITE_SECS", 60):
            writer = livetext.Writer(self.log)
            self.addCleanup(writer.clear)
            for word in ("a ", "b ", "c "):
                writer.feed(piece("text_delta", word))
            self.assertEqual(len(runners.text_file().read_text().splitlines()), 2)
            writer._written = 0
            writer.feed(piece("text_delta", "d"))
        self.assertEqual(len(runners.text_file().read_text().splitlines()), 3)
        self.assertEqual(self.new(livetext.Reader(self.log)), "a b c d")

    def test_a_file_that_the_model_writes(self):
        text = json.dumps({"path": "a.c", "content": "int x;\nint y;"})
        self.feed(START, piece("toolcall_start", "", toolName="write"), *(piece("toolcall_delta", c) for c in text))
        got = livetext.Reader(self.log).new(os.getpid(), self.size())
        self.assertEqual(got[-1]["part"]["tool"], "write")
        self.assertEqual(got[-1]["part"]["state"]["input"]["content"], "int x;\nint y;")

    def test_the_file_of_a_killed_run_is_deleted(self):
        pid = 999999999
        (runners.runners_dir() / f"{pid}.json").write_text(json.dumps({"project": str(self.project), "pid": pid}))
        runners.text_file(pid).write_text("half a thought")
        self.assertEqual(runners.running_tasks(), [])
        self.assertEqual([p.name for p in runners.runners_dir().iterdir()], [f"{os.getpid()}.json"])

    def test_without_a_run_nothing_is_written(self):
        runners.unregister()
        writer = livetext.Writer(self.log)
        writer.feed(piece("text_delta", "x"))
        self.assertEqual(list(runners.runners_dir().iterdir()), [])


class WatchTests(LiveTextTest):
    def watch(self, *moments, **how):
        """What `bonsai watch` prints while `moments` happen, one between two looks."""
        left = list(moments)
        self.above = []

        def sleep(_):
            self.above.append([ui.strip_ansi(r) for r in ui.Spinner._active.above])
            if left:
                left.pop(0)()
            else:
                runners.unregister()
        with mock.patch.object(ui, "TTY", True), mock.patch.object(ui.Spinner, "_draw"), \
                mock.patch.object(watch, "runner_of", lambda _: dict(runners._mine) or None), \
                mock.patch.object(watch.time, "sleep", sleep):
            _, out = self.capture(watch.watch, self.project, Settings.load(), **{"steps": True, **how})
        return ui.strip_ansi(out).replace("\r", "")

    def shown(self, out):
        return [l for l in out.splitlines() if l.startswith(("    ∴", "    │", "    $"))]

    def test_the_newest_words_show_and_the_end_is_as_in_the_log(self):
        for verbose in (False, True):
            self.log.write_text("")
            self.record({"type": "session_meta", "label": "T1 · Parse it"})
            self.feed(START, piece("thinking_delta", "thought 0\nthou"))        # it joins in the middle
            rest = THOUGHT[len("thought 0\nthou"):]
            out = self.watch(
                lambda: self.feed(piece("thinking_delta", rest[:30])),
                lambda: self.record({"type": "status", "text": "status line"}),
                lambda: self.feed(piece("thinking_delta", rest[30:]), piece("text_delta", "I have", 1)),
                lambda: self.feed(end(THOUGHT, "I have it.")),
                lambda: self.feed(START, {"type": "tool_execution_start", "toolCallId": "a", "toolName": "bash",
                                          "args": {"command": "make test"}}),
                lambda: self.feed({"type": "tool_execution_end", "toolCallId": "a", "toolName": "bash", "result": {}}),
                verbose=verbose)
            want = [l for lines in events.render_log(self.log, events.View(verbose=verbose))[0] for l in lines]
            self.assertEqual(self.shown(out), self.shown("\n".join(want)))
            self.assertEqual(out.count("status line"), 1)
            above = ["\n".join(rows) for rows in self.above]
            self.assertEqual(above[0], "")
            self.assertIn("∴ thou", above[1])
            self.assertIn("│ I have", above[3])
            self.assertEqual(above[4], "")
            self.assertIn("make test", above[5])
            self.assertEqual(above[6], "")
            runners.register(self.project, local=False)

    def test_an_answer_that_was_cut_off_is_kept(self):
        for last in ([{"type": "session_end", "outcome": "stopped"}], []):       # with nothing: bonsai was killed
            self.log.write_text("")
            self.record({"type": "session_meta", "label": "T1 · Parse it"})
            self.feed(START, piece("text_delta", "first\nsec"))
            out = self.watch(lambda: None, lambda: self.record(*last))
            self.assertEqual(self.shown(out), ["    │ first", "    │ sec"])
            runners.register(self.project, local=False)

    def test_a_script_gets_whole_answers(self):
        self.feed(START, piece("text_delta", "first\nsec"))
        with mock.patch.object(watch, "runner_of", side_effect=[self.run_, self.run_, None]), \
                mock.patch.object(watch.time, "sleep"):
            _, out = self.capture(watch.watch, self.project, Settings.load())
        self.assertNotIn("first", out)


class RunTests(LiveTextTest):
    """run_session writes the file, and goes on if it can't."""

    def session(self):
        evs = [START, piece("text_delta", "first"), piece("text_delta", " line"), end(text="first line"), START,
               piece("text_delta", "second"), end(text="second line"), {"type": "agent_settled"}]
        script = self.tmp / "pi.py"
        script.write_text(f"import json\nfor e in {evs!r}:\n    print(json.dumps(e), flush=True)\n")
        launch = harness.Launch(argv=[sys.executable, str(script)], env=dict(os.environ), cwd=self.project,
                                session_id="s", prompt="p")
        log = self.log.with_name("iter-02.jsonl")
        log.unlink(missing_ok=True)
        result, _ = self.capture(session.run_session, launch, log, status_every=0)
        self.assertFalse(result.failed)
        self.assertEqual(result.stats.steps, 2)
        self.assertEqual([ev["part"]["text"] for ev in events.read_log(log)[0] if ev["type"] == "text"],
                         ["first line", "second line"])

    def test_it_writes_and_cleans_up(self):
        seen = []
        real = livetext.Writer._add
        with mock.patch.object(livetext.Writer, "_add", lambda w, p: (real(w, p), seen.append(w._path.read_text()))):
            self.session()
        self.assertEqual(len(seen), 3)
        self.assertIn("first", seen[0])
        self.assertIn("second", seen[2])
        self.assertFalse(runners.text_file().exists())

    def test_a_failure_never_reaches_the_run(self):
        runners.text_file().mkdir()                 # can't be opened
        self.session()
        runners.text_file().rmdir()
        for error in (OSError(28, "No space left on device"), ValueError("a mistake"), RuntimeError("a mistake")):
            with mock.patch.object(livetext, "json", mock.Mock(dumps=mock.Mock(side_effect=error))):
                self.session()
            self.assertFalse(runners.text_file().exists())
        full = mock.Mock(flush=mock.Mock(side_effect=OSError(28, "No space left on device")),
                         close=mock.Mock(side_effect=OSError(28, "No space left on device")))
        with mock.patch.object(livetext, "open", mock.Mock(return_value=full), create=True):
            self.session()
        full.flush.assert_called_once()             # and it isn't tried again in this session


if __name__ == "__main__":
    unittest.main()
