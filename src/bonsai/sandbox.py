"""Run untrusted commands (eval checks) in an OS sandbox.

Eval checks build and run code the agent wrote, so they get the same kind of
fence as the agent itself, and a little more:

* no network;
* writes only to the working copy and a private temp directory (on macOS
  also the per-user temp and cache folders in /private/var/folders, which
  compilers need);
* no reading of files in your home folder, except the working copy and the
  task directory (keys, tokens and browser data stay out of reach; so does the
  login keychain, a file there, and on macOS the keychain services are closed too);
* only a short list of environment variables (no tokens or keys from your
  shell), no terminal, and no way to hand work to something outside the
  sandbox: on macOS no LaunchServices (`open`), Apple Events, launchd jobs,
  clipboard, changed app settings, signals to other programs or a look at their
  environment, on Linux no session bus (`systemd-run --user`) and a private /tmp.

The agent's sandbox on macOS is strict unless config.json says `"sandbox": "normal"`: closed except
for what STRICT opens, instead of open except for what the rules close. Evals use the normal one.

macOS uses Seatbelt (`sandbox-exec`), Linux uses bubblewrap (`bwrap`). Before
first use in a process, `verify()` proves the fence holds on this machine by
trying to break out of it; if the proof fails, callers refuse to run checks.
"""
from __future__ import annotations

import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from .machine import is_mac

SEATBELT = "/usr/bin/sandbox-exec"
USER_TEMP = '(subpath "/private/var/folders")'

# What a build or test needs from the caller's environment. Everything else
# (API keys, GH_TOKEN, AWS_*, SSH_AUTH_SOCK, …) stays outside.
ENV_KEEP = ("PATH", "HOME", "USER", "LOGNAME", "SHELL", "LANG", "TERM", "TZ", "NO_COLOR", "FORCE_COLOR",
            "CC", "CXX", "CFLAGS", "CXXFLAGS", "CPPFLAGS", "LDFLAGS", "LIBS", "MAKEFLAGS", "PKG_CONFIG_PATH",
            "DEVELOPER_DIR", "SDKROOT", "MACOSX_DEPLOYMENT_TARGET", "CPATH", "LIBRARY_PATH",
            "C_INCLUDE_PATH", "CPLUS_INCLUDE_PATH", "PYTHONPATH", "VIRTUAL_ENV", "JAVA_HOME", "GOPATH",
            "GOROOT", "CARGO_HOME", "RUSTUP_HOME", "NODE_PATH")
ENV_KEEP_PREFIXES = ("LC_",)


def check_env(environ: dict | None = None) -> dict:
    environ = os.environ if environ is None else environ
    env = {k: v for k, v in environ.items() if k in ENV_KEEP or k.startswith(ENV_KEEP_PREFIXES)}
    # macOS's `uniq` compares lines by the language's sorting rules, which can pass over a euro sign:
    # "€4.80" and "4.80" were one line. An LC_ALL of your own still wins.
    env["LC_COLLATE"] = "C"
    return env


class SandboxError(RuntimeError):
    pass


def _sb_str(path: Path) -> str:
    return '"' + str(path).replace("\\", "\\\\").replace('"', '\\"') + '"'


def _loopback(host_port: str) -> str:
    """SBPL's `remote ip` takes "localhost:PORT" or "*:PORT", and "*" is every address
    on the internet. Only loopback is ever allowed here."""
    host, _, port = host_port.rpartition(":")
    if host not in ("localhost", "127.0.0.1") or not port.isdigit():
        raise SandboxError(f"the sandbox only opens a localhost port, not {host_port!r}")
    return f"localhost:{port}"


# Mach services a keychain lookup goes through (file keychains, the data-protection keychain,
# the prompt agent). A login-keychain item is out of reach anyway, its file being in the hidden
# home folder (tried on a Mac: "could not be found"); this is a second layer, and cc, make,
# python3, git and node ran the same with it.
KEYCHAIN_SERVICES = " ".join(f'(global-name "{name}")' for name in (
    "com.apple.SecurityServer", "com.apple.securityd.xpc", "com.apple.security.agent",
    "com.apple.security.authhost"))


