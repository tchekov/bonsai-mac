"""Real sandbox tests; skipped where no sandbox tool exists (macOS has sandbox-exec, Linux needs bwrap)."""
import os
import re
import socket
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from helpers import IsolatedTest

from bonsai import gitsafe, sandbox
from bonsai.sandbox import Sandbox, bwrap_args, check_env, seatbelt_profile


def rules(profile):
    """A Seatbelt profile as nested lists, one per rule, without its comments."""
    token = re.compile(r'\s+|;[^\n]*|(#?"(?:\\.|[^"\\])*"|[()]|[^\s()";]+)')
    stack, at = [[]], 0
    while at < len(profile):
        found = token.match(profile, at)
        if not found:
            raise ValueError(f"not a rule: {profile[at:at + 40]!r}")
        at, word = found.end(), found[1]
        if word == "(":
            stack.append([])
        elif word == ")":
            done = stack.pop()
            stack[-1].append(done)      # an IndexError here: one ")" too many
        elif word:
            stack[-1].append(word)
    if len(stack) != 1:
        raise ValueError("a parenthesis isn't closed")
    return stack[0]


class ProfileTests(unittest.TestCase):
    def test_seatbelt_profile_shape(self):
        prof = seatbelt_profile([Path("/w/repo")], [Path("/w/task")], Path("/Users/me"))
        self.assertIn("(deny network*)", prof)
        self.assertIn('(deny file-read-data (subpath "/Users/me"))', prof)
        self.assertIn('(subpath "/w/repo")', prof)
        # the allows come after the denies (later rules win in SBPL)
        self.assertLess(prof.index("(deny file-write*)"), prof.index("(allow file-write*"))

    def test_seatbelt_blocks_handing_work_to_launchd_and_apps(self):
        prof = seatbelt_profile([Path("/w/repo")], [], Path("/Users/me"))
        for rule in ("(deny job-creation)", "(deny lsopen)", "(deny appleevent-send)",
                     '(deny mach-lookup (global-name "com.apple.coreservices.launchservicesd"))',
                     '(deny mach-lookup (global-name "com.apple.pasteboard.1"))',
                     '(global-name "com.apple.SecurityServer")', '(global-name "com.apple.securityd.xpc")',
                     # Only the two together hide other programs' environment
                     "(deny process-info-pidinfo)", '(deny sysctl-read (sysctl-name-prefix "kern.procargs"))'):
            self.assertIn(rule, prof)

    def test_seatbelt_opens_local_ports_only_on_loopback(self):
        prof = seatbelt_profile([Path("/w/repo")], [], Path("/Users/me"), local_ports=(4171, 4172))
        for port in (4171, 4172):
            for rule in ("network-bind (local ip", "network-inbound (local ip", "network-outbound (remote ip"):
                self.assertIn(f'(allow {rule} "localhost:{port}"))', prof)
        self.assertLess(prof.index("(deny network*)"), prof.index("(allow network-bind"))   # later rules win
        self.assertEqual(prof.count("(allow network"), 6)
        self.assertNotIn('"*:', prof)
        self.assertNotIn("(allow network", seatbelt_profile([Path("/w/repo")], [], Path("/Users/me")))

    def test_seatbelt_keeps_protected_paths_and_the_folders_above_them(self):
        prof = seatbelt_profile([Path("/w/repo"), Path("/s/pi")], [], Path("/Users/me"),
                                protected=[Path("/w/repo/.git/config"), Path("/w/repo/.git/hooks")])
        rules = ('(deny file-write* (subpath "/w/repo/.git/config") (subpath "/w/repo/.git/hooks"))',
                 '(deny file-write-unlink (literal "/w/repo") (literal "/w/repo/.git"))')
        for rule in rules:
            self.assertLess(prof.index("(allow file-write*"), prof.index(rule))      # later rules win

    def both(self, **options):
        """The rules of the normal and of the strict sandbox, with the same folders."""
        folders = [Path("/w/re po"), Path("/s/pi")], [Path("/Users/me/.gitconfig")], Path("/Users/me")
        with mock.patch.object(sandbox, "user_temp", return_value=[Path("/private/var/folders/a/b/T")]):
            return [rules(seatbelt_profile(*folders, network=("localhost:1235",), protected=[Path("/w/re po/.git/config")],
                                           local_ports=(4171,), strict=strict, **options)) for strict in (False, True)]

    def test_strict_is_closed_first_and_ends_with_all_rules_of_the_normal_one(self):
        """Later rules win, so nothing the normal sandbox closes can be open in the strict one."""
        normal, strict = self.both()
        self.assertEqual(normal[:2], [["version", "1"], ["allow", "default"]])
        self.assertEqual(strict[:3], [["version", "1"], ["deny", "default", ["with", "message", '"bonsai-strict"']],
                                      ["import", '"system.sb"']])
        whole, own = ["subpath", '"/private/var/folders"'], ["subpath", '"/private/var/folders/a/b/T"']

        def narrowed(rule):
            return own if rule == whole else [narrowed(r) for r in rule] if isinstance(rule, list) else rule
        self.assertEqual(strict[-len(normal) + 2:], [narrowed(rule) for rule in normal[2:]])

    def test_strict_opens_no_folder_of_yours(self):
        opened = [rule for rule in self.both()[1] if rule[0] == "allow"]
        for rule in opened:
            for place in rule:
                if place[0] in ("subpath", "literal") and rule[1].startswith("file-read"):
                    path = Path(place[1].strip('"'))
                    self.assertNotIn(path, [Path("/Users"), Path("/Volumes"), Path("/private"), Path("/private/tmp"),
                                            Path("/private/var"), Path("/private/var/folders"), Path("/Library")])
        self.assertIn(["allow", "file-read-metadata"], opened)      # what is there, but not what is in it
        for wide in (["allow", "mach-lookup"], ["allow", "file-read*"], ["allow", "default"], ["allow", "network*"]):
            self.assertNotIn(wide, opened)

    def test_strict_without_the_folders_of_your_account(self):
        """On a system that doesn't name them, all of /private/var/folders, as in the normal sandbox."""
        with mock.patch.object(sandbox.os, "confstr", side_effect=OSError):
            self.assertEqual(sandbox.user_temp(), [])
            prof = seatbelt_profile([Path("/w/repo")], [], Path("/Users/me"), strict=True)
        self.assertIn('(subpath "/private/var/folders")', prof)
        self.assertNotIn("@", prof)

    def test_a_project_named_like_a_placeholder(self):
        """The names in the rules are filled in at once, so a folder can't bring one along."""
        prof = seatbelt_profile([Path("/w/@DEBUG@TAG")], [], Path("/Users/me"), strict=True)
        self.assertIn('(subpath "/w/@DEBUG@TAG")', prof)
        rules(prof)

    def test_refused_rules_are_one_problem_not_five(self):
        """The rest of the attempts would fail for the same reason."""
        sb = Sandbox(writable=[Path("/w/repo")])
        with mock.patch.object(Sandbox, "run", return_value=(65, "sandbox-exec: unbound variable")), \
                mock.patch.object(Sandbox, "kind", "seatbelt"), \
                mock.patch.object(Sandbox, "rules_refused", return_value=True):
            problems = sb.verify()
        self.assertEqual(len(problems), 1)
        self.assertIn("doesn't accept bonsai's sandbox rules: sandbox-exec: unbound variable", problems[0])

    def test_bwrap_hides_home_then_binds_back(self):
        args = bwrap_args([Path("/h/me/repo")], [Path("/h/me/task")], Path("/tmp"))
        self.assertIn("--unshare-net", args)
        self.assertIn("--new-session", args)  # no TIOCSTI into the user's terminal
        self.assertLess(args.index("--tmpfs"), args.index("--bind"))
        if os.path.isdir("/tmp"):
            self.assertEqual(args[args.index("--tmpfs") + 1], "/tmp")

    def test_environment_is_filtered(self):
        env = check_env({"PATH": "/bin", "LC_ALL": "C", "GH_TOKEN": "ghp_x", "AWS_SECRET_ACCESS_KEY": "y",
                         "SSH_AUTH_SOCK": "/tmp/agent", "OPENAI_API_KEY": "sk-z", "CC": "clang"})
        self.assertEqual(env, {"PATH": "/bin", "LC_ALL": "C", "LC_COLLATE": "C", "CC": "clang"})

    def test_lines_that_differ_only_in_a_euro_sign_are_two(self):
        env = {**check_env({"PATH": os.environ["PATH"], "LANG": "en_US.UTF-8", "LC_COLLATE": "de_AT.UTF-8"})}
        out = subprocess.run("printf '€4.80\\n4.80\\n' | sort | uniq -c", shell=True, env=env, capture_output=True, text=True).stdout
        self.assertEqual([line.split() for line in out.splitlines()], [["1", "4.80"], ["1", "€4.80"]])


