"""A second model (Qwen4-35B-A3B) next to Bonsai: pins, profiles, download, profile editing."""
import io
from contextlib import redirect_stdout
from dataclasses import replace
from unittest import mock

from helpers import IsolatedTest, flat

from bonsai import bench, install, server
from bonsai import config as cfg
from bonsai import profileedit as pe


def make_qwen4(size=None):
    """Qwen4's files (sparse), both parts: it counts as downloaded only with its n-gram table."""
    m = cfg.MODELS["qwen-35b"]
    first = cfg.model_path(None, "qwen-35b")
    first.parent.mkdir(parents=True, exist_ok=True)
    for path, n in ((first, size or m.size), (first.parent / m.parts[0][0], m.parts[0][2])):
        with open(path, "wb") as fh:
            fh.truncate(n)
    return first


class ModelTableTests(IsolatedTest):
    def test_every_model_is_pinned(self):
        for m in cfg.MODELS.values():
            self.assertRegex(m.revision, r"^[0-9a-f]{40}$", m.key)
            self.assertRegex(m.sha256, r"^[0-9a-f]{64}$", m.key)
            self.assertTrue(m.file.endswith(".gguf"), m.key)
            self.assertTrue(m.url.endswith(f"/resolve/{m.revision}/{m.folder + '/' if m.folder else ''}{m.file}"))
            for name, sha, size in m.parts:
                self.assertRegex(sha, r"^[0-9a-f]{64}$")
                self.assertTrue(m.url_of(name).endswith("/" + name))
            self.assertGreater(m.size, m.min_bytes)

    def test_muse_is_unsloths_smallest_file_on_upstream(self):
        m = cfg.MODELS["glimmer"]
        self.assertEqual((m.runtime, m.family, m.moe_layers, m.kv_kib), ("upstream", "glimmer", 0, 13))
        self.assertEqual((m.size, m.sha256[:12]), (10_740_580_128, "e47bd96abd79"))
        self.assertTrue(m.url.endswith("/resolve/2f2d818a542e31d00203291df69713c8fbbf11bf/"
                                       "Muse-Glimmer-1.5-30B-UD-IQ2_XXS.gguf"))
        fast = cfg.PROFILES["glimmer"]["fast"]
        self.assertEqual((fast.model, fast.top_k, fast.min_p, fast.server_runtime), ("glimmer", 64, 0.01, "upstream"))
        self.assertEqual(fast.problem(), "")

    def test_every_profile_names_a_model_and_fits_its_layers(self):
        for p in (p for table in cfg.PROFILES.values() for p in table.values()):
            self.assertIn(p.model, cfg.MODELS, p.name)
            self.assertLessEqual(p.cpu_moe, cfg.MODELS[p.model].moe_layers, p.name)

    def test_moe_estimate_adds_up(self):
        """wired_gb of each MoE profile not measured yet (GiB, as vm_stat counts) = weights on the
        GPU + KV cache + 3.0 for the rest (what the Bonsai profiles wire beyond weights and cache:
        2.4-3.5), with ~0.2 GiB of experts a layer."""
        for p in (p for table in cfg.PROFILES.values() for p in table.values()):
            m = p.weights
            if not m.moe_layers or p.decode != "not measured":
                continue
            kv = p.context * m.kv_kib / 2**20 * (1 if p.kv == "f16" else 0.53 if p.kv == "q8_0" else 0.28)
            estimate = m.size / 2**30 - m.expert_gib * p.cpu_moe + kv + 3.0
            self.assertAlmostEqual(p.wired_gb, estimate, delta=0.1, msg=p.name)
            self.assertTrue(p.experimental, f"{p.name}: not measured yet")

    def test_a_profile_of_your_own_can_use_the_moe(self):
        p = cfg.profile_override({}, "mine", {"model": "qwen-35b", "cpu_moe": 6})
        self.assertEqual((p.model, p.cpu_moe, p.family), ("qwen-35b", 6, "qwen-35b"))
        p = cfg.profile_override({}, "mine", {"cpu_moe": 6}, model="qwen-35b")     # config.json's "qwen-35b": {...}
        self.assertEqual((p.model, p.cpu_moe, p.family), ("qwen-35b", 6, "qwen-35b"))
        p = cfg.profile_override({}, "typo", {"model": "qwen-4"})
        self.assertEqual(p.model, cfg.DEFAULT_MODEL)              # config.json: skipped
        with self.assertRaisesRegex(ValueError, "unknown model `qwen-4`"):
            cfg.profile_override({}, "typo", {"model": "qwen-4"}, strict=True)   # suite files
        with self.assertRaisesRegex(ValueError, "cpu_moe needs a mixture-of-experts model"):
            cfg.profile_override({}, "x", {"cpu_moe": 4}, strict=True)
        with self.assertRaisesRegex(ValueError, "cpu_moe must be 0 to 40"):
            cfg.profile_override({}, "x", {"model": "qwen-35b", "cpu_moe": 41}, strict=True)

    def test_every_model_lives_in_the_model_dir(self):
        s = cfg.Settings.load()
        s.model_dir = str(self.tmp / "elsewhere")
        self.assertEqual(cfg.model_path(s, "qwen-35b"), self.tmp / "elsewhere" / cfg.MODELS["qwen-35b"].file)

    def test_find_model_per_model(self):
        s = cfg.Settings.load()
        self.assertIsNone(cfg.find_model(s, "qwen-35b"))
        target = make_qwen4(cfg.MODELS["qwen-35b"].min_bytes)
        self.assertEqual(cfg.find_model(s, "qwen-35b"), target)
        self.assertIsNone(cfg.find_model(s))                      # Bonsai is still missing


