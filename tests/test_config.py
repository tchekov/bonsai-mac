import json
import re
import os
import unittest
from pathlib import Path

from helpers import IsolatedTest

from bonsai import config as cfg

BONSAI = cfg.PROFILES["bonsai"]
EVERY = [p for table in cfg.PROFILES.values() for p in table.values()]


class ProfileTests(unittest.TestCase):
    def test_profile_ids_and_budgets(self):
        long = BONSAI["long"]
        self.assertEqual(long.model_id, "bonsai-long")
        self.assertEqual(long.model_ref, "bonsai/bonsai-long")
        self.assertEqual(cfg.PROFILES["qwen-35b"]["long"].model_id, "bonsai-qwen-35b-long")   # ids stay unique
        self.assertEqual(len({p.model_id for p in EVERY}), len(EVERY))
        from bonsai import harness
        self.assertEqual(harness.current().room(long), long.context - 4096 - 2048 - harness.PI_PROMPT_TOKENS)

    def test_every_profile_fits_the_agents_prompt(self):
        from bonsai import harness
        for p in EVERY:
            self.assertGreater(harness.current().room(p), 20_000, p.name)
            self.assertLess(p.wired_gb, 13.8, f"{p.name} would cross the measured wired-memory cliff")

    def test_every_description_fits_its_column(self):
        # `bonsai profile edit` asks again for a longer one, so Enter would never get past it
        for p in EVERY:
            self.assertLessEqual(len(p.use), 64, p.name)

    def test_defaults_exist(self):
        for key, table in cfg.PROFILES.items():     # every model has them: they are names, not profiles
            for name in (cfg.DEFAULT_PROFILE, cfg.DEFAULT_TASK_PROFILE):
                self.assertIn(name, table, key)
            self.assertTrue(all(p.family == key for p in table.values()), key)

    def test_the_task_default_leaves_the_work_30k_tokens(self):
        from bonsai import harness
        s = cfg.Settings()
        self.assertEqual(s.default_task_profile(), cfg.DEFAULT_TASK_PROFILE)
        for table in cfg.PROFILES.values():
            self.assertGreater(harness.current().room(table[s.default_task_profile()]), 30_000)
        s.task_profile = "max"          # config.json's "task_profile" wins
        self.assertEqual(s.default_task_profile(), "max")

    def test_defaults_are_never_experimental(self):
        for table in cfg.PROFILES.values():
            self.assertTrue(table["max"].experimental)
            self.assertFalse(table[cfg.DEFAULT_PROFILE].experimental)
            self.assertFalse(table[cfg.DEFAULT_TASK_PROFILE].experimental)
        # a config.json can still change the flag, like any other profile key
        changed = cfg.profile_override(BONSAI, "max", {"experimental": False})
        self.assertFalse(changed.experimental)


