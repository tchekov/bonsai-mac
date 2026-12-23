"""Qwen 35B on Splash instead of llama.cpp, a trial: its file, profiles, server, setup and logs."""
import hashlib
import io
import json
import shlex
import shutil
import tarfile
import unittest
from pathlib import Path
from unittest import mock

from helpers import IsolatedTest

from bonsai import config as cfg
from bonsai import harness, install, models, server
from bonsai.config import Settings
from bonsai.models import FILES, PROFILES, make_profile
from bonsai_evals import names, suites, timing
from bonsai_evals import run as eval_run

FILE = FILES["qwen-35b-splash"]
ROOT = Path(__file__).resolve().parents[1]


def splash48(**values):
    return make_profile("splash48", {"file": "qwen-35b-splash", "kv": "int8", **values})


class ProfileTests(unittest.TestCase):
    def test_it_shares_qwens_files_and_adds_the_draft_model(self):
        qwen = FILES["qwen-35b"]
        self.assertEqual((FILE.name, FILE.sha256, FILE.model), (qwen.name, qwen.sha256, "qwen-35b"))
        self.assertEqual(FILE.url(), qwen.url())
        self.assertEqual(FILE.url("Qwen4-35B-A3B-DFlash2/config.json"), "https://huggingface.co/incoai/Qwen4-35B-A3B-DFlash2"
                         "/resolve/c5a9152602aa9af9165e518f1df3aa09688217fe/config.json")

    def test_no_built_in_profile_uses_it(self):
        self.assertNotIn(FILE.key, [p.file for table in PROFILES.values() for p in table.values()])

    def test_what_a_profile_may_say(self):
        p = splash48(server_args="--expert-file-cache on --max-memory 9G")
        self.assertEqual((p.model_id, p.min_p), ("bonsai-qwen-35b-splash48", 0.01))
        for values, message in (({"kv": "f16"}, "unknown KV cache type"), ({"cpu_moe": 10}, "not for Splash"),
                                ({"ubatch": 256}, "not for Splash"), ({"server_args": "--host 0.0.0.0"}, "SPLASH_TUNING"),
                                ({"server_args": "--cache-dir x"}, "SPLASH_TUNING")):
            with self.assertRaisesRegex(ValueError, message):
                splash48(**values)
        with self.assertRaisesRegex(ValueError, "isn't allowed"):       # still not for llama-server
            make_profile("x", {"file": "qwen-35b", "server_args": "--expert-file-cache on"})

    def test_the_suite_is_sound(self):
        suite = suites.parse(ROOT / "evals", "16g-splash", Settings())
        self.assertEqual(([e.error for e in suite.entries if e.error], suite.errors), ([], []))
        self.assertEqual({suite.model(e) for e in suite.entries}, {"qwen-35b"})


class ServerTests(IsolatedTest):
    def setUp(self):
        super().setUp()
        self.s = Settings.load()
        self.python = cfg.splash_dir() / "python" / "bin" / "python3"
        self.python.parent.mkdir(parents=True)
        self.python.write_text("#!/bin/sh\n")
        self.python.chmod(0o755)

    def files(self):
        for name, _, size in ((FILE.name, "", FILE.size), *FILE.parts):
            path = cfg.models_dir(self.s) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "wb") as fh:
                fh.truncate(size)       # sparse

    def test_the_command_and_its_environment(self):
        self.files()
        p = splash48(server_args="--max-memory 9G")
        text = server.swap_config(self.s, [p])
        argv = shlex.split(text.split("cmd: |\n")[1].splitlines()[0].replace("${PORT}", "10001"))
        self.assertEqual(argv[:6], [str(self.python), "-s", "-B", "-u", str(cfg.splash_dir() / "install/launcher.py"), "serve"])
        folder = cfg.models_dir(self.s)
        for flag, value in (("--model-dir", folder / FILE.name), ("--draft-model", folder / "Qwen4-35B-A3B-DFlash2"),
                            ("--host", "127.0.0.1"), ("--port", 10001), ("--served-model-name", p.model_id),
                            ("--max-context", 49152), ("--kv-format", "int8"), ("--reasoning-effort", "high"),
                            ("--thinking-token-budget", 2048)):
            self.assertEqual(argv[argv.index(flag) + 1], str(value), flag)
        self.assertEqual(argv[-2:], ["--max-memory", "9G"])
        self.assertNotIn("-ot", argv)                                   # Qwen's flags for llama-server
        self.assertNotIn(server.api_key(), argv)                        # `ps` shows a command to everyone
        env = [json.loads(line.strip()[2:]) for line in text.splitlines() if line.startswith("      - ")]
        self.assertIn(f"SPLASH_API_KEY={server.api_key()}", env)
        self.assertIn(f"SPLASH_THINKING_END_TEXT=\n\n{server.REASONING_BUDGET_MESSAGE}\n</think>", env)
        self.assertIn("checkEndpoint: /ready", text)
        self.assertIn("healthCheckTimeout: 540", text)

    def test_what_is_missing_is_named(self):
        fix = "`bonsai setup --download qwen-35b-splash`"
        self.assertIn(f"or its draft model not found; run {fix}", server.unavailable(self.s, splash48()))
        self.files()
        self.assertEqual(server.unavailable(self.s, splash48()), "")
        self.assertEqual(eval_run.llama_version(self.s, splash48()), f"splash {models.SPLASH_RELEASE}")
        self.python.unlink()
        self.assertIn(f"needs Splash; run {fix}", server.unavailable(self.s, splash48()))

    def test_only_bonsais_own_copy_is_found_and_stopped(self):
        root = cfg.splash_dir()
        ps = (f"  11  300000 {self.python} -u -P -m server.server /x --binary {root}/engine/splash --port 10001\n"
              f"  12 9000000 {root}/engine/splash /x\n"
              "  13 9000000 /opt/homebrew/Cellar/splash/engine/splash /x\n")
        with mock.patch.object(server.subprocess, "run", return_value=mock.Mock(stdout=ps, returncode=0)):
            self.assertEqual([(pid, name) for pid, _, name in server.model_processes()], [(11, "splash"), (12, "splash")])
            self.assertTrue(server.is_own_process(12))
            self.assertFalse(server.is_own_process(13))


