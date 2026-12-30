"""One agent session: run Pi, show it live, end it when told to.

The task loop (task.py) and single-session eval runs run their sessions
through run_session(). It tees the events to a log, renders them
(events.View), keeps the statistics (events.Stats) and samples memory. Callers
decide when a session should end (`should_end`, `deadline`); ending one that way
is not a failure (RunResult.ended_early).
"""
from __future__ import annotations

import io
import json
import os
import queue
import re
import signal
import subprocess
import threading
import time
from collections.abc import Sequence
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass, field
from pathlib import Path

from . import events, harness, livetext, machine, runners, server, steer, summary, ui
from .config import Settings
from .plan import PlanError, ensure_dir, open_for_write, read_text_safe, whole_characters
from .proc import stop_listeners

MEMORY_SAMPLE_SECS = 15   # how often run_session reads memory and power (macOS: vm_stat, sysctl, ioreg, a few ms)
MEMORY_LOG_EVERY = 4      # every 4th reading (a minute) also goes to the session's memory log
NOTE_SECS = 2             # how often run_session notes what the model does, for `bonsai watch` in another terminal
STREAM_SECS = 0.1         # how often run_session shows what the model has written since
TIME_LIMIT = "the time limit was reached"
STOPPING = "stopping the agent (a few seconds)…"
EXIT_GRACE_SECS = 5       # Pi's time to exit once its output has ended
ABORT_GRACE_SECS = 5      # a session ended for a hung tool call: Pi's time to abort it before SIGTERM


def tool_limit(settings: Settings | None = None) -> float:
    """Seconds a single tool call may run before the session is ended ("tool_minutes" in
    config.json, default 10; 0 = no limit). Pi's bash has no timeout unless the model gives
    one, so a query that never ends held a session for the run's whole time limit
    (sqlite-reports, 2026-12-17: a recursive CTE whose next month was '2024--01')."""
    return float(max(0, settings.tool_minutes if settings else 10) * 60)


_CD = re.compile(r"""\s*cd\s+("/[^"]*"|'/[^']*'|/\S*)\s*(&&|;|\n)\s*""")


def running_text(part: dict, limit: int = 80) -> str:
    """'bash `sqlite3 velo.db < …`' for a tool call (its tool_start or tool_use part), one line.
    Without the `cd <full path> &&` that many commands start with: it can be longer than `limit`."""
    tool = part.get("tool") or "?"
    inp = (part.get("state") or {}).get("input") or {}
    if inp.get("command"):
        return f"{tool} `{ui.shorten(ui.safe(_CD.sub('', str(inp['command']), count=1)), limit)}`"
    detail = ui.strip_ansi(events.tool_summary(part)[0])
    return f"{tool} {ui.shorten(detail, limit)}".strip()


def status_interval(settings: Settings | None = None) -> float:
    """Seconds between status lines in a session; 0 = off.
    BONSAI_HEARTBEAT_SECS overrides "status_minutes" in config.json (default 10 minutes)."""
    env = os.environ.get("BONSAI_HEARTBEAT_SECS", "")
    if env.strip().isdigit():
        return float(env)
    return float((settings.status_minutes if settings else 10) * 60)


@dataclass
class RunResult:
    rc: int
    stats: events.Stats
    seconds: float
    stderr_tail: list = field(default_factory=list)
    interrupted: bool = False
    ended_early: str = ""     # why the runner ended the session itself (not a failure)
    hung_tool: str = ""       # the tool call that ran past `tool_limit` and ended it (running_text)

    @property
    def timed_out(self) -> bool:
        return self.ended_early == TIME_LIMIT

    @property
    def failed(self) -> bool:
        if self.ended_early or self.interrupted:
            return False
        return self.rc != 0 or (bool(self.stats.errors) and self.stats.steps == 0)


