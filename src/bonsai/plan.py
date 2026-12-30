"""The durable plan in <project>/.bonsai/.

state.json is the source of truth. The agent edits it (mostly through
`bonsai checkpoint`); the runner only reads it, picks the next task itself,
and normalises `status`/`next_task_id` between sessions so a forgetful agent
cannot stall the loop or mislabel the next session.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from . import gitsafe
from .proc import pid_alive

TARGET_PCT = 10   # target share of the conversation budget per task
MAX_PCT = 20      # hard ceiling; the runner warns when one file a task reads whole takes this much
CHECKPOINT_TOOL_CALLS = 25

STATUSES = ("pending", "in_progress", "done", "blocked")


class PlanError(RuntimeError):
    pass


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _printable(value) -> str:
    """The agent writes state.json; its strings are printed in the runner's terminal."""
    return re.sub("[\x00-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]", " ", str(value))


# What the agent writes when it has nothing to list: '--files "none"', '--done "[]"'
_EMPTY_ITEMS = {"[]", "none", "(none)", "n/a", "-", "nothing", "\"\"", "''"}


def _split(value: str) -> list[str]:
    items = [x.strip() for x in re.split(r"[;,]", value or "") if x.strip()]
    return [x for x in items if x.lower() not in _EMPTY_ITEMS]


# --------------------------------------------------------------------------
# Writing where the agent can write too
#
# The agent can create anything inside the project, symlinks included, and its
# background processes may keep running while bonsai works. bonsai writes into
# `.bonsai/` from outside the sandbox, so a planted link such as
# `.bonsai/logs -> ~/Library` would let it write where the agent cannot. Every
# write below walks from the project folder down one directory at a time with
# O_NOFOLLOW and then works relative to that open directory, so a link swapped
# in between a check and the write cannot redirect it.

_NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
_DIR_FLAGS = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | _NOFOLLOW | getattr(os, "O_CLOEXEC", 0)


def _link_error(path: Path) -> PlanError:
    return PlanError(f"{path} is a symbolic link; bonsai does not follow links in .bonsai/")


def open_dir(root: Path, directory: Path, create: bool = False) -> int:
    """A descriptor for `directory`, reached from `root` (trusted) without following links.
    With `create`, missing folders on the way are made. Raises PlanError for a link."""
    root, directory = Path(root), Path(directory)
    if create:
        root.mkdir(parents=True, exist_ok=True)
    fd = os.open(root, _DIR_FLAGS & ~_NOFOLLOW)
    cur = root
    try:
        for part in directory.relative_to(root).parts:
            cur = cur / part
            if create:
                try:
                    os.mkdir(part, 0o755, dir_fd=fd)
                except FileExistsError:
                    pass
            try:
                child = os.open(part, _DIR_FLAGS, dir_fd=fd)
            except OSError:
                if os.path.islink(cur):
                    raise _link_error(cur) from None
                raise
            os.close(fd)
            fd = child
        return fd
    except BaseException:
        os.close(fd)
        raise


def check_dirs(root: Path, directory: Path) -> None:
    """Raise PlanError unless every folder from `root` down to `directory` is a real folder."""
    try:
        os.close(open_dir(root, directory))
    except FileNotFoundError:
        pass


def ensure_dir(root: Path, directory: Path) -> None:
    """mkdir -p below `root`, never through a link."""
    os.close(open_dir(root, directory, create=True))


def open_for_write(path: Path, root: Path, append: bool = False, encoding: str = "utf-8"):
    """Open a file under `root` for writing without following links the agent may have planted.

    Refuses a symlink anywhere below `root` and a file with more than one hard link
    (it could be another name for a file outside the project). Truncates only after
    those checks.
    """
    path = Path(path)
    dfd = open_dir(root, path.parent)
    try:
        flags = os.O_WRONLY | os.O_CREAT | _NOFOLLOW | getattr(os, "O_CLOEXEC", 0) | (os.O_APPEND if append else 0)
        try:
            fd = os.open(path.name, flags, 0o644, dir_fd=dfd)
        except OSError:
            if path.is_symlink():
                raise _link_error(path) from None
            raise
    finally:
        os.close(dfd)
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_nlink > 1:
            raise PlanError(f"{path} is not a plain file (hard link or special file); refusing to write it")
        if not append:
            os.ftruncate(fd, 0)
        return os.fdopen(fd, "a" if append else "w", encoding=encoding)
    except BaseException:
        os.close(fd)
        raise


