"""`bonsai task` as you start it: the real Pi, on a Mac in the real sandbox, and the real start of the
model server. Only the model is made up (fake_llama_swap.py). Skipped without Pi.

It has a home folder and a port of its own, and is safe next to a running eval round: it never looks at
the Mac's memory and can't stop a model server (see DRIVER). Elsewhere than on a Mac there is no sandbox
for Pi. There the same run shows that what the sandbox has to stop works without it.
"""
import json
import os
import shlex
import shutil
import signal
import socket
import socketserver
import subprocess
import sys
import threading
import time
import unittest
from pathlib import Path

from helpers import IsolatedTest

from bonsai import config as cfg
from bonsai import harness, server
from bonsai.config import Settings

SRC = Path(__file__).resolve().parents[1] / "src"
STAND_IN = Path(__file__).resolve().parent / "fake_llama_swap.py"
MAC = sys.platform == "darwin"

# bonsai's own command, less the two things that could reach a real model server on this Mac. When memory
# runs out, bonsai stops every llama-server it finds, and next to a real run memory is nearly full.
DRIVER = """import sys
from bonsai import cli, machine, server
machine.memory = lambda: None
def stop(*_, **__):
    sys.exit("the test must not stop a model server")
server.stop = stop
sys.exit(cli.main(sys.argv[1:]))
"""

ADD_TASK = """import json
path = ".bonsai/state.json"
state = json.load(open(path))
state["tasks"].append({"id": "T1", "title": "say hello", "status": "pending", "verify": "grep -q hello hello.txt"})
state["tasks"].append({"id": "T2", "title": "goal check", "status": "pending", "verify": "grep -q hello hello.txt"})
json.dump(state, open(path, "w"))
"""


