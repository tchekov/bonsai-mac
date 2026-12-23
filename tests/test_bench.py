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