def read_text_safe(path: Path, root: Path) -> str:
    """The text of a file under `root`, by the same rules. What bonsai reads here ends up where the
    agent can read it (state.json is written back, notes and errors go into prompts and logs), so
    `.bonsai/state.json -> ~/.docker/config.json` would show it a file its sandbox hides."""
    path = Path(path)
    dfd = open_dir(root, path.parent)
    try:
        # O_NONBLOCK: opening a named pipe would wait for its other end
        fd = os.open(path.name, os.O_RDONLY | os.O_NONBLOCK | _NOFOLLOW | getattr(os, "O_CLOEXEC", 0), dir_fd=dfd)
    except OSError:
        if path.is_symlink():
            raise _link_error(path) from None
        raise
    finally:
        os.close(dfd)
    with os.fdopen(fd, encoding="utf-8", errors="replace") as fh:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_nlink > 1:
            raise PlanError(f"{path} is not a plain file (hard link or special file); refusing to read it")
        return fh.read()


def write_text_safe(path: Path, root: Path, text: str) -> None:
    with open_for_write(path, root) as fh:
        fh.write(text)


def write_json_atomic(path: Path, data, root: Path) -> None:
    """Replace `path` (below `root`) in one step: a reader never sees half a file."""
    path = Path(path)
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    dfd = open_dir(root, path.parent)
    tmp = f".tmp.{path.name}.{os.urandom(4).hex()}"
    try:
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | _NOFOLLOW, 0o644, dir_fd=dfd)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(text)
            os.replace(tmp, path.name, src_dir_fd=dfd, dst_dir_fd=dfd)
        except BaseException:
            try:
                os.unlink(tmp, dir_fd=dfd)
            except OSError:
                pass
            raise
    finally:
        os.close(dfd)


T0 = {
    "id": "T0",
    "title": "Break the goal into small tasks",
    "status": "pending",
    "estimate_pct": 5,
    "estimate": "planning only; no source edits",
    "files": [],
    "read_files": [],
    "read_ranges": [],
    "verify": "true",
    "progress": None,
}

PLAN_TEMPLATE = """# Plan

Goal:
{goal}

Status: pending
Next: T0 - Break the goal into small tasks

## Acceptance criteria
- (T0: derive these from the goal)

## Tasks
- [ ] T0 - Break the goal into small tasks (verify: `true`)

## Policy
- One task per session. Target <= {target}% of the context window per task, never more than {ceiling}%.
- One task: one function, one test group or one fix, ~10-40 minutes. Size the plan to the goal (one function with tests: 2-4 tasks).
- A task's verify runs what it changed: a task that implements code adds a first test of it (a smoke test is enough).
- Tests run in the task that writes them: register new tests with the runner in that same task.
- Checkpoint with `bonsai checkpoint` after each unit of work and before stopping.

## Handoff
- Read ranges: (none)
- Last evidence: (none)
- Open questions: (none)
"""


def whole_characters(data):
    """JSON data without half characters: an agent that writes "\\ud83d", one half of an emoji,
    makes a string that can't be written to a file or sent to Pi."""
    return json.loads(json.dumps(data, ensure_ascii=False).encode("utf-8", "replace"))


def _texts(value) -> list[str]:
    """A list the agent wrote, as strings: it may have written one name, or anything else."""
    if isinstance(value, str):
        return [value]
    return [x for x in value if isinstance(x, str)] if isinstance(value, list) else []


# The goal check's list, CHECKS.md: "- [ ] <point>", ticked "- [x] <point> => `<command>`: <what came out>"
# or "- [x] <point> => wrong: <fix task>". A tick that says neither is still open.
_POINT = re.compile(r"(?m)^\s*[-*+]\s+\[([ xX])\]\s+(\S.*)$")
_TRIED = re.compile(r"=>(.*`[^`]+`|\s*wrong\b)", re.I)


