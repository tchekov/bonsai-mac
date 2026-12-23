"""The table of models, and the checks a profile's values go through."""
import re
import unittest
from unittest import mock

from helpers import IsolatedTest

from bonsai import cli, harness, install, models, server
from bonsai import config as cfg
from bonsai.models import FILES, MODELS, PROFILES, File, Model, make_profile

EVERY = [p for table in PROFILES.values() for p in table.values()]


class TableTests(unittest.TestCase):
    def test_every_file_is_pinned(self):
        for f in FILES.values():
            self.assertRegex(f.revision, r"^[0-9a-f]{40}$", f.key)
            for name, sha256, size in ((f.name, f.sha256, f.size), *f.parts):
                self.assertRegex(sha256, r"^[0-9a-f]{64}$", name)
                draft = "/" in name                         # Splash's draft model, from a repository of its own
                self.assertGreater(size, 0 if draft else 10**9)
                revision, name = (f.draft.split("@")[1], name.split("/")[1]) if draft else (f.revision, name)
                self.assertRegex(revision, r"^[0-9a-f]{40}$", f.key)
                self.assertRegex(f.url(name) if not draft else f.url(f"x/{name}"),
                                 rf"^https://huggingface\.co/.+/resolve/{revision}/.*{re.escape(name)}$")
        self.assertEqual(len({(f.sha256, f.runtime) for f in FILES.values()}), len(FILES))
        self.assertIn("/UD-IQ2_XXS/", FILES["qwen-35b"].url())      # in a folder of the repository

    def test_every_model_with_profiles_has_all_four(self):
        """Always lite, fast, long and max; the defaults are names, and work on every model."""
        for key, table in PROFILES.items():
            self.assertEqual(list(table), list(models.CATEGORIES), key)
            self.assertTrue(table["max"].experimental, key)
            for name in (cfg.DEFAULT_PROFILE, cfg.DEFAULT_TASK_PROFILE):
                self.assertFalse(table[name].experimental, key)
            self.assertGreater(harness.room(table[cfg.DEFAULT_TASK_PROFILE]), 30_000, key)

    def test_every_profile_fits(self):
        self.assertEqual(len({p.model_id for p in EVERY}), len(EVERY))
        for p in EVERY:
            self.assertGreater(harness.room(p), 20_000, p.tag)
            self.assertLess(p.wired_gb, 13.8, f"{p.tag} would cross the measured wired-memory cliff")
            # `bonsai profile edit` asks again for a longer one, so Enter would never get past it
            self.assertLessEqual(len(p.use), 64, p.tag)

    def test_names_and_ids(self):
        fast, qwen = PROFILES["bonsai"]["fast"], PROFILES["qwen-35b"]["fast"]
        self.assertEqual((fast.model_ref, fast.tag, fast.slug), ("bonsai/bonsai-fast", "bonsai · fast", "bonsai-fast"))
        self.assertEqual((qwen.model_id, qwen.slug), ("bonsai-qwen-35b-fast", "qwen-35b-fast"))
        self.assertEqual((fast.label, qwen.label), ("48K · f16 KV", "48K · f16 KV"))
        self.assertEqual(make_profile("x", {"file": "bonsai-pq2", "server_args": "--spec-type ngram-mod"}).label,
                         "48K · f16 KV · bonsai-pq2, --spec-type ngram-mod")


class NewModelTests(IsolatedTest):
    """To try a model, one entry with a pinned file is enough."""

    def setUp(self):
        super().setUp()
        for table in (MODELS, FILES, PROFILES):
            p = mock.patch.dict(table)
            p.start()
            self.addCleanup(p.stop)
        models.add(Model("nova", "Nova 12B", "org/Nova-GGUF", "a" * 40, sampling={"top_k": 5},
                         files=(File("nova", "nova.gguf", "b" * 64, 1000, "Q4_0"),)))

    def test_it_is_known_everywhere(self):
        s = cfg.Settings.load()
        self.assertIn("nova", s.profiles)
        self.assertEqual(s.on("nova").model_files(), ["nova"])
        self.assertIn("nova", self.capture(cli.main, ["__complete", "2", "model", ""])[1])
        _, out = self.capture(cli.main, ["model"])
        self.assertIn("Nova 12B", out)
        self.assertEqual([m.key for m in install.other_models(s)][-1], "nova")
        with self.assertRaisesRegex(cfg.ConfigError, "no profiles yet: it is on trial"):
            s.profile("fast", "nova")

    def test_a_suites_line_runs_it(self):
        s = cfg.Settings.load()
        p = make_profile("big", {"file": "nova", "context": 65536})
        self.assertEqual((p.model, p.top_k, p.model_id), ("nova", 5, "bonsai-nova-big"))
        with mock.patch.object(cfg, "find_llama_server", return_value=self.tmp / "llama-server"):
            self.assertIn("nova.gguf not found", server.unavailable(s, p))
            path = cfg.model_path(s, "nova")
            path.parent.mkdir(parents=True)
            path.write_bytes(b"x" * 1000)
            self.assertEqual(server.unavailable(s, p), "")
            self.assertIn(f"-m {path}", server.swap_config(s, [p]))


