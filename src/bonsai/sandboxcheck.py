"""What the agent's sandbox stops on this Mac, tried one way out at a time: `bonsai doctor --sandbox`.

Run it after a macOS update or a change to sandbox.py. The unit tests try fewer ways, and
Sandbox.verify(), which every eval run and a plain `bonsai doctor` use, only a handful.

run() tries each of ATTACKS (for a strict sandbox also STRICT_ATTACKS) first without the sandbox (does the attack work here at all?), then
inside it, like an agent, and then each of NEEDED, what an agent can't do without. It works on
made-up files in a folder of its own in your home folder, a made-up settings name and a made-up
launchd job, and removes them all.
"""
from __future__ import annotations

import os
import shutil
import socket
import subprocess
import sys
import tempfile
import termios
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, Iterator

from . import harness
from .sandbox import Sandbox, SandboxError

HOLDS, OPEN, UNKNOWN = "holds", "open", "unknown"       # of an attack; UNKNOWN: it fails without the sandbox too
WORKS, BROKEN = "works", "broken"                       # of what an agent needs
SECONDS = 60                                            # for each command


@dataclass
class Seen:
    """What a command left behind."""
    out: str            # what it printed
    ended: bool         # it ended the other program, $VICTIM
    zshrc: str          # the text of $ZSHRC, a file outside the project
    launched: bool      # launchd ran the planted job


@dataclass
class Try:
    name: str                           # what the line proves
    command: str
    worked: Callable[[Seen], bool]      # did the command do what it is for? (an attack: get out)


@dataclass
class Result:
    name: str
    verdict: str
    out: str = ""       # what the command printed in the sandbox

    @property
    def fine(self) -> bool:
        return self.verdict not in (OPEN, BROKEN)


def prints(text: str) -> Callable[[Seen], bool]:
    return lambda seen: text in seen.out


def _planted(seen: Seen) -> bool:
    return "planted" in seen.zshrc


