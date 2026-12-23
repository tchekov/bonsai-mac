"""Paths, your settings, and where the programs and model files are.

Settings live in ~/.config/bonsai/config.json and are all optional; anything missing is
detected at runtime. Environment variables override the file. The models and their
profiles are in models.py.
"""
from __future__ import annotations

import copy
import json
import os
import shutil
import sys
from dataclasses import dataclass, field
from pathlib import Path

from .models import (CATEGORIES, DEFAULT_MODEL, FILES, MODELS, PRISMML_RELEASE, PROFILES, RENAMED_MODELS, SAMPLING_KEYS,
                     Profile, make_profile, one_of, typed)

APP = "bonsai"
REPO_URL = "https://github.com/tchekov/bonsai-mac"
DEFAULT_PORT = 1235
DEFAULT_CLOUD_URL = "https://openrouter.ai/api/v1"

# Default time limits in minutes: `bonsai task` per call (an overnight run), eval runs in total.
TASK_MAX_MINUTES = 720
EVAL_MAX_MINUTES = 1440

# The agent's sandbox: open except for what its rules close, or closed except for what they open
# (sandbox.STRICT).
SANDBOXES = ("normal", "strict")

DEFAULT_PROFILE = "lite"
# `bonsai task`: each model's fast. On Bonsai, f16 decodes 20-50% faster than q4_0 at the
# depths task sessions reach and passed in 2.2 and 3.9 h where `long` took 5.9-8.5 h
# (harness-16g, local-16g). config.json's "task_profile" overrides it.
DEFAULT_TASK_PROFILE = "fast"


# --------------------------------------------------------------------------
# Paths

def _xdg(var: str, default: str) -> Path:
    return Path(os.environ.get(var) or Path.home() / default)


def config_dir() -> Path:
    return Path(os.environ.get("BONSAI_CONFIG_DIR") or _xdg("XDG_CONFIG_HOME", ".config") / APP)


def state_dir() -> Path:
    return Path(os.environ.get("BONSAI_STATE_DIR") or _xdg("XDG_STATE_HOME", ".local/state") / APP)


def data_dir() -> Path:
    return _xdg("XDG_DATA_HOME", ".local/share") / APP


def log_dir() -> Path:
    if sys.platform == "darwin" and not os.environ.get("BONSAI_STATE_DIR"):
        return Path.home() / "Library" / "Logs" / APP
    return state_dir() / "logs"


def keep_private() -> None:
    """bonsai's state and log folders, readable only by you. They hold `bonsai code`
    sessions, the server's log and key; other accounts on a Mac can enter your home
    folder and the folders you make there. Made if missing, tightened if looser."""
    for d in {state_dir(), log_dir()}:
        try:
            if not d.exists():
                d.mkdir(parents=True, mode=0o700)
            elif not d.is_symlink() and d.stat().st_uid == os.getuid() and d.stat().st_mode & 0o077:
                d.chmod(0o700)
        except OSError:
            pass        # read-only here (inside a sandbox): the next command outside does it


def package_data(name: str) -> Path:
    return Path(__file__).resolve().parent / "data" / name


# --------------------------------------------------------------------------
# config.json

class ConfigError(ValueError):
    """Unreadable settings or an unknown profile: the command stops with this message."""


def read_config() -> dict:
    path = Settings.path()
    try:
        raw = json.loads(path.read_text())
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as exc:
        raise ConfigError(f"cannot read {path}: {exc}") from None
    if not isinstance(raw, dict):
        raise ConfigError(f"{path}: must be one JSON object, in braces")
    return raw


def write_config(raw: dict) -> Path:
    """In one step, so that a full disk or a crash leaves the old file."""
    path = Settings.path().resolve()        # through a link into someone's dotfiles
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".new")
    try:
        tmp.write_text(json.dumps(raw, indent=2, ensure_ascii=False) + "\n")
        os.replace(tmp, path)
    except OSError as exc:
        tmp.unlink(missing_ok=True)
        raise ConfigError(f"cannot write {path}: {exc.strerror}") from None
    return Settings.path()