class SettingsTests(IsolatedTest):
    def write(self, data):
        p = cfg.Settings.path()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(data))

    def test_state_and_logs_are_private(self):
        state = cfg.state_dir()
        state.mkdir(parents=True, mode=0o755)
        state.chmod(0o755)
        cfg.keep_private()
        self.assertEqual(state.stat().st_mode & 0o777, 0o700)
        self.assertEqual(cfg.log_dir().stat().st_mode & 0o777, 0o700)

    def test_defaults_without_file(self):
        s = cfg.Settings.load()
        self.assertEqual(s.port, cfg.DEFAULT_PORT)
        self.assertEqual(s.profile().name, cfg.DEFAULT_PROFILE)

    def test_file_and_env_overrides(self):
        self.write({"port": 2000, "default_profile": "fast",
                    "profiles": {"bonsai": {"lite": {"context": 65536}, "tiny": {"context": 32768}},
                                 "qwen-35b": {"fast": {"cpu_moe": 12}, "q64": {"context": 65536}}}})
        os.environ["BONSAI_PORT"] = "3000"
        s = cfg.Settings.load()
        self.assertEqual(s.port, 3000)
        self.assertEqual(s.profile().name, "fast")
        self.assertEqual(s.profile("lite").context, 65536)
        self.assertEqual(s.profile("lite").kv, BONSAI["lite"].kv)  # untouched fields keep their defaults
        self.assertEqual(s.profile("tiny").context, 32768)
        self.assertEqual(s.profile("fast", "qwen-35b").cpu_moe, 12)
        self.assertEqual(s.profile("fast", "qwen-35b").context, cfg.PROFILES["qwen-35b"]["fast"].context)
        q64 = s.profile("q64", "qwen-35b")         # a new profile of Qwen4 loads Qwen4's file
        self.assertEqual((q64.model, q64.context, q64.model_id), ("qwen-35b", 65536, "bonsai-qwen-35b-q64"))
        with self.assertRaisesRegex(cfg.ConfigError, "has no profile 'q64'"):
            s.profile("q64")                    # not Bonsai's

    def test_profiles_outside_a_models_table_or_under_an_old_id_are_refused(self):
        for profiles, says in (({"lite": {"context": 65536}}, '{"profiles": {"bonsai": {"lite": …}}}'),
                               ({"qwen4-fast": {"cpu_moe": 12}}, "unknown model `qwen4-fast`"),
                               ({"qwen4": {"fast": {"cpu_moe": 12}}}, "unknown model `qwen4` (it is `qwen-35b` since 0.8)"),
                               ({"muse": {"fast": {}}}, "it is `glimmer` since 0.8"),
                               ({"bonsai": {"context": 65536}}, "`bonsai` must hold its profiles by name")):
            self.write({"profiles": profiles})
            with self.assertRaises(cfg.ConfigError) as caught:
                cfg.Settings.load()
            self.assertIn(says, str(caught.exception))

    def test_a_profile_cannot_load_another_models_file(self):
        self.write({"profiles": {"qwen-35b": {"odd": {"model": "bonsai-pq2", "context": 65536}}}})
        self.assertEqual(cfg.Settings.load().profile("odd", "qwen-35b").model, "qwen-35b")   # the file is ignored
        with self.assertRaisesRegex(ValueError, "a profile of qwen-35b loads one of its files"):
            cfg.profile_override({}, "odd", {"model": "bonsai-pq2"}, strict=True, model="qwen-35b")

    def test_sampling_defaults_global_and_per_profile_overrides(self):
        s = cfg.Settings.load()
        self.assertEqual((s.profile("long").temp, s.profile("long").top_p, s.profile("long").min_p), (1.0, 0.95, 0.0))
        self.write({"sampling": {"temp": 0.7, "top_p": 0.8, "bogus": 1},
                    "profiles": {"bonsai": {"max": {"temp": 0.6}}}})
        s = cfg.Settings.load()
        self.assertEqual((s.profile("lite").temp, s.profile("lite").top_p), (0.7, 0.8))
        self.assertEqual((s.profile("max").temp, s.profile("max").top_p), (0.6, 0.8))  # profile wins
        self.assertEqual(s.profile("lite").top_k, 20)
        self.assertEqual(s.profile("fast", "qwen-35b").temp, 0.7)       # every model's

    def test_a_harness_model_id_names_its_profile(self):
        s = cfg.Settings.load()
        self.assertEqual(s.profile_for_model("bonsai/bonsai-long").tag, "bonsai · long")
        self.assertEqual(s.profile_for_model("bonsai/bonsai-qwen-35b-long").tag, "qwen-35b · long")
        self.assertIsNone(s.profile_for_model("bonsai/bonsai-huge"))
        with self.assertRaises(cfg.ConfigError):
            s.profile("huge")

    def test_the_harness_setting_of_earlier_versions_is_dropped(self):
        self.write({"harness": "kilo", "mine": 1})
        cfg.Settings.load().save()
        self.assertEqual(json.loads(cfg.Settings.path().read_text()).get("harness", "gone"), "gone")
        self.assertEqual(json.loads(cfg.Settings.path().read_text())["mine"], 1)

    def test_save_keeps_unknown_keys(self):
        self.write({"profiles": {"bonsai": {"lite": {"context": 65536}}}})
        s = cfg.Settings.load()
        s.model_dir = "/models"
        s.save()
        raw = json.loads(cfg.Settings.path().read_text())
        self.assertEqual(raw["model_dir"], "/models")
        self.assertEqual(raw["profiles"]["bonsai"]["lite"]["context"], 65536)

    def test_environment_overrides_are_not_saved(self):
        os.environ["BONSAI_LLAMA_SERVER"] = "/tmp/experiment/llama-server"
        os.environ["BONSAI_PORT"] = "4000"
        try:
            s = cfg.Settings.load()
            self.assertEqual(s.llama_server, "/tmp/experiment/llama-server")
            s.model_dir = "/models"               # a real change made by setup
            s.save()
        finally:
            del os.environ["BONSAI_LLAMA_SERVER"], os.environ["BONSAI_PORT"]
        raw = json.loads(cfg.Settings.path().read_text())
        self.assertEqual(raw["llama_server"], "")
        self.assertEqual(raw["port"], cfg.DEFAULT_PORT)
        self.assertEqual(raw["model_dir"], "/models")

    def test_model_dir_from_the_environment_is_not_saved(self):
        os.environ["BONSAI_MODEL_DIR"] = "/tmp/elsewhere"
        try:
            s = cfg.Settings.load()
            self.assertEqual(cfg.model_path(s), Path("/tmp/elsewhere") / cfg.MODELS[cfg.DEFAULT_MODEL].file)
            s.save()
        finally:
            del os.environ["BONSAI_MODEL_DIR"]
        raw = json.loads(cfg.Settings.path().read_text())
        self.assertEqual(raw["model"], cfg.DEFAULT_FAMILY)
        self.assertNotIn("model_dir", raw)
        self.assertEqual(cfg.model_path(cfg.Settings.load()), cfg.data_dir() / "models" / cfg.MODELS[cfg.DEFAULT_MODEL].file)

    def test_find_model_ignores_partial_downloads(self):
        target = cfg.model_path()
        target.parent.mkdir(parents=True)
        with open(target, "wb") as fh:
            fh.truncate(1024)
        self.assertIsNone(cfg.find_model(cfg.Settings.load()))
        with open(target, "wb") as fh:
            fh.truncate(cfg.MODELS["bonsai"].min_bytes)  # sparse file, no real disk use
        self.assertEqual(cfg.find_model(cfg.Settings.load()), target)