@dataclass(frozen=True)
class Points:
    """What the goal check has to try (Plan.points)."""
    total: int
    open: tuple[str, ...]


@dataclass
class Task:
    """A task in state.json. The agent writes that file, so only `raw` is as it stands there."""
    id: str
    title: str
    status: str
    raw: dict

    @property
    def read_files(self) -> list[str]:
        return _texts(self.raw.get("read_files"))

    @property
    def read_ranges(self) -> list[str]:
        return _texts(self.raw.get("read_ranges"))

    @property
    def progress(self) -> dict:
        """Its last checkpoint. One of the 68 recorded plans has a sentence there instead."""
        value = self.raw.get("progress")
        return value if isinstance(value, dict) else {}

    @property
    def next_action(self) -> str:
        return str(self.raw.get("next_action") or self.progress.get("next_action") or "")

    @property
    def aside(self) -> dict:
        """What Plan.set_aside noted."""
        noted = self.raw.get("set_aside")
        return noted if isinstance(noted, dict) else {}

    @property
    def is_goal_check(self) -> bool:
        """By its title, as the worker prompt asks for it. All 11 longer plans of the first 16g-jobs round had one."""
        return bool(re.match(r"\W*goal[ -]?check\b", self.title, re.I))

    @property
    def waits_for_answer(self) -> bool:
        """The agent marked it blocked, not the runner (see Plan.set_aside)."""
        return self.status == "blocked" and not self.aside.get("stuck")

    @property
    def question(self) -> str:
        """Why it is blocked, in the agent's words or the runner's."""
        return " ".join(_printable(self.aside.get("why") or self.progress.get("result") or "").split())

    @property
    def answers(self) -> list[dict]:
        """What the user answered when it was blocked (Plan.answer): {"question", "answer"}."""
        value = self.raw.get("answers")
        return [a for a in value if isinstance(a, dict)] if isinstance(value, list) else []

    @property
    def retried(self) -> bool:
        """This is its second try, or was."""
        return bool(self.aside.get("retried"))


