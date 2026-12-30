#!/usr/bin/env python3
"""A stand-in for the `pi` CLI in RPC mode, used by the tests.

Replays one scripted session per invocation from ~/.fake-pi/script.json (a JSON
list, consumed in order via a counter file; bonsai passes Pi a filtered environment,
so the fake finds its files through HOME):

    {"shell": ["bonsai checkpoint …"],   # commands run in the working directory first; "add T1 T2"
                                          # puts tasks into the plan
     "cli": false,                        # run `bonsai checkpoint` as a program; otherwise it is only
                                          # the call it ends in, which saves starting Python
     "total": 16000,                      # the context after the assistant's step
     "turns": [{…}],                      # the assistant's steps, instead of one checkpoint call:
                                          # total, input, output, thinking, text, and a call:
                                          # command (bash), or tool + args; result: its output
     "sleep": 0,                          # seconds of silence after them, or until a record comes
     "error": "",                         # an assistant message that failed with this text (alone,
                                          # without "turns"); Pi exits with 0 all the same
     "await_steer": false,                # wait for a steer record after the tool call
     "hang": false,                       # then start a bash call that never ends, until
                                          # an abort record (like Pi, it kills the call's process)
     "exit": 0}

The prompt arrives on stdin, and the fake exits once stdin closes after `agent_settled`, like Pi.

Every invocation's argv is appended to ~/.fake-pi/pi.log.
"""
import json
import os
import shlex
import subprocess
import sys
import time

args = sys.argv[1:]
home = os.path.join(os.environ["HOME"], ".fake-pi")
log = os.path.join(home, "pi.log")
with open(log, "a") as fh:
    fh.write(json.dumps(args) + "\n")
if args[:1] == ["--version"]:
    print("1.8.0")
    sys.exit(0)

script = json.load(open(os.path.join(home, "script.json")))
counter = os.path.join(home, "script.json.n")
n = int(open(counter).read()) if os.path.exists(counter) else 0
open(counter, "w").write(str(n + 1))
step = script[n] if n < len(script) else {}
first = json.loads(sys.stdin.readline())
assert first.get("type") == "prompt", first
with open(os.path.join(home, "prompts.txt"), "a") as fh:
    fh.write(first.get("message", "").replace("\n", " ") + "\n")
print(json.dumps({"type": "response", "command": "prompt", "success": True,
                  "data": {"disposition": "started"}}), flush=True)


def checkpoint(options):
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "src"))
    from pathlib import Path
    from bonsai.plan import Plan
    names = {"--task": "task_id", "--next": "next_action"}
    Plan(Path(".")).checkpoint(**{names.get(k, k[2:]): v for k, v in zip(options[::2], options[1::2])})


def add_tasks(ids):
    with open(".bonsai/state.json") as fh:
        state = json.load(fh)
    state["tasks"] += [{"id": tid, "title": "task " + tid, "status": "pending",
                        "estimate_pct": 8, "verify": "true"} for tid in ids]
    with open(".bonsai/state.json.new", "w") as fh:
        json.dump(state, fh, indent=2)
    os.replace(".bonsai/state.json.new", ".bonsai/state.json")      # a test may end the fake at any moment


for cmd in step.get("shell", []):
    if cmd.startswith("add "):
        add_tasks(cmd.split()[1:])
    elif cmd.startswith("bonsai checkpoint ") and not step.get("cli"):
        checkpoint(shlex.split(cmd)[2:])
    else:
        subprocess.run(cmd, shell=True, check=False)

sid = args[args.index("--session-id") + 1] if "--session-id" in args else f"s{n}"
if "--session-dir" in args:      # Pi keeps every session in a file
    folder = args[args.index("--session-dir") + 1]
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, f"2026-12-07_{sid}.jsonl"), "a") as fh:
        fh.write(json.dumps({"type": "session", "id": sid, "cwd": os.getcwd()}) + "\n")
now = int(time.time() * 1000)


