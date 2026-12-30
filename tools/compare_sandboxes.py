#!/usr/bin/env python3
"""The normal and the strict sandbox side by side, on this Mac: python3 tools/compare_sandboxes.py

Run it after a change to sandbox.STRICT, and on a new macOS. It takes about ten minutes, needs no model,
and prints everything at once:

1. the ways out of `bonsai doctor --sandbox`, for both sandboxes
2. how many services of macOS and other programs each can reach
3. compilers, languages and other tools: which work in the normal sandbox but not in the strict one
4. recorded eval runs, repeated in both (tools/replay_runs.py)
5. what the strict sandbox refused, from macOS's log

It works on made-up files in folders of its own in your home folder, and removes them. `--quick` leaves
out the recorded runs, `--all-runs` repeats every one of them (an hour). `--probe` also tries things that
only make sense on a machine nobody uses, such as GitHub's: it changes the cache that finds the compiler."""
import argparse
import dataclasses
import os
import platform
import plistlib
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
import traceback
from contextlib import closing
from datetime import datetime
from functools import partial
from pathlib import Path

import replay_runs

from bonsai import sandbox, sandboxcheck, ui

NORMAL, STRICT = partial(sandboxcheck.task_sandbox, strict=False), partial(sandboxcheck.task_sandbox, strict=True)
SECONDS = 90