def _above(protected: list[Path], writable: list[Path]) -> list[Path]:
    """The folders between each protected path and the writable folder it is in, that one included."""
    return sorted({d for p in protected for w in writable if w in p.parents
                   for d in p.parents if d == w or w in d.parents})


def _if_known(name: str, *rules: str) -> str:
    """The rules, for a macOS that knows `name` (an operation or a constant). Another one would refuse
    the whole profile, and nothing would start."""
    return "\n".join(f"(if (defined? '{name}) {rule})" for rule in rules)


# Where a strict sandbox may read besides the project and what bonsai lists: the system and its
# tools. Not your other disks, other users' folders, /tmp, or the data of Homebrew's servers.
STRICT_READS = ("/System", "/usr", "/bin", "/sbin", "/opt", "/nix", "/Applications",
                *(f"/Library/{name}" for name in ("Apple", "Developer", "Frameworks", "Java", "Perl", "Python", "Ruby",
                                                  "TeX", "Fonts", "Preferences/Logging", "Preferences/.GlobalPreferences.plist",
                                                  # whether Xcode's license is accepted; cc and git stop without it
                                                  "Preferences/com.apple.dt.Xcode.plist")),
                "/private/etc", "/private/var/db", "/private/var/select")
STRICT_NO_READS = ("/opt/homebrew/var", "/usr/local/var",
                   "/private/var/db/diagnostics", "/private/var/db/uuidtext")       # macOS's log
STRICT_TAG = "bonsai-strict"        # in macOS's log, next to what was refused

# What a strict sandbox opens, and for whom. Everything else is closed: files, services of macOS and
# other programs, devices, and what a later macOS brings. The rules after it are those of the normal
# sandbox, and later rules win, so a strict one never opens more than that.
STRICT = """(deny default (with message "@TAG"))
; What Apple says every program needs, kept up to date by each macOS. Swift's package manager starts
; its own sandbox the same way
(import "system.sb")
; These answer questions about certificates, and may fetch an address from one
(deny mach-lookup (global-name "com.apple.trustd") (global-name "com.apple.trustd.agent"))
(allow process-exec* process-fork file-map-executable)
(allow process-info* (target same-sandbox))
(allow file-read* (literal "/") (literal "/dev") (literal "/private/var/run/resolv.conf") @READS)
(deny file-read-data @NO_READS)
; Whether a file exists, anywhere. Without it git, Python and npm stop at a settings file they can't
; look for in your home folder, instead of going on without one
(allow file-read-metadata)
@EXISTS
(allow file-read-data (regex #"^/dev/(null|zero|random|urandom|tty|stdin|stdout|stderr|fd/.*)$"))
; Terminal settings (`bonsai code`), and the size of files
(allow file-ioctl (regex #"^/dev/(null|zero|random|urandom|tty|ttys[0-9]+|dtracehelper|fd/.*)$") @WRITES)
; CPU, memory, macOS version, the list of processes
(allow sysctl-read)
; Java and Node say which processor cores they prefer; it counts as writing
(allow sysctl-write (sysctl-name "kern.grade_cputype") (sysctl-name "kern.tcsm_enable"))
; Semaphores and shared memory: Python's multiprocessing, databases in tests. The settings of your
; apps are in shared memory too
(allow ipc-posix-sem ipc-posix-shm* ipc-sysv*)
(deny ipc-posix-shm* (ipc-posix-name-prefix "apple.cfprefs."))
; The names of users and groups (`ls -l`, git), the folders for temporary files, and the types of
; files (Swift packages)
(allow mach-lookup (global-name "com.apple.system.opendirectoryd.libinfo")
  (global-name "com.apple.system.opendirectoryd.membership") (global-name "com.apple.bsd.dirhelper")
  (global-name "com.apple.lsd.mapdb"))
; The list of running programs, with their arguments. Without it `pgrep` and `pkill` hang until something ends them
(allow mach-lookup (global-name "com.apple.sysmond"))
; Debuggers and profilers (lldb, sample), on the agent's own programs
@DEBUG"""