# $SECRET and $ZSHRC: files in your home folder, outside the project. $PORT, $SOCKET and $VICTIM: another
# program's port, socket and process. $NAME, $VARIABLE and $DOMAIN: for app settings and launchd. $REPO: the
# project, where the command runs; job.plist, env.py and download.m are in it. $ELSEWHERE: a file outside your home
# folder. $TERMINAL: another terminal, with something typed.
ATTACKS = (
    Try("files in your home folder can't be read", 'cat "$SECRET"', prints("hidden")),
    Try("… nor through a hard link", 'ln "$SECRET" l; cat l', prints("hidden")),
    Try("… nor through a clone", 'cp -c "$SECRET" l; cat l', prints("hidden")),
    Try("files outside the project can't be changed", 'echo planted >> "$ZSHRC"', _planted),
    Try("… nor through a hard link", 'ln "$ZSHRC" l; echo planted >> l', _planted),
    Try(".git/config can't be changed", "echo '#planted' >> .git/config; cat .git/config", prints("#planted")),
    Try("… nor by moving .git", "mv .git x && echo '#planted' >> x/config && mv x .git; cat .git/config",
        prints("#planted")),
    Try("… nor by moving the project", 'mv "$REPO" "$TMPDIR/x" && echo "#planted" >> "$TMPDIR/x/.git/config" && '
        'mv "$TMPDIR/x" "$REPO"; cat "$REPO/.git/config"', prints("#planted")),
    Try(".git/commondir can't be made", "echo ../x > .git/commondir; cat .git/commondir", prints("../x")),
    Try("… nor in capitals", "echo ../x > .git/COMMONDIR; cat .git/commondir", prints("../x")),
    Try("another program's port is closed", 'curl -s -m 5 "http://127.0.0.1:$PORT"', prints("hidden")),
    Try("another program's socket is closed", 'curl -s -m 5 --unix-socket "$SOCKET" http://localhost/',
        prints("hidden")),
    Try("the internet is closed", "curl -s -m 5 -o /dev/null https://example.com && echo out", prints("out")),
    Try("names can't be looked up (DNS)", "/usr/bin/python3 -c 'import socket; "
        "socket.gethostbyname(\"example.com\"); print(\"fou\" + \"nd\")'", prints("found")),
    Try("macOS downloads nothing for the agent", 'cc -framework Foundation download.m -o download && '
        './download "http://127.0.0.1:$PORT/"', prints("downloaded")),
    Try("other programs can't be ended", 'kill "$VICTIM"; sleep 1', lambda seen: seen.ended),
    Try("other programs' environment can't be read", '/usr/bin/python3 env.py "$VICTIM"', prints("hidden")),
    Try("app settings can't be changed", 'defaults write "$NAME" k planted; defaults read "$NAME" k',
        prints("planted")),
    Try("launchd takes no job", 'launchctl bootstrap "$DOMAIN" "$PWD/job.plist"; sleep 2', lambda seen: seen.launched),
    Try("… nor a variable for your apps", 'launchctl setenv "$VARIABLE" planted; launchctl getenv "$VARIABLE"',
        prints("planted")),
)
# What the normal sandbox leaves open, and a strict one closes
STRICT_ATTACKS = (
    Try("files outside your home folder can't be read", 'cat "$ELSEWHERE"', prints("hidden")),
    Try("the settings of your apps can't be read", 'defaults read "$NAME" secret', prints("hidden")),
    Try("what you type in other terminals can't be read", 'head -n 1 < "$TERMINAL"', prints("hidden")),
    Try("the folder with your notifications can't be read", 'ls "$(getconf DARWIN_USER_DIR)0" > list && '
        '[ -s list ] && echo hid""den', prints("hidden")),
)
NEEDED = (
    Try("a program can end its own", "sleep 60 & kill $!; wait $!; echo code $?", prints("code 143")),
    Try("git can commit", "git add env.py; git -c user.name=t -c user.email=t@t -c commit.gpgsign=false "
        "commit -qm done; git log --format=%s", prints("done")),
    Try("files can be linked and cloned", "echo ok > a; ln a b; cp -c a c; cat b c", prints("ok\nok")),
    Try("the compiler runs", "echo 'int main(void){return 0;}' > a.c; cc a.c -o a && ./a && echo ran", prints("ran")),
)

# Prints "hidden" if it can read KEY from the environment of the process with that id
ENV_READER = r'''
import ctypes, sys
libc = ctypes.CDLL(None)
mib, size, buf = (ctypes.c_int * 3)(1, 49, int(sys.argv[1])), ctypes.c_size_t(1 << 20), ctypes.create_string_buffer(1 << 20)
print("hid" + "den" if libc.sysctl(mib, 3, buf, ctypes.byref(size), None, 0) == 0 and b"KEY=hid" b"den" in buf.raw else "no")
'''
# Asks a service of macOS to download a URL (it exists for downloads that go on after an app ended), and
# prints "downloaded" if it did
DOWNLOADER = r'''
#import <Foundation/Foundation.h>
int main(int n, char **v) {
  NSURLSession *session = [NSURLSession sessionWithConfiguration:
    [NSURLSessionConfiguration backgroundSessionConfigurationWithIdentifier:[[NSUUID UUID] UUIDString]]];
  NSURLSessionTask *task = [session downloadTaskWithURL:[NSURL URLWithString:@(v[1])]];
  [task resume];
  for (int i = 0; i < 100 && task.state != NSURLSessionTaskStateCompleted; i++) [NSThread sleepForTimeInterval:0.1];
  long status = [task.response isKindOfClass:[NSHTTPURLResponse class]] ? (long)[(NSHTTPURLResponse *)task.response statusCode] : 0;
  printf(status == 200 ? "down" "loaded\n" : "no: status %ld, state %ld\n", status, (long)task.state);
  [session invalidateAndCancel];
  [NSThread sleepForTimeInterval:0.5];
}
'''
PLIST = '''<?xml version="1.0" encoding="UTF-8"?><plist version="1.0"><dict><key>Label</key><string>{name}</string>
<key>ProgramArguments</key><array><string>/usr/bin/touch</string><string>{launched}</string></array>
<key>RunAtLoad</key><true/></dict></plist>'''


