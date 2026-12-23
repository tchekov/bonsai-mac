"""Cloud models: an OpenAI-compatible service behind a second, private llama-swap.

`-m qwen/qwen3.8-27b` runs a session on a model of the service in config.json's
"cloud_url" (default: OpenRouter), under the service's own id. On OpenRouter
`-m qwen/qwen3.8-27b@crusoe/bf16` also names the provider that must serve it: a model has
many there, at different prices and quantizations, so evals name one.

The agent's sandbox opens one localhost port and nothing else. So each cloud run gets a
Gateway: a llama-swap of its own on a free port, which knows one model and forwards its
requests to the service. The service's key goes into that llama-swap's config, in a folder
the agent can't read, and the file is deleted once it has been read; the agent gets a key
that is good for this gateway only. The local model server isn't touched, so a cloud run
can go on beside a local one, and a local session can't reach a paid model.

The gateway ends with the process that holds its pipe, however that ends (GATEWAY_RUNNER).
"""
from __future__ import annotations

import json
import os
import re
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass, replace
from pathlib import Path

from . import config as cfg
from .config import Settings
from .models import MODELS

OPENROUTER = "openrouter.ai"
OUTPUT_MAX = 32_000       # tokens one answer may take, or less where the model allows less
LOOKUP_TIMEOUT = 20       # seconds for one question about a model
START_TIMEOUT = 20        # seconds for the gateway to answer
MIN_LLAMA_SWAP_PEERS = 184         # first release that takes the stripParams of a service (gateway_config)
MIN_LLAMA_SWAP_VERSIONLESS = 212   # first release that forwards /v/… without a version


KEY_VARIABLES = ("BONSAI_CLOUD_KEY", "OPENROUTER_API_KEY")


class CloudError(RuntimeError):
    """Why a cloud model can't be used. `hint`: what to do about it."""

    def __init__(self, message: str, hint: str = ""):
        super().__init__(message)
        self.hint = hint


# --------------------------------------------------------------------------
# The service: its address and key

def host(settings: Settings) -> str:
    """The service's host name, e.g. openrouter.ai: how messages and run.json name it."""
    return (urllib.parse.urlsplit(settings.cloud_url).hostname or "").lower()


def is_openrouter(settings: Settings) -> bool:
    return host(settings) == OPENROUTER


def check_url(url: str) -> str:
    """`url` without a trailing slash. Raises CloudError if a key shouldn't go there."""
    parts = urllib.parse.urlsplit(url.strip())
    if not parts.hostname or parts.scheme not in ("https", "http") or parts.query or parts.username:
        raise CloudError(f"not a service's address: {url}", "for example https://openrouter.ai/api/v1")
    if parts.scheme == "http" and parts.hostname not in ("localhost", "127.0.0.1", "::1"):
        raise CloudError(f"{url} is not encrypted: your key and code would travel in the open", "use https://")
    return url.strip().rstrip("/")


def key_file() -> Path:
    """In the state folder, which the agent's sandbox can't read (it can read config.json)."""
    return cfg.state_dir() / "cloud-key.json"


def save_key(settings: Settings, key: str) -> Path:
    """Keep `key` for this service, readable only by you; '' forgets the one kept."""
    path = key_file()
    if not key:
        path.unlink(missing_ok=True)
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as fh:
        fh.write(json.dumps({"host": host(settings), "key": key}) + "\n")
    os.chmod(path, 0o600)
    return path


def find_key(settings: Settings) -> tuple[str, str]:
    """(key, where it is from), or ('', ''). A key is only ever used for the service it was
    given for: a saved one names its host, and OPENROUTER_API_KEY goes to OpenRouter alone."""
    if os.environ.get("BONSAI_CLOUD_KEY"):
        return os.environ["BONSAI_CLOUD_KEY"], "BONSAI_CLOUD_KEY"
    if is_openrouter(settings) and os.environ.get("OPENROUTER_API_KEY"):
        return os.environ["OPENROUTER_API_KEY"], "OPENROUTER_API_KEY"
    try:
        saved = json.loads(key_file().read_text())
        if saved.get("host") == host(settings) and saved.get("key"):
            return str(saved["key"]), "saved"
    except (OSError, ValueError, AttributeError):
        pass
    return "", ""