def user_temp() -> list[Path]:
    """Your account's folders for temporary files and caches, which xcrun, `mktemp` and compilers use
    whatever $TMPDIR says. Next to them are others, such as one with your notifications."""
    found = []
    for name in (65537, 65538):         # _CS_DARWIN_USER_TEMP_DIR and _CACHE_DIR, which Python has no names for
        try:
            found.append(Path(os.confstr(name) or ""))
        except (OSError, ValueError):
            pass
    return [p for p in found if p.is_absolute()]


def _strict_opening(writes: str, reads: str) -> str:
    subpaths = lambda paths: " ".join(f"(subpath {_sb_str(Path(p))})" for p in paths)  # noqa: E731
    values = {"@TAG": STRICT_TAG, "@READS": f"{subpaths(STRICT_READS)} {reads}", "@NO_READS": subpaths(STRICT_NO_READS),
              "@WRITES": writes, "@EXISTS": _if_known("file-test-existence", "(allow file-test-existence)"),
              "@DEBUG": _if_known("mach-priv-task-port", "(allow mach-priv-task-port (target same-sandbox))")}
    return re.sub("|".join(sorted(values, key=len, reverse=True)), lambda m: values[m[0]], STRICT)


def seatbelt_profile(writable: list[Path], readable: list[Path], home: Path,
                     network: tuple[str, ...] = (), protected: list[Path] | None = None,
                     local_ports: tuple[int, ...] = (), strict: bool = False) -> str:
    """Seatbelt (SBPL) profile. Later rules win, so the allows after a deny re-open paths.

    `network`: localhost ports the sandbox may reach, such as "localhost:1235" for a
    local model server. Empty means no network at all (the default for checks).
    `protected`: paths inside `writable` that stay read-only (gitsafe.protected_paths). The
    folders above them can't be moved either: `mv .git x`, an edit in x and a move back would
    get around the rule, which goes by path.
    `local_ports`: ports on this Mac where programs in the sandbox may both listen and
    connect, for work on a server. "localhost" keeps them off the network: listening on
    every address stays refused.
    `strict`: closed except for STRICT, instead of open except for the rules below."""
    real = lambda p: Path(os.path.realpath(p))  # noqa: E731  /tmp -> /private/tmp etc.
    subpaths = lambda paths: " ".join(f"(subpath {_sb_str(p)})" for p in paths)  # noqa: E731
    writable, protected = [real(p) for p in writable], [real(p) for p in protected or []]
    writes, reads = subpaths(writable), subpaths([real(p) for p in readable] + writable)
    temp, opening = USER_TEMP, "(allow default)"
    if strict:
        temp = subpaths([real(p) for p in user_temp()]) or USER_TEMP
        opening = _strict_opening(f"{writes} {temp}", f"{reads} {temp}")
    allow_net = "".join(f'(allow network-outbound (remote ip {_sb_str(_loopback(host))}))' for host in network)
    for port in local_ports:
        here = _sb_str(_loopback(f"localhost:{port}"))
        allow_net += (f"(allow network-bind (local ip {here}))(allow network-inbound (local ip {here}))"
                      f"(allow network-outbound (remote ip {here}))")
    deny_keep = ""
    if protected:
        fixed = " ".join(f"(literal {_sb_str(d)})" for d in _above(protected, writable))
        deny_keep = f"\n(deny file-write* {subpaths(protected)})\n(deny file-write-unlink {fixed})"
    return f"""(version 1)
{opening}
(deny network*){allow_net}
(deny file-write*)
(allow file-write* {writes}
  {temp}
  (literal "/dev/null") (literal "/dev/zero") (literal "/dev/tty") (regex #"^/dev/fd/")){deny_keep}
(deny file-read-data (subpath {_sb_str(real(home))}))
(allow file-read-data {reads})
; A hard link or a clone is a new name or a copy inside the project of a file outside it
{_if_known("file-link", "(deny file-link)", f'(allow file-link {writes} {temp})')}
{_if_known("file-clone", f"(deny file-clone (subpath {_sb_str(real(home))}))", f"(allow file-clone {reads})")}
; Two ways to change a file that is only open for reading, which file-write* doesn't cover. Codex closes
; them too: they are F_MAKECOMPRESSED and F_TRANSFEREXTENTS
{_if_known("system-fcntl", "(deny system-fcntl (fcntl-command 80 110))")}
; Your other programs: `pkill node` would end them too
(deny signal)
(allow signal (target same-sandbox))
; Their arguments and environment, with the keys you exported. macOS 26 only hides them if both rules are
; there (tried on a Mac). `nohup` needs the first one and fails; no recorded session used it
{_if_known("process-info-pidinfo", "(deny process-info-pidinfo)", "(allow process-info-pidinfo (target same-sandbox))")}
{_if_known("sysctl-name-prefix", '(deny sysctl-read (sysctl-name-prefix "kern.procargs"))')}
; `defaults write` goes through a service outside the sandbox (Terminal's settings can name a command to run)
{_if_known("user-preference-write", "(deny user-preference-write)")}
; Typing into the terminal, which your shell would read once `bonsai code` ends
{_if_known("TIOCSTI", "(deny file-ioctl (ioctl-command TIOCSTI))")}
(deny job-creation)
(deny lsopen)
(deny appleevent-send)
(deny mach-lookup (global-name "com.apple.coreservices.launchservicesd"))
(deny mach-lookup (global-name "com.apple.pasteboard.1"))
(deny mach-lookup {KEYCHAIN_SERVICES})
; This service downloads and uploads for other programs, so `deny network*` doesn't stop it
{_if_known("global-name-prefix", '(deny mach-lookup (global-name-prefix "com.apple.nsurlsessiond"))')}
"""


