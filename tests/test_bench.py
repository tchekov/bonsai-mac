"""`bonsai bench`: what it measures, and what it can't."""
import json
import subprocess
from unittest import mock

from helpers import IsolatedTest, flat, terminal, too_wide

from bonsai import bench, machine, models, proc, server
from bonsai import config as cfg


class BenchTests(IsolatedTest):
    def _bench(self, wall_jump):
        clock = {"jump": 0.0}
        real = bench.time.time

        def request(*a, **k):
            clock["jump"] += wall_jump                        # the wall clock runs on while asleep
            return {"timings": {"prompt_n": 4000, "prompt_per_second": 3.0, "predicted_per_second": 9.0,
                                "predicted_n": 128}}
        s = cfg.Settings.load()
        with mock.patch.object(server, "unavailable", return_value=""), \
                mock.patch.object(server, "unload_all"), mock.patch.object(machine, "memory", return_value=None), \
                mock.patch.object(server, "load_model", return_value=7.0), \
                mock.patch.object(bench, "request", side_effect=request), \
                mock.patch.object(bench.time, "time", side_effect=lambda: real() + clock["jump"]), \
                mock.patch.object(bench.time, "sleep"):
            return self.capture(bench.bench_profile, s, s.profile("fast"), [4000], 128)

    def test_a_prompt_the_mac_slept_through_is_an_error(self):
        # 16g-prismml, 2026-12-15: `fast` read prompts at 3 tok/s while the Mac slept for 6 hours
        samples, out = self._bench(6 * 3600 + 30)
        self.assertIn("the Mac slept 6h", samples[0].error)
        self.assertIn("not valid", flat(out))
        samples, out = self._bench(0)
        self.assertEqual(samples[0].error, "")

    def test_paged_in_is_the_growth_during_the_request(self):
        sampler = bench.MemorySampler()
        sampler.samples = [machine.Memory(pageins=2**30), machine.Memory(pageins=3 * 2**30)]
        self.assertEqual(sampler.paged_in(), 2.0)
        sampler.samples = sampler.samples[:1]
        self.assertEqual(sampler.paged_in(), 0.0)

    def test_the_worst_memory_level_counts(self):
        gb = 2**30
        sampler = bench.MemorySampler()
        self.assertEqual(sampler.level(), "")
        sampler.samples = [machine.Memory(wired=int(w * gb), total=16 * gb) for w in (12, 15.1, 14.1)]
        self.assertEqual(sampler.level(), "critical")


class PromptTests(IsolatedTest):
    def test_the_prompt_is_code_and_differs_at_the_start_only(self):
        one, two = bench.make_prompt(4000), bench.make_prompt(4000)
        self.assertNotEqual(one, two)                                       # nothing comes from the server's cache
        self.assertEqual(one.split("]", 1)[1], two.split("]", 1)[1])
        self.assertIn("import", one)
        self.assertAlmostEqual(len(one), 4000 * bench.CHARS_PER_TOKEN, delta=200)
        self.assertGreater(len(bench.make_prompt(250_000)), 250_000 * bench.CHARS_PER_TOKEN)    # longer than the source