class ServerTests(IsolatedTest):
    def test_starting_a_moe_profile_without_its_file_says_how_to_get_it(self):
        s = cfg.Settings.load()
        with mock.patch.object(cfg, "find_llama_server", return_value=self.tmp / "llama-server"), \
                mock.patch.object(cfg, "find_llama_swap", return_value=self.tmp / "llama-swap"), \
                mock.patch.object(cfg, "find_model", side_effect=lambda s, k=cfg.DEFAULT_MODEL: self.tmp / "b.gguf"
                                  if k == cfg.DEFAULT_MODEL else None):
            server.prepare(s)                                     # Bonsai's profiles only
            text = server.swap_config_file().read_text()
            self.assertIn("bonsai-fast:", text)
            self.assertNotIn("bonsai-qwen-35b-fast:", text)
            with self.assertRaisesRegex(server.ServerError, "run `bonsai setup --model qwen-35b`"):
                server.prepare(s, s.profile("fast", "qwen-35b"))

    def test_a_run_on_a_moe_profile_stops_before_the_server_if_its_file_is_missing(self):
        from bonsai import preflight
        s = cfg.Settings.load()

        def run():
            try:
                preflight.ensure_server(s, s.profile("fast", "qwen-35b"))
            except SystemExit as exc:
                return exc.code
        with mock.patch.object(server, "is_up", return_value=False), \
                mock.patch.object(cfg, "find_llama_server", return_value=self.tmp / "llama-server"), \
                mock.patch.object(server, "start_detached", side_effect=AssertionError("started the server")):
            code, out = self.capture(run)
        self.assertEqual(code, 1)
        self.assertIn("bonsai setup --model qwen-35b", " ".join(out.split()))

    def test_memory_counts_pageins(self):
        vm = "Mach Virtual Memory Statistics: (page size of 16384 bytes)\nPageins:  1000.\nPages wired down: 10.\n"
        self.assertEqual(server.parse_memory(vm, "").pageins, 1000 * 16384)


