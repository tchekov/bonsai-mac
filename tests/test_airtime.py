"""The airtime problem: its stored results, and that its servers never outlive a check."""
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

from helpers import only_if_changed

CHECK = Path(__file__).resolve().parents[1] / "evals" / "problems" / "airtime" / "check"
sys.path.insert(0, str(CHECK))
sys.dont_write_bytecode, _before = True, sys.dont_write_bytecode
_others = {name: sys.modules.pop(name, None) for name in ("run", "make_cases", "variants")}     # waterbook's
try:
    import make_cases
    import run as checks
    import simple
    import variants
finally:
    sys.dont_write_bytecode = _before
    sys.path.remove(str(CHECK))
    for _name, _module in _others.items():
        sys.modules.pop(_name, None)
        if _module:
            sys.modules[_name] = _module


def node_version() -> tuple:
    if not shutil.which("node"):
        return ()
    out = subprocess.run(["node", "--version"], capture_output=True, text=True).stdout
    return tuple(int(n) for n in out.strip().lstrip("v").split(".")[:2])


def alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


load_tests = only_if_changed("airtime")


class AirtimeTests(unittest.TestCase):
    def test_the_stored_results_follow_from_the_simple_planner(self):
        for part in ("shows", "pages", "import", "history"):        # the quick ones
            self.assertEqual((CHECK / "cases" / f"{part}.json").read_text(encoding="utf-8"), make_cases.written(part), part)

    def test_the_prompts_examples(self):
        planner = simple.Planner()

        def ask(method, path, value=None):
            return planner.request(method, path, json.dumps(value))[1]
        ask("PUT", "/api/shows/jazz", {"title": "Jazz Hour"})
        late = {"show": "jazz", "day": "Mon", "start": "22:30", "minutes": 120, "from": "2026-01-01", "every": 2}
        ask("PUT", "/api/slots/late", late)
        prompt = (CHECK.parent / "PROMPT.md").read_text(encoding="utf-8")
        self.assertEqual(ask("GET", "/api/day/2026-01-06"), json.loads(prompt.split("```json\n")[1].split("```")[0]))
        ask("PUT", "/api/specials/s", {"show": "jazz", "start": "2026-01-19T22:35", "minutes": 60})
        self.assertEqual([e["start"][11:] for e in ask("GET", "/api/day/2026-01-19")], ["00:00", "22:35", "23:35"])
        ask("DELETE", "/api/slots/late")
        ask("PUT", "/api/slots/a", {**late, "start": "18:00", "minutes": 60, "from": "2026-01-05"})
        clash = ask("PUT", "/api/slots/b", {**late, "start": "18:30", "minutes": 60, "from": "2026-01-12", "every": 3})
        self.assertEqual((clash["with"], clash["at"]), ("a", "2026-02-02T18:30"))
        ask("DELETE", "/api/slots/a")
        for text, counts in ((prompt.split("```\n# Winter\n")[1].split("```")[0], {"shows": 2, "slots": 7}),
                             ((CHECK.parent / "source" / "old-plan.txt").read_text(), {"shows": 7, "slots": 18})):
            self.assertEqual(planner.request("POST", "/api/import", text)[:2], (200, counts))

    def test_the_prompt_names_the_open_ports(self):
        prompt = (CHECK.parent / "PROMPT.md").read_text(encoding="utf-8")
        ports = checks.ports()
        self.assertIn(f"only the local ports {ports[0]} to {ports[-1]};", prompt)
        self.assertEqual(ports, list(range(ports[0], ports[-1] + 1)))

    def test_every_mistake_still_fits_the_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            reference = variants.reference_copy(Path(tmp))
            for variant in variants.VARIANTS:
                self.assertTrue(set(variant[0].split()) <= set(checks.PARTS))
                self.assertTrue(variants.changed(reference, variant))

    @unittest.skipUnless(node_version() >= (22, 13), "needs Node 22.13")
    def test_the_reference_passes_a_part_and_a_stopped_check_leaves_no_server(self):
        with tempfile.TemporaryDirectory() as tmp:
            reference = variants.reference_copy(Path(tmp))
            res = subprocess.run([sys.executable, "-B", str(CHECK / "run.py"), "history"], cwd=reference,
                                 capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            # A planner that writes down its process and never gets ready.
            pid_file = Path(tmp) / "pid"
            (reference / "server.js").write_text(
                f"import {{ writeFileSync, renameSync }} from 'node:fs';\nwriteFileSync({json.dumps(str(pid_file) + '.new')}, "
                f"String(process.pid));\nrenameSync({json.dumps(str(pid_file) + '.new')}, {json.dumps(str(pid_file))});\n"
                "setInterval(() => {}, 1000);\n")
            check = subprocess.Popen([sys.executable, "-B", str(CHECK / "run.py"), "history"], cwd=reference,
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            try:
                end = time.monotonic() + 15
                while not pid_file.exists() and time.monotonic() < end:
                    time.sleep(0.05)
                pid = int(pid_file.read_text())
            finally:
                check.send_signal(signal.SIGKILL)
                check.wait()
            end = time.monotonic() + 10
            while alive(pid) and time.monotonic() < end:
                time.sleep(0.05)
            self.assertFalse(alive(pid), "the server outlived its check")


if __name__ == "__main__":
    unittest.main()
