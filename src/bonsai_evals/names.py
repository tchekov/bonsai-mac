"""How a run or benchmark is named in tables: its model, quantization and profile.

A record says `"model": "qwen-35b", "model_name": "Qwen4 35B-A3B", "quant": "UD-IQ2_XXS",
"profile": "fast"`; a cloud run has only its model's id. Records that older versions of bonsai
wrote in other ways are brought into this form once, by tools/migrate_evals.py.
"""
from __future__ import annotations

from bonsai.ui import DOT


def port_list(ports) -> str:
    """`4171–4178` for a run of ports, else `4171, 4200`."""
    ports = sorted(ports)
    if len(ports) > 1 and ports[-1] - ports[0] == len(ports) - 1:
        return f"{ports[0]}–{ports[-1]}"
    return ", ".join(map(str, ports))


def model_text(info: dict) -> str:
    """The model in full: "Ternary Bonsai 2.5 27B · PTQ1_0", or a cloud model's id."""
    return f" {DOT} ".join(filter(None, [info.get("model_name") or info.get("model") or "?", info.get("quant")]))


def model_quant(info: dict) -> str:
    """For a model column: "qwen-35b UD-IQ2_XXS", or a cloud model's id."""
    return " ".join(filter(None, [info.get("model") or "?", info.get("quant")]))


def setup(info: dict, quant: bool = True) -> str:
    """For tables: "qwen-35b UD-IQ2_XXS · fast" ("qwen-35b · fast" without `quant`), or a cloud model's id."""
    return f" {DOT} ".join(filter(None, [model_quant(info) if quant else info.get("model") or "?", info.get("profile")]))


def server_text(info: dict) -> str:
    """The model server and its version: "llama-server 12977 (1579b0254)", "splash 1.9.1-m1"; "" for a cloud run."""
    version = info.get("llama_server") or ""
    return version if version.startswith("splash") else version and f"llama-server {version}"


def problems_note(info: dict) -> str:
    """For tables, so runs on different prompts stay apart: "problems v1.1", "" for v1.0 and for a
    collection without versions (collection.problems_version)."""
    version = info.get("problems") or "1.0"
    return f"problems v{version}" if version != "1.0" else ""