class ServerArgsTests(IsolatedTest):
    def bench(self, args, up=False, failing="", profiles=("long",), width=80):
        """`bonsai bench … --server-args`: (exit code, output, the profiles measured, what the server was started with)."""
        started, measured = [], []

        def measure(settings, profile, sizes, max_tokens):
            measured.append(profile)
            flags = profile.name.endswith("-flags")
            return [bench.Sample(profile.name, profile.context, profile.kv, n, prompt_tokens=n - 100, prefill_tps=100.0,
                                 decode_tps=11.6 if flags else 10.0, server_args=profile.server_args, peak_wired_gb=11.2,
                                 min_free_gb=0.4, error=failing if flags else "") for n in sizes]
        s = cfg.Settings.load().on("qwen-35b")
        with terminal(width), mock.patch.object(server, "is_up", return_value=up), \
                mock.patch.object(server, "current_mode", return_value="all"), mock.patch.object(server, "stop"), \
                mock.patch.object(server, "start_detached", side_effect=lambda s, *a: started.append(s)), \
                mock.patch.object(machine, "memory", return_value=None), mock.patch.object(server, "unload_all"), \
                mock.patch.object(proc, "keep_awake", return_value=None), \
                mock.patch.object(bench, "bench_profile", side_effect=measure):
            rc, out = self.capture(bench.run, s, list(profiles), [4000, 60000], 64, args)
        return rc, out, measured, started

    def test_each_profile_is_measured_without_and_with_the_flags(self):
        for up in (False, True):                # a server that runs already may know the name with other flags
            for width in (60, 80):
                rc, out, measured, started = self.bench("LLAMA_ATTN_ROT_DISABLE=1 -ub 256", up=up, width=width)
                self.assertEqual(rc, 0, out)
                self.assertEqual(too_wide(out, width), [], out)
                self.assertEqual([p.name for p in measured], ["long", "long-flags"])
                self.assertEqual(measured[1].extra, (["LLAMA_ATTN_ROT_DISABLE=1"], ["-ub", "256"]))
                self.assertEqual(len(started), 1)
                self.assertIs(started[0].profile("long-flags", "qwen-35b"), measured[1])
                self.assertEqual(flat(out).count("11.6 (+16%)"), 2, out)
        self.assertNotIn("long-flags", cfg.Settings.load().profiles_of("qwen-35b"))

    def test_the_flags_come_after_the_profiles_own(self):
        s = cfg.Settings.load()
        mine = models.make_profile("fast", {"server_args": "LLAMA_ATTN_ROT_DISABLE=1 -ub 256"}, s.profile("fast"))
        s.profiles[mine.model]["fast-flags"] = mine
        new = bench.with_flags(s, mine, "-ub 512")
        self.assertEqual((new.name, new.server_args), ("fast-flags-2", "LLAMA_ATTN_ROT_DISABLE=1 -ub 256 -ub 512"))
        splash = models.make_profile("mine", {"file": "qwen-35b-splash", "kv": "int8", "server_args": "--max-memory 9G"})
        self.assertEqual(bench.with_flags(s, splash, "--verify-rows 4").server_args, "--max-memory 9G --verify-rows 4")
        with self.assertRaisesRegex(ValueError, "`-ub` isn't allowed"):
            bench.with_flags(s, splash, "-ub 512")      # llama-server's

    def test_flags_that_are_not_allowed_or_not_known(self):
        for args, why in (("--host 0.0.0.0", "`--host` isn't allowed"), ("fast", "not with a flag"), (" ", "no flags given")):
            rc, out, measured, started = self.bench(args)
            self.assertEqual((rc, measured, started), (1, [], []), out)
            self.assertIn("--server-args: ", flat(out))
            self.assertIn(why, flat(out))
        rc, out, _, _ = self.bench("--spec-nonsense 1", failing="the model process ended")
        self.assertEqual(rc, 1)
        self.assertIn("does llama-server know these flags?", flat(out))


class BenchBannerTests(IsolatedTest):
    def test_bench_names_the_model_of_its_profiles(self):
        s = cfg.Settings.load().on("qwen-35b")
        sample = bench.Sample("fast", 49152, "f16", 4000, prompt_tokens=4000, prefill_tps=90.0, decode_tps=20.0)
        for cols in (60, 80):
            with terminal(cols), mock.patch.object(server, "is_up", return_value=True), \
                    mock.patch.object(machine, "memory", return_value=None), mock.patch.object(server, "unload_all"), \
                    mock.patch.object(proc, "keep_awake", return_value=subprocess.Popen(["sleep", "60"])) as awake, \
                    mock.patch.object(bench, "bench_profile", return_value=[sample]):
                rc, out = self.capture(bench.run, s, ["fast"], [4000])
            self.assertEqual(rc, 0, out)
            self.assertIsNotNone(awake.return_value.returncode)     # ended and waited for: no warning from Python
            self.assertEqual(too_wide(out, cols), [], out)
            self.assertIn(f"model       {models.MODELS['qwen-35b'].name} · {s.profile('fast').quant}", out)
        saved = json.loads(sorted((cfg.state_dir() / "bench").glob("*.json"))[-1].read_text())
        self.assertEqual((saved["model"], saved["quant"]), ("qwen-35b", s.profile("fast").quant))