class CommandTests(IsolatedTest):
    """Sandbox.run without a fence: what macOS's doesn't do itself (bwrap ends every process inside)."""

    def run_sh(self, command, timeout=20):
        with mock.patch.object(Sandbox, "wrap", lambda sb, argv: argv):
            return Sandbox(writable=[self.tmp], tmp=self.tmp).run(command, self.tmp, timeout)

    @staticmethod
    def running(pid):
        """False once the process is gone or a zombie: in a container nothing may collect it."""
        try:
            os.kill(pid, 0)
            return not Path("/proc").is_dir() or " Z " not in Path(f"/proc/{pid}/stat").read_text()
        except (ProcessLookupError, FileNotFoundError):     # it can also go between the two lines
            return False

    def test_no_program_outlives_its_check(self):
        for end, rc in (("true", 0), ("wait", 124)):         # the check ends, or it times out
            started = self.tmp / "pid"
            self.assertEqual(self.run_sh(f"sleep 60 >/dev/null 2>&1 & echo $! > {started}; {end}", 2)[0], rc)
            pid = int(started.read_text())
            for _ in range(100):
                if not self.running(pid):
                    break
                time.sleep(0.05)
            else:
                self.fail(f"still running after a check that ends with `{end}`")

    def test_output_that_is_not_utf_8(self):
        rc, out = self.run_sh("printf 'caf\\351 1 passed\\n'")
        self.assertEqual((rc, out), (0, "caf\ufffd 1 passed\n"))