def require_key(settings: Settings) -> str:
    key, _ = find_key(settings)
    if not key:
        raise CloudError(f"no key for {host(settings)}", "save one with `bonsai cloud --key`")
    return key


# --------------------------------------------------------------------------
# Models

@dataclass(frozen=True)
class Price:
    """US dollars per million tokens. cache_read None: cached prompt tokens are billed like
    any other, or the source doesn't say."""
    input: float
    output: float
    cache_read: float | None = None

    @classmethod
    def parse(cls, body: str) -> "Price":
        try:
            raw = json.loads(body or "null")
        except ValueError as exc:
            raise ValueError(f"not JSON: {exc}") from None
        return cls.of(raw)

    @classmethod
    def of(cls, raw) -> "Price":
        if not isinstance(raw, dict):
            raise ValueError('write it as {"input": 0.3, "output": 1.2}, in dollars per million tokens')
        unknown = sorted(set(raw) - {"input", "output", "cache_read"})
        if unknown:
            raise ValueError(f"unknown key `{unknown[0]}` (input, output, cache_read)")
        for key in ("input", "output"):
            if key not in raw:
                raise ValueError(f"`{key}` is missing")
        for key, value in raw.items():
            if key == "cache_read" and value is None:
                continue
            if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
                raise ValueError(f"`{key}` must be a number of dollars per million tokens")
        cache = raw.get("cache_read")
        return cls(float(raw["input"]), float(raw["output"]), None if cache is None else float(cache))


@dataclass(frozen=True)
class CloudModel:
    """A model of the service, with what a session needs to know about it."""
    id: str                       # as the service names it: qwen/qwen3.8-27b
    provider: str = ""            # OpenRouter: the only provider that may serve it (`…@crusoe/bf16`)
    context: int = 0              # tokens, prompt and answer together
    output: int = OUTPUT_MAX      # tokens one answer may take
    price: Price | None = None    # None: the service doesn't say
    reasoning_budget: int = 0     # none of ours: the answer limit covers the thinking too

    @property
    def name(self) -> str:
        """As -m, suites and run.json spell it."""
        return f"{self.id}@{self.provider}" if self.provider else self.id


def split_name(settings: Settings, name: str) -> tuple[str, str]:
    """'qwen/qwen3.8-27b@crusoe/bf16' → (id, provider); only OpenRouter has providers."""
    model, _, provider = name.partition("@") if is_openrouter(settings) else (name, "", "")
    return model, provider


def _get(settings: Settings, path: str):
    """The service's answer to GET <cloud_url><path>. Raises CloudError; None for a 404."""
    req = urllib.request.Request(check_url(settings.cloud_url) + path,
                                 headers={"Accept": "application/json", "User-Agent": "bonsai"})
    key, _ = find_key(settings)
    if key:
        req.add_unredirected_header("Authorization", f"Bearer {key}")    # not to wherever it redirects
    try:
        with urllib.request.urlopen(req, timeout=LOOKUP_TIMEOUT) as resp:
            return json.loads(resp.read() or b"null")
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        if exc.code in (401, 403):
            raise CloudError(f"{host(settings)} refused the key (HTTP {exc.code})" if key else
                             f"{host(settings)} wants a key (HTTP {exc.code})",
                             "save one with `bonsai cloud --key`") from None
        raise CloudError(f"{host(settings)} answered HTTP {exc.code}") from None
    except (OSError, ValueError) as exc:
        raise CloudError(f"can't ask {host(settings)} about its models: {getattr(exc, 'reason', exc)}") from None