class LogTests(IsolatedTest):
    LOG = ("10:30:58 Started · request 4 · input 9,120 · cached 8,120 · effort absent → high · thinking on\n"
           "10:31:07 Done · request 4 · input 9,120 · cached 8,120 · output 401 · tools 7·a1b2 · TTFT 2.5s · 20.0 tok/s"
           " · 3.1 tok/cycle · strict thinking\n"
           "10:31:09 Done · request 5 · input 9,600 · cached 9,500 · output 1 · TTFT 0.4s\n"
           "10:31:20 Cancelled · request 6 · input 20,000 · cached 0 · deduplicated 64 · output 11 · TTFT 60.0s · 10.0 tok/s\n")

    def test_the_speed_of_each_request(self):
        path = self.tmp / "server.log"
        path.write_text("\n".join(line for line in self.LOG.splitlines() if eval_run.SERVER_LINE.match(line)))
        self.assertNotIn("Started", path.read_text())
        self.assertEqual([(r.prompt_tokens, r.prompt_s, r.gen_tokens, r.gen_s, r.context) for r in timing.server_requests(path)],
                         [(1000, 2.5, 401, 20.0, 9521), (20000, 60.0, 11, 1.0, 20011)])

    def test_a_full_context_and_the_version(self):
        self.assertRegex("prompt exceeds the context window: 50000 tokens > 49152", harness.OVERFLOW)
        self.assertEqual([names.server_text({"llama_server": v}) for v in ("splash 1.9.1-m1", "12977 (1579b0254)", None)],
                         ["splash 1.9.1-m1", "llama-server 12977 (1579b0254)", ""])


class SetupTests(IsolatedTest):
    def install(self, chip="Apple M1 Pro", macos="26.4"):
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz") as tar:
            for name, data in (("s/install/launcher.py", b""), ("s/python/bin/python3", b"#!/bin/sh\nexit 0\n")):
                info = tarfile.TarInfo(name)
                info.size, info.mode = len(data), 0o755
                tar.addfile(info, io.BytesIO(data))
        path = self.tmp / "release.tar.gz"
        path.write_bytes(buf.getvalue())
        with mock.patch.multiple(models, SPLASH_URL=path.as_uri(), SPLASH_SIZE=path.stat().st_size,
                                 SPLASH_SHA256=hashlib.sha256(buf.getvalue()).hexdigest()), \
                mock.patch.multiple(install.machine, machine_summary=lambda: (chip, 16.0), macos_version=lambda: macos):
            return self.capture(install.install_splash, True)

    @unittest.skipUnless(shutil.which("curl"), "needs curl")
    def test_unpacked_and_found(self):
        python, out = self.install()
        self.assertEqual(python, cfg.splash_dir() / "python/bin/python3", out)
        self.assertEqual(cfg.find_llama_server(Settings.load(), "splash"), python)

    def test_other_macs_are_told(self):
        for chip, macos in (("Apple M3", "26.4"), ("Apple M1 Pro", "26.3.1"), ("Apple M10", "27.0"), ("x86_64", "")):
            python, out = self.install(chip, macos)
            self.assertIsNone(python)
            self.assertIn("M1 and M2 Macs with macOS 26.4 or later only", out)

    def test_only_what_is_missing_is_downloaded(self):
        dest = cfg.model_path(Settings.load(), FILE.key)
        dest.parent.mkdir(parents=True)
        for name, size in ((FILE.name, FILE.size), (FILE.parts[0][0], FILE.parts[0][2])):
            with open(dest.parent / name, "wb") as fh:
                fh.truncate(size)
        with mock.patch.object(install, "download", return_value=True) as download:
            self.assertTrue(install.download_model(FILE, dest, True))
        self.assertEqual([c.args[1].relative_to(dest.parent).as_posix() for c in download.call_args_list],
                         ["Qwen4-35B-A3B-DFlash2/config.json", "Qwen4-35B-A3B-DFlash2/model.safetensors"])