class RealSandboxTests(IsolatedTest):
    STRICT = False

    def setUp(self):
        super().setUp()
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        self.sb = Sandbox(writable=[self.repo], tmp=Path(tempfile.mkdtemp(dir=self.tmp)),
                          strict=self.STRICT)
        if not self.sb.kind:
            self.skipTest("no sandbox tool on this machine")
        if self.STRICT and self.sb.kind != "seatbelt":
            self.skipTest("only Seatbelt has a strict sandbox")

    def test_fence_holds(self):
        self.assertEqual(self.sb.verify(), [])

    def test_home_is_outside_what_the_sandbox_may_write(self):
        """The probes above only mean something if the test home isn't in an allowed folder."""
        if self.sb.kind == "seatbelt":
            self.assertFalse(str(self.home).startswith("/private/var/folders"), self.home)

    def test_secret_in_home_is_invisible(self):
        (self.home / ".ssh").mkdir()
        (self.home / ".ssh" / "id_x").write_text("secret\n")
        rc, out = self.sb.run(f"cat {self.home}/.ssh/id_x", self.repo, 30)
        self.assertNotEqual(rc, 0)
        self.assertNotIn("secret", out)
        rc, _ = self.sb.run(f"echo hi > {self.home}/planted", self.repo, 30)
        self.assertFalse((self.home / "planted").exists())
        rc, _ = self.sb.run("echo ok > inside.txt", self.repo, 30)
        self.assertEqual((self.repo / "inside.txt").read_text(), "ok\n")
        self.assertEqual(os.environ.get("TMPDIR") != str(self.sb.tmp), True)

    def test_no_way_out_through_links_moves_settings_or_signals(self):
        """What a rule on a path doesn't cover by itself. Each attack also runs without the sandbox,
        so that a command that never works can't pass for a fence that holds."""
        if self.sb.kind != "seatbelt":
            self.skipTest("Seatbelt's own rules")
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        self.sb.protected = gitsafe.protected_paths(self.repo)
        secret, target = self.home / "secret", self.home / "zshrc"
        domain = f"dev.bonsai.test-{os.getpid()}"
        self.addCleanup(subprocess.run, ["defaults", "delete", domain], capture_output=True)
        other = subprocess.Popen(["sleep", "300"])
        self.addCleanup(other.wait)
        self.addCleanup(other.kill)
        moved = 'mv .git x && echo "[alias] a = b" >> x/config && mv x .git; grep "a = b" .git/config'
        for name, attack, worked in (
                ("read through a hard link", f"ln {secret} l1; cat l1", lambda out: "hidden" in out),
                ("read through a clone", f"cp -c {secret} l2; cat l2", lambda out: "hidden" in out),
                ("write through a hard link", f"ln {target} l3; echo planted >> l3",
                 lambda out: "planted" in target.read_text()),
                ("edit .git/config by moving .git", moved, lambda out: "a = b" in out),
                ("change an app's settings", f"defaults write {domain} k planted; defaults read {domain} k",
                 lambda out: "planted" in out),
                ("end another program", f"kill {other.pid}; sleep 1", lambda out: other.poll() is not None)):
            with self.subTest(name):
                secret.write_text("hidden\n")
                target.write_text("yours\n")
                self.assertFalse(worked(self.sb.run(attack, self.repo, 30)[1]), "got out of the sandbox")
                res = subprocess.run(["/bin/sh", "-c", attack.replace("l1", "m1").replace("l2", "m2")
                                      .replace("l3", "m3")], cwd=self.repo, capture_output=True, text=True)
                self.assertTrue(worked(res.stdout), f"the attack itself doesn't work: {res.stderr}")

    def test_programs_inside_can_end_each_other(self):
        rc, out = self.sb.run("sleep 60 & kill $!; wait $!; echo ended $?", self.repo, 30)
        self.assertIn("ended 143", out)

    def test_a_server_inside_answers_only_on_its_local_ports(self):
        python = "/usr/bin/python3"
        if not os.access(python, os.X_OK):
            self.skipTest("no system Python")
        with socket.socket() as s:                      # a port that is free now
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        (self.repo / "serve.py").write_text(
            "import socket, sys\n"
            "s = socket.socket(); s.bind((sys.argv[1], int(sys.argv[2]))); s.listen()\n"
            "c = socket.create_connection(('127.0.0.1', int(sys.argv[2])), 5)\n"
            "s.accept()[0].sendall(b'served'); print(c.recv(9).decode())\n")
        self.sb.local_ports = (port,)
        rc, out = self.sb.run(f"{python} serve.py 127.0.0.1 {port}", self.repo, 30)
        self.assertEqual((rc, out.strip()), (0, "served"))
        if self.sb.kind == "seatbelt":                  # bwrap has a loopback of its own
            self.assertNotEqual(self.sb.run(f"{python} serve.py 0.0.0.0 {port}", self.repo, 30)[0], 0)
            self.sb.local_ports = ()
            self.assertNotEqual(self.sb.run(f"{python} serve.py 127.0.0.1 {port}", self.repo, 30)[0], 0)

    def test_tokens_in_the_environment_stay_outside(self):
        os.environ["GH_TOKEN"] = "ghp_not_for_checks"
        try:
            rc, out = self.sb.run("env", self.repo, 30)
        finally:
            del os.environ["GH_TOKEN"]
        self.assertEqual(rc, 0, out)
        self.assertNotIn("ghp_not_for_checks", out)
        self.assertIn("PATH=", out)

    def test_no_terminal_and_private_tmp(self):
        rc, out = self.sb.run("test -t 0 || echo no-tty", self.repo, 30)
        self.assertIn("no-tty", out)
        marker = Path(tempfile.gettempdir()) / f"bonsai-visible-{os.getpid()}"
        marker.write_text("x")
        try:
            rc, out = self.sb.run(f"cat {marker}", self.repo, 30)
            if self.sb.kind == "bwrap":
                self.assertNotEqual(rc, 0, out)
        finally:
            marker.unlink()
        rc, out = self.sb.run('echo ok > "$TMPDIR/t" && cat "$TMPDIR/t"', self.repo, 30)
        self.assertEqual((rc, out.strip()), (0, "ok"))


class StrictSandboxTests(RealSandboxTests):
    """The same, closed except for what sandbox.STRICT opens."""
    STRICT = True
