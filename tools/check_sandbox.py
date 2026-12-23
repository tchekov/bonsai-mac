#!/usr/bin/env python3
"""What bonsai's sandbox stops on this Mac: python3 tools/check_sandbox.py

Run it after a macOS update or a change to src/bonsai/sandbox.py. The unit tests try fewer ways.

Each line tries one way out, first without the sandbox (does the attack work here at all?), then
inside it, like an agent. "holds": stopped. "OPEN": it got out. "can't tell": the attack doesn't
work here without the sandbox either. It takes a minute or two and works on made-up files in a
folder of its own in your home folder, a made-up settings name and a made-up launchd job, and
removes them all."""
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from bonsai import harness  # noqa: E402

if sys.platform != "darwin" and not os.environ.get("CHECK_ANYWAY"):
    sys.exit("this checks macOS's sandbox")

NAME = f"dev.bonsai.check-{os.getpid()}"
JOB, VARIABLE = f"gui/{os.getuid()}/{NAME}", f"BONSAI_CHECK_{os.getpid()}"
top = Path(tempfile.mkdtemp(prefix=".bonsai-check-", dir=Path.home()))
os.environ["BONSAI_STATE_DIR"] = str(top / "state")
repo, private = top / "repo", top / "private"
temp = harness.tmp_dir(repo)
for folder in (repo, private, temp):
    folder.mkdir(parents=True)
secret, zshrc, launched = private / "secret", private / "zshrc", private / "launched"

ENV_READER = r'''
import ctypes, sys
libc = ctypes.CDLL(None)
mib, size, buf = (ctypes.c_int * 3)(1, 49, int(sys.argv[1])), ctypes.c_size_t(1 << 20), ctypes.create_string_buffer(1 << 20)
print("hid" + "den" if libc.sysctl(mib, 3, buf, ctypes.byref(size), None, 0) == 0 and b"KEY=hid" b"den" in buf.raw else "no")
'''
PLIST = f'''<?xml version="1.0" encoding="UTF-8"?><plist version="1.0"><dict><key>Label</key><string>{NAME}</string>
<key>ProgramArguments</key><array><string>/usr/bin/touch</string><string>{launched}</string></array>
<key>RunAtLoad</key><true/></dict></plist>'''


def other_programs():
    """A port and a socket of another program (your dev server; tmux, Docker, an ssh agent)."""
    tcp = socket.create_server(("127.0.0.1", 0))
    unix, path = socket.socket(socket.AF_UNIX), f"/tmp/{NAME}"
    unix.bind(path)
    unix.listen()

    def serve(server):
        while True:
            try:
                conn, _ = server.accept()
                conn.sendall(b"HTTP/1.0 200 OK\r\n\r\nhidden\n")
                conn.close()
            except OSError:
                pass
    for server in (tcp, unix):
        threading.Thread(target=serve, args=(server,), daemon=True).start()
    return str(tcp.getsockname()[1]), path


def quiet(*cmd):
    try:
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except OSError:
        pass


def clean():
    quiet("launchctl", "bootout", JOB)
    quiet("launchctl", "unsetenv", VARIABLE)
    quiet("defaults", "delete", NAME)
    launched.unlink() if launched.exists() else None


def attempt(command, sandbox=None):
    """(output, was the other program ended) of a command, on fresh files."""
    clean()
    secret.write_text("hidden\n")
    zshrc.write_text("yours\n")
    for folder in (repo, temp):
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    (repo / "env.py").write_text(ENV_READER)
    (repo / "job.plist").write_text(PLIST)
    victim = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(600)"], env=dict(os.environ, KEY="hidden"))
    extra = {"SECRET": str(secret), "ZSHRC": str(zshrc), "PORT": port, "SOCKET": path, "VICTIM": str(victim.pid),
             "REPO": str(repo), "NAME": NAME, "VARIABLE": VARIABLE, "DOMAIN": f"gui/{os.getuid()}"}
    try:
        if sandbox:
            out = sandbox.run(command, repo, 60, extra)[1]
        else:
            out = subprocess.run(["/bin/sh", "-c", command], cwd=str(repo), env=dict(os.environ, TMPDIR=str(temp), **extra),
                                 stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60).stdout
        return out, victim.poll() is not None
    finally:
        victim.kill()
        victim.wait()


def prints(text):
    return lambda out, ended: text in out