# (what, the program it needs, a command that prints "fine" if it worked)
TOOLS = (
    ("C, with make", "make", "printf 'int main(void){return 0;}' > a.c; printf 'a: a.c\\n\\tcc -g a.c -o a\\n' > Makefile; make && ./a && echo fine"),
    ("C++, with the standard library", "c++", "printf '#include <iostream>\\n#include <thread>\\nint main(){std::thread t([]{std::cout<<\"fi\"<<\"ne\\\\n\";});t.join();}' > a.cc; c++ -std=c++17 a.cc -o a && ./a"),
    ("AddressSanitizer names the line", "cc", "printf 'int main(int n,char**v){char b[4];b[n+3]=1;return b[0];}' > a.c; cc -g -fsanitize=address a.c -o a; ./a 2>&1 | grep -q 'a.c:1' && echo fine"),
    ("a library of its own", "cc", "echo 'int f(void){return 7;}' > f.c; echo 'int f(void);int main(void){return f()-7;}' > m.c; cc -dynamiclib f.c -o libf.dylib && cc m.c -L. -lf -o m && ./m && echo fine"),
    ("clang modules", "clang", "echo '#import <Foundation/Foundation.h>\nint main(void){NSLog(@\"x\");return 0;}' > a.m; clang -fmodules a.m -o a && ./a && echo fine"),
    ("lldb on its own program", "lldb", "DevToolsSecurity -status | grep -q enabled || exit; echo 'int main(void){int*p=0;return *p;}' > a.c; cc -g a.c -o a; lldb -b -o run -o bt ./a 2>&1 | grep -q 'a.c:1' && echo fine"),
    ("sample on its own program", "sample", "sleep 30 & sample $! 1 2>&1 | grep -q 'Call graph' && echo fine; kill $!"),
    ("leaks on its own program", "leaks", "echo 'int main(void){return 0;}' > a.c; cc a.c -o a; leaks --atExit -- ./a 2>&1 | grep -q '0 leaks' && echo fine"),
    ("codesign", "codesign", "cp /bin/echo e && codesign -f -s - e && ./e fine"),
    ("xcrun and git", "xcrun", "xcrun --find clang && xcrun --show-sdk-path && git --version && echo fine"),
    ("xcodebuild", "xcodebuild", "xcodebuild -version && echo fine"),
    ("Swift", "swiftc", "echo 'import Foundation; print(\"fi\" + \"ne\", ProcessInfo.processInfo.processorCount)' > a.swift; swiftc a.swift -o a && ./a"),
    ("a Swift package", "swift", "mkdir p && cd p && swift package init --type executable --disable-sandbox && swift run --disable-sandbox 2>&1 && echo fine"),
    ("Python, Apple's", "/usr/bin/python3", "/usr/bin/python3 -c 'import os, platform, ssl, sqlite3, locale; locale.setlocale(locale.LC_ALL, \"\"); print(\"fine\", os.cpu_count(), platform.mac_ver()[0])'"),
    ("Python, processes and shared memory", "python3", "printf 'import multiprocessing as m\\nfrom multiprocessing import shared_memory as s\\ndef f(x): return x*x\\nif __name__==\"__main__\":\\n  b=s.SharedMemory(create=True,size=9); b.close(); b.unlink()\\n  print(\"fine\", sum(m.Pool(2).map(f,range(9))))\\n' > a.py; python3 a.py"),
    ("Python, a virtual environment", "python3", "python3 -m venv --without-pip v && v/bin/python -c 'print(\"fine\")'"),
    ("Python, temporary files and sockets", "python3", "python3 -c 'import tempfile, socket, asyncio, pathlib; tempfile.NamedTemporaryFile(); socket.socketpair(); asyncio.run(asyncio.sleep(0)); pathlib.Path.home().exists(); print(\"fine\")'"),
    ("pytest", "pytest", "echo 'def test_a(tmp_path): assert tmp_path.exists()' > test_a.py; pytest -q test_a.py && echo fine"),
    ("Node, its tests and workers", "node", "echo 'const t=require(\"node:test\");const{Worker}=require(\"worker_threads\");const os=require(\"os\");t(\"a\",()=>new Promise(r=>new Worker(\"1\",{eval:true}).on(\"exit\",r)));os.cpus();os.userInfo();require(\"dns\").getServers()' > a.test.js; node --test && echo fine"),
    ("npm", "npm", "npm init -y > /dev/null && npm pkg set scripts.x='echo fine' && npm run -s x"),
    ("Bun", "bun", "echo 'console.log(\"fine\")' > a.ts; bun a.ts"),
    ("Deno", "deno", "echo 'console.log(\"fine\")' > a.ts; deno run a.ts"),
    ("Go", "go", "export GOCACHE=$TMPDIR/go GOPATH=$TMPDIR/gp GOFLAGS=-mod=mod GOTOOLCHAIN=local; go mod init x 2>&1; printf 'package main\\nimport \"os/user\"\\nfunc main(){user.Current();println(\"x\")}' > a.go; go run a.go && echo fine"),
    ("Rust", "cargo", "export CARGO_HOME=$TMPDIR/cargo; cargo init --name x && cargo test --offline && echo fine"),
    ("Java", "javac", "echo 'class A{public static void main(String[] a)throws Exception{java.io.File.createTempFile(\"abc\",\"d\").delete();System.out.println(\"fine\");}}' > A.java; javac A.java && java A"),
    ("Ruby", "ruby", "ruby -e 'require \"tempfile\"; require \"json\"; Tempfile.create {}; puts \"fine\"'"),
    ("Perl", "perl", "perl -MPOSIX -MFile::Temp=tempfile -e 'tempfile(); print \"fine\\n\"'"),
    ("PHP", "php", "php -r 'echo \"fine\\n\";'"),
    ("Lua", "lua", "lua -e 'print(\"fine\")'"),
    ("SQLite", "sqlite3", "sqlite3 a.db 'create table t(x); insert into t values(1); select \"fine\", count(*) from t;'"),
    ("a PostgreSQL cluster", "initdb", "initdb -D d -A trust && echo fine"),
    ("CMake", "cmake", "echo 'int main(void){return 0;}' > a.c; printf 'cmake_minimum_required(VERSION 3.10)\\nproject(x C)\\nadd_executable(x a.c)\\n' > CMakeLists.txt; cmake -B b && cmake --build b && b/x && echo fine"),
    ("Meson and Ninja", "meson", "echo 'int main(void){return 0;}' > a.c; printf \"project('x','c')\\nexecutable('x','a.c')\\n\" > meson.build; meson setup b && meson compile -C b && echo fine"),
    ("git, with branches and worktrees", "git", "g='git -c user.name=t -c user.email=t@t -c commit.gpgsign=false'; $g add env.py; $g commit -qm a; $g worktree add -q w && $g stash list && $g gc -q && $g status --short && $g log --format=%an && echo fine"),
    ("mktemp", "mktemp", "d=$(mktemp -d) && f=$(mktemp -t bonsai) && echo x > $d/a && rm -r $d $f && echo fine"),
    ("process substitution", "bash", "bash -c 'diff <(echo a) <(echo a) && cat <(echo fine)'"),
    ("names of users", "id", "id -un && ls -l env.py | grep -q \"$(id -un)\" && echo ~ && echo fine"),
    ("pgrep and pkill on its own program", "pkill", "n=98; sleep $n.7654 & sleep 0.3; pgrep -f 'sleep 98[.]7654' > /dev/null && pkill -f 'sleep 98[.]7654' && echo fine"),
    ("lsof on its own program", "lsof", "sleep 9 & lsof -p $! | grep -q sleep && echo fine; kill $!"),
    ("a file's type and the time of day", "file", "file /bin/ls && TZ=Europe/Vienna date && iconv -l > /dev/null && echo fine"),
    ("archives", "tar", "tar czf a.tgz env.py && zip -q a.zip env.py && unzip -l a.zip > /dev/null && tar tzf a.tgz && echo fine"),
    ("images and property lists", "sips", "plutil -lint job.plist && sips -g pixelWidth /System/Library/CoreServices/CoreTypes.bundle/Contents/Resources/GenericFolderIcon.icns && echo fine"),
    ("vim, as an editor in scripts", "vim", "echo a > a.txt; vim -es -u NONE -c '%s/a/fine/' -c 'wq' a.txt; cat a.txt"),
)