class _Agent:
    """Pi, running one session. Its events, in the shape events.py reads, are also written to the
    log with `record` before they reach the queue. With `deltas`, the queue also gets the pieces of an
    answer (harness.PiAdapter), which aren't logged. `text` gets them for `bonsai watch`."""

    def __init__(self, launch: harness.Launch, record, err, text: livetext.Writer, deltas: bool = False):
        self.events: queue.Queue = queue.Queue()        # None: there will be no more
        self._record, self._adapter = record, harness.PiAdapter(session_id=launch.session_id, deltas=deltas)
        self._text, self._stdin = text, threading.Lock()
        self._proc = subprocess.Popen(launch.argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err,
                                      text=True, encoding="utf-8", errors="replace", bufsize=1, env=launch.env,
                                      cwd=str(launch.cwd), start_new_session=True)
        self.send({"id": "prompt", "type": "prompt", "message": launch.prompt})
        self._reader = threading.Thread(target=self._read, daemon=True)
        self._reader.start()

    def _read(self) -> None:
        try:
            for line in self._proc.stdout:
                ev = events.parse(line)
                if ev is None:
                    continue
                if ev.get("type") == "agent_settled":
                    self.close()        # nothing more to send, so Pi exits
                ev = whole_characters(ev)
                for out in self._adapter.feed(ev):
                    if out["type"] != "delta":
                        self._record(out)
                    self.events.put(out)
                self._text.feed(ev)
        finally:
            self.events.put(None)       # or run_session would wait for ever
            self._text.clear()

    @property
    def now(self) -> tuple[str, float, int]:
        """What the model does right now (PiAdapter.now)."""
        return self._adapter.now

    def send(self, command: dict) -> bool:
        """Give Pi a command; False once it has settled or exited."""
        with self._stdin:
            try:
                self._proc.stdin.write(json.dumps(command, ensure_ascii=False) + "\n")
                self._proc.stdin.flush()
                return True
            except (OSError, ValueError):       # ValueError: closed
                return False

    def close(self) -> None:
        with self._stdin:
            try:
                self._proc.stdin.close()
            except OSError:
                pass

    def stop(self) -> None:
        """End Pi and what it runs: SIGTERM, and SIGKILL if that isn't enough."""
        for sig, wait in ((signal.SIGTERM, 5), (signal.SIGKILL, 2)):
            if self._proc.poll() is not None:
                return
            try:
                os.killpg(self._proc.pid, sig)
                self._proc.wait(timeout=wait)
            except (ProcessLookupError, PermissionError):
                return
            except subprocess.TimeoutExpired:
                pass

    def finish(self) -> int:
        """The exit code, once Pi is gone, one way or another."""
        self.close()
        try:
            self._proc.wait(timeout=EXIT_GRACE_SECS)
        except subprocess.TimeoutExpired:
            self.stop()
        rc = self._proc.wait()
        self._reader.join(timeout=2)
        if not self._reader.is_alive():
            self._proc.stdout.close()
        return rc


class _Meter:
    """The session's memory and power (macOS): each reading goes into its statistics, and one a
    minute into `log`, to see memory grow over a session, not just its peak."""

    def __init__(self, stats: events.Stats, log, first: machine.Memory):
        self._stats, self._log, self.memory = stats, log, first
        self.swap_before = first.swap_used
        self._start = self._last = time.monotonic()
        self._readings = 0
        for name, gb in machine.memory_hogs(6):      # records get shared: no names of your other apps
            name = name if name in ("llama-server", "WindowServer", *machine.VIDEO_PROGRAMS) else "other programs"
            stats.memory_users[name] = round(stats.memory_users.get(name, 0) + gb, 2)
        self._add()

    def due(self) -> bool:
        """Take a reading if it is time for one."""
        if time.monotonic() - self._last < MEMORY_SAMPLE_SECS:
            return False
        self._last = time.monotonic()
        self.memory = machine.memory() or self.memory
        self._add()
        return True

    def _add(self) -> None:
        m, stats, seconds = self.memory, self._stats, time.monotonic() - self._start
        footprint, power = server.model_footprint(), machine.power()
        stats.add_memory(m.wired, m.free, m.swap_used, m.pressure, self.swap_before, m.stored, footprint,
                         m.level)
        if power is not None:
            stats.add_power(seconds, power.watts, power.accumulated, power.count)
        if self._readings % MEMORY_LOG_EVERY == 0:
            gb = lambda b: round(b / 2**30, 2)
            row = {"s": round(seconds), "step": stats.steps, "context": stats.context,
                   "wired_gb": gb(m.wired), "available_gb": gb(m.free), "swap_gb": gb(m.swap_used),
                   "compressed_gb": gb(m.stored), "server_gb": gb(footprint), "pressure": m.pressure}
            if power is not None:
                # the latest minute's average where the running sums gave one, else the latest reading
                row.update(power_w=round(stats.minute_power or power.watts, 1), power_from=power.source)
            self._log.write(json.dumps(row) + "\n")
            self._log.flush()
        self._readings += 1