class SetupTests(IsolatedTest):
    def test_setup_downloads_the_moe_when_asked(self):
        m = cfg.MODELS["qwen-35b"]
        with mock.patch.object(install, "download", return_value=True) as dl, \
                mock.patch.object(install, "brew_install", return_value=False), \
                mock.patch.object(install, "install_prismml", return_value=None), \
                mock.patch.object(install, "install_pi", return_value=True):
            self.capture(install.setup, assume_yes=True, download=("qwen-35b",))
        calls = [c.args for c in dl.call_args_list]
        self.assertIn((m.url, cfg.model_path(None, "qwen-35b"), m.sha256, m.size), calls)

    def test_the_files_of_the_chosen_models_profiles_are_needed(self):
        s = cfg.Settings.load()
        self.assertEqual(install.needed_models(s), [cfg.DEFAULT_MODEL])
        s.profiles["bonsai"]["pq"] = cfg.profile_override({}, "pq", {"model": "bonsai-pq2"}, model="bonsai")
        s.task_profile = "pq"                       # a task profile of its own on another file
        self.assertIn("bonsai-pq2", install.needed_models(s))
        self.assertEqual(install.needed_models(s.on("qwen-35b")), ["qwen-35b"])   # pq is Bonsai's, not Qwen4's

    def test_verify_uses_the_models_pin(self):
        f = self.tmp / "o.gguf"
        f.write_bytes(b"x" * 10)
        with mock.patch.object(install, "sha256_file", side_effect=AssertionError("hashed")):
            self.assertIs(install.verify_model(f, cfg.MODELS["qwen-35b"]), False)   # wrong size: no hashing
        pin = cfg.Model("other", "o.gguf", "ab" * 32, 10, "O")
        with mock.patch.object(install, "sha256_file", return_value="ab" * 32):
            self.assertIs(install.verify_model(f, pin), True)
            self.assertIs(install.verify_model(f), False)             # Bonsai's pin: another size

    def test_setup_mentions_the_moe_without_downloading_it(self):
        # PrismML's runtime is downloaded on Apple Silicon only (test_prismml covers it); a
        # Mac CI runner would otherwise count its download here
        with mock.patch.object(install, "download", return_value=False) as dl, \
                mock.patch.object(install, "brew_install", return_value=False), \
                mock.patch.object(install, "install_prismml", return_value=None), \
                mock.patch.object(install, "install_pi", return_value=True):
            rc, out = self.capture(install.setup, skip_model=True)
        dl.assert_not_called()
        self.assertIn("bonsai setup --model qwen-35b", " ".join(out.split()))


class ProfileEditTests(IsolatedTest):
    def test_a_profile_based_on_moe_keeps_its_model(self):
        ask = iter(["32K", "", "", "", "", "", "6", "", "qwen-35b at 32K"])
        with redirect_stdout(io.StringIO()) as out:
            p = pe.ask_values(cfg.PROFILES["qwen-35b"]["fast"], lambda q: next(ask))
        self.assertIn("run on the CPU", out.getvalue())
        self.assertEqual((p.context, p.cpu_moe, p.model, p.min_p), (32768, 6, "qwen-35b", 0.01))
        stored = pe.stored(replace(p, name="moe32"))
        self.assertEqual((stored["cpu_moe"], stored["min_p"]), (6, 0.01))
        self.assertNotIn("model", stored)           # Qwen4's own file: config.json keeps it under "qwen-35b"
        back = cfg.profile_override({}, "moe32", stored, model="qwen-35b")
        self.assertEqual((back.model, back.cpu_moe, back.min_p), ("qwen-35b", 6, 0.01))

    def test_dense_profiles_are_not_asked_about_experts(self):
        prompts = []
        with redirect_stdout(io.StringIO()):
            pe.ask_values(cfg.PROFILES["bonsai"]["fast"], lambda q: (prompts.append(q), "")[1])
        self.assertFalse(any("experts" in q for q in prompts))

    def test_cpu_moe_is_checked_against_the_models_layers(self):
        with self.assertRaisesRegex(pe.Invalid, "0 to 40"):
            pe._cpu_moe("41", cfg.PROFILES["qwen-35b"]["fast"])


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
                mock.patch.object(server, "unload_all"), mock.patch.object(server, "memory", return_value=None), \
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
        sampler.samples = [server.Memory(pageins=2**30), server.Memory(pageins=3 * 2**30)]
        self.assertEqual(sampler.paged_in(), 2.0)
        sampler.samples = sampler.samples[:1]
        self.assertEqual(sampler.paged_in(), 0.0)


class BenchBannerTests(IsolatedTest):
    def test_bench_names_the_model_of_its_profiles(self):
        import json
        from helpers import terminal, too_wide
        s = cfg.Settings.load().on("qwen-35b")
        sample = bench.Sample("fast", 49152, "f16", 4000, prompt_tokens=4000, prefill_tps=90.0, decode_tps=20.0)
        for cols in (60, 80):
            with terminal(cols), mock.patch.object(server, "is_up", return_value=True), \
                    mock.patch.object(server, "memory", return_value=None), mock.patch.object(server, "unload_all"), \
                    mock.patch.object(bench, "bench_profile", return_value=[sample]):
                rc, out = self.capture(bench.run, s, ["fast"], [4000])
            self.assertEqual(rc, 0, out)
            self.assertEqual(too_wide(out, cols), [], out)
            self.assertIn(f"model       {cfg.FAMILIES['qwen-35b'].name} · {s.profile('fast').quant}", out)
        saved = json.loads(sorted((cfg.state_dir() / "bench").glob("*.json"))[-1].read_text())
        self.assertEqual((saved["model"], saved["quant"]), ("qwen-35b", s.profile("fast").quant))


