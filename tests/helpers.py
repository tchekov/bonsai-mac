"""Shared test setup: an isolated HOME and plain (uncoloured, non-live) output."""
from __future__ import annotations

import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

os.environ["NO_COLOR"] = "1"
os.environ["COLUMNS"] = "120"     # tables and lines fit the terminal; tests use the widest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from bonsai import ui  # noqa: E402

ui.COLOR = False
ui.TTY = False

# No test waits for an answer. Run from a terminal, stdin is one, and a prompt (ui.confirm)
# would wait for a key; on CI it is not. Every test sees what CI sees.
sys.stdin = open(os.devnull)

FIXTURES = Path(__file__).parent / "fixtures"
FAKE_PI = Path(__file__).parent / "fake_pi.py"

REPO = Path(__file__).resolve().parents[1]


def changed_here(*paths: str) -> bool:
    """Do these files differ from what GitHub has (origin/main), committed or not? Yes if git can't tell."""
    try:
        found = [subprocess.run(["git", "-C", str(REPO), *args, "--", *paths], capture_output=True, text=True, timeout=30)
                 for args in (["diff", "--name-only", "origin/main"], ["ls-files", "--others", "--exclude-standard"])]
    except (OSError, subprocess.SubprocessError):
        return True
    return any(res.returncode or res.stdout.strip() for res in found)


def only_if_changed(problem: str):
    """`load_tests` for the tests of an eval problem, which are slow: a run of all tests leaves them out
    where the problem and its tests are as on GitHub. GitHub always runs them, and so does naming the file:
    `cd tests && python3 -m unittest test_kennel`."""
    def load_tests(loader, tests, pattern):
        name = problem.rpartition("/")[2]
        files = f"evals/problems/{problem}", f"tests/test_{name.replace('-', '_')}.py", "tests/helpers.py"
        if pattern != "test*.py" or os.environ.get("CI") or changed_here(*files):
            return tests

        def unchanged(self):
            self.skipTest(f"{problem} is as on GitHub, which tests it")
        return unittest.TestSuite([type("UnchangedProblem", (unittest.TestCase,), {f"test_{name}": unchanged})(f"test_{name}")])
    return load_tests


ENV_KEYS = ("HOME", "XDG_CONFIG_HOME", "XDG_STATE_HOME", "XDG_DATA_HOME", "BONSAI_CONFIG_DIR",
            "BONSAI_STATE_DIR", "BONSAI_PORT", "BONSAI_MODEL_DIR", "BONSAI_LLAMA_SERVER", "BONSAI_LLAMA_SWAP",
            "BONSAI_PRISMML_SERVER", "BONSAI_MODEL", "BONSAI_CLOUD_URL", "BONSAI_CLOUD_KEY",
            "OPENROUTER_API_KEY")


class IsolatedTest(unittest.TestCase):
    """Each test gets its own HOME with XDG dirs inside it."""

    def setUp(self):
        # On macOS the default temp folder is under /private/var/folders, which the check
        # sandbox may write to (compilers need it). A test home there would make the
        # "can't write outside" probes meaningless, so use /private/tmp, like a real home
        # outside that folder. Resolved, because /tmp and /var are symlinks on macOS.
        base = "/private/tmp" if sys.platform == "darwin" else None
        self.tmp = Path(tempfile.mkdtemp(prefix="bonsai-test-", dir=base)).resolve()
        self.home = self.tmp / "home"
        self.home.mkdir()
        # Cleanups, not tearDown: a test's own cleanups (a patched os.environ) run before these
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.addCleanup(self._restore, {k: os.environ.get(k) for k in ENV_KEYS})
        for k in ENV_KEYS:
            os.environ.pop(k, None)
        os.environ["HOME"] = str(self.home)
        os.environ["BONSAI_STATE_DIR"] = str(self.home / ".local/state/bonsai")

    def _restore(self, env: dict) -> None:
        for k, v in env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def capture(self, fn, *args, **kw):
        """Run fn and return (result, stdout+stderr text)."""
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(out):
            result = fn(*args, **kw)
        return result, out.getvalue()


def too_wide(out: str, cols: int) -> list[str]:
    """The lines of `out` wider than `cols` columns. A line that is one word (a path or a
    command, which ui.wrap keeps whole so that it can be copied) doesn't count."""
    return [line for line in ui.strip_ansi(out).splitlines() if len(line) > cols and " " in line.strip()]


def terminal(cols: int):
    """A terminal `cols` wide for what runs inside."""
    from unittest import mock
    return mock.patch.dict(os.environ, {"COLUMNS": str(cols)})


def flat(text: str) -> str:
    """Output with its line breaks and indents gone: text to find in it may be wrapped."""
    return " ".join(text.split())