@contextmanager
def _undisturbed():
    """A second Ctrl-C, `kill` or the terminal closing must not cut the cleanup short: Pi has a
    process group of its own and would go on unattended."""
    before = {s: signal.signal(s, signal.SIG_IGN) for s in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)}
    try:
        yield
    finally:
        for s, handler in before.items():
            signal.signal(s, handler)


def _stop_servers(launch: harness.Launch) -> None:
    """Stop the agent's servers that still listen on the problem's local ports. Pi's bash starts
    each command in a process group of its own, so on macOS a `node server.js &` outlives the
    session. The next one then got "address already in use" and tested the old server without
    noticing. (bwrap ends every process of a session with it.)"""
    if not launch.local_ports:
        return
    scratch = (launch.env or {}).get("TMPDIR")
    n = stop_listeners(launch.local_ports, [launch.cwd] + ([Path(scratch)] if scratch else []))
    if n:
        ui.say(f"    {ui.muted('stopped ' + (f'{n} servers' if n != 1 else 'a server') + ' the agent left running')}")


def log_event(log_path: Path, ev: dict, root: Path | None = None) -> None:
    """Append a synthetic event (status line, session summary) to a session log so
    `bonsai watch` can show what the live terminal showed. `root` defaults
    to the log's folder, which is the directory `run_session` trusts for it."""
    try:
        with open_for_write(log_path, Path(root) if root else log_path.parent, append=True) as fh:
            fh.write(json.dumps(ev, ensure_ascii=False) + "\n")
    except (OSError, PlanError, ValueError):
        pass


def report(outcome: str, result: RunResult, window: int, log_path: Path, verbose: bool = False,
           lines: Sequence[str] = ()) -> None:
    """A session's outcome and numbers, on the terminal and at the end of its log (for `bonsai watch`).
    `lines`: what else there is to say, for the log only."""
    details, line = summary.session_details(result.stats, window), summary.session_line(result.stats, window)
    if result.failed:
        ui.fail(outcome)
    else:
        ui.say(outcome)
    if verbose:
        ui.kv(details)
    else:
        for row in ui.wrap(f"    {line}"):
            ui.say(row)
    log_event(log_path, {
        "type": "session_end", "timestamp": int(time.time() * 1000), "failed": result.failed,
        "outcome": ui.strip_ansi(outcome).lstrip(),
        "line": ui.strip_ansi(line), "rows": [[k, ui.strip_ansi(v)] for k, v in details],
        "lines": list(lines), "seconds": round(result.seconds, 1)})