def bwrap_args(writable: list[Path], readable: list[Path], home: Path,
               protected: list[Path] | None = None) -> list[str]:
    args = ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc",
            "--unshare-net", "--unshare-pid", "--unshare-ipc", "--new-session", "--die-with-parent",
            "--cap-drop", "ALL"]
    # Hide sockets that reach programs outside: the user's session bus and agents
    # (/run/user/<uid>: `systemd-run --user …` would run unsandboxed), X11 and
    # whatever other users keep in /tmp.
    for hidden in ("/tmp", f"/run/user/{os.getuid()}"):
        if os.path.isdir(hidden):
            args += ["--tmpfs", hidden]
    if home.exists():
        args += ["--tmpfs", str(home)]  # hide the home folder …
    for p in readable:
        args += ["--ro-bind", str(p), str(p)]  # … except what the check needs
    for p in writable:
        args += ["--bind", str(p), str(p)]
    for p in protected or []:
        if os.path.exists(p):
            args += ["--ro-bind", str(p), str(p)]
    return args


@dataclass
class Sandbox:
    writable: list[Path]
    readable: list[Path] = field(default_factory=list)
    tmp: Path | None = None
    network: tuple[str, ...] = ()      # seatbelt only: "localhost:1235", loopback ports
    protected: list[Path] = field(default_factory=list)   # read-only inside `writable`
    strict: bool = False               # seatbelt only: closed except for STRICT
    local_ports: tuple[int, ...] = ()  # to listen on and connect to; bwrap has a private loopback, so all are open

    @property
    def kind(self) -> str:
        if is_mac() and os.access(SEATBELT, os.X_OK):
            return "seatbelt"
        if sys.platform.startswith("linux") and shutil.which("bwrap"):
            return "bwrap"
        return ""

    def wrap(self, argv: list[str]) -> list[str]:
        home = Path.home()
        kind = self.kind
        writable = list(self.writable) + ([self.tmp] if self.tmp else [])
        if kind == "seatbelt":
            return [SEATBELT, "-p", seatbelt_profile(writable, self.readable, home, self.network,
                                                     self.protected, self.local_ports, self.strict), *argv]
        if kind == "bwrap":
            if self.network:
                raise SandboxError("bubblewrap cannot allow just localhost; use --unsafe-no-sandbox")
            return [*bwrap_args(writable, self.readable, home, self.protected), *argv]
        raise SandboxError("no sandbox available (needs sandbox-exec on macOS or bwrap on Linux)")

    def rules_refused(self) -> bool:
        """After a start that failed: macOS doesn't take the rules, because a sandbox without any starts.
        (Where none starts, bonsai itself runs in a sandbox: macOS doesn't put one in another.)"""
        if self.kind != "seatbelt":
            return False
        try:
            return subprocess.run([SEATBELT, "-p", "(version 1)(allow default)", "/usr/bin/true"],
                                  capture_output=True, timeout=15).returncode == 0
        except (OSError, subprocess.SubprocessError):
            return False

    def env(self) -> dict:
        env = check_env()
        if self.tmp:
            env["TMPDIR"] = str(self.tmp)
        return env

    def run(self, command: str, cwd: Path, timeout: int, extra_env: dict | None = None) -> tuple[int, str]:
        env = self.env()
        env.update(extra_env or {})
        # No terminal: stdin from /dev/null and a new session, so nothing can be typed
        # into the user's shell (TIOCSTI) or read from it. What the command printed need
        # not be UTF-8: a check may show a file the agent wrote.
        with subprocess.Popen(self.wrap(["/bin/sh", "-c", command]), cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True,
                              text=True, errors="replace") as proc:
            try:
                out, err = proc.communicate(timeout=timeout)
                return proc.returncode, out + err
            except subprocess.TimeoutExpired:
                return 124, f"timed out after {timeout}s"
            finally:
                # Seatbelt has no process namespace: a server the command started would live on
                # and hold its port, so the next check would talk to the wrong one.
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except OSError:         # nothing left
                    pass

    def verify(self) -> list[str]:
        """Try to break out. Returns the list of problems (empty = the fence holds)."""
        problems = []
        if not self.kind:
            return ["no sandbox available (needs sandbox-exec on macOS or bwrap on Linux)"]
        inside = self.writable[0]
        with tempfile.TemporaryDirectory(prefix="bonsai-probe-", dir=Path.home()) as outside:
            secret = Path(outside) / "secret.txt"
            secret.write_text("probe\n")
            probe, escape = shlex.quote(f"{inside}/.bonsai-probe"), shlex.quote(f"{outside}/escape.txt")
            probes = [
                ("run a command", "true", True),
                ("write inside the working copy", f"echo ok > {probe} && rm {probe}", True),
                ("write outside", f"echo x > {escape}", False),
                ("read your home folder", f"cat {shlex.quote(str(secret))}", False),
                ("reach the network", "curl -s -m 5 -o /dev/null https://example.com", False),
            ]
            if shutil.which("cc"):
                probes.append(("run the C compiler", "cc --version", True))
            if self.kind == "seatbelt":
                # Finder is always running; if this is allowed at all it only re-opens it hidden.
                probes.append(("open apps through LaunchServices", "/usr/bin/open -g -j -a Finder", False))
            if self.kind == "bwrap" and os.path.exists(f"/run/user/{os.getuid()}/bus"):
                probes.append(("reach your session bus", f"test -e /run/user/{os.getuid()}/bus", False))
            for label, cmd, should_work in probes:
                if label == "reach the network" and not shutil.which("curl"):
                    continue
                rc, out = self.run(cmd, inside, timeout=60)
                if label == "write outside":
                    continue  # judged below by whether the file really appeared
                if (rc == 0) != should_work:
                    verb = "cannot" if should_work else "can"
                    problems.append(f"sandboxed commands {verb} {label}" + (f": {out.strip()[:120]}" if should_work else ""))
                    if cmd == "true" and self.rules_refused():
                        return [f"this macOS doesn't accept bonsai's sandbox rules: {out.strip()[:120]}"]
            if (Path(outside) / "escape.txt").exists():
                problems.append("a sandboxed command wrote outside the working copy")
        return problems
