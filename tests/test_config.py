import json
import os
from pathlib import Path
from unittest import mock

from helpers import IsolatedTest

from bonsai import config as cfg
from bonsai.cli import main
from bonsai.models import FILES, PROFILES

BONSAI = PROFILES["bonsai"]


class ConfigTest(IsolatedTest):
    def write(self, data):
        cfg.Settings.path().parent.mkdir(parents=True, exist_ok=True)
        cfg.Settings.path().write_text(data if isinstance(data, str) else json.dumps(data))

    def saved(self) -> dict:
        return json.loads(cfg.Settings.path().read_text())

    def refused(self, *says):
        with self.assertRaises(cfg.ConfigError) as caught:
            cfg.Settings.load()
        for text in says:
            self.assertIn(text, str(caught.exception))


class SettingsTests(ConfigTest):
    def test_state_and_logs_are_private(self):
        state = cfg.state_dir()
        state.mkdir(parents=True, mode=0o755)
        state.chmod(0o755)
        cfg.keep_private()
        self.assertEqual(state.stat().st_mode & 0o777, 0o700)
        self.assertEqual(cfg.log_dir().stat().st_mode & 0o777, 0o700)

    def test_defaults_without_file(self):
        s = cfg.Settings.load()
        self.assertEqual((s.port, s.profile().name, s.default_task_profile()),
                         (cfg.DEFAULT_PORT, cfg.DEFAULT_PROFILE, cfg.DEFAULT_TASK_PROFILE))

    def test_file_and_env_overrides(self):
        self.write({"port": 2000, "default_profile": "fast", "task_profile": "max",
                    "profiles": {"bonsai": {"lite": {"context": 65536}, "tiny": {"context": 32768}},
                                 "qwen-35b": {"fast": {"cpu_moe": 12}, "q64": {"context": 65536}}}})
        os.environ["BONSAI_PORT"] = "3000"
        s = cfg.Settings.load()
        self.assertEqual((s.port, s.profile().name, s.default_task_profile()), (3000, "fast", "max"))
        self.assertEqual((s.profile("lite").context, s.profile("lite").kv), (65536, BONSAI["lite"].kv))
        self.assertEqual(s.profile("tiny").context, 32768)
        self.assertEqual(s.profile("fast", "qwen-35b").cpu_moe, 12)
        q64 = s.profile("q64", "qwen-35b")         # a new profile of Qwen4 loads Qwen4's file
        self.assertEqual((q64.file, q64.context, q64.min_p, q64.model_id), ("qwen-35b", 65536, 0.01, "bonsai-qwen-35b-q64"))
        with self.assertRaisesRegex(cfg.ConfigError, "has no profile `q64`"):
            s.profile("q64")                    # not Bonsai's

    def test_sampling_is_for_every_profile_and_a_profiles_own_wins(self):
        self.write({"sampling": {"temp": 0.7, "top_p": 0.8},
                    "profiles": {"bonsai": {"max": {"temp": 0.6}, "mine": {}}}})
        s = cfg.Settings.load()
        for name, model, want in (("lite", "", (0.7, 0.8, 20)), ("max", "", (0.6, 0.8, 20)), ("mine", "", (0.7, 0.8, 20)),
                                  ("fast", "qwen-35b", (0.7, 0.8, 20))):
            p = s.profile(name, model)
            self.assertEqual((p.temp, p.top_p, p.top_k), want, p.tag)

    def test_a_wrong_key_or_value_is_named(self):
        for raw, *says in (("{oops", "cannot read"),
                           ([], "must be one JSON object"),
                           ({"prot": 1}, "unknown setting `prot` (did you mean `port`?)"),
                           ({"port": "1235"}, "`port` must be a whole number"),
                           ({"port": 0}, "`port` can't be 0"),
                           ({"sandbox": "strickt"}, "unknown sandbox `strickt` (did you mean `strict`?)"),
                           ({"sandbox": True}, "`sandbox` must be text in quotes"),
                           ({"status_minutes": -1}, "`status_minutes` can't be -1"),
                           ({"llama_server": "/nowhere/llama-server"}, "`llama_server`: no program at /nowhere/llama-server"),
                           ({"cloud_models": {"x": 1}}, "`cloud_models` must be like"),
                           ({"sampling": {"temp": "0.7"}}, "sampling: `temp` must be a number"),
                           ({"sampling": {"temprature": 1}}, "sampling: unknown key `temprature`"),
                           ({"profiles": {"bonsai": {"lite": {"contxt": 1}}}}, "profiles: bonsai: lite: unknown key `contxt`"),
                           ({"profiles": {"bonsai": {"lite": {"spec": "x"}}}}, "`spec` is no longer", '"server_args"'),
                           ({"profiles": {"bonsai": {"context": 65536}}}, "`bonsai` must hold its profiles by name"),
                           ({"profiles": []}, "must be a table of models")):
            self.write(raw)
            self.refused(str(cfg.Settings.path()), *says)
        self.write({})
        os.environ["BONSAI_PORT"] = "abc"
        self.refused("BONSAI_PORT: `port` must be a whole number")

    def test_profiles_outside_a_models_table_or_under_an_old_id_say_where_they_go(self):
        for profiles, says in (({"lite": {}}, 'no model `lite`; a profile goes under its model\'s name: {"bonsai": {"lite": {…}}}'),
                               ({"qwen4-fast": {}}, '{"qwen-35b": {"fast": {…}}}'),
                               ({"qwen-35b-fast": {}}, '{"qwen-35b": {"fast": {…}}}'),
                               ({"qwen4": {"fast": {}}}, "model `qwen4` is `qwen-35b` since 0.8; rename it in that file"),
                               ({"muse": {"fast": {}}}, "model `muse` is `glimmer` since 0.8")):
            self.write({"profiles": profiles})
            self.refused(str(cfg.Settings.path()), says)

    def test_a_harness_model_id_names_its_profile(self):
        s = cfg.Settings.load()
        self.assertEqual(s.profile_for_model("bonsai/bonsai-long").tag, "bonsai · long")
        self.assertEqual(s.profile_for_model("bonsai/bonsai-qwen-35b-long").tag, "qwen-35b · long")
        self.assertIsNone(s.profile_for_model("bonsai/bonsai-huge"))