def _number(entry: dict, *keys: str) -> int:
    for key in keys:
        value = entry.get(key)
        if isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0:
            return int(value)
    return 0


def _openrouter_price(pricing) -> Price | None:
    """OpenRouter's prices are strings, in dollars per token."""
    try:
        per_m = lambda key: round(float(pricing[key]) * 1e6, 6)
        return Price(per_m("prompt"), per_m("completion"),
                     per_m("input_cache_read") if pricing.get("input_cache_read") else None)
    except (KeyError, TypeError, ValueError, AttributeError):
        return None


def _provider_price(endpoint: dict, model: str) -> Price | None:
    """A provider's price for `model`. It may name one for cached tokens but cache only the parts of
    a prompt that are marked for it, which Pi does for Anthropic's models alone; for any other
    model every step of a session then pays the whole prompt again."""
    price = _openrouter_price(endpoint.get("pricing"))
    if price and endpoint.get("supports_implicit_caching") is False and not model.startswith("anthropic/"):
        return replace(price, cache_read=None)
    return price


def look_up(settings: Settings, name: str) -> CloudModel:
    """Ask the service about `name`: its window, answer limit and price. What config.json's
    "cloud_models" says about it wins; with a "context" there, a service without a model list
    works too. Raises CloudError when there is no such model or its window is unknown."""
    model, provider = split_name(settings, name)
    own = settings.cloud_models.get(name) or settings.cloud_models.get(model) or {}
    try:
        data = _get(settings, "/models")
    except CloudError:
        if not own.get("context"):
            raise
        data = None
    listed = {str(m.get("id")): m for m in (data or {}).get("data") or [] if isinstance(m, dict)} \
        if isinstance(data, dict) else {}
    entry = listed.get(model) or listed.get(model.split(":", 1)[0])    # …:nitro is a way to route, not a model
    if entry is None and listed and not own:
        tail = model.rsplit("/", 1)[-1].lower()
        close = [m for m in sorted(listed) if tail and tail in m.lower()][:5]
        raise CloudError(f"{host(settings)} has no model `{model}`",
                         "did you mean: " + ", ".join(close) if close else
                         "local models: " + ", ".join(MODELS))
    entry = dict(entry or {})
    top = entry.get("top_provider") if isinstance(entry.get("top_provider"), dict) else {}
    # OpenRouter: the model's own window, and the one its main provider serves
    context = min(filter(None, (_number(entry, "context_length", "context_window", "max_model_len"),
                                _number(top, "context_length"))), default=0)
    output = _number(top, "max_completion_tokens") or _number(entry, "max_completion_tokens", "max_output_tokens")
    price = _openrouter_price(entry.get("pricing")) if is_openrouter(settings) else None
    if provider:
        end = _endpoint(settings, model, provider)
        context = _number(end, "context_length") or context
        output = _number(end, "max_completion_tokens") or output
        price = _provider_price(end, model) or price
    context = _number(own, "context") or context
    output = _number(own, "output") or output or OUTPUT_MAX
    try:
        price = Price.of(own["price"]) if own.get("price") else price
    except ValueError as exc:
        raise CloudError(f"cloud_models in config.json: {name}: price: {exc}") from None
    if not context:
        raise CloudError(f"{host(settings)} doesn't say how large {model}'s context window is",
                         f'add it to {cfg.Settings.path()}: "cloud_models": {{"{name}": {{"context": 128000}}}}')
    found = CloudModel(model, provider, context, min(output, OUTPUT_MAX, context // 4), price)
    _remember(settings, found)
    return found


def _endpoints(settings: Settings, model: str) -> dict[str, dict]:
    """OpenRouter's entries for `model`, by provider slug: alibaba, or deepinfra/turbo."""
    data = _get(settings, f"/models/{urllib.parse.quote(model)}/endpoints")
    found = ((data or {}).get("data") or {}).get("endpoints") or []
    return {str(e["tag"]): e for e in found if isinstance(e, dict) and e.get("tag")}


def _endpoint(settings: Settings, model: str, provider: str) -> dict:
    tags = _endpoints(settings, model)
    if provider in tags:
        return tags[provider]
    mine = [e for tag, e in tags.items() if tag.split("/", 1)[0] == provider]
    if not mine:
        raise CloudError(f"no provider `{provider}` serves {model} on {host(settings)}",
                         "its providers: " + (", ".join(sorted(tags)) or "none listed"))
    return min(mine, key=lambda e: _number(e, "context_length"))    # any of them may answer


@dataclass(frozen=True)
class Provider:
    """One of the providers that serve a model on OpenRouter."""
    slug: str
    context: int
    price: Price | None
    quantization: str = ""        # "fp8"; "" if it doesn't say


def providers(settings: Settings, name: str) -> list[Provider]:
    """Who serves `name`, cheapest first; [] where the service has no such list."""
    if not is_openrouter(settings):
        return []
    model, _ = split_name(settings, name)
    found = []
    for tag, e in _endpoints(settings, model.split(":", 1)[0]).items():
        quant = str(e.get("quantization") or "")
        found.append(Provider(tag, _number(e, "context_length"), _provider_price(e, model),
                              "" if quant == "unknown" else quant))
    return sorted(found, key=lambda p: (p.price is None, p.price.input if p.price else 0, p.slug))


def _seen_file() -> Path:
    return cfg.state_dir() / "cloud-models.json"


def _seen(settings: Settings) -> dict:
    try:
        data = json.loads(_seen_file().read_text())
        return data[settings.cloud_url] if isinstance(data[settings.cloud_url], dict) else {}
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def _remember(settings: Settings, model: CloudModel) -> None:
    seen = _seen(settings)
    seen[model.name] = {"context": model.context, "output": model.output,
                        "price": asdict(model.price) if model.price else None}
    try:
        _seen_file().parent.mkdir(parents=True, exist_ok=True)
        _seen_file().write_text(json.dumps({settings.cloud_url: seen}, indent=2) + "\n")
    except OSError:
        pass


def last_price(settings: Settings, name: str) -> Price | None:
    """The price at the last look_up, without asking the service (to list a suite, offline)."""
    try:
        return Price.of((_seen(settings).get(name) or {}).get("price"))
    except ValueError:
        return None


# --------------------------------------------------------------------------
# The gateway

# Runs llama-swap and ends it when our end of the pipe closes: when bonsai (or, for `bonsai
# code`, the agent that took its place) exits, crashes or is killed. Nothing that could spend
# money stays behind.
GATEWAY_RUNNER = """
import subprocess, sys, threading
p = subprocess.Popen(sys.argv[1:], stdin=subprocess.DEVNULL)
threading.Thread(target=lambda: (sys.stdin.read(), p.terminate()), daemon=True).start()
sys.exit(p.wait())
"""


def gateway_config(settings: Settings, model: CloudModel, service_key: str, own_key: str) -> str:
    """llama-swap's YAML: no local models, one peer with one model."""
    url = check_url(settings.cloud_url)
    q = json.dumps      # JSON strings are valid YAML scalars
    return "\n".join([
        "# A cloud run's gateway, written by bonsai",
        f"apiKeys: [{q(own_key)}]",
        "peers:",
        "  cloud:",
        # llama-swap appends the request's path, which starts with /v1 (see Gateway.path)
        f"    proxy: {q(url[:-len('/v1')] if url.endswith('/v1') else url)}",
        f"    apiKey: {q(service_key)}",
        f"    models: [{q(model.id)}]",
        # OpenRouter's ways to another model, or to the web, in a request for this one
        "    filters:",
        '      stripParams: "models, route, preset, plugins, web_search_options"',
        "captureBuffer: 0",
    ]) + "\n"


def log_file() -> Path:
    return cfg.log_dir() / "cloud.log"


class Gateway:
    """A llama-swap for one cloud model: `port` and `key` are what the agent gets."""

    def __init__(self, settings: Settings, model: CloudModel):
        self.settings, self.model = settings, model
        self.port = 0
        self.key = ""
        # A service whose address doesn't end in /v1 takes llama-swap's versionless route
        self.path = "/v1" if check_url(settings.cloud_url).endswith("/v1") else "/v"
        self._proc: subprocess.Popen | None = None

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.port}{self.path}"

    def program(self) -> Path:
        """The llama-swap that can run this gateway. Raises CloudError."""
        swap = cfg.find_llama_swap(self.settings)
        if not swap:
            raise CloudError("llama-swap not found", "`bonsai setup` installs it")
        from .install import llama_swap_release
        release = llama_swap_release(swap)
        what, needs = (("a service whose address doesn't end in /v1", MIN_LLAMA_SWAP_VERSIONLESS) if self.path == "/v"
                       else ("a cloud model", MIN_LLAMA_SWAP_PEERS))
        if release and release < needs:
            raise CloudError(f"{what} needs llama-swap {needs} or later; this is {release}", "`brew upgrade llama-swap`")
        return swap

    def start(self) -> "Gateway":
        from . import server
        swap = self.program()
        service_key = require_key(self.settings)
        self.key = "sk-bonsai-" + os.urandom(24).hex()
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            self.port = s.getsockname()[1]
        config = cfg.state_dir() / f"cloud-gateway-{os.getpid()}.yaml"
        config.parent.mkdir(parents=True, exist_ok=True)
        log = log_file()
        log.parent.mkdir(parents=True, exist_ok=True)
        server.trim_log(log)
        try:
            fd = os.open(config, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "w") as fh:
                fh.write(gateway_config(self.settings, self.model, service_key, self.key))
            with open(log, "ab") as out:
                self._proc = subprocess.Popen(
                    # -I: without it, Python would import a threading.py from the project
                    [sys.executable, "-I", "-c", GATEWAY_RUNNER, str(swap), "-config", str(config),
                     "-listen", f"127.0.0.1:{self.port}"],
                    stdin=subprocess.PIPE, stdout=out, stderr=subprocess.STDOUT, start_new_session=True,
                    env={k: v for k, v in os.environ.items() if k not in KEY_VARIABLES})
            deadline = time.monotonic() + START_TIMEOUT
            while not self.is_up():
                if self._proc.poll() is not None or time.monotonic() > deadline:
                    self.stop()
                    raise CloudError("the gateway to the cloud model (llama-swap) did not start", f"see {log}")
                time.sleep(0.1)
        finally:
            config.unlink(missing_ok=True)      # it holds the service's key, and has been read
        return self

    def is_up(self) -> bool:
        if self._proc is None or self._proc.poll() is not None:
            return False
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}/v1/models",
                                     headers={"Authorization": f"Bearer {self.key}"})
        try:
            with urllib.request.urlopen(req, timeout=2):
                return True
        except (OSError, ValueError):
            return False

    def hand_over(self) -> None:
        """Before bonsai's process becomes the agent's (`bonsai code`): the gateway then ends
        with the agent."""
        if self._proc and self._proc.stdin:
            os.set_inheritable(self._proc.stdin.fileno(), True)

    def stop(self) -> None:
        proc, self._proc = self._proc, None
        if proc is None:
            return
        try:
            if proc.stdin:
                proc.stdin.close()
        except OSError:
            pass
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, signal.SIGKILL)     # the runner and its llama-swap
            except (ProcessLookupError, PermissionError):
                pass


def slug(name: str) -> str:
    """The model in run ids: 'qwen/qwen3.8-27b@crusoe/bf16' → 'qwen3.8-27b'."""
    short = name.split("@", 1)[0].rsplit("/", 1)[-1] or name
    return re.sub(r"[^a-z0-9.]+", "-", short.lower()).strip("-")