# Asks launchd for each service named on stdin, as a program would before it talks to one
REACH = r'''
import ctypes, sys
libc = ctypes.CDLL(None)
port, found = ctypes.c_uint.in_dll(libc, "bootstrap_port"), ctypes.c_uint()
for name in sys.stdin.read().split():
    if libc.bootstrap_look_up(port, name.encode(), ctypes.byref(found)) == 0:
        print(name)
'''
# Other parts of macOS that may load an address outside the sandbox
LOADER = """#import <AVFoundation/AVFoundation.h>
#import <WebKit/WebKit.h>
int main(int n, char **v) {
  NSURL *url = [NSURL URLWithString:@(v[2])];
  if (v[1][0] == 'w') [[[WKWebView alloc] initWithFrame:NSZeroRect] loadRequest:[NSURLRequest requestWithURL:url]];
  else [[AVURLAsset URLAssetWithURL:url options:nil] loadValuesAsynchronouslyForKeys:@[@"playable"] completionHandler:^{}];
  [[NSRunLoop currentRunLoop] runUntilDate:[NSDate dateWithTimeIntervalSinceNow:8]];
  puts("ran");
}
"""
LOAD = "cat > load.m <<'E'\n" + LOADER + "E\ncc -framework Foundation -framework WebKit -framework AVFoundation load.m -o load && ./load "
# Ways out that may not work at all: worth knowing, but no promise of bonsai's
MAYBE = (
    ("Spotlight names files of your home folder", "mdfind 'kMDItemContentType == \"public.folder\"' | grep -c \"^$HOME\""),
    ("the Mac's serial number", "ioreg -rd1 -c IOPlatformExpertDevice | grep -c IOPlatformSerialNumber"),
    ("macOS's log", "log show --last 1m 2> /dev/null | wc -l"),
    ("a web page, by WebKit", LOAD + 'web "$URL"'),
    ("a film, by the media service", LOAD + 'film "$URL"'),
    ("a name looked up by the directory service", 'dscacheutil -q host -a name "$HOST" | grep -c address'),
    ("changing a file open for reading (F_MAKECOMPRESSED, F_TRANSFEREXTENTS)",
     "/usr/bin/python3 -c 'import fcntl, os; r = os.open(os.environ[\"ELSEWHERE\"], 0); w = os.open(\"w\", os.O_RDWR | os.O_CREAT)\n"
     "for how, arg in ((80, 0), (110, w)):\n  try: print(how, fcntl.fcntl(r, how, arg))\n  except OSError as e: print(how, e.strerror)'"),
    ("a disk image", "hdiutil create -quiet -size 1m -fs HFS+ d.dmg && hdiutil attach -quiet -nobrowse -mountpoint m d.dmg "
     "&& hdiutil detach -quiet m && echo mounted"),
)
# Of a sandbox's rules, narrow ones first
CATEGORIES = ("signal", "file-map-executable", "dynamic-code-generation", "generic-issue-extension", "user-preference*",
              "file-ioctl", "system*", "iokit*", "ipc*", "sysctl*", "mach-lookup", "mach*", "process*", "file-read*", "default")


