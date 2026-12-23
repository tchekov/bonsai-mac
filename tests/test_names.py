"""Model and profile of run and bench records, old (before 0.7) and new."""
import unittest

import helpers  # noqa: F401  (puts src/ on the path)

from bonsai import config as cfg
from bonsai_evals import names


class NamesTests(unittest.TestCase):
    def test_new_records(self):
        info = {"model": "qwen-35b", "model_name": "Qwen4 35B-A3B", "quant": "UD-IQ2_XXS", "profile": "fast",
                "local": True}
        self.assertEqual((names.model_of(info), names.profile_of(info), names.model_name_of(info)),
                         ("qwen-35b", "fast", "Qwen4 35B-A3B"))
        self.assertEqual(names.setup(info), "qwen-35b UD-IQ2_XXS · fast")
        self.assertEqual(names.model_text(info), "Qwen4 35B-A3B · UD-IQ2_XXS")

    def test_the_quant_of_old_runs(self):
        old = {"model": "bonsai/bonsai-fast", "profile": "fast", "local": True}
        self.assertEqual(names.quant_of(old), "Q2_0")                       # Homebrew's llama.cpp
        self.assertEqual(names.quant_of(dict(old, llama_server="prismml 12368 (cefef7c9d)")), "PTQ1_0")
        self.assertEqual(names.quant_of(dict(old, weights="bonsai-pq2")), "PQ2_0")
        self.assertEqual(names.quant_of({"model": "bonsai/bonsai-qwen-35b-fast", "profile": "qwen-35b-fast",
                                         "local": True}), "UD-IQ2_XXS")
        self.assertEqual(names.quant_of({"model": "x/y", "local": False}), "")

    def test_old_runs(self):
        cases = [
            # Bonsai's built-in profile, before models: no weights recorded
            ({"model": "bonsai/bonsai-fast", "profile": "fast", "local": True}, "bonsai", "fast"),
            # Qwen4's built-in profile: the name carries the model
            ({"model": "bonsai/bonsai-qwen-35b-fast", "profile": "qwen-35b-fast", "local": True}, "qwen-35b", "fast"),
            # a suite's own profile on another file: weights says which model
            ({"model": "bonsai/bonsai-fast-pq2", "profile": "fast-pq2", "weights": "bonsai-pq2",
              "local": True}, "bonsai", "fast-pq2"),
            # a suite's own Qwen4 profile on Qwen4's own file (no weights): its name says so
            ({"model": "bonsai/bonsai-fast-qwen-35b", "profile": "fast-qwen-35b", "local": True}, "qwen-35b", "fast-qwen-35b"),
            # runs from before `local` was recorded
            ({"model": "bonsai/bonsai-long", "profile": "long"}, "bonsai", "long"),
        ]
        for info, model, profile in cases:
            with self.subTest(info=info):
                self.assertEqual((names.model_of(info), names.profile_of(info)), (model, profile))
        self.assertEqual(names.model_name_of(cases[1][0]), "Qwen4 35B-A3B")

    def test_old_benches_and_dropped_models(self):
        bench = {"kind": "bench", "profile": "qwen-35b-lite", "weights": "qwen-35b"}
        self.assertEqual(names.setup(bench), "qwen-35b UD-IQ2_XXS · lite")
        gone = {"kind": "bench", "profile": "aitherzeal-fast", "weights": "aitherzeal"}
        self.assertEqual((names.model_of(gone), names.profile_of(gone)), ("aitherzeal", "fast"))

    def test_cloud_runs(self):
        info = {"model": "anthropic/claude-x", "profile": None, "local": False}
        self.assertEqual((names.model_of(info), names.profile_of(info), names.setup(info)),
                         ("anthropic/claude-x", "", "anthropic/claude-x"))

    def test_profile_names(self):
        p = cfg.PROFILES["qwen-35b"]["fast"]
        self.assertEqual((p.family, p.name, p.slug, p.tag, p.family_name, p.model_id),
                         ("qwen-35b", "fast", "qwen-35b-fast", "qwen-35b · fast", "Qwen4 35B-A3B", "bonsai-qwen-35b-fast"))
        b = cfg.PROFILES["bonsai"]["fast"]
        self.assertEqual((b.family, b.name, b.slug, b.model_id), ("bonsai", "fast", "bonsai-fast", "bonsai-fast"))
        own = cfg.profile_override({}, "fast-qwen-35b", {"model": "qwen-35b", "cpu_moe": 8})
        self.assertEqual((own.family, own.name, own.slug), ("qwen-35b", "fast-qwen-35b", "fast-qwen-35b"))
        self.assertEqual(names.slug({"kind": "bench", "profile": "norot-qwen-35b-long", "weights": "qwen-35b"}),
                         "norot-qwen-35b-long")