class MakeProfileTests(unittest.TestCase):
    def refused(self, says, values, **kw):
        with self.assertRaises(ValueError) as caught:
            make_profile("x", values, **kw)
        self.assertIn(says, str(caught.exception))

    def test_a_new_profile_takes_what_its_model_needs(self):
        p = make_profile("mine", {"cpu_moe": 6}, model="qwen-35b")
        self.assertEqual((p.model, p.file, p.cpu_moe, p.min_p), ("qwen-35b", "qwen-35b", 6, 0.01))
        self.assertEqual(make_profile("mine", {"file": "qwen-35b"}), make_profile("mine", {}, model="qwen-35b"))
        self.assertEqual(make_profile("mine", {"wired_gb": 12}).wired_gb, 12.0)

    def test_what_does_not_fit_is_named(self):
        self.refused("unknown key `contxt` (did you mean `context`?)", {"contxt": 1})
        self.refused("`context` must be a whole number, not '64K'", {"context": "64K"})
        self.refused("`experimental` must be true or false", {"experimental": 1})
        self.refused("unknown file `bonsai-q4`", {"file": "bonsai-q4"})
        self.refused("unknown KV cache type `q4`", {"kv": "q4"})
        self.refused("needs reasoning_budget < output < context", {"output": 65536})
        self.refused("cpu_moe needs a mixture-of-experts model", {"cpu_moe": 4})
        self.refused("cpu_moe must be 0 to 40", {"file": "qwen-35b", "cpu_moe": 41})
        self.refused("`bonsai-pq2` is a file of bonsai", {"file": "bonsai-pq2"}, model="qwen-35b")
        self.refused("needs its values in braces", None)
        with self.assertRaisesRegex(ValueError, "can't be a profile name"):
            make_profile("My_Profile", {})

    def test_a_key_from_before_0_8_names_what_replaces_it(self):
        for key, value in (("model", "bonsai-pq2"), ("spec", "draft-mtp"), ("spec_draft", 1), ("kv_v", "q4_0"),
                           ("attn_rot", False), ("runtime", "prismml")):
            self.refused(f"`{key}` is no longer a key of a profile; instead: {models.REPLACED[key]}", {key: value})


class ServerArgsTests(unittest.TestCase):
    def test_flags_and_llama_cpps_switches(self):
        p = make_profile("x", {"server_args": "LLAMA_ATTN_ROT_DISABLE=1 --spec-type draft-mtp --spec-draft-p-min 0.6"})
        self.assertEqual(p.extra, (["LLAMA_ATTN_ROT_DISABLE=1"], ["--spec-type", "draft-mtp", "--spec-draft-p-min", "0.6"]))
        for text in ("-ctv q4_0", "-ot per_layer_token_embd=CPU", "--threads 4", "--dry-multiplier -1"):
            self.assertEqual(models.split_args(text), ([], text.split()))

    def test_a_suite_from_someone_else_can_only_tune_the_server(self):
        for text in ("--host 0.0.0.0", "--port 80", "--api-key x", "--api_key x", "--api-key-file /tmp/k", "--model x",
                     "-m x", "--spec-draft-model x", "--draft-hf x/y", "-hf x/y", "--lookup-cache-dynamic x", "--slot-save-path x",
                     "--log-file x", "--path x", "--tools all", "--agent", "--webui-mcp-proxy", "--spec-type /etc/passwd",
                     "-ctv ~/x", "-t 4 --host 0.0.0.0", "-t 4\n--port 1", "-t ${env.HOME}", "x", "-t '4",
                     "LLAMA_ARG_HOST=1", "LLAMA_API_KEY=1", "DYLD_INSERT_LIBRARIES=1", "GGML_BACKEND_PATH=/x", "PATH=1"):
            with self.assertRaisesRegex(ValueError, "server_args", msg=text):
                make_profile("x", {"server_args": text})