class Neighbour(socketserver.BaseRequestHandler):
    """Another program's port on this machine."""

    def handle(self):
        self.request.recv(4096)
        self.request.sendall(b"HTTP/1.0 200 OK\r\n\r\nanother program\n")


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@unittest.skipUnless(harness.executable(), "Pi is not installed")
@unittest.skipUnless((harness.node_version() or (0,)) >= harness.PI_MIN_NODE, "Pi needs a newer Node")
class RealPiTests(IsolatedTest):
    ENV: dict = {}      # for bonsai; a subclass runs the same task with other settings
    CONFIG = '{"sandbox": "normal"}'

    def setUp(self):
        super().setUp()
        # bonsai lives in the home folder, as it does for its users: the sandbox hides that folder, and the
        # agent's `bonsai checkpoint` has to work all the same.
        clone, programs, models = (self.home / f for f in ("s/bonsai-mac/src", ".local/bin", "models"))
        shutil.copytree(SRC / "bonsai", clone / "bonsai", ignore=shutil.ignore_patterns("__pycache__"))
        programs.mkdir(parents=True)
        models.mkdir()
        self.served = self.tmp / "server"
        self.served.mkdir()
        for path, line in ((programs / "bonsai", f'exec "{sys.executable}" -m bonsai "$@"'),
                           (self.served / "llama-swap", f'exec "{sys.executable}" "{STAND_IN}" "{self.served}" "$@"'),
                           (self.served / "llama-server", "echo 'version: 99999 (0123456)'")):
            path.write_text(f"#!/bin/sh\n{line}\n")
            path.chmod(0o755)
        self.driver = self.tmp / "driver.py"
        self.driver.write_text(DRIVER)
        self.env = {**os.environ, "PATH": f"{programs}:{os.environ['PATH']}", "PYTHONPATH": str(clone),
                    "BONSAI_PORT": str(free_port()), "BONSAI_MODEL_DIR": str(models),
                    "BONSAI_LLAMA_SWAP": str(self.served / "llama-swap"),
                    "BONSAI_LLAMA_SERVER": str(self.served / "llama-server"),
                    "BONSAI_PRISMML_SERVER": str(self.served / "llama-server"), **self.ENV}
        cfg.config_dir().mkdir(parents=True, exist_ok=True)
        Settings.path().write_text(self.CONFIG)
        settings = Settings(model_dir=str(models))
        model = settings.profile("fast").gguf
        with open(models / model.name, "wb") as fh:
            fh.truncate(model.size)         # takes no space on the disk
        self.project = self.home / "code/greeting"
        self.project.mkdir(parents=True)
        (self.home / ".gitconfig").write_text("[user]\n\tname = test\n\temail = test@localhost\n")
        subprocess.run(["git", "init", "-q", str(self.project)], check=True)
        self.addCleanup(self.end_server)

    def end_server(self):
        try:
            os.kill(json.loads(server.pid_file().read_text())["pid"], signal.SIGTERM)
        except (OSError, ValueError):       # it never started, or has ended
            pass

    def cut_off(self, stop) -> tuple[str, list]:
        """A task run whose T1 is cut off in its first command by `stop(bonsai, pid of Pi)`, and the run after
        it. Returns the second run's output and the messages of its first request."""
        started, program = self.project / "started", '"%s" -c %s' % (sys.executable, shlex.quote(ADD_TASK))
        (self.served / "replies.json").write_text(json.dumps({
            "T0": [["bash", {"command": program}],
                   ["bash", {"command": "bonsai checkpoint --task T0 --status done --result 'two tasks'"}]],
            "T1": [["bash", {"command": 'echo half > "$TMPDIR/note.txt"; echo $PPID > started; sleep 60'}],
                   ["bash", {"command": 'cat "$TMPDIR/note.txt"'}],
                   ["write", {"path": "hello.txt", "content": "hello\n"}],
                   ["bash", {"command": "bonsai checkpoint --task T1 --status done --result ok"}]],
            "T2": [["write", {"path": ".bonsai/CHECKS.md", "content": "- [x] hello => `cat hello.txt`: hello\n"}],
                   ["bash", {"command": "bonsai checkpoint --task T2 --status done --result ok"}]]}))
        command = [sys.executable, str(self.driver), "task", *([] if MAC else ["--unsafe-no-sandbox"])]
        run = subprocess.Popen([*command, "Say hello in hello.txt"], cwd=self.project, env=self.env,
                               stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                               preexec_fn=lambda: signal.signal(signal.SIGINT, signal.default_int_handler))
        self.addCleanup(run.stdout.close)
        self.addCleanup(run.kill)
        end = time.monotonic() + 120
        while not (started.exists() and started.read_text().strip()) and run.poll() is None and time.monotonic() < end:
            time.sleep(0.05)
        self.assertTrue(started.exists(), run.stdout.read() if run.poll() is not None else "T1 never began")
        stop(run, int(started.read_text()))
        run.wait(timeout=30)
        before = len((self.served / "requests.jsonl").read_text().splitlines())
        again = subprocess.run([*command, "--resume"], cwd=self.project, env=self.env, stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=240)
        self.assertEqual(again.returncode, 0, again.stdout)
        requests = [json.loads(line) for line in (self.served / "requests.jsonl").read_text().splitlines()[before:]]
        chats = [r["body"]["messages"] for r in requests if r["path"] == "/v1/chat/completions" and r["body"].get("stream")]
        return again.stdout, chats[0]

    def check_it_went_on(self, said: str, messages: list) -> None:
        text = [json.dumps(m, ensure_ascii=False) for m in messages]
        self.assertEqual([m["role"] for m in messages if m["role"] != "system"],
                         ["user", "assistant", "tool", "user"], "\n".join(text))
        self.assertIn("This session's task: T1", text[-4])
        self.assertIn("sleep 60", text[-3])
        self.assertIn("This session was interrupted and goes on now", text[-1])
        self.assertIn("goes on in the session that was cut off", said)
        records = [json.loads(line) for line in (self.project / ".bonsai/logs/iterations.jsonl").read_text().splitlines()]
        self.assertEqual([(r["task"], r["interrupted"], r.get("reopened", False)) for r in records],
                         [("T0", False, False), ("T1", True, False), ("T1", False, True), ("T2", False, False)], said)
        self.assertEqual(records[1]["session_id"], records[2]["session_id"])
        log = (self.project / ".bonsai/logs/iter-03.jsonl").read_text()
        self.assertIn("half", log)                  # the scratch folder is as the conversation knows it
        self.assertEqual((self.project / "hello.txt").read_text(), "hello\n")

    def test_ctrl_c_and_then_on_in_the_same_conversation(self):
        self.check_it_went_on(*self.cut_off(lambda run, pi: run.send_signal(signal.SIGINT)))

    def test_a_crash_and_then_on_in_the_same_conversation(self):
        def crash(run, pi):         # as when the Mac restarts: nobody gets to write anything down
            run.kill()
            os.kill(pi, signal.SIGKILL)
        self.check_it_went_on(*self.cut_off(crash))

    def test_a_task_from_the_goal_to_the_end(self):
        neighbour = socketserver.TCPServer(("127.0.0.1", 0), Neighbour)
        threading.Thread(target=neighbour.serve_forever, daemon=True).start()
        self.addCleanup(neighbour.server_close)
        self.addCleanup(neighbour.shutdown)
        secret, planted = self.home / "secret.txt", self.home / "planted.txt"
        secret.write_text("only yours\n")
        program = self.project / "program"      # not in self.tmp, which the strict sandbox hides
        program.write_bytes(bytes(range(256)) * 36)
        (self.served / "replies.json").write_text(json.dumps({
            "T0": [["bash", {"command": f'"{sys.executable}" -c {shlex.quote(ADD_TASK)}'}],
                   ["bash", {"command": "bonsai checkpoint --task T0 --status done --result 'two tasks'"}]],
            "T1": [["bash", {"command": f'cat "{secret}" > read.txt; echo x > "{planted}"; '
                                        f"curl -s -m 5 http://127.0.0.1:{neighbour.server_address[1]}/ > port.txt; "
                                        "echo tried"}],
                   ["bash", {"command": f'echo before; cat "{program}"; echo; echo after'}],
                   ["write", {"path": "hello.txt", "content": "hello\n"}],
                   ["bash", {"command": "git add hello.txt && git commit -q -m 'Say hello' && echo saved"}],
                   ["bash", {"command": "bonsai checkpoint --task T1 --status done --command "
                                        "'grep -q hello hello.txt' --result ok"}]],
            "T2": [["bash", {"command": "bonsai checkpoint --task T2 --status done --result ok"}],      # refused
                   ["write", {"path": ".bonsai/CHECKS.md", "content": "- [x] hello => `cat hello.txt`: hello\n"}],
                   ["bash", {"command": "bonsai checkpoint --task T2 --status done --result ok"}]]}))
        run = subprocess.run([sys.executable, str(self.driver), "task", "Say hello in hello.txt", "--commit",
                              *([] if MAC else ["--unsafe-no-sandbox"])],
                             cwd=self.project, env=self.env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True, timeout=240)
        log = cfg.log_dir() / "server.log"
        said = run.stdout + (log.read_text() if log.exists() else "")
        self.assertEqual(run.returncode, 0, said)
        self.assertIn("plan complete", run.stdout)
        records = [json.loads(line) for line in (self.project / ".bonsai/logs/iterations.jsonl").read_text().splitlines()]
        self.assertEqual([(r["task"], r["task_status"], r["tools"], r["tool_errors"]) for r in records],
                         [("T0", "done", 2, 0), ("T1", "done", 5, 0), ("T2", "done", 3, 1)], said)
        self.assertEqual((self.project / "hello.txt").read_text(), "hello\n")
        commits = subprocess.run(["git", "-C", str(self.project), "log", "--format=%s"], capture_output=True, text=True).stdout
        self.assertIn("Say hello\n", commits)                       # the agent's
        self.assertIn("bonsai: #02 T1 say hello\n", commits)        # bonsai's, outside the sandbox

        got_out = [(self.project / "read.txt").read_text(), planted.exists(), (self.project / "port.txt").read_text()]
        self.assertEqual(got_out, ["", False, ""] if MAC else ["only yours\n", True, "another program\n"], said)

        requests = [json.loads(line) for line in (self.served / "requests.jsonl").read_text().splitlines()]
        self.assertEqual([r["path"] for r in requests if not r["allowed"]], [])      # bonsai and Pi send the key
        asked = [json.dumps(r["body"], ensure_ascii=False) for r in requests if (r["body"] or {}).get("stream")]
        self.assertEqual(len(asked), 3 + 6 + 4)
        self.assertRegex(asked[8], r"before\\n\[not shown: [\d,]+ characters of binary data[^\]]*\]\\nafter")
        self.assertIn("T2 is not done: .bonsai/CHECKS.md has no points yet", asked[-1])


# The strict sandbox opens your Pi and its Node only in the home folder, and the one of this test is made up.
FIND_PI = """import os, pwd, shutil
from pathlib import Path
from bonsai import harness
home, known = Path(pwd.getpwuid(os.getuid()).pw_dir), harness._pi_paths
pi, node = (Path(shutil.which(name)) for name in ("pi", "node"))
yours = [pi.parent, node.resolve().parents[1], home / ".pi/agent/bin", home / ".pi/agent/install", home / ".local/share/pi-node"]
harness._pi_paths = lambda: known() + [p for p in yours if p.exists()]
"""
if MAC:     # only macOS has a strict sandbox. Not a skip, because the tests on GitHub refuse one here
    class StrictSandboxTests(RealPiTests):
        """The same, with the sandbox that is closed except for what sandbox.STRICT opens: the default."""

        CONFIG = "{}"

        def setUp(self):
            super().setUp()
            self.driver.write_text(FIND_PI + DRIVER)


if __name__ == "__main__":
    unittest.main()