class ChangeTests(ConfigTest):
    def test_it_writes_only_what_was_chosen(self):
        """Not the defaults, and not what the environment says for this shell."""
        self.write({"weights": "bonsai-pq2", "harness": "kilo", "model": "glimmer",     # the first two are of earlier versions
                    "profiles": {"bonsai": {"lite": {"context": 65536}}}})
        os.environ["BONSAI_MODEL"], os.environ["BONSAI_PORT"] = "qwen-35b", "4000"
        s = cfg.Settings.load()
        self.assertEqual((s.model, s.port), ("qwen-35b", 4000))
        s.change(model_dir="/models")
        self.assertEqual(s.model_dir, "/models")
        self.assertEqual(self.saved(), {"model": "glimmer", "profiles": {"bonsai": {"lite": {"context": 65536}}},
                                        "model_dir": "/models"})

    def test_a_choice_the_environment_also_makes_is_kept(self):
        os.environ["BONSAI_MODEL"] = "qwen-35b"
        cfg.Settings.load().change(model="qwen-35b")
        self.assertEqual(self.saved(), {"model": "qwen-35b"})

    def test_a_full_disk_leaves_the_old_file(self):
        self.write({"port": 2000})
        with mock.patch.object(os, "replace", side_effect=OSError(28, "No space left on device")), \
                self.assertRaisesRegex(cfg.ConfigError, "cannot write .*No space left"):
            cfg.Settings.load().change(port=3000)
        self.assertEqual(self.saved(), {"port": 2000})
        self.assertEqual([p.name for p in cfg.config_dir().iterdir()], ["config.json"])


class BrokenConfigTests(ConfigTest):
    """Every command stops with the message, but for those that repair it or have to work anyway."""

    def test_choosing_a_model_repairs_an_old_or_unknown_one(self):
        for old in ("qwen4", "nonsense"):
            self.write({"model": old, "port": 2000})
            rc, out = self.capture(main, ["status"])
            self.assertEqual(rc, 2, out)
            self.assertIn("choose one with `bonsai model NAME`", " ".join(out.split()))
            rc, out = self.capture(main, ["model", "qwen-35b"])
            self.assertEqual(rc, 0, out)
            self.assertEqual(self.saved(), {"model": "qwen-35b", "port": 2000})

    def test_a_choice_says_that_the_environment_wins(self):
        os.environ["BONSAI_MODEL"] = "qwen4"
        self.refused("BONSAI_MODEL: model `qwen4` is `qwen-35b` since 0.8")
        rc, out = self.capture(main, ["model", "glimmer"])
        self.assertEqual(rc, 0, out)
        self.assertIn("BONSAI_MODEL is set in this shell", out)

    def test_these_go_on(self):
        self.write({"port": "x"})
        with mock.patch("bonsai.server.stop", return_value=False), mock.patch("bonsai.server.is_up", return_value=False):
            for argv, want in ((["version"], 0), (["stop"], 0), (["uninstall", "--yes"], 0)):
                rc, out = self.capture(main, argv)
                self.assertEqual(rc, want, out)
        self.assertFalse(cfg.config_dir().exists())