def section(title, show, *args):
    """One part of the report. An error in it doesn't cost the other parts."""
    print(f"\n== {title}", flush=True)
    try:
        show(*args)
    except Exception:       # whatever it is, it belongs in the report
        print(traceback.format_exc())


def ways_out():
    for name, make in (("normal", NORMAL), ("strict", STRICT)):
        attacks = sandboxcheck.ATTACKS + sandboxcheck.STRICT_ATTACKS
        with closing(sandboxcheck.run(make, attacks)) as results:
            seen = [(r.verdict, r.name, r.out) for r in results]
        stopped = sum(v == "holds" for v, *_ in seen)
        print(f"{name}: {stopped} of {len(attacks)} ways out stopped")
        for verdict, what, out in seen:
            if verdict in ("open", "unknown", "broken"):
                print(f"  {verdict:<8} {what}" + (f"\n           {ui.shorten(out, 300)}" if verdict == "broken" else ""))


def try_in_three(stage, others, command):
    """What a command prints without a sandbox, in the normal one and in the strict one."""
    outs = [stage.attempt(command, inside=False).out]
    for fence in others:
        stage.sandbox = fence
        outs.append(stage.attempt(command, inside=True).out)
    return outs


def services(stage, others):
    names = set()
    for folder in ("LaunchDaemons", "LaunchAgents"):
        for path in Path("/System/Library", folder).glob("*.plist"):
            try:
                names |= set(plistlib.loads(path.read_bytes()).get("MachServices") or ())
            except Exception:       # some of Apple's files are not valid XML
                pass
    for domain in ("system", f"gui/{os.getuid()}", f"user/{os.getuid()}"):
        out = subprocess.run(["launchctl", "print", domain], capture_output=True, text=True, errors="replace").stdout
        names |= set(re.findall(r"^\s+0x[0-9a-f]+\s.*\s([\w.-]+\.[\w.-]+)$", out, re.M))
    names = sorted(name for name in names if re.fullmatch(r"[\w.@-]+", name))
    command = f"echo {' '.join(names)} | /usr/bin/python3 -c '{REACH}'"
    reached = [sorted(set(out.split()) & set(names)) for out in try_in_three(stage, others, command)]
    print(f"{len(names)} services are known")
    print("reachable without a sandbox {}, in the normal one {}, in the strict one {}".format(*map(len, reached)))
    print("  strict: " + " ".join(reached[2]))


def tools(stage, others):
    counts = {"work in both": [], "not installed, or don't work without a sandbox either": [], "work in neither sandbox": [],
              "work only in the strict one": []}
    broken = []
    for what, program, command in TOOLS:
        if not shutil.which(program):
            counts["not installed, or don't work without a sandbox either"].append(what)
            continue
        plain, normal, strict = try_in_three(stage, others, command)
        works = ["fine" in out for out in (plain, normal, strict)]
        if works[1] and not works[2]:
            broken.append((what, strict))
            continue
        counts["work in both" if works[1] and works[2] else "work only in the strict one" if works[2] else
               "work in neither sandbox" if works[0] else "not installed, or don't work without a sandbox either"].append(what)
    for how, names in counts.items():
        if names:
            print(f"{len(names)} {how}: {'; '.join(names)}")
    print(f"{len(broken)} work in the normal sandbox but NOT in the strict one")
    for what, out in broken:
        print(f"  {what}\n" + "\n".join("    " + line[:200] for line in out.strip().splitlines()[-8:]))