def run_session(launch: harness.Launch, log_path: Path, *, context_limit: int = 0, verbose: bool = False,
                label: str = "working", should_end=None, deadline: float | None = None,
                log_root: Path | None = None, status_every: float | None = None,
                memory_log: Path | None = None, nudge=None, memory_guard=None, ends_at: int = 0,
                tool_limit: float = 0, view=None) -> RunResult:
    """Run `launch`, show it live and log its events to `log_path`. `view`: the live view of
    `bonsai task` (taskview.TaskView), which shows the session instead of printing it.

    What may end the session early (not a failure, see RunResult.ended_early):
    `should_end(event)` and `memory_guard(memory)` return a reason; `deadline` is a
    time.monotonic(); `tool_limit` is how many seconds one tool call may run.
    `nudge(event)` may return a message for the agent, sent like `bonsai steer`. One that can't be
    delivered any more is dropped: it was about this session.
    `log_root`: a folder the agent can write to that contains the logs; they are then opened
    without following links planted below it (plan.open_for_write).
    `status_every`: seconds between status lines, which stay in the output; default
    status_interval(), 0 = none. `memory_log`: where a memory reading a minute goes.
    `ends_at`: the context at which bonsai ends the session (task sessions); the live context is
    shown against it instead of the window, so 80% means what the nudge means.
    """
    if status_every is None:
        status_every = status_interval()
    if log_root is None:
        log_root = log_path.parent
        log_root.mkdir(parents=True, exist_ok=True)
    ensure_dir(log_root, log_path.parent)
    err_path = log_path.with_suffix(".stderr.log")
    inbox = steer.inbox(launch.cwd)
    _stop_servers(launch)       # of a session that a crash cut off
    stats = events.Stats(context_limit=context_limit)
    start = time.monotonic()
    memory = machine.memory()
    window = ends_at or context_limit
    interrupted, ended, hung = False, "", ""
    with ExitStack() as files:
        # Opened before the agent starts: it can move or delete the folder at once, and an open
        # file keeps working (the loop then reports the folder gone). Appended to: a single eval
        # session that was interrupted goes on in the same logs.
        log, err = (files.enter_context(open_for_write(p, log_root, append=True)) for p in (log_path, err_path))
        memlog = (files.enter_context(open_for_write(memory_log, log_root, append=True))
                  if memory and memory_log else io.StringIO())
        log_lock = threading.Lock()

        def record(ev: dict) -> None:
            with log_lock:
                log.write(json.dumps(ev, ensure_ascii=False) + "\n")
                log.flush()

        def status(text: str) -> None:
            record({"type": "status", "timestamp": int(time.time() * 1000), "text": ui.strip_ansi(text)})

        record({"type": "session_meta", "timestamp": int(time.time() * 1000), "label": label,
                "context_limit": context_limit, "model": launch.model, "profile": launch.profile or None})
        spinner = ui.Spinner(label)
        # in a script, whole events are enough
        agent = _Agent(launch, record, err, livetext.Writer(log_path), deltas=spinner.live)
        spinner.begin()
        printed = events.View(str(launch.cwd), verbose)
        calls: dict = {}            # the tool calls that run: id -> (when it started, its tool_start part)

        def show(lines: Sequence[str]) -> None:
            """Print `lines`, above what the model is writing now."""
            if spinner.live:
                spinner.above = printed.live()
            if lines:
                ui.say("\n".join(lines))

        def end(why: str) -> str:
            ui.say(f"    {ui.warn_text('↳')} {ui.muted('ending the session: ' + why)}")
            return why

        try:
            meter = _Meter(stats, memlog, memory) if memory else None
            last_status, noted, streamed = start, ("", 0.0), 0.0
            stop_at = None              # Pi was asked to abort: when it has to be ended
            while True:
                try:
                    ev = agent.events.get(timeout=0.2)
                except queue.Empty:
                    ev = {}
                if ev is None:
                    break
                if ev and ev["type"] == "delta":
                    printed.stream(ev)
                elif ev:
                    kind, part = ev.get("type"), ev.get("part") or {}
                    stats.add(ev, after_end=bool(ended))
                    if kind == "tool_start":
                        calls[part.get("callID")] = (time.monotonic(), part)
                    elif kind == "tool_use":
                        calls.pop(part.get("callID"), None)
                    elif kind == "step_finish" and not stats.first_step_s:
                        stats.first_step_s = time.monotonic() - start
                    if ended and events.is_abort(ev):
                        continue        # our own abort, already announced ("ending the session: …")
                    if view:
                        view.step(ev)
                    else:
                        show(printed.lines(ev))
                    why = "" if ended or not should_end else should_end(ev)
                    if why:
                        ended = end(why)
                        agent.stop()
                    note = "" if ended or not nudge else nudge(ev)
                    if note and agent.send({"type": "steer", "message": note}):
                        status("bonsai told the agent: " + note)
                if not ended:
                    _steer(agent, inbox, status)
                now = time.monotonic()
                if deadline is not None and not ended and now >= deadline:
                    ended = end(TIME_LIMIT)
                    agent.stop()
                since, call = min(calls.values(), key=lambda c: c[0], default=(now, None))
                if tool_limit and not ended and now - since >= tool_limit:
                    hung = running_text(call)
                    ended = end(f"{hung} ran {ui.duration(tool_limit)} without finishing (an endless loop or a "
                                "command waiting for something?)")
                    # Pi's abort kills the call's process tree (its bash runs in a process group of
                    # its own) and settles; SIGTERM only follows if it doesn't in time.
                    stop_at = now + (ABORT_GRACE_SECS if agent.send({"type": "abort"}) else 0)
                if stop_at is not None and now >= stop_at:
                    stop_at = None
                    agent.stop()
                spinner.update(detail=events.live_detail(stats, window))
                if spinner.live and (now - streamed >= STREAM_SECS or not ev):
                    streamed = now
                    show(printed.settled())
                doing, since_when, n = agent.now
                if doing != noted[0] or now - noted[1] >= NOTE_SECS:    # for `bonsai watch`
                    noted = (doing, now)
                    runners.note(now=[doing, round(time.time() - (now - since_when)), n],
                                 swap_before=meter.swap_before if meter else 0)
                if view:
                    view.update(stats, agent.now, (since, call) if call else None, meter and meter.memory,
                                meter.swap_before if meter else 0)
                if meter and meter.due() and memory_guard and not ended:
                    why = memory_guard(meter.memory)
                    if why:
                        ended = end(why)
                        agent.stop()
                if status_every and now - last_status >= status_every:
                    last_status = now
                    text = status_line(spinner.elapsed, stats, window, meter and meter.memory,
                                       meter.swap_before if meter else 0,
                                       running=running_text(call) if now - since >= 60 else "", running_s=now - since)
                    if not view:        # it shows these figures all the time
                        ui.say(text)
                    status(text)
        except KeyboardInterrupt:
            interrupted = True
            with _undisturbed():
                spinner.update(text=STOPPING)
                if view:
                    view.stopping = STOPPING
                agent.stop()
        finally:
            with _undisturbed():
                spinner.stop()
                show(printed.unfinished())
                rc = agent.finish()
                _stop_servers(launch)
    try:
        tail = [l for l in read_text_safe(err_path, log_root).splitlines() if l.strip()][-3:]
    except (OSError, PlanError):
        tail = []
    if err_path.exists() and err_path.stat().st_size == 0:
        err_path.unlink()
    return RunResult(rc=rc, stats=stats, seconds=time.monotonic() - start, stderr_tail=tail,
                     interrupted=interrupted, ended_early=ended, hung_tool=hung)