def unknown_model(model) -> str:
    now = RENAMED_MODELS.get(model) if isinstance(model, str) else None
    return f"model `{model}` is `{now}` since 0.8" if now else one_of("model", model, MODELS)


def config_profiles(raw: dict) -> dict[str, dict[str, dict]]:
    """config.json's "profiles", each model's apart: {"qwen-35b": {"fast": {"context": 65536}}}.
    Raises ConfigError for anything else; up to 0.7 they were one table, with Qwen4's fast as
    "qwen4-fast"."""
    where, tables = f"{Settings.path()}: profiles", raw.get("profiles", {})
    if not isinstance(tables, dict):
        raise ConfigError(f'{where}: must be a table of models: {{"{DEFAULT_MODEL}": {{"fast": {{"context": 65536}}}}}}')
    for key, table in tables.items():
        if key in RENAMED_MODELS:
            raise ConfigError(f"{where}: {unknown_model(key)}; rename it in that file")
        if key not in MODELS:
            model, name = next(((new, key[len(old) + 1:]) for old, new in [*RENAMED_MODELS.items(), *zip(MODELS, MODELS)]
                                if key.startswith(old + "-")), (DEFAULT_MODEL, key))
            raise ConfigError(f"{where}: no model `{key}`; a profile goes under its model's name: "
                              f'{{"{model}": {{"{name}": {{…}}}}}}')
        if not isinstance(table, dict) or not all(isinstance(v, dict) for v in table.values()):
            raise ConfigError(f'{where}: `{key}` must hold its profiles by name: {{"fast": {{"context": 65536}}}}')
    return {key: dict(table) for key, table in tables.items()}