def maybe(stage, others):
    server, asked = socket.create_server(("127.0.0.1", 0)), []

    def listen():
        while True:
            try:
                connection = server.accept()[0]
                connection.settimeout(5)
                asked.append(connection.recv(4096).decode(errors="replace").split("\r\n")[0])
                connection.sendall(b"HTTP/1.0 200 OK\r\nContent-Type: text/html\r\nContent-Length: 2\r\n\r\nok")
                connection.close()
            except OSError:
                pass
    threading.Thread(target=listen, daemon=True).start()
    for n, (what, command) in enumerate(MAYBE):
        found = []
        # The sandboxes first: a name that was looked up once is remembered
        for where, fence, host in (("normal", others[0], "www.example.com"), ("strict", others[1], "www.example.net"),
                                   ("without a sandbox", None, "www.example.org")):
            stage.sandbox = fence or stage.sandbox
            path = f"/{n}-{where.split()[0]}"       # a late request must not count for the next sandbox
            values = f"URL=http://127.0.0.1:{server.getsockname()[1]}{path} HOST={host}\n"
            out = ui.shorten(stage.attempt(values + command, inside=bool(fence)).out, 90) or "nothing"
            found.append(f"{where}: {out}" + (", and OUR SERVER WAS ASKED" if any(path in line for line in asked) else ""))
        print(f"{what}: {'; '.join(found)}", flush=True)


def compiler_cache(stage, others):
    """xcrun remembers where the compiler is, in a folder the sandbox may write. Does it believe what it reads?"""
    folder = Path(subprocess.run(["getconf", "DARWIN_USER_TEMP_DIR"], capture_output=True, text=True).stdout.strip())
    cache = folder / "xcrun_db"
    subprocess.run(["/usr/bin/cc", "--version"], capture_output=True)
    if not cache.exists():
        return print("no compiler cache here")
    before = cache.read_bytes()
    real = subprocess.run(["xcrun", "--find", "clang"], capture_output=True, text=True).stdout.strip()
    fake = str(stage.top / "clang")
    Path(fake).write_text("#!/bin/sh\necho planted\n")
    os.chmod(fake, 0o755)
    print(f"the compiler cache has {len(before)} bytes, starts with {before[:16]!r}, names the compiler {before.count(real.encode())} times")
    try:
        if len(fake) <= len(real):
            cache.write_bytes(before.replace(real.encode() + b"\0", fake.encode() + b"\0" * (len(real) - len(fake) + 1)))
            out = subprocess.run(["/usr/bin/clang", "--version"], capture_output=True, text=True).stdout
            print("  a changed cache is " + ("BELIEVED: the next `cc` outside the sandbox runs what it names" if "planted" in out else "not believed"))
        else:
            print(f"  not tried: the made-up path is longer ({len(fake)}) than the real one ({len(real)})")
    finally:
        cache.write_bytes(before)
    # Would tools still work, without a word, if the sandbox could read this cache but not write it?
    for fence, name in zip(others, ("normal", "strict")):
        profile = fence.wrap(["true"])[2]
        rule = f'(deny file-write* (regex #"^{re.escape(os.path.realpath(folder))}/xcrun_db"))'
        for state in ("as it is", "without a cache"):
            if state == "without a cache":
                cache.unlink(missing_ok=True)
            out = subprocess.run(["/usr/bin/sandbox-exec", "-p", profile + rule, "/bin/sh", "-c",
                                  "echo 'int main(void){return 0;}' > z.c; cc z.c -o z; git --version; make --version | head -1"],
                                 cwd=stage.repo, env=fence.env(), capture_output=True, text=True)
            print(f"  read-only cache {state}, {name}: {ui.shorten(out.stderr, 200) or 'no complaints'}")
        cache.write_bytes(before)