def _steer(agent: _Agent, inbox: Path, status) -> None:
    """Hand Pi the messages `bonsai steer` left. Once it has settled, they wait for the next session."""
    waiting = steer.take(inbox)
    for i, message in enumerate(waiting):
        if not agent.send({"type": "steer", "message": message}):
            for late in waiting[i:]:
                steer.put(inbox, late)
            ui.say(f"    {ui.accent('↪')} " + ui.muted("steering kept for the next session: " + ui.shorten(message, 100)))
            return
        ui.say(f"    {ui.accent('↪')} " + ui.muted("steering, delivered after the current tool calls: "
                                                    + ui.shorten(message, 100)))
        status("steering queued: " + message)


def memory_trouble(mem, baseline_swap: int = 0) -> list[str]:
    """'swap +0.4 GB' and 'memory low', if it has come to that."""
    bits = []
    if mem.swap_used - baseline_swap > 64 * 2**20:
        bits.append(ui.warn_text(f"swap +{ui.gib(mem.swap_used - baseline_swap)}"))
    if mem.level:
        bits.append(summary.level_text(mem.level))
    return bits


def status_line(elapsed: float, stats: events.Stats, window: int, mem, baseline_swap: int = 0,
                running: str = "", running_s: float = 0) -> str:
    """The periodic line during a session: time, progress, context, speed and memory now,
    and `running` (running_text), a tool call that has run `running_s` seconds. It fits the
    terminal: the least useful details go first (peak and average, the window, the step)."""
    def build(less: int) -> str:
        full = not less
        bits = [f"step {stats.steps}"] if less < 3 else []
        if stats.context:
            ctx = f"ctx {ui.tokens(stats.context)}"
            if window:
                ctx += (f"/{ui.ctx(window)}" if less < 2 else "") + f" ({stats.context * 100 // window}%)"
            if full and stats.peak_context > stats.context + 1024:
                ctx += f", peak {ui.tokens(stats.peak_context)}"
            bits.append(ctx)
        if stats.tok_per_s:
            bits.append(f"{stats.tok_per_s:.1f} t/s" + (f" (avg {stats.avg_tok_per_s:.1f})" if full else ""))
        if stats.compactions:
            bits.append(ui.warn_text(f"compacted ×{stats.compactions}"))
        if mem is not None:
            bits += [f"{ui.gib(mem.wired)} wired, {ui.gib(mem.free)} free", *memory_trouble(mem, baseline_swap)]
        if running:     # second: a command that may never end matters more than the figures
            bits.insert(1 if less < 3 else 0, ui.warn_text(f"{running if full else ui.shorten(running, 40)} "
                                        f"running {ui.duration(running_s)}"))
        return f"    {ui.muted('⏱ ' + ui.duration(elapsed))}  " + ui.muted(f" {ui.DOT} ").join(
            ui.muted(b) if "\x1b" not in b else b for b in bits)
    lines = [build(less) for less in range(4)]
    return next((line for line in lines if ui.visible_len(line) <= ui.width()), ui.clip(lines[-1]))