class ModelTests(ConfigTest):
    """`bonsai model` and -m: whose profiles -p names."""

    def test_a_profile_name_means_the_chosen_models(self):
        s = cfg.Settings.load()
        self.assertEqual(s.profile("fast").tag, "bonsai · fast")
        self.assertEqual(s.profile("fast", "qwen-35b").tag, "qwen-35b · fast")    # another model's, once
        self.assertEqual(s.on("glimmer").profile("fast").tag, "glimmer · fast")
        self.assertEqual(s.model, "bonsai")                                 # on() leaves s as it was
        s.model = "qwen-35b"
        self.assertEqual((s.profile("fast").tag, s.profile().tag), ("qwen-35b · fast", "qwen-35b · lite"))
        with self.assertRaisesRegex(cfg.ConfigError, "unknown model `llama`"):
            s.profile("fast", "llama")
        with self.assertRaisesRegex(cfg.ConfigError, r"Qwen4 35B-A3B has no profile `huge` \(its profiles: lite, fast"):
            s.profile("huge")

    def test_the_model_is_never_part_of_a_profiles_name(self):
        s = cfg.Settings.load()
        for name in ("qwen-35b-fast", "qwen-35b:fast", "glimmer-long"):
            with self.assertRaisesRegex(cfg.ConfigError, "the model goes in -m: `-m (qwen-35b -p fast|glimmer -p long)`"):
                s.profile(name)
        with self.assertRaisesRegex(cfg.ConfigError, "-m bonsai -p fast"):
            s.on("qwen-35b").profile("bonsai:fast")

    def test_the_files_a_model_needs(self):
        self.write({"task_profile": "pq", "profiles": {"bonsai": {"pq": {"file": "bonsai-pq2"}, "other": {"file": "bonsai"}}}})
        s = cfg.Settings.load()
        self.assertEqual(s.model_files(), ["bonsai-ptq1", "bonsai-pq2"])        # the task profile's too
        self.assertEqual(s.model_files("bonsai"), ["bonsai-ptq1"])
        self.assertEqual(s.on("qwen-35b").model_files(), ["qwen-35b"])          # pq is Bonsai's, not Qwen4's


class FindTests(IsolatedTest):
    def put(self, path: Path, size: int) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "wb") as fh:
            fh.truncate(size)           # sparse: no real disk use
        return path

    def test_a_model_file_in_the_one_folder_and_whole(self):
        s, f = cfg.Settings.load(), FILES["bonsai"]
        self.put(self.tmp / "mine" / f.name, f.size)
        self.assertIsNone(cfg.find_model(s, "bonsai"))              # only looked for in models_dir
        s.model_dir = str(self.tmp / "mine")
        self.assertEqual(cfg.find_model(s, "bonsai"), self.tmp / "mine" / f.name)
        self.put(self.tmp / "mine" / f.name, 1024)                  # a partial copy
        self.assertIsNone(cfg.find_model(s, "bonsai"))

    def test_a_split_file_with_all_its_parts(self):
        s, f = cfg.Settings.load(), FILES["qwen-35b"]
        first = self.put(cfg.model_path(s, "qwen-35b"), f.size)
        self.assertIsNone(cfg.find_model(s, "qwen-35b"))            # the n-gram table is missing
        self.put(first.parent / f.parts[0][0], f.parts[0][2])
        self.assertEqual(cfg.find_model(s, "qwen-35b"), first)

    def test_prismmls_server_from_the_data_folder_or_the_setting(self):
        s = cfg.Settings.load()
        self.assertIsNone(cfg.find_llama_server(s, "prismml"))
        for exe in (cfg.prismml_dir() / "llama-server", self.tmp / "llama-server"):
            exe.parent.mkdir(parents=True, exist_ok=True)
            exe.write_text("#!/bin/sh\n")
            exe.chmod(0o755)
        self.assertEqual(cfg.find_llama_server(s, "prismml"), cfg.prismml_dir() / "llama-server")
        s.prismml_server = str(exe)
        self.assertEqual(cfg.find_llama_server(s, "prismml"), exe)
        self.assertEqual({f.runtime for k, f in FILES.items() if f.model != "bonsai"}, {"upstream"})
        self.assertEqual([k for k in FILES if FILES[k].model == "bonsai" and FILES[k].runtime == "upstream"], ["bonsai"])