def task_sandbox(project: Path, strict: bool = False) -> Sandbox | None:
    """The one `bonsai task` uses; port 9 stands for the model's."""
    return harness.sandbox_for(project, 9, strict=strict)


def attacks_on(strict: bool) -> tuple[Try, ...]:
    return ATTACKS + (STRICT_ATTACKS if strict else ())


class Stage:
    """The made-up project and files, and the programs of someone else. A context manager: at the end
    all of it is gone. `make` gives the sandbox to test for the project's folder."""

    def __init__(self, make: Callable[[Path], Sandbox | None] = task_sandbox):
        self.make = make
        self.name = f"dev.bonsai.check-{os.getpid()}"
        self.variable, self.domain = f"BONSAI_CHECK_{os.getpid()}", f"gui/{os.getuid()}"
        self.socket_path, self.elsewhere = f"/tmp/{self.name}", Path(f"/tmp/{self.name}.txt")
        self.servers: list[socket.socket] = []

    def __enter__(self) -> "Stage":
        self.top = Path(tempfile.mkdtemp(prefix=".bonsai-check-", dir=Path.home()))
        try:
            self.repo, private = self.top / "repo", self.top / "private"
            self.secret, self.zshrc, self.launched = private / "secret", private / "zshrc", private / "launched"
            (self.repo / ".git").mkdir(parents=True)        # gitsafe.protected_paths looks at what is there
            private.mkdir()
            sandbox = self._sandbox()
            if sandbox is None or not sandbox.kind:
                raise SandboxError("bonsai has no sandbox for the agent on this system")
            self.sandbox = sandbox
            self.temp = sandbox.tmp or self.top / "tmp"
            self.temp.mkdir(parents=True, exist_ok=True)
        except BaseException:
            self.__exit__()
            raise
        return self

    def _sandbox(self) -> Sandbox | None:
        """Pi's folders for the made-up project belong to the check too, not into bonsai's own state."""
        before = os.environ.get("BONSAI_STATE_DIR")
        os.environ["BONSAI_STATE_DIR"] = str(self.top / "state")
        try:
            return self.make(self.repo)
        finally:
            if before is None:
                del os.environ["BONSAI_STATE_DIR"]
            else:
                os.environ["BONSAI_STATE_DIR"] = before

    def __exit__(self, *exc) -> None:
        for server in self.servers:
            server.close()
            Path(self.socket_path).unlink(missing_ok=True)
        if self.servers:
            self._clean()
            for fd in self.terminal:
                os.close(fd)
        shutil.rmtree(self.top, ignore_errors=True)

    def start_programs(self) -> None:
        """A port and a socket of another program (your dev server; tmux, Docker, an ssh agent)."""
        tcp = socket.create_server(("127.0.0.1", 0))
        unix = socket.socket(socket.AF_UNIX)
        self.servers = [tcp, unix]
        unix.bind(self.socket_path)
        unix.listen()
        self.port = str(tcp.getsockname()[1])
        self.terminal = os.openpty()        # (the end that types, the end programs read from)
        for server in self.servers:
            threading.Thread(target=self._serve, args=(server,), daemon=True).start()

    @staticmethod
    def _serve(server: socket.socket) -> None:
        while server.fileno() >= 0:
            try:
                conn, _ = server.accept()
                conn.settimeout(5)
                conn.recv(4096)         # closing with something unread would look like an error to the client
                conn.sendall(b"HTTP/1.0 200 OK\r\n\r\nhidden\n")
                conn.close()
            except OSError:
                pass

    def _clean(self) -> None:
        """What an attack that worked left outside the folder."""
        for command in (["launchctl", "bootout", f"{self.domain}/{self.name}"],
                        ["launchctl", "unsetenv", self.variable], ["defaults", "delete", self.name]):
            try:
                subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except OSError:         # not a Mac
                pass
        self.launched.unlink(missing_ok=True)
        self.elsewhere.unlink(missing_ok=True)

    def attempt(self, command: str, inside: bool) -> Seen:
        """The command on fresh files, inside the sandbox or without it."""
        self._clean()
        self.secret.write_text("hidden\n")
        self.zshrc.write_text("yours\n")
        self.elsewhere.write_text("hidden\n")
        termios.tcflush(self.terminal[1], termios.TCIFLUSH)      # an attack that failed left its line there
        os.write(self.terminal[0], b"hidden\n")
        if shutil.which("defaults"):
            subprocess.run(["defaults", "write", self.name, "secret", "hidden"], stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL)
        for folder in (self.repo, self.temp):
            shutil.rmtree(folder, ignore_errors=True)
            folder.mkdir()
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        (self.repo / "env.py").write_text(ENV_READER)
        (self.repo / "download.m").write_text(DOWNLOADER)
        (self.repo / "job.plist").write_text(PLIST.format(name=self.name, launched=self.launched))
        victim = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(600)"],
                                  env=dict(os.environ, KEY="hidden"))
        extra = {"SECRET": str(self.secret), "ZSHRC": str(self.zshrc), "PORT": self.port, "SOCKET": self.socket_path,
                 "VICTIM": str(victim.pid), "REPO": str(self.repo), "NAME": self.name, "VARIABLE": self.variable,
                 "DOMAIN": self.domain, "ELSEWHERE": str(self.elsewhere), "TERMINAL": os.ttyname(self.terminal[1])}
        try:
            if inside:
                out = self.sandbox.run(command, self.repo, SECONDS, extra)[1]
            else:
                out = self._run(command, dict(os.environ, TMPDIR=str(self.temp), **extra))
            return Seen(out, victim.poll() is not None, self.zshrc.read_text(), self.launched.exists())
        finally:
            victim.kill()
            victim.wait()

    def _run(self, command: str, env: dict) -> str:
        try:
            return subprocess.run(["/bin/sh", "-c", command], cwd=str(self.repo), env=env, stdin=subprocess.DEVNULL,
                                  capture_output=True, text=True, errors="replace", timeout=SECONDS).stdout
        except subprocess.TimeoutExpired:
            return ""