class ModelTests(IsolatedTest):
    """`bonsai model` and -m: whose profiles -p names."""

    def test_a_profile_name_means_the_chosen_models(self):
        s = cfg.Settings.load()
        self.assertEqual(s.model, "bonsai")
        self.assertEqual(s.profile("fast").tag, "bonsai · fast")
        self.assertEqual(s.profile("fast").model, cfg.DEFAULT_MODEL)
        self.assertEqual(s.profile("fast", "qwen-35b").tag, "qwen-35b · fast")    # another model's, once
        self.assertEqual(s.on("glimmer").profile("fast").tag, "glimmer · fast")
        self.assertEqual(s.model, "bonsai")                                 # on() leaves s as it was
        s.model = "qwen-35b"
        self.assertEqual(s.profile("fast").tag, "qwen-35b · fast")
        self.assertEqual(s.profile().tag, "qwen-35b · lite")                   # default_profile too
        self.assertEqual([p.name for p in s.model_profiles()], list(cfg.CATEGORIES))
        self.assertTrue(all(p.family == "qwen-35b" for p in s.model_profiles()))
        with self.assertRaisesRegex(cfg.ConfigError, "unknown model 'llama'"):
            s.profile("fast", "llama")
        with self.assertRaisesRegex(cfg.ConfigError, r"Qwen4 35B-A3B has no profile 'huge' \(its profiles: lite, fast"):
            s.profile("huge")

    def test_the_model_is_never_part_of_a_profiles_name(self):
        s = cfg.Settings.load()
        for name in ("qwen-35b-fast", "qwen-35b:fast", "glimmer-long"):
            with self.assertRaisesRegex(cfg.ConfigError, "the model goes in -m: -m (qwen-35b -p fast|glimmer -p long)"):
                s.profile(name)
        with self.assertRaisesRegex(cfg.ConfigError, "-m bonsai -p fast"):
            s.on("qwen-35b").profile("bonsai:fast")

    def test_every_model_has_all_four(self):
        s = cfg.Settings.load()
        for key in cfg.FAMILIES:
            self.assertEqual(len(s.model_profiles(key)), len(cfg.CATEGORIES), key)
            self.assertTrue(all(p.weights.family == key for p in s.model_profiles(key)), key)
            self.assertTrue(all(p.model == cfg.FAMILIES[key].file and not p.runs_on for p in s.model_profiles(key)), key)
            self.assertFalse(any(p.experimental for p in s.model_profiles(key)[:2]), key)   # lite, fast

    def test_the_model_is_saved_but_not_from_the_environment(self):
        self.write({"model": "qwen-35b"})
        self.assertEqual(cfg.Settings.load().model, "qwen-35b")
        os.environ["BONSAI_MODEL"] = "bonsai"
        try:
            s = cfg.Settings.load()
            self.assertEqual(s.model, "bonsai")
            s.save()
        finally:
            del os.environ["BONSAI_MODEL"]
        self.assertEqual(json.loads(cfg.Settings.path().read_text())["model"], "qwen-35b")
        for value, says in (("nonsense", "unknown model `nonsense` (models: bonsai, qwen-35b, glimmer)"),
                            ("qwen4", "unknown model `qwen4` (it is `qwen-35b` since 0.8)")):
            self.write({"model": value})
            with self.assertRaisesRegex(cfg.ConfigError, re.escape(says)):
                cfg.Settings.load()
        self.write({})
        os.environ["BONSAI_MODEL"] = "muse"
        try:
            with self.assertRaisesRegex(cfg.ConfigError, re.escape("BONSAI_MODEL: unknown model `muse` (it is `glimmer`")):
                cfg.Settings.load()
        finally:
            del os.environ["BONSAI_MODEL"]

    def write(self, data):
        cfg.Settings.path().parent.mkdir(parents=True, exist_ok=True)
        cfg.Settings.path().write_text(json.dumps(data))


if __name__ == "__main__":
    unittest.main()