def emit(ev):
    print(json.dumps(ev), flush=True)


emit({"type": "message_end", "message": {"role": "user", "content": [{"type": "text", "text": "prompt"}]}})
total = int(step.get("total", 16000))
default = [] if step.get("error") else [{"thinking": "plan", "command": "bonsai checkpoint"}]
for i, turn in enumerate(step.get("turns") or default):
    total = int(turn.get("total", total))
    given, answer = turn.get("input", 100), turn.get("output", 100)
    emit({"type": "message_start", "message": {"role": "assistant"}})
    emit({"type": "message_end", "message": {
        "role": "assistant", "timestamp": now, "stopReason": "toolUse" if turn.get("command") or turn.get("tool") else "stop",
        "content": [{"type": kind, kind: turn[kind]} for kind in ("thinking", "text") if turn.get(kind)],
        "usage": {"input": given, "output": answer, "cacheRead": total - given - answer, "cacheWrite": 0,
                  "totalTokens": total}}})
    if turn.get("command") or turn.get("tool"):
        call = {"toolCallId": f"c1{i}", "toolName": turn.get("tool", "bash")}
        emit({"type": "tool_execution_start", **call, "args": turn.get("args") or {"command": turn["command"]}})
        emit({"type": "tool_execution_end", **call, "isError": False, "timestamp": now, "result": {
            "content": [{"type": "text", "text": turn.get("result", "ok")}], "details": {"exitCode": 0}}})
if step.get("sleep"):
    import select
    select.select([sys.stdin], [], [], step["sleep"])
if step.get("await_steer"):
    import select
    open(os.path.join(home, "waiting"), "w").close()
    ready, _, _ = select.select([sys.stdin], [], [], 20)
    if not ready:
        print("no steer arrived", file=sys.stderr)
        sys.exit(3)
    record = json.loads(sys.stdin.readline())
    assert record.get("type") == "steer", record
    with open(os.path.join(home, "steered.txt"), "a") as fh:
        fh.write(record["message"] + "\n")
    emit({"type": "message_end", "message": {"role": "user", "timestamp": now,
                                             "content": [{"type": "text", "text": record["message"]}]}})
    emit({"type": "message_end", "message": {
        "role": "assistant", "timestamp": now, "stopReason": "stop", "content": [{"type": "text", "text": "ok"}],
        "usage": {"input": 10, "output": 5, "cacheRead": total, "cacheWrite": 0, "totalTokens": total + 15}}})
if step.get("hang"):
    emit({"type": "tool_execution_start", "toolCallId": "c2", "toolName": "bash",
          "args": {"command": "sqlite3 velo.db < reports/03_revenue_by_month.sql"}})
    child = subprocess.Popen(["sleep", "60"], start_new_session=True)   # Pi's bash runs detached
    open(os.path.join(home, "hung.pid"), "w").write(str(child.pid))
    import signal

    def stop(*_):       # like Pi: SIGTERM kills the detached children it tracks
        child.kill()
        child.wait()
        sys.exit(143)
    signal.signal(signal.SIGTERM, stop)
    record = json.loads(sys.stdin.readline() or "{}")
    with open(os.path.join(home, "commands.txt"), "a") as fh:
        fh.write(json.dumps(record) + "\n")
    if record.get("type") == "abort":
        child.kill()
        child.wait()
        emit({"type": "tool_execution_end", "toolCallId": "c2", "toolName": "bash", "isError": True,
              "result": {"content": [{"type": "text", "text": "Command aborted"}]}, "timestamp": now})
if step.get("error"):
    emit({"type": "message_end", "message": {
        "role": "assistant", "timestamp": now, "stopReason": "error", "errorMessage": step["error"],
        "content": [], "usage": {"input": 0, "output": 0, "totalTokens": 0}}})
emit({"type": "agent_settled", "aborted": False})
sys.stdin.read()        # Pi exits once bonsai closes stdin
sys.exit(step.get("exit", 0))
