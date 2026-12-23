"""Model and profile of a run or bench record, whichever bonsai wrote it.

Since 0.7 a local run.json (and a bench's record) says `"model": "qwen-35b"`, `"model_name":
"Qwen4 35B-A3B"`, `"quant": "UD-IQ2_XXS"` and `"profile": "fast"`. Before, `model` was the harness's provider/model
(`bonsai/bonsai-qwen-35b-fast`; benches had none) and `profile` the profile's full name
(`qwen-35b-fast`), with `weights` (the file) only where it wasn't the model's own. These
functions read both, so old runs show in tables next to new ones; `tools/migrate_names.py`
rewrites old records in the new form.
"""
from __future__ import annotations

from bonsai import config as cfg

DOT = cfg.DOT


def port_list(ports) -> str:
    """`4171–4178` for a run of ports, else `4171, 4200`."""
    ports = sorted(ports)
    if len(ports) > 1 and ports[-1] - ports[0] == len(ports) - 1:
        return f"{ports[0]}–{ports[-1]}"
    return ", ".join(map(str, ports))


def is_local(info: dict) -> bool:
    if "local" in info:
        return bool(info["local"])
    return bool(info.get("profile")) or info.get("kind") == "bench"


def harness_of(info: dict) -> str:
    """The agent a run or session used. Up to 0.7 bonsai also ran on Kilo; records from before
    there was a choice name none, and were Kilo's."""
    return info.get("harness") or "kilo"


def _old_family(info: dict) -> str:
    """The model of a record from before 0.7: its file's, else the one its profile names."""
    weights = info.get("weights") or ""
    if weights in cfg.MODELS:
        return cfg.MODELS[weights].family
    if weights:
        return weights                  # a model bonsai no longer knows (aitherzeal)
    name = info.get("profile") or ""
    for key in cfg.FAMILIES:         # Qwen4's fast was "qwen-35b-fast"
        if key != cfg.DEFAULT_FAMILY and name.startswith(key + "-"):
            return key
    return next((key for key in cfg.FAMILIES if cfg.names_model(name, key)), cfg.DEFAULT_FAMILY)


def model_of(info: dict) -> str:
    """Short: "bonsai", "qwen-35b", or a cloud model's id ("" if unknown)."""
    model = info.get("model") or ""
    if not is_local(info):
        return model
    if model and "/" not in model:
        return model
    return _old_family(info)


def profile_of(info: dict) -> str:
    """The profile without the model: "fast"; a suite's own profile keeps its name."""
    if not is_local(info):
        return ""
    name = info.get("profile") or ""
    prefix = model_of(info) + "-"       # qwen-35b-fast; and models bonsai no longer has (aitherzeal-fast)
    if name.startswith(prefix) and name[len(prefix):] in cfg.CATEGORIES:
        return name[len(prefix):]
    return name


def model_name_of(info: dict) -> str:
    """In full: "Ternary Bonsai 2.5 27B"; a cloud model's id."""
    if info.get("model_name"):
        return info["model_name"]
    model = model_of(info)
    if model in cfg.FAMILIES:
        return cfg.FAMILIES[model].name
    if model in cfg.MODELS:
        return cfg.MODELS[model].name
    return model or "?"


def quant_of(info: dict) -> str:
    """The file's quantization: "PTQ1_0", "UD-IQ2_XXS" ("" for a cloud model or one bonsai
    no longer knows). Older records name the file only when it wasn't the model's own; then
    Bonsai's was Q2_0 on Homebrew's llama.cpp, and PTQ1_0 on PrismML's (from 0.7's model split)."""
    if not is_local(info):
        return ""
    if info.get("quant"):
        return info["quant"]
    weights = info.get("weights") or ""
    if weights:
        return cfg.MODELS[weights].quant if weights in cfg.MODELS else ""
    fam = cfg.FAMILIES.get(model_of(info))
    if fam is None:
        return ""
    if fam.key == cfg.DEFAULT_FAMILY and not str(info.get("llama_server") or "").startswith("prismml"):
        return cfg.MODELS["bonsai"].quant           # Q2_0, the file before PrismML's packings
    return cfg.MODELS[fam.file].quant


def model_text(info: dict) -> str:
    """The model in full, with its quantization: "Ternary Bonsai 2.5 27B · PTQ1_0"."""
    quant = quant_of(info)
    return f"{model_name_of(info)} {DOT} {quant}" if quant else model_name_of(info)


def model_quant(info: dict) -> str:
    """For a model column: "qwen-35b UD-IQ2_XXS", or a cloud model's id ("" if unknown)."""
    model, quant = model_of(info), quant_of(info)
    return f"{model} {quant}" if model and quant else model


def setup(info: dict) -> str:
    """For tables: "qwen-35b UD-IQ2_XXS · fast", or a cloud model's id."""
    model, profile = model_quant(info), profile_of(info)
    return f"{model} {DOT} {profile}" if model and profile else profile or model or "?"


FIRST_PROBLEMS = "1.0"     # the problems of every run from before run.json recorded their version


def problems_of(info: dict) -> str:
    """The version of the problem collection a run used (collection.problems_version)."""
    return info.get("problems") or FIRST_PROBLEMS


def problems_note(info: dict) -> str:
    """For tables, so runs on different prompts stay apart: "problems v1.1", "" for v1.0."""
    version = problems_of(info)
    return f"problems v{version}" if version != FIRST_PROBLEMS else ""


def new_form(info: dict) -> dict:
    """The record with model, model_name and profile as 0.7 writes them (a copy; the rest
    as it was). Used by tools/migrate_names.py."""
    out = dict(info)
    if not is_local(info):
        return out
    fresh = {"model": model_of(info), "model_name": model_name_of(info), "quant": quant_of(info) or None,
             "profile": profile_of(info)}
    # keep the key order: the four together, where model or profile were
    ordered: dict = {}
    for key, value in out.items():
        if key in fresh:
            for k in fresh:
                ordered.setdefault(k, fresh[k])
            continue
        ordered[key] = value
    for k in fresh:
        ordered.setdefault(k, fresh[k])
    return ordered


def slug(info: dict) -> str:
    """Model and profile as run and bench ids spell them: "qwen-35b-fast"."""
    return cfg.slug(model_of(info), profile_of(info))