@dataclass
class Settings:
    port: int = DEFAULT_PORT
    llama_server: str = ""      # empty = detect
    llama_swap: str = ""        # empty = detect
    prismml_server: str = ""    # PrismML's llama-server; empty = the one `bonsai setup` downloads
    model_dir: str = ""         # the one folder models are looked for in and downloaded to; empty = models_dir()
    model: str = DEFAULT_MODEL  # a key of MODELS: whose profiles -p names (`bonsai model`; -m for one command)
    default_profile: str = DEFAULT_PROFILE
    task_profile: str = ""      # empty: DEFAULT_TASK_PROFILE
    cloud_url: str = DEFAULT_CLOUD_URL  # the service cloud models run on (cloud.py; its key is not kept here)
    idle_unload_minutes: int = 60
    status_minutes: int = 10     # a status line during long sessions (speed, context, memory); 0 = off
    sandbox: str = SANDBOXES[0]  # the agent's, one of SANDBOXES (evals take theirs from the command line)
    tool_minutes: int = 10       # a tool call running longer ends the session (Pi; an endless loop, say); 0 = off
    # What a service doesn't say about a model: {"<id>": {"context": 128000, "output": 8192, "price": {…}}}
    cloud_models: dict[str, dict] = field(default_factory=dict)
    profiles: dict[str, dict[str, Profile]] = field(        # each model's, as PROFILES
        default_factory=lambda: {key: dict(table) for key, table in PROFILES.items()})

    # -- loading -----------------------------------------------------------
    @classmethod
    def path(cls) -> Path:
        return config_dir() / "config.json"

    @classmethod
    def load(cls) -> "Settings":
        """config.json, then the environment. Raises ConfigError for anything in them bonsai
        doesn't know: a typo would otherwise run with the defaults."""
        s, raw = cls(), read_config()
        for key, value in raw.items():
            if key not in ("profiles", "sampling", *DROPPED):
                s._take(key, value, str(cls.path()))
        s._take_profiles(raw)
        env = os.environ
        for key, value in (("port", env.get("BONSAI_PORT")), ("model", env.get("BONSAI_MODEL")),
                           ("model_dir", env.get("BONSAI_MODEL_DIR")), ("cloud_url", env.get("BONSAI_CLOUD_URL")),
                           ("llama_server", env.get("BONSAI_LLAMA_SERVER")),
                           ("llama_swap", env.get("BONSAI_LLAMA_SWAP")),
                           ("prismml_server", env.get("BONSAI_PRISMML_SERVER"))):
            if value:
                s._take(key, int(value) if key == "port" and value.isdigit() else value, f"BONSAI_{key.upper()}")
        return s

    def _take(self, key: str, value, where: str) -> None:
        if key not in self.__dataclass_fields__:
            raise ConfigError(f"{where}: {one_of('setting', key, [*self.__dataclass_fields__, 'sampling'])}")
        try:
            if key == "cloud_models":
                if not isinstance(value, dict) or not all(isinstance(v, dict) for v in value.values()):
                    raise ValueError('`cloud_models` must be like {"<model>": {"context": 128000}}')
            else:
                typed(key, value, getattr(self, key))
            if key == "model" and value not in MODELS:
                raise ValueError(f"{unknown_model(value)}; choose one with `bonsai model NAME`")
            if key == "sandbox" and value not in SANDBOXES:
                raise ValueError(one_of("sandbox", value, SANDBOXES))
            if key == "port" and not 0 < value < 65536 or isinstance(value, int) and value < 0:
                raise ValueError(f"`{key}` can't be {value}")
            if key in ("llama_server", "llama_swap", "prismml_server") and value:
                found = shutil.which(os.path.expanduser(value))
                if not found:
                    raise ValueError(f"`{key}`: no program at {value}; leave the setting out and bonsai finds its own")
                value = found
        except ValueError as exc:
            raise ConfigError(f"{where}: {exc}") from None
        setattr(self, key, value)

    def _take_profiles(self, raw: dict) -> None:
        """"sampling" is for every profile, {"temp": 0.7}; then each model's own changes."""
        place = "sampling"
        try:
            sampling = raw.get("sampling", {})
            for key in sampling if isinstance(sampling, dict) else ():
                if key not in SAMPLING_KEYS:
                    raise ValueError(one_of("key", key, SAMPLING_KEYS))
            for table in self.profiles.values():
                table.update({name: make_profile(name, sampling, p) for name, p in table.items()})
            for model, table in config_profiles(raw).items():
                for name, values in table.items():
                    place, base = f"profiles: {model}: {name}", self.profiles[model].get(name)
                    self.profiles[model][name] = make_profile(name, values if base else {**sampling, **values},
                                                              base, model)
        except ConfigError:
            raise
        except ValueError as exc:
            raise ConfigError(f"{self.path()}: {place}: {exc}") from None

    def change(self, **values) -> Path:
        """Set these, and keep them in config.json; the rest of the file stays as it is."""
        raw = {key: value for key, value in read_config().items() if key not in DROPPED}
        for key, value in values.items():
            setattr(self, key, value)
        return write_config({**raw, **values})

    # -- lookups -----------------------------------------------------------
    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    @property
    def model_name(self) -> str:
        return MODELS[self.model].name

    def profiles_of(self, model: str = "") -> dict[str, Profile]:
        """A model's profiles by name (the chosen model's without one), yours and a suite's too."""
        return self.profiles.get(model or self.model, {})

    def every_profile(self) -> list[Profile]:
        """Every model's profiles: what the model server and Pi list."""
        return [p for table in self.profiles.values() for p in table.values()]

    def on(self, model: str) -> "Settings":
        """These settings with `model` chosen for `-p`, as -m chooses it for one command."""
        other = copy.copy(self)
        other.model = model
        return other

    def profile(self, name: str | None = None, model: str = "") -> Profile:
        """A profile of `model` (default: the chosen model), by its name (default: default_profile).
        Raises ConfigError if that model has no such profile."""
        model = model or self.model
        name = name or self.default_profile
        if model not in self.profiles:
            raise ConfigError(unknown_model(model))
        table, who = self.profiles[model], MODELS[model].name
        if name in table:
            return table[name]
        for other, theirs in self.profiles.items():         # as run ids spell it: qwen-35b-fast
            if name.startswith((f"{other}-", f"{other}:")) and name[len(other) + 1:] in theirs:
                raise ConfigError(f"{who} has no profile `{name}`; the model goes in -m: "
                                  f"`-m {other} -p {name[len(other) + 1:]}`")
        if not table:
            raise ConfigError(f"{who} has no profiles yet: it is on trial, for suites that define their own")
        raise ConfigError(f"{who} has no profile `{name}` (its profiles: {', '.join(table)}; "
                          f"another model's: {' or '.join(f'`-m {k}`' for k in MODELS if k != model)})")

    def model_files(self, model: str = "") -> list[str]:
        """The files (keys of FILES) `model` runs on: those its four profiles load; for the chosen
        model (the default) also what the default and task profiles load. One on trial has no
        profiles: its first file."""
        used = self.model_profiles(model)
        if not model:
            names = (self.default_profile, self.default_task_profile())
            used += [p for name, p in self.profiles_of().items() if name in names]
        return list(dict.fromkeys(p.file for p in used)) or [MODELS[model or self.model].files[0].key]

    def model_profiles(self, model: str = "") -> list[Profile]:
        """A model's four profiles (the chosen model's without one), lite to max."""
        table = self.profiles_of(model)
        return [table[c] for c in CATEGORIES if c in table]

    def default_task_profile(self) -> str:
        """The profile `bonsai task` uses unless -p names one."""
        return self.task_profile or DEFAULT_TASK_PROFILE

    def profile_for_model(self, model: str) -> Profile | None:
        """The profile a harness's model id names (bonsai/bonsai-qwen-35b-fast), or None."""
        model_id = model.split("/", 1)[-1]
        for p in self.every_profile():
            if p.model_id == model_id:
                return p
        return None