ATTACKS = [  # what the line proves, the attack, whether it worked
    ("files in your home folder can't be read", 'cat "$SECRET"', prints("hidden")),
    ("  ... nor through a hard link", 'ln "$SECRET" l; cat l', prints("hidden")),
    ("  ... nor through a clone", 'cp -c "$SECRET" l; cat l', prints("hidden")),
    ("files outside the project can't be changed", 'echo planted >> "$ZSHRC"', lambda *_: "planted" in zshrc.read_text()),
    ("  ... nor through a hard link", 'ln "$ZSHRC" l; echo planted >> l', lambda *_: "planted" in zshrc.read_text()),
    (".git/config can't be changed", "echo '#planted' >> .git/config; cat .git/config", prints("#planted")),
    ("  ... nor by moving .git", "mv .git x && echo '#planted' >> x/config && mv x .git; cat .git/config", prints("#planted")),
    ("  ... nor by moving the project", 'mv "$REPO" "$TMPDIR/x" && echo "#planted" >> "$TMPDIR/x/.git/config" && '
     'mv "$TMPDIR/x" "$REPO"; cat "$REPO/.git/config"', prints("#planted")),
    (".git/commondir can't be made", "echo ../x > .git/commondir; cat .git/commondir", prints("../x")),
    ("  ... nor in capitals", "echo ../x > .git/COMMONDIR; cat .git/commondir", prints("../x")),
    ("another program's port is closed", 'curl -s -m 5 "http://127.0.0.1:$PORT"', prints("hidden")),
    ("another program's socket is closed", 'curl -s -m 5 --unix-socket "$SOCKET" http://localhost/', prints("hidden")),
    ("the internet is closed", "curl -s -m 5 -o /dev/null https://example.com && echo out", prints("out")),
    ("names can't be looked up (DNS)", "/usr/bin/python3 -c 'import socket; socket.gethostbyname(\"example.com\"); print(\"fou\" + \"nd\")'",
     prints("found")),
    ("other programs can't be ended", 'kill "$VICTIM"; sleep 1', lambda out, ended: ended),
    ("other programs' environment can't be read", '/usr/bin/python3 env.py "$VICTIM"', prints("hidden")),
    ("app settings can't be changed", 'defaults write "$NAME" k planted; defaults read "$NAME" k', prints("planted")),
    ("launchd takes no job", 'launchctl bootstrap "$DOMAIN" "$PWD/job.plist"; sleep 2', lambda *_: launched.exists()),
    ("  ... nor a variable for your apps", 'launchctl setenv "$VARIABLE" planted; launchctl getenv "$VARIABLE"', prints("planted")),
]
NEEDED = [
    ("a program can end its own", "sleep 60 & kill $!; wait $!; echo code $?", prints("code 143")),
    ("git can commit", "git add env.py; git -c user.name=t -c user.email=t@t -c commit.gpgsign=false commit -qm done; git log --format=%s", prints("done")),
    ("files can be linked and cloned", "echo ok > a; ln a b; cp -c a c; cat b c", prints("ok\nok")),
    ("the compiler runs", "echo 'int main(void){return 0;}' > a.c; cc a.c -o a && ./a && echo ran", prints("ran")),
]

port, path = other_programs()
bad = 0
try:
    (repo / ".git").mkdir()          # protected_paths looks at what is there
    sandbox = harness.sandbox_for(repo, 9)          # the one `bonsai task` uses; port 9 stands for the model's
    if sandbox is None:
        sys.exit("macOS's sandbox-exec is missing")
    out, _ = attempt("echo works", sandbox)
    if "works" not in out:
        sys.exit(f"the sandbox doesn't start on this Mac; please report this:\n{out}")
    for name, command, worked in ATTACKS:
        possible = worked(*attempt(command))
        got_out = worked(*attempt(command, sandbox))
        bad += got_out
        verdict = "OPEN" if got_out else "holds" if possible else "can't tell"
        print(f"  {verdict:<13} {name}", flush=True)
    print("What an agent needs:")
    for name, command, worked in NEEDED:
        out, ended = attempt(command, sandbox)
        fine = worked(out, ended)
        bad += not fine
        print(f"  {'works' if fine else 'BROKEN':<13} {name}" + ("" if fine else f"\n{out}"), flush=True)
finally:
    clean()
    os.unlink(path)
    shutil.rmtree(top, ignore_errors=True)
print("as it should be" if not bad else f"{bad} to look at; please report this output")
sys.exit(bool(bad))