class SplitModelTests(IsolatedTest):
    """Qwen4: a split GGUF whose second file is the n-gram table, kept on the CPU."""

    def test_found_only_with_all_its_parts(self):
        m = cfg.MODELS["qwen-35b"]
        s = cfg.Settings.load()
        first = cfg.model_path(None, "qwen-35b")
        first.parent.mkdir(parents=True)
        with open(first, "wb") as fh:
            fh.truncate(m.size)                                   # sparse
        self.assertIsNone(cfg.find_model(s, "qwen-35b"))             # the table is missing
        name, _, size = m.parts[0]
        with open(first.parent / name, "wb") as fh:
            fh.truncate(size)
        self.assertEqual(cfg.find_model(s, "qwen-35b"), first)

    def test_download_fetches_every_part_into_one_folder(self):
        m = cfg.MODELS["qwen-35b"]
        dest = self.tmp / "models" / m.file
        with mock.patch.object(install, "download", return_value=True) as dl:
            self.assertTrue(install.download_model(m, dest))
        self.assertEqual([c.args for c in dl.call_args_list], [
            (m.url, dest, m.sha256, m.size),
            (m.url_of(m.parts[0][0]), dest.parent / m.parts[0][0], m.parts[0][1], m.parts[0][2])])
        self.assertIn("/UD-IQ2_XXS/", m.url_of(m.parts[0][0]))

    def test_a_wrong_part_fails_verification(self):
        m = cfg.Model("x", "a.gguf", "aa" * 32, 3, "X", parts=(("b.gguf", "bb" * 32, 3),))
        (self.tmp / "a.gguf").write_bytes(b"aaa")
        (self.tmp / "b.gguf").write_bytes(b"bbb")
        sums = {"a.gguf": "aa" * 32, "b.gguf": "cc" * 32}
        with mock.patch.object(install, "sha256_file", side_effect=lambda p, label: sums[p.name]):
            self.assertIs(install.verify_model(self.tmp / "a.gguf", m), False)
            sums["b.gguf"] = "bb" * 32
            self.assertIs(install.verify_model(self.tmp / "a.gguf", m), True)

    def test_server_keeps_the_table_on_the_cpu_and_asks_for_an_effort_it_knows(self):
        s = cfg.Settings.load()
        text = server.swap_config(s, self.tmp / "llama-server",
                                  {cfg.DEFAULT_MODEL: self.tmp / "b.gguf", "qwen-35b": self.tmp / "q.gguf"})
        cmd = text.split("  bonsai-qwen-35b-fast:\n", 1)[1].split("proxy:", 1)[0]
        self.assertIn("-ot per_layer_token_embd=CPU --load-mode mmap --lazy-mode on", cmd)
        self.assertIn("--reasoning-effort high", cmd)
        self.assertIn("--n-cpu-moe 10", cmd)
        self.assertIn("--min-p 0.01", cmd)
        self.assertNotIn("--chat-template-file", cmd)
        fast = text.split("  bonsai-fast:\n", 1)[1].split("proxy:", 1)[0]
        self.assertIn("--reasoning-effort medium", fast)
        self.assertNotIn("per_layer_token_embd", fast)

    def test_an_old_llama_cpp_is_named(self):
        s = cfg.Settings.load()
        server._builds.clear()
        with mock.patch.object(cfg, "find_llama_server", return_value=self.tmp / "llama-server"), \
                mock.patch.object(cfg, "find_model", return_value=self.tmp / "q.gguf"), \
                mock.patch.object(install, "llama_build", return_value=(12720, "33aeb17")):
            why = server.unavailable(s, s.profile("fast", "qwen-35b"))
            self.assertIn("needs llama.cpp build 12969 or later", why)
            self.assertEqual(server.unavailable(s, s.profile("fast")), "")          # no minimum
        server._builds.clear()