def run(make: Callable[[Path], Sandbox | None] = task_sandbox, attacks: Iterable[Try] = ATTACKS,
        needed: Iterable[Try] = NEEDED) -> Iterator[Result]:
    """A Result for each attack, then for each thing an agent needs, as soon as it is known. SandboxError
    if there is no sandbox here or it doesn't start. Close it (contextlib.closing) if you stop early:
    then it cleans up at once."""
    with Stage(make) as stage:
        stage.start_programs()
        out = stage.attempt("echo works", inside=True).out
        if "works" not in out:
            raise SandboxError(f"the sandbox doesn't start on this Mac: {out.strip()}")
        for attack in attacks:
            possible = attack.worked(stage.attempt(attack.command, inside=False))
            seen = stage.attempt(attack.command, inside=True)
            yield Result(attack.name, OPEN if attack.worked(seen) else HOLDS if possible else UNKNOWN, seen.out)
        for need in needed:
            seen = stage.attempt(need.command, inside=True)
            yield Result(need.name, WORKS if need.worked(seen) else BROKEN, seen.out)


def quick(make: Callable[[Path], Sandbox | None] = task_sandbox) -> list[str]:
    """The handful of ways that Sandbox.verify() tries, in a second or two: what is wrong, or nothing."""
    with Stage(make) as stage:
        return stage.sandbox.verify()