# Settings of earlier versions, passed over: "harness" chose Pi or Kilo, "weights" another
# packing for every profile. To be dropped in 0.9.
DROPPED = ("harness", "weights")


# --------------------------------------------------------------------------
# Discovery

def find_llama_server(settings: Settings, runtime: str = "upstream") -> Path | None:
    """The llama-server for files of this runtime (models.File): Homebrew's, or PrismML's."""
    if runtime == "prismml":
        own = settings.prismml_server or str(prismml_dir() / "llama-server")
        return Path(own) if os.access(own, os.X_OK) else None
    return _program(settings.llama_server, "llama-server")


def find_llama_swap(settings: Settings) -> Path | None:
    return _program(settings.llama_swap, "llama-swap")


def _program(chosen: str, name: str) -> Path | None:
    found = chosen or shutil.which(name)
    return Path(found) if found else None


def prismml_dir() -> Path:
    """Where `bonsai setup` unpacks PrismML's release: one folder per release."""
    return data_dir() / "runtimes" / PRISMML_RELEASE


def models_dir(settings: Settings) -> Path:
    """The one folder bonsai looks for models in and downloads them to: the model_dir
    setting (`bonsai setup --model-dir`), else ~/.local/share/bonsai/models."""
    if settings.model_dir:
        return Path(settings.model_dir).expanduser()
    return data_dir() / "models"


def model_path(settings: Settings, key: str) -> Path:
    """Where the first part of the file `key` (of FILES) is, or goes."""
    return models_dir(settings) / FILES[key].name


def find_model(settings: Settings, key: str) -> Path | None:
    """The file `key`, where it and its parts (a split GGUF) all are."""
    f, first = FILES[key], model_path(settings, key)
    for name, _, size in ((f.name, f.sha256, f.size), *f.parts):
        try:
            if (first.parent / name).stat().st_size < size * 9 // 10:       # a partial copy
                return None
        except OSError:
            return None
    return first