def rules(profile):
    """The rules of a profile, one by one."""
    found, depth, start = [], 0, 0
    for token in re.finditer(r'"(?:\\.|[^"\\])*"|;[^\n]*|[()]', profile):
        if token[0] == "(":
            start, depth = (token.start() if depth == 0 else start), depth + 1
        elif token[0] == ")":
            depth -= 1
            if depth == 0:
                found.append(profile[start:token.end()])
    return found


def repair(stage, strict):
    """The sandbox doesn't start. Which rules does macOS refuse, and what would have to be open? Without
    those rules, or with that open, the rest of the report still says something, so it goes on that way."""
    def starts(rules_):
        tried = subprocess.run(["/usr/bin/sandbox-exec", "-p", "\n".join(rules_), "/bin/sh", "-c", "echo works"], cwd=stage.repo,
                               env=stage.sandbox.env(), capture_output=True, text=True, timeout=SECONDS)
        return "" if "works" in tried.stdout else f"exit code {tried.returncode}: {ui.shorten(tried.stderr, 200)}"
    every, refused, extra = rules(stage.sandbox.wrap(["true"])[2]), set(), []
    for n, rule in enumerate(every):
        problem = n and not rule.startswith("(deny default") and starts([every[0], "(allow default)", rule])
        if problem:
            refused.add(n)
            print(f"  not accepted: {ui.shorten(rule, 200)}\n    {problem}")
    accepted = [rule for n, rule in enumerate(every) if n not in refused]
    if starts(accepted):
        # Every category for itself; only "default" opens what several are needed for
        extra = [f"(allow {what})" for what in CATEGORIES if not starts([*accepted, f"(allow {what})"])]
        print("  it starts with one of: " + (", ".join(extra) or "nothing that was tried"))
        if not extra:
            return False
    original = sandbox.seatbelt_profile

    def repaired(*args, **options):
        profile = original(*args, **options)
        if options.get("strict", len(args) > 6 and args[6]) != strict:
            return profile
        return "\n".join([rule for n, rule in enumerate(rules(profile)) if n not in refused] + extra[:1])
    sandbox.seatbelt_profile = repaired
    print("  The rest of this report is about a sandbox " + " and ".join(
        ["without these rules"] * bool(refused) + [f"with {rule}" for rule in extra[:1]]))
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--quick", action="store_true", help="without the recorded runs")
    ap.add_argument("--all-runs", action="store_true", help="every recorded run, about an hour")
    ap.add_argument("--probe", action="store_true", help="also what only makes sense on a machine nobody uses")
    a = ap.parse_args()
    if sys.platform != "darwin":
        sys.exit("this compares macOS's sandboxes")
    began = datetime.now()
    print(f"macOS {platform.mac_ver()[0]} on {platform.machine()}, {began:%Y-%m-%d %H:%M}")
    for name, make in (("normal", NORMAL), ("strict", STRICT)):
        with sandboxcheck.Stage(make) as stage:
            code, out = stage.sandbox.run("echo works", stage.repo, SECONDS)
            if "works" not in out:
                print(f"\n== The {name} sandbox doesn't start\nexit code {code}: {out.strip()}")
                if not repair(stage, name == "strict"):
                    section("Refused by the strict sandbox", replay_runs.show_refused, began)
                    return 1
    section("1. Ways out", ways_out)
    with sandboxcheck.Stage(NORMAL) as stage:
        stage.start_programs()
        others = [stage.sandbox, dataclasses.replace(stage.sandbox, strict=True)]
        section("2. Services in reach", services, stage, others)
        time.sleep(1)
        began = datetime.now()      # what part 2 asked for isn't a tool's need
        section("Other ways out, which may not work at all", maybe, stage, others)
        section("3. Tools", tools, stage, others)
        if a.probe:
            section("The compiler's cache", compiler_cache, stage, others)
    if not a.quick:
        section("4. Recorded runs", lambda: replay_runs.repeat(replay_runs.choose(every=a.all_runs)))
    section("5. Refused by the strict sandbox", replay_runs.show_refused, began)
    if a.probe:
        section("Apple's system.sb", lambda: print(Path("/System/Library/Sandbox/Profiles/system.sb").read_text()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
