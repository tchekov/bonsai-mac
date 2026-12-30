"""The answer that the model is writing right now, for `bonsai watch -v` in another terminal.

The log gets an answer when it is complete, which can take minutes. Until then its pieces are in a
small file next to what the run noted about itself (runners.py), so in no project and no git
repository. Its first line says which log the answer will be in and after which byte. The run deletes
the file as soon as the log has the answer.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from . import events, harness, runners

WRITE_SECS = 0.5        # how often the pieces that came since are written


class Writer:
    """Keeps the file of this process's run up to date. feed() gets every event of Pi, after what
    belongs in the log was logged."""

    def __init__(self, log: Path):
        self._log, self._path = log, runners.text_file()
        self._file = None
        self._new: list[dict] = []
        self._written = 0.0

    def feed(self, ev: dict) -> None:
        if self._path is None:
            return
        try:
            if ev.get("type") == "message_update":
                self._add(ev.get("assistantMessageEvent") or {})
            elif ev.get("type") in ("message_start", "message_end"):
                self.clear()
        except Exception:       # whatever it is: a run must not end because nobody could watch it
            self.clear()
            self._path = None

    def _add(self, piece: dict) -> None:
        if piece.get("type") not in ("text_delta", "thinking_delta", "toolcall_start", "toolcall_delta"):
            return
        piece = {k: piece[k] for k in ("type", "contentIndex", "toolName", "delta") if piece.get(k) is not None}
        last = self._new[-1] if self._new else {}
        if (last.get("type"), last.get("contentIndex")) == (piece["type"], piece.get("contentIndex")):
            last["delta"] = last.get("delta", "") + piece.get("delta", "")
        else:
            self._new.append(piece)
        if time.monotonic() - self._written < WRITE_SECS:
            return
        self._written = time.monotonic()
        lines, self._new = self._new, []
        if self._file is None:
            lines.insert(0, {"log": self._log.name, "after": self._log.stat().st_size})
            self._file = open(self._path, "w", encoding="utf-8")
        self._file.write("".join(json.dumps(line) + "\n" for line in lines))
        self._file.flush()

    def clear(self) -> None:
        """The answer is complete, or there will be no more of it."""
        self._new = []
        file, self._file = self._file, None
        if file is None:
            return
        try:
            file.close()
        except OSError:         # a full disk: what is left in its buffer can't be written either
            pass
        try:
            self._path.unlink()
        except OSError:
            pass


class Reader:
    """Reads the file of another process's run, for one session (one log)."""

    def __init__(self, log: Path):
        self._log = log
        self._head, self._seen, self._adapter = "", 0, harness.PiAdapter(deltas=True)

    def new(self, pid: int, pos: int) -> list[dict]:
        """The "delta" events since the last call. `pos`: so far the log has been shown. An answer
        that the log has by now, or that comes after something not shown yet, gives none."""
        try:
            lines = runners.text_file(pid).read_text(encoding="utf-8", errors="replace").split("\n")[:-1]
            if not lines:
                return []
            head = json.loads(lines[0])
            if head["log"] != self._log.name or head["after"] > pos:
                return []
            # status lines are logged at any time, everything else after the answer
            if any(ev["type"] != "status" for ev in events.new_events(self._log, head["after"])[0]):
                return []
            if lines[0] != self._head:
                self._head, self._seen, self._adapter = lines[0], 1, harness.PiAdapter(deltas=True)
            pieces, self._seen = [json.loads(line) for line in lines[self._seen:]], len(lines)
        except (OSError, ValueError, KeyError, TypeError):
            return []
        return [ev for piece in pieces
                for ev in self._adapter.feed({"type": "message_update", "assistantMessageEvent": piece})]