class Plan:
    def __init__(self, project: Path, folder: Path | None = None):
        """The project's current plan, or an older one in `folder`."""
        self.project = Path(project).resolve()
        self.dir = folder or self.project / ".bonsai"
        self.state_path = self.dir / "state.json"
        self.plan_path = self.dir / "PLAN.md"
        self.journal_path = self.dir / "JOURNAL.jsonl"
        self.checks_path = self.dir / "CHECKS.md"
        self.logs = self.dir / "logs"
        self.lock_path = self.dir / "lock"

    # ------------------------------------------------------------ lifecycle
    def exists(self) -> bool:
        return self.state_path.exists()

    def check_links(self) -> None:
        """PlanError if `.bonsai/` or its logs folder is a symlink (see open_dir)."""
        check_dirs(self.project, self.logs)

    def create(self, goal: str) -> None:
        ensure_dir(self.project, self.dir)
        state = {
            "goal": goal,
            "status": "pending",
            "next_task_id": "T0",
            "created": now(),
            "policy": {"target_pct": TARGET_PCT, "max_pct": MAX_PCT,
                       "checkpoint_tool_calls": CHECKPOINT_TOOL_CALLS},
            "tasks": [dict(T0)],
            "last_result": None,
        }
        write_json_atomic(self.state_path, state, self.project)
        # Quoted: a goal's own headings and "Status:" lines must not look like the plan's.
        quoted = "\n".join(f"> {line}".rstrip() for line in goal.strip().splitlines())
        write_text_safe(self.plan_path, self.project,
                        PLAN_TEMPLATE.format(goal=quoted, target=TARGET_PCT, ceiling=MAX_PCT))
        write_text_safe(self.journal_path, self.project, "")
        self.ensure_gitignore()

    def ensure_gitignore(self) -> None:
        """Keep logs and the lock out of the project's git history."""
        ensure_dir(self.project, self.dir)
        gi = self.dir / ".gitignore"
        if not gi.exists() and not gi.is_symlink():
            write_text_safe(gi, self.project, "logs/\nlock\narchive/\n")

    def every(self) -> list["Plan"]:
        """The project's plans, the current one and those in the archive, by when they were made: so a
        plan keeps its number. One that can't be read is left out."""
        folder = self.dir / "archive"
        check_dirs(self.project, folder)
        found = []
        for plan in (self, *(Plan(self.project, d) for d in folder.glob("*"))):
            try:
                found.append((str(plan.load().get("created")), plan))
            except (OSError, PlanError):
                pass
        return [plan for _, plan in sorted(found, key=lambda f: f[0])]

    def last_worked_on(self) -> float:
        """When bonsai last wrote to its files. That is after the last commit of `--commit`."""
        return max((p.lstat().st_mtime for p in (self.state_path, *self.logs.glob("iter*"))), default=0)

    def changes_since(self) -> tuple[int, int] | None:
        """(commits since the plan was last worked on, files that aren't committed), None if git can't
        tell. The reflog says where HEAD was then, so pulled commits count whatever their date, and
        so do those that a switch to another branch took away."""
        then = datetime.fromtimestamp(self.last_worked_on() + 1).strftime("%Y-%m-%d %H:%M:%S")
        try:
            commits = gitsafe.run(self.project, "rev-list", "--count", f"HEAD@{{{then}}}...HEAD", timeout=30)
            files = gitsafe.run(self.project, "status", "--porcelain", "--", ".", ":!.bonsai", timeout=30)
            return int(commits.stdout), len(files.stdout.splitlines())
        except (OSError, subprocess.SubprocessError, ValueError):
            return None

    def archive(self) -> Path:
        """Move the current plan aside, for a new goal or an older plan."""
        dest = self.dir / "archive" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        self._move(self.dir, dest)
        return dest

    def bring_back(self, old: "Plan") -> None:
        """Make an archived plan the current one, which goes to the archive."""
        self.acquire_lock()
        try:
            if self.exists():
                self.archive()
            self._move(old.dir, self.dir)
        finally:
            self.release_lock()
        try:
            old.dir.rmdir()
        except OSError:         # something else is in it
            pass

    def _move(self, src: Path, dest: Path) -> None:
        src_fd = open_dir(self.project, src)
        try:
            dest_fd = open_dir(self.project, dest, create=True)
            try:
                for p in (self.state_path, self.plan_path, self.journal_path, self.checks_path, self.logs):
                    try:
                        os.rename(p.name, p.name, src_dir_fd=src_fd, dst_dir_fd=dest_fd)
                    except FileNotFoundError:
                        pass
            finally:
                os.close(dest_fd)
        finally:
            os.close(src_fd)

    # ------------------------------------------------------------ reading
    def load(self) -> dict:
        try:
            data = whole_characters(json.loads(read_text_safe(self.state_path, self.project)))
        except FileNotFoundError:
            raise PlanError(f"no plan in {self.dir}") from None
        except ValueError as exc:
            raise PlanError(f"{self.state_path} is not valid JSON: {exc}") from None
        if not isinstance(data, dict) or not isinstance(data.get("tasks", []), list):
            raise PlanError(f"{self.state_path} has an unexpected shape")
        return data

    @staticmethod
    def tasks(state: dict) -> list[Task]:
        out = []
        for raw in state.get("tasks") or []:
            if not isinstance(raw, dict):
                continue
            status = raw.get("status")
            out.append(Task(
                id=_printable(raw.get("id", "?")).strip() or "?",
                title=" ".join(_printable(raw.get("title") or "").split()),
                # Anything else is a task nobody has started. A script of the agent once wrote each
                # task's estimate there (uplink 2026-12-27-0939, "status": 8): no task was pending,
                # and the run ended after its plan.
                status=status if status in STATUSES else "pending",
                raw=raw,
            ))
        return out

    @classmethod
    def next_task(cls, state: dict) -> Task | None:
        """The task the next session works on: in_progress first, then the first pending.

        An in_progress task whose checkpoint names another unfinished task as
        its next step ("T4b: fix the tests") hands over to that task: it waits for it. Without
        this, json-patch 2026-12-18-0234 deadlocked: the re-plan kept T4 (verify `make test`)
        and moved the fix for its failing tests to T4b, and the next two sessions on T4
        would not do T4b's work, could not mark T4 done, and changed nothing."""
        tasks = cls.tasks(state)
        for t in tasks:
            if t.status == "in_progress":
                return cls._handoff(t, tasks) or t
        for t in tasks:
            if t.status == "pending":
                return t
        return None

    @staticmethod
    def _handoff(task: Task, tasks: list[Task]) -> Task | None:
        """The unfinished task that `task`'s next action starts with, if any."""
        m = re.match(r"\s*([A-Za-z]+\d+[a-z]*)\b", task.next_action)
        if not m or m.group(1) == task.id:
            return None
        return next((t for t in tasks if t.id == m.group(1) and t.status in ("pending", "in_progress")), None)

    @classmethod
    def overall_status(cls, state: dict) -> str:
        tasks = cls.tasks(state)
        if tasks and all(t.status == "done" for t in tasks):
            return "done"
        # A blocked task doesn't block the others: the loop goes on with them first.
        if any(t.status == "blocked" for t in tasks) and cls.next_task(state) is None:
            return "blocked"
        if any(t.status in ("done", "in_progress") for t in tasks):
            return "in_progress"
        return "pending"

    @classmethod
    def counts(cls, state: dict) -> tuple[int, int]:
        tasks = cls.tasks(state)
        return sum(t.status == "done" for t in tasks), len(tasks)

    @classmethod
    def only_t0(cls, state: dict) -> bool:
        """No task but the planning itself: T0 can't be done yet, or the run would end without any work.
        Qwen worked out ten tasks, came to its thinking limit and marked T0 done without having written them
        (waterbook 2026-12-30-1350)."""
        return [t.id for t in cls.tasks(state)] == [T0["id"]]

    def normalize(self) -> dict:
        """Fix `status` and `next_task_id` from the task list. Returns the state.

        T0 marked done in state.json itself is opened again while it is the only task.

        A goal check that was marked done in state.json itself, past the rule in `checkpoint`, is
        opened again if its list has open points. Without a list it stays done, as in plans
        from before this rule."""
        state = self.load()
        checks = [t for t in self.tasks(state) if t.is_goal_check]
        if checks and all(t.status == "done" for t in checks) and self.points().open:
            checks[-1].raw["status"], state["status"] = "in_progress", ""       # "": written below
        if self.only_t0(state) and self.overall_status(state) == "done":
            self.tasks(state)[0].raw["status"], state["status"] = "pending", ""
        nxt = self.next_task(state)
        want_status = self.overall_status(state)
        want_next = nxt.id if nxt else None
        if state.get("status") != want_status or state.get("next_task_id") != want_next:
            state["status"] = want_status
            state["next_task_id"] = want_next
            write_json_atomic(self.state_path, state, self.project)
        return state

    def fingerprint(self) -> str:
        """Changes whenever the plan files, working tree or commit change (stall detection).

        The commit counts because `bonsai task --commit` commits each session's work before
        the stall check, which leaves `git status` clean: without HEAD, two sessions that
        only changed code looked like no progress (json-patch, 2026-12-13-2327). Without --commit,
        a file changed once stays " M" however often it changes again, hence size and time."""
        h = hashlib.sha256()
        for p in (self.state_path, self.plan_path, self.journal_path, self.checks_path):
            try:
                h.update(p.read_bytes())
            except OSError:
                pass
        for args in (("rev-parse", "-q", "--verify", "HEAD"), ("status", "--porcelain")):
            try:
                out = gitsafe.run(self.project, *args, timeout=30).stdout
            except (OSError, subprocess.SubprocessError):
                continue
            h.update(out.encode())
            for line in out.splitlines() if args[0] == "status" else ():
                try:
                    st = os.lstat(self.project / line[3:].split(" -> ")[-1].strip('"'))
                    h.update(f"{st.st_size} {st.st_mtime_ns}".encode())
                except OSError:         # deleted, or a name git shows with escapes
                    pass
        return h.hexdigest()

    # ------------------------------------------------------------ the goal check
    def points(self) -> Points:
        """The goal check's list, which the agent writes and ticks."""
        try:
            found = _POINT.findall(read_text_safe(self.checks_path, self.project))
        except (OSError, PlanError):        # none yet, or a link
            found = []
        return Points(len(found), tuple(_printable(text).strip() for box, text in found
                                        if box == " " or not _TRIED.search(text)))

    def _refuse_open_points(self, task_id: str) -> None:
        """PlanError if the goal check can't be done yet. In the first 16g-jobs round, 3 of 5 found nothing with
        18K to 35K of 43K tokens used, and hidden checks failed in all three jobs: one had never tried
        undo and publish, which the goal describes. So bonsai counts what is left, and doesn't ask the agent."""
        points = self.points()
        how = ("Try each one and tick it with the command and what came out: "
               "- [x] <point> => `<command>`: <output>, or => wrong: <fix task>.")
        if not points.total:
            raise PlanError(f"{task_id} is not done: .bonsai/CHECKS.md has no points yet. Write a line for everything "
                            f"the goal asks for: - [ ] <point>. {how}")
        if points.open:
            first = points.open[0] if len(points.open[0]) <= 200 else points.open[0][:199] + "…"
            raise PlanError(f"{task_id} is not done: {len(points.open)} of {points.total} points in .bonsai/CHECKS.md "
                            f"are open, the first is: {first}. {how} If there is no room left, checkpoint with "
                            "--next and stop: the next session goes on with the open points.")

    # ------------------------------------------------------------ checkpoint
    def checkpoint(self, task_id: str = "", next_action: str = "", done: str = "", remaining: str = "",
                   files: str = "", command: str = "", result: str = "", read_ranges: str = "",
                   status: str = "in_progress") -> str:
        """Record progress for a task (used by the agent via `bonsai checkpoint`)."""
        if status not in STATUSES:
            raise PlanError(f"status must be one of {', '.join(STATUSES)}")
        state = self.load()
        tasks = state.get("tasks") or []
        if not task_id:
            nxt = self.next_task(state)
            task_id = nxt.id if nxt else ""
        task = next((t for t in tasks if isinstance(t, dict) and str(t.get("id")) == task_id), None)
        if task is None:
            raise PlanError(f"task {task_id or '?'} not found in {self.state_path}")
        if status == "in_progress" and not (next_action or task.get("next_action")):
            raise PlanError("--next is required while a task is in progress")
        if status == "done" and next(t for t in self.tasks(state) if t.raw is task).is_goal_check:
            self._refuse_open_points(task_id)
        if status == "done" and self.only_t0(state):
            raise PlanError(f"{task_id} is not done: .bonsai/state.json has no other task yet. Add the tasks of your "
                            "plan to its list now, a few per call, each with id, title, status \"pending\", files and "
                            f"verify. Then mark {task_id} done.")

        event = {
            "event": {"done": "task_done", "blocked": "task_blocked"}.get(status, "progress"),
            "task_id": task_id,
            "status": status,
            "time": now(),
            "next_action": next_action or "",
            "done": _split(done),
            "remaining": _split(remaining),
            "files_changed": _split(files),
            "last_command": command,
            "result": result,
            "read_ranges": _split(read_ranges),
        }
        self._note(event)

        task["status"] = status
        if status == "done":
            task["progress"] = None
            task.pop("next_action", None)
            if command or result:
                task["evidence"] = {"command": command, "result": result, "time": event["time"]}
        else:
            task["progress"] = {k: event[k] for k in ("time", "done", "remaining", "files_changed",
                                                     "last_command", "result", "next_action",
                                                     "read_ranges")}
            if next_action:
                task["next_action"] = next_action
        if event["read_ranges"]:
            task["read_ranges"] = event["read_ranges"]
        if result:
            state["last_result"] = result
        nxt = self._save(state)

        if status == "done":
            following = f" The supervisor starts {nxt.id} in a fresh session." if nxt else " The plan is complete."
            return (f"{task_id} is done.{following} STOP NOW: do not start another task; end your turn "
                    "with the task id, evidence and files changed.")
        if status == "blocked":
            return f"{task_id} is blocked: {result or next_action}. STOP NOW and end your turn."
        return f"checkpoint {task_id}: {next_action or task.get('next_action')}"

    def _note(self, event: dict) -> None:
        """Append an event to the journal."""
        with open_for_write(self.journal_path, self.project, append=True) as fh:
            fh.write(json.dumps(event, ensure_ascii=False, separators=(",", ":")) + "\n")

    def _save(self, state: dict) -> Task | None:
        """Write the state with its derived fields, and PLAN.md. Returns the next task."""
        nxt = self.next_task(state)
        state["next_task_id"] = nxt.id if nxt else None
        state["status"] = self.overall_status(state)
        write_json_atomic(self.state_path, state, self.project)
        self._update_plan_md(state)
        return nxt

    # ------------------------------------------------------------ stuck tasks
    def set_aside(self, task_id: str, why: str) -> None:
        """Mark a task blocked, or note why the agent did, so the loop goes on with the others.
        Its last checkpoint stays. `set_aside` holds the reason and how many tasks were done by
        then (see to_retry); `stuck` says that the runner did it, not the agent."""
        state = self.load()
        task = next((t for t in self.tasks(state) if t.id == task_id), None)
        if task is None:
            return
        by_agent = task.status == "blocked"             # it is in the journal already
        retried = task.retried
        task.raw["status"] = "blocked"
        task.raw["set_aside"] = {"why": why, "tasks_done": self.counts(state)[0], "stuck": not by_agent,
                                 "retried": retried}
        if not by_agent:
            self._note({"event": "task_set_aside", "task_id": task_id, "status": "blocked", "time": now(),
                        "result": why, "retried": retried})
        self._save(state)

    @classmethod
    def to_retry(cls, state: dict) -> Task | None:
        """The first task set aside that is due its second try: once, and only if other tasks
        were finished since, because otherwise nothing has changed for it."""
        done = cls.counts(state)[0]
        for t in cls.tasks(state):
            before = t.aside.get("tasks_done")
            if t.status == "blocked" and not t.retried and isinstance(before, int) and done > before:
                return t
        return None

    def stuck_in_a_row(self) -> list[str]:
        """The tasks the runner set aside since a task was last finished, second tries left out.
        From the journal, so an interruption doesn't lose the count."""
        ids: list[str] = []
        for line in read_text_safe(self.journal_path, self.project).splitlines():
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            kind = ev.get("event") if isinstance(ev, dict) else ""
            if kind in ("task_done", "tasks_reopened"):
                ids = []
            elif kind == "task_set_aside" and not ev.get("retried"):
                ids.append(_printable(ev.get("task_id")))
        return ids

    @classmethod
    def why_blocked(cls, state: dict) -> str:
        """The blocked tasks and their reasons, as the end of a run says them."""
        rows = []
        for t in cls.tasks(state):
            if t.status == "blocked":
                why = t.question
                rows.append(f"{t.id} ({why[:119] + '…' if len(why) > 120 else why})" if why else t.id)
        return ", ".join(rows)

    def reopen_stuck(self) -> list[str]:
        """The user started the loop again: tasks the runner set aside get a fresh start. What the
        agent marked blocked needs an answer, so it stays."""
        state = self.load()
        ids = self.reopen(state)
        if ids:
            self._note({"event": "tasks_reopened", "tasks": ids, "time": now()})
            self._save(state)
        return ids

    @classmethod
    def reopen(cls, state: dict) -> list[str]:
        """What reopen_stuck does, to `state` alone."""
        ids = []
        for t in cls.tasks(state):
            if t.status == "blocked" and t.aside.get("stuck"):
                t.raw["status"] = "pending"
                del t.raw["set_aside"]
                ids.append(t.id)
        return ids

    def answer(self, task_id: str, text: str) -> None:
        """The user's answer to a task that the agent marked blocked: the task goes on, as if it had
        never been set aside. Its sessions find the answer in their first message (brief.py)."""
        state = self.load()
        task = next(t for t in self.tasks(state) if t.id == task_id)
        task.raw["answers"] = [*task.answers, {"question": task.question, "answer": text}]
        task.raw["status"] = "in_progress"
        task.raw.pop("set_aside", None)
        self._note({"event": "task_answered", "task_id": task_id, "status": "answered", "time": now(),
                    "result": f"the user's answer: {text}"})
        self._save(state)

    def code_changed(self, changed: bool) -> None:
        """Keep in state.json that the code may have changed while another plan was the current one,
        until a session has been told (task.CODE_CHANGED). In the file, because the run can end before that."""
        state = self.load()
        if changed:
            state["code_changed"] = True
        elif not state.pop("code_changed", False):
            return
        self._save(state)

    def retry(self, task_id: str) -> None:
        state = self.load()
        task = next(t for t in self.tasks(state) if t.id == task_id)
        task.raw["status"] = "in_progress"
        task.raw["set_aside"] = {**task.aside, "retried": True}
        self._save(state)

    def _update_plan_md(self, state: dict) -> None:
        """Keep the `Status:` / `Next:` lines and the task list in PLAN.md current. The list is
        written from state.json, so the agent never has to write it twice."""
        try:
            text = read_text_safe(self.plan_path, self.project)
        except OSError:
            return
        nxt = self.next_task(state)
        nxt_line = f"Next: {nxt.id} - {nxt.title}" if nxt else "Next: (none)"
        text = re.sub(r"(?m)^Status:.*$", f"Status: {state.get('status')}", text, count=1)
        text = re.sub(r"(?m)^Next:.*$", lambda _: nxt_line, text, count=1)
        rows = []
        for t in self.tasks(state):
            box = "x" if t.status == "done" else ("!" if t.status == "blocked" else " ")
            verify = _printable(t.raw.get("verify") or "")
            rows.append(f"- [{box}] {t.id} - {t.title}" + (f" (verify: `{verify}`)" if verify else ""))
        section = "## Tasks\n" + "\n".join(rows) + "\n\n"
        text, found = re.subn(r"(?ms)^## Tasks\b.*?(?=^## |\Z)", lambda _: section, text, count=1)
        if not found:
            text = text.rstrip("\n") + "\n\n" + section.rstrip("\n") + "\n"
        write_text_safe(self.plan_path, self.project, text)

    # ------------------------------------------------------------ lock
    def lock_owner(self) -> int | None:
        """PID of a live runner holding the lock, else None (stale locks are ignored)."""
        try:
            pid = int(self.lock_path.read_text().strip() or 0)
            noted = self.lock_path.stat().st_mtime
        except (OSError, ValueError):
            return None
        return pid if pid > 0 and pid_alive(pid, noted) else None

    def acquire_lock(self) -> None:
        dfd = open_dir(self.project, self.dir, create=True)
        try:
            for attempt in (1, 2):
                try:
                    fd = os.open(self.lock_path.name, os.O_CREAT | os.O_EXCL | os.O_WRONLY | _NOFOLLOW, 0o644,
                                 dir_fd=dfd)
                    break
                except FileExistsError:
                    owner = self.lock_owner()
                    if owner and owner != os.getpid():
                        raise PlanError(f"a task runner is already working on this project (pid {owner})") from None
                    if attempt == 2:
                        raise PlanError(f"could not take the lock {self.lock_path}") from None
                    os.unlink(self.lock_path.name, dir_fd=dfd)      # stale: its runner is gone
        finally:
            os.close(dfd)
        with os.fdopen(fd, "w") as fh:
            fh.write(str(os.getpid()))

    def release_lock(self) -> None:
        if self.lock_owner() not in (None, os.getpid()):
            return
        try:
            dfd = open_dir(self.project, self.dir)
        except (OSError, PlanError):
            return
        try:
            os.unlink(self.lock_path.name, dir_fd=dfd)
        except OSError:
            pass
        finally:
            os.close(dfd)
