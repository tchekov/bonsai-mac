"""The rules of the task loop: what ends a session, and what follows from it.

While a session runs, session.run_session asks the guards here after every event or memory
reading. What ends it, and what the loop (task._loop) then does:

  the agent stops by itself                 goes on with the plan's next task, or this one again
  the task is done, the agent goes on       the next task                             OneTaskGuard
  the context is nearly full                resumes, and names a very long output     ContextGuard
  the Mac is about to run out of memory     pauses the model server, resumes          MemoryGuard
  one tool call ran past the limit          resumes, and names the call               session.tool_limit
  the run's time limit                      the run stops                             --max-minutes
  Ctrl-C, kill, the window closed           the run stops; `bonsai task --resume` goes on

Progress then counts the session:

  no request succeeded                      again; twice in a row stops the run
  the task isn't done after 3 sessions, or  a re-plan session, which only splits the task
    2 in a row filled their context         (T0 and a goal check: set aside after 3)
  a goal check got some points done         doesn't count against it
  ... nor 2 sessions after that             the task is set aside
  2 sessions in a row changed nothing       the task is set aside
  out of memory                             doesn't count against the task; the 4th stops the run

A task set aside (or blocked by the agent) gets a second try of two sessions once the others are
through, if one of them was finished since. STUCK_IN_A_ROW tasks set aside in a row stop the run.

Who keeps what:

  a queue    bonsai_evals.suites: which runs are finished, waiting or to do, from their run.json
  a run      .bonsai/state.json and JOURNAL.jsonl: the tasks, and which were set aside (plan.Plan);
             logs/iterations.jsonl: a record for each session. Progress comes from these records
             alone, so a run that goes on after an interruption counts as if it had never stopped
  a session  the guards and run_session's variables, new each time; its log, record and RunResult
             are all that is left of it
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import events, harness, ui
from .plan import Plan, PlanError, Task
from .summary import session_result

CONTEXT_FULL_REPLAN = 2   # the same task filling the context this often in a row gets a re-plan session
TASK_SESSIONS_REPLAN = 3  # ... and so does a task still not done after this many sessions, however they ended
TASK_SESSIONS_AFTER_REPLAN = 2   # after its re-plan, this many more sessions without it done set it aside.
                          # Edits don't count as progress here: Ornith's json-pointer run
                          # spent 7 sessions on T1, committing small fixes, and two that ended by
                          # themselves broke the context-full streak. Bonsai's tasks took at most 3.
UNCHANGED_IN_A_ROW = 2    # sessions that changed neither the plan nor a file
FAILED_IN_A_ROW = 2
STUCK_IN_A_ROW = 3        # this many stuck tasks with none finished in between stop the run: each took
                          # up to 6 sessions. Four Bonsai runs in December ended at their first stuck
                          # task, three of them with 3-8 tasks not started.
MEMORY_HEADROOM_GB = 1.0   # wired memory within this of the physical memory: the zone where macOS stalls
MEMORY_STRIKES = 2         # readings in a row (15 s apart, session.MEMORY_SAMPLE_SECS) before acting
MEMORY_PAUSES_MAX = 3      # pauses in one run before it stops


# --------------------------------------------------------------------------
# While a session runs

class OneTaskGuard:
    """Ends a session that keeps working after its task is finished.

    After the session's task is marked done or blocked, the agent gets
    `grace_steps` more steps for its summary. A checkpoint for a different task
    means it started the next one: the session is ended right away.
    """

    def __init__(self, plan: Plan, task_id: str, grace_steps: int = 2):
        self.plan, self.task_id, self.grace = plan, task_id, grace_steps
        self.finished_at: int | None = None
        self.steps = 0

    def _task_status(self) -> str:
        try:
            state = self.plan.load()
        except PlanError:
            return ""
        t = next((t for t in Plan.tasks(state) if t.id == self.task_id), None)
        if t and t.status == "done" and Plan.only_t0(state):    # by hand; Plan.normalize opens it again
            return "in_progress"
        return t.status if t else "split"

    def __call__(self, ev: dict) -> str:
        kind = ev.get("type")
        if kind == "tool_use":
            cmd = str(((ev.get("part") or {}).get("state") or {}).get("input", {}).get("command") or "")
            m = re.search(r"bonsai\s+checkpoint\b.*--task[ =]+(\S+)", cmd)
            other = m.group(1).strip("'\"") if m else ""
            if other and other != self.task_id and (
                    self.finished_at is not None or self._task_status() in ("done", "blocked")):
                return f"{self.task_id} is finished and the agent started {other}"
            return ""
        if kind != "step_finish":
            return ""
        self.steps += 1
        if self.finished_at is None:
            if self._task_status() in ("done", "blocked"):
                self.finished_at = self.steps
            return ""
        if self.steps - self.finished_at >= self.grace:
            return f"{self.task_id} is finished; the next task gets a fresh session"
        return ""


class ContextGuard:
    """Ends a session when its context is nearly full, instead of letting the harness compact it.

    A compaction summary written by the local model is lossy and slow; the
    checkpoint in .bonsai/ is exact. So `bonsai task` never compacts: the
    session ends while there is room for one more step (Harness.context_limit), and the
    next session resumes the task from its newest checkpoint. A compaction that happens
    anyway or a request the server refuses as too long ends the session too.

    `filled_by` names the tool call whose output took the last of the room, for the next session,
    which otherwise makes the same call: 29 of 142 full sessions ended on one output of 20K characters
    or more, up to five in a row on the same file. The next smaller one had 12K.
    """

    def __init__(self, limit: int = 0, resume: bool = True):
        self.limit = limit      # tokens; 0: only compactions and refused requests end the session
        self.resume = resume    # a task session (the next one resumes), not a single session
        self.fired = False
        self.filled_by: tuple[dict, int] | None = None      # the call (its tool_use part) and its characters
        self._largest: tuple[dict, int] = ({}, 0)           # among the calls since the last step

    def __call__(self, ev: dict) -> str:
        reason = self._reason(ev)
        if reason:
            self.fired = True
            if self.limit and self._largest[1] / 3 >= self.limit * LONG_OUTPUT:     # a token is about 3 characters
                self.filled_by = self._largest
            return reason + ("; the next session resumes from the checkpoint" if self.resume else "")
        if ev.get("type") == "step_finish":
            self._largest = ({}, 0)
        elif ev.get("type") == "tool_use":
            part = ev.get("part") or {}
            size = len(str((part.get("state") or {}).get("output") or ""))
            if size > self._largest[1]:
                self._largest = (part, size)
        return ""

    def _reason(self, ev: dict) -> str:
        reason = ""
        if ev.get("type") == "step_finish" and self.limit:
            total = int(((ev.get("part") or {}).get("tokens") or {}).get("total") or 0)
            if total >= self.limit:
                reason = f"the context is nearly full ({ui.tokens(total)})"
        elif ev.get("type") == "text" and events.is_compaction(ev):
            reason = "the harness compacted the context"
        elif ev.get("type") == "error" and harness.is_overflow(events.error_message(ev)):
            reason = "the context is full (the model server refused the next request)"
        return reason


class MemoryGuard:
    """Ends a session when the Mac is about to run out of memory.

    The model's memory is wired: macOS can't swap it out, and past the wired limit it stalls
    and can panic instead of slowing down. A moving wallpaper's video buffers took two runs
    to 14.4-15.1 GB wired on a 16 GB Mac, and f16 at 64K crashed one. The guard acts when
    the kernel reports critical pressure, or wired memory comes within MEMORY_HEADROOM_GB of
    the physical memory, for MEMORY_STRIKES readings in a row. The loop then stops the model
    server for MEMORY_PAUSE_SECS and resumes the task from its checkpoint (_memory_pause).
    """

    def __init__(self, headroom_gb: float = MEMORY_HEADROOM_GB, strikes: int = MEMORY_STRIKES,
                 resume: bool = True):
        self.headroom, self.need = int(headroom_gb * 2**30), strikes
        self.resume = resume    # a task session (the server pauses, the next one resumes)
        self.strikes = 0
        self.fired = False

    def __call__(self, mem) -> str:
        if mem is None or not getattr(mem, "total", 0):
            return ""
        why = ("memory pressure is critical" if mem.pressure == "critical" else
               f"wired memory is at {mem.wired / 2**30:.1f} of {mem.total / 2**30:.0f} GB"
               if mem.wired >= mem.total - self.headroom else "")
        self.strikes = self.strikes + 1 if why else 0
        if self.strikes < self.need:
            return ""
        self.fired = True
        return why + ("; the model server pauses and the next session resumes from the checkpoint"
                      if self.resume else "")


# Bonsai often writes state.json anew, with the goal in it (52 of 131 recorded plans). With the longest
# goal that took more than a step may write: both tries were lost, and so was the plan (calendar-rules
# 2026-12-29-0241).
PLAN_IN_PARTS = ("Leave the goal in state.json as it is and add a few tasks per call: a very long call is cut off "
                 "and lost.")

LONG_OUTPUT = 0.1   # of a session's context limit: a tool output this long can be what filled it (ContextGuard)
NUDGE_SHARE = 0.8   # of a session's context limit: past it, the agent is told to wrap up (ContextNudge)


class ContextNudge:
    """Tells the agent, once, that its session is about to end at a full context.

    The agent can't see how full its context is. Past NUDGE_SHARE of the limit the
    runner sends one steering message (Pi only, run_session's `nudge`): if the task is
    finished and verify passes, mark it done; otherwise checkpoint the exact next step.

    In the 16g-breadth and 16g-all passes the agent mostly finished the check it was in
    first, and that checking found real bugs verify couldn't see, so the message no
    longer says "mark it done, later tasks test the rest". A steering message is a user
    message: the server then drops the reasoning of every earlier step
    (--no-reasoning-preserve) and reads the session again, 6-7 minutes at 25K, which
    frees about 8K tokens.

    Known limitation: Bonsai 2.5 has not checkpointed after the message in any run (0 of
    the 9 nudged sessions that went on to fill their context, check round for 0.6.0). It
    stays for the room it frees; the next session resumes from the committed work.
    """

    def __init__(self, limit: int, plan: Plan, task_id: str, share: float = NUDGE_SHARE):
        self.limit, self.plan, self.task_id = limit, plan, task_id
        self.at = int(limit * share) if limit else 0
        self.sent = False
        self.note = ""      # the message, once one was due

    def _tasks(self) -> list[Task]:
        try:
            return Plan.tasks(self.plan.load())
        except PlanError:
            return []

    def __call__(self, ev: dict) -> str:
        if self.sent or not self.at or ev.get("type") != "step_finish":
            return ""
        total = int(((ev.get("part") or {}).get("tokens") or {}).get("total") or 0)
        if total < self.at:
            return ""
        self.sent = True
        tasks = self._tasks()
        i = next((i for i, t in enumerate(tasks) if t.id == self.task_id), None)
        if i is None or tasks[i].status in ("done", "blocked"):
            return ""
        self.note = self._message(tasks[i], total)
        return self.note

    def _message(self, task: Task, total: int) -> str:
        tid = self.task_id
        head = (f"{events.RUNNER_NOTE} Your context holds {ui.tokens(total)} tokens; this session ends at "
                f"about {ui.tokens(self.limit)}. ")
        if tid == "T0":
            return head + ("As soon as possible, write the tasks to state.json and mark T0 done. "
                           + PLAN_IN_PARTS)
        verify = str(task.raw.get("verify") or "").strip()
        check = f"`{verify}`" if verify else "its verify command"
        return (head + f"If {tid} is finished and {check} passes, mark it done; otherwise record the exact "
                f"next step now with `bonsai checkpoint --task {tid} --next \"<exact next step>\" --done \"…\" "
                "--files \"…\"` so the next session continues from there.")


def first_of(*guards):
    """Combine `should_end` callbacks: the first one that answers wins."""
    def check(ev: dict) -> str:
        for g in guards:
            why = g(ev)
            if why:
                return why
        return ""
    return check


# --------------------------------------------------------------------------
# After a session

@dataclass
class Progress:
    """The counts behind the loop's decisions, from the sessions' records (iterations.jsonl)."""
    sessions: int = 0
    cut_off: int = 0            # sessions an interruption ended: they don't count for max_iter
    failed: int = 0             # in a row
    unchanged: int = 0          # in a row
    memory_pauses: int = 0
    tries: dict = field(default_factory=dict)       # sessions by task since the run or its re-plan began
    replanned: set = field(default_factory=set)
    retried: set = field(default_factory=set)       # tasks on their second try
    full: tuple = ("", 0)       # the task that filled its context, and how often in a row
    replan: tuple = ("", "")    # the task whose next session re-plans it, and why
    resume: tuple = ("", "", "")    # the task whose session was ended early, why (task.RESUME_NOTE),
                                    # and the call that hung or filled the context

    def retry(self, tid: str) -> None:
        """A second try has two sessions, without another re-plan."""
        self.retried.add(tid)
        self.replanned.add(tid)
        self.tries[tid] = 0
        self.full = ("", 0)

    def add(self, r: dict) -> str:
        """Count a session. Returns why its task is stuck and to be set aside, or ""."""
        tid, result = str(r.get("task") or ""), session_result(r)
        self.sessions += 1
        if self.replan[0] != tid:       # the plan moved on: finished, or split some other way
            self.replan = ("", "")
        if r.get("retry") and tid not in self.retried:
            self.retry(tid)
        if result == "interrupted":
            self.cut_off += 1
            self.resume = (tid, "interrupted", "")
            return ""
        if result == "failed":
            self.failed += 1
            return ""
        self.failed = 0
        full, memory = bool(r.get("context_full")), bool(r.get("memory_full"))
        hung = str(r.get("hung_tool") or "")
        unfinished = r.get("task_status") not in ("done", "split", "blocked")
        self.memory_pauses += memory
        self.resume = ("", "", "")
        stuck = ""
        check = r.get("goal_check") or {}
        if check.get("closed"):         # a long goal takes many sessions, and each gets some points done
            self.tries[tid] = 0
        if r.get("replan"):     # its own context doesn't count; what it left starts afresh
            self.replan, self.full = ("", ""), ("", 0)
            self.replanned.add(tid)
            self.tries[tid] = 0
        else:
            self.full = (tid, self.full[1] + 1 if self.full[0] == tid else 1) if full and unfinished else ("", 0)
            if unfinished and not memory and not check.get("closed"):
                stuck = self._unfinished(tid, can_replan=tid != "T0" and not check)
            if unfinished and (full or memory or hung or tid == "T0"):
                self.resume = (tid, "context" if full else "memory" if memory else "tool" if hung else "plan",
                               str(r.get("filled_by") or "") if full else hung)
        if not memory:          # else the server is stopped, and there is no progress to judge
            self.unchanged = 0 if r.get("changed", True) else self.unchanged + 1
            if self.unchanged >= UNCHANGED_IN_A_ROW:
                stuck = "made no progress in the plan, journal or files for two sessions"
        if stuck:
            self.unchanged, self.replan, self.resume = 0, ("", ""), ("", "", "")
        return stuck

    def _unfinished(self, tid: str, can_replan: bool) -> str:
        """One more session that didn't finish its task: is a re-plan due, or is it stuck? There is
        nothing to split in the plan itself, or in a goal check, whose list says what is left."""
        n = self.tries[tid] = self.tries.get(tid, 0) + 1
        full = self.full[1]
        if tid in self.replanned:
            if full >= CONTEXT_FULL_REPLAN:
                return f"filled the context {full} sessions in a row after it was re-planned"
            if n >= TASK_SESSIONS_AFTER_REPLAN:
                return (f"is still not done after {n} more sessions" if tid in self.retried
                        else f"is still not done {n} sessions after it was re-planned")
        elif not can_replan:
            if n >= TASK_SESSIONS_REPLAN:
                return f"is not done after {n} sessions"
        elif full >= CONTEXT_FULL_REPLAN:
            self.replan = (tid, f"filled its context {CONTEXT_FULL_REPLAN} sessions in a row")
        elif n >= TASK_SESSIONS_REPLAN:
            self.replan = (tid, f"is not done after {n} sessions")
        return ""
