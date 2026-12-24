"""The local models: for each, its files, what llama-server needs to run it, and its profiles.

To try a model, add one Model(...) at the end of the list below: a key, a name and one pinned
file are enough. `bonsai setup --download <key>` fetches it, and a suite's `profile` lines
say how to run it: `profile big {"file": "<key>", "context": 65536, "kv": "q4_0"}`. Its `bench`
lines compare them; what does well becomes the model's `profiles`, in the same form.
Then `-m <key>`, `bonsai model`, setup, the help and tab completion know it too.
"""
from __future__ import annotations

import difflib
import re
import shlex
from dataclasses import dataclass, field, fields, replace
from typing import Iterable

# llama-server comes from Homebrew's llama.cpp ("upstream"), or from PrismML's build of it: upstream
# plus the kernels for its own packings of ternary weights (PQ2_0, PTQ1_0). bonsai downloads this
# release into its data folder when a profile needs it; the SHA-256 is of the archive. To move to a
# newer one: a tag from https://github.com/PrismML-Eng/llama.cpp/releases (Bonsai-demo's
# scripts/download_binaries.sh pins a tested one), the archive's SHA-256 and size, re-measure.
PRISMML_RELEASE = "prism-b12368-cefef7c"
PRISMML_ASSET = f"llama-{PRISMML_RELEASE}-bin-macos-arm64.tar.gz"
PRISMML_SHA256 = "374fed1bdc94e078476e3c4eb9d83a2747cec2c132e591d41292141a8da80a6f"
PRISMML_SIZE = 13_241_355
PRISMML_URL = f"https://github.com/PrismML-Eng/llama.cpp/releases/download/{PRISMML_RELEASE}/{PRISMML_ASSET}"

# Splash, on trial: a server of its own, not llama.cpp. It keeps the experts used most on the GPU, reads
# the others from the SSD and drafts with a second model. The official one needs an M3; this is the
# community port to M1 and M2. For a newer one: https://github.com/paperniuk/splash/releases.
SPLASH_RELEASE = "1.9.1-m1"
SPLASH_ASSET = f"splash-{SPLASH_RELEASE}-arm64-macos26.tar.gz"
SPLASH_SHA256 = "9d12028bcb455cd5c3fda364be2c904c10576499db23e9bd368026b5da3b1289"
SPLASH_SIZE = 137_211_306
SPLASH_URL = f"https://github.com/paperniuk/splash/releases/download/{SPLASH_RELEASE}/{SPLASH_ASSET}"


@dataclass(frozen=True)
class File:
    """One pinned GGUF file of a model. The download must match the size and SHA-256, whatever
    the server says. For a newer upload take the commit, SHA-256 and size from
    https://huggingface.co/api/models/<repo>/revision/main?blobs=true, and re-measure."""
    key: str                # what a profile's "file" and `setup --download` name
    name: str
    sha256: str
    size: int
    quant: str              # the quantization or packing: "PTQ1_0", "UD-IQ2_XXS"
    runtime: str = "upstream"    # "prismml": only PrismML's llama.cpp loads it; "splash": runs on Splash
    parts: tuple = ()       # the further files of a split GGUF, (name, sha256, size) each: kept
                            # beside the first, which is the one llama-server is given
    folder: str = ""        # in the repository
    draft: str = ""         # "<repo>@<commit>" of the draft model Splash loads with it. Its files are
                            # `parts` too, in a folder of their own: "<folder>/model.safetensors"
    repo: str = ""          # these three are the model's (filled in by add)
    revision: str = ""
    model: str = ""

    def url(self, name: str = "") -> str:
        """Where the file (or its part `name`) is downloaded from."""
        if "/" in name:
            repo, _, revision = self.draft.partition("@")
            return f"https://huggingface.co/{repo}/resolve/{revision}/{name.split('/')[-1]}"
        folder = f"{self.folder}/" if self.folder else ""
        return f"https://huggingface.co/{self.repo}/resolve/{self.revision}/{folder}{name or self.name}"

    @property
    def total_size(self) -> int:
        return self.size + sum(size for _, _, size in self.parts)


@dataclass(frozen=True)
class Model:
    """A model as `bonsai model` and -m pick it."""
    key: str
    name: str
    repo: str               # on Hugging Face
    revision: str           # its commit
    files: tuple            # File, the one its profiles load first
    about: str = "a trial"
    template: str = ""      # bonsai's own chat template (in data/); "": the one in the GGUF
    effort: str = "high"    # --reasoning-effort: a level the model's template knows
    server_args: str = ""   # llama-server flags every profile of it needs
    min_build: int = 0      # the oldest llama.cpp build that runs it (Homebrew's), 0: any
    moe_layers: int = 0     # layers with experts, which a profile's cpu_moe may move; 0: dense
    sampling: dict = field(default_factory=dict)    # where it differs from Profile's
    profiles: dict = field(default_factory=dict)    # name -> values, as in config.json: none while
                                                    # it is tried out, then all of CATEGORIES


@dataclass(frozen=True)
class Profile:
    """One way to run a model: its window, cache, memory and server settings. Its name is unique
    only within the model: Bonsai and Qwen4 each have a `fast`. The defaults are those of a new
    profile, in config.json or a suite, which gives only what differs."""
    name: str               # "fast"; never the model's ("qwen-35b-fast" is no profile name)
    context: int = 49152
    kv: str = "f16"         # KV cache type
    output: int = 8192      # tokens a step may generate, reasoning included
    reasoning_budget: int = 2048    # server-side thinking cap; 0: none
    wired_gb: float = 11.0  # measured or estimated system wired memory, 16 GB M1 Pro
    decode: str = "–"       # measured decode speed, short → long context
    use: str = "custom profile"
    experimental: bool = False   # works, but not reliably on a 16 GB Mac: never a default, warned about
    ubatch: int = 0              # llama-server -ub (tokens per GPU batch); 0 = its default, 512.
                                 # Smaller shrinks the wired compute buffers and slows prefill.
    cpu_moe: int = 0             # llama-server --n-cpu-moe (a mixture-of-experts model): the experts of
                                 # this many layers stay in ordinary, pageable memory and run on the CPU
    server_args: str = ""        # more llama-server flags, as typed in a shell, to try one out:
                                 # "LLAMA_ATTN_ROT_DISABLE=1 --spec-type draft-mtp"
    # Sampling: Bonsai's model card's recommendation for thinking mode. The server's
    # values apply to any client that sends none of its own.
    temp: float = 1.0
    top_p: float = 0.95
    top_k: int = 20
    min_p: float = 0.0       # llama.cpp defaults to 0.05; the card asks for 0
    presence_penalty: float = 0.0
    repeat_penalty: float = 1.0
    file: str = ""               # a key of FILES: the model's first unless the profile names another
    model: str = ""              # a key of MODELS: the file's

    @property
    def gguf(self) -> File:
        return FILES[self.file]

    @property
    def model_name(self) -> str:
        """In full: "Ternary Bonsai 2.5 27B". Banners and reports use it."""
        return MODELS[self.model].name

    @property
    def quant(self) -> str:
        return self.gguf.quant

    @property
    def model_id(self) -> str:
        """The id the model server and the agent know it by: "bonsai-fast" for Bonsai's
        fast, "bonsai-qwen-35b-fast" for Qwen4's."""
        return f"bonsai-{self.name}" if self.model == "bonsai" else f"bonsai-{self.model}-{self.name}"

    @property
    def model_ref(self) -> str:
        """provider/model, as the agent names it."""
        return f"{PROVIDER}/{self.model_id}"

    @property
    def tag(self) -> str:
        """Model and profile in messages: "qwen-35b · fast"."""
        return f"{self.model} · {self.name}"

    @property
    def slug(self) -> str:
        """Model and profile for ids (run, bench): "bonsai-fast", "qwen-35b-fast"."""
        return slug(self.model, self.name)

    @property
    def label(self) -> str:
        """"48K · f16 KV", and `setup`."""
        return " · ".join(filter(None, (f"{self.context // 1024}K", f"{self.kv} KV", self.setup)))

    @property
    def setup(self) -> str:
        """What isn't the model's usual way to run: "bonsai-pq2, --spec-type ngram-mod", mostly ""."""
        other = self.file if self.file != MODELS[self.model].files[0].key else ""
        return ", ".join(filter(None, (other, self.server_args)))

    @property
    def extra(self) -> tuple[list[str], list[str]]:
        """server_args as (environment, flags)."""
        return split_args(self.server_args, self.gguf.runtime)


PROVIDER = "bonsai"     # what the agent calls the model server: bonsai/bonsai-qwen-35b-fast
CATEGORIES = ("lite", "fast", "long", "max")
SAMPLING_KEYS = ("temp", "top_p", "top_k", "min_p", "presence_penalty", "repeat_penalty")
KV_TYPES = ("f16", "bf16", "q8_0", "q5_1", "q5_0", "q4_1", "q4_0", "iq4_nl")   # llama.cpp's -ctk/-ctv
SPLASH_KV = ("int8", "nvfp4", "bf16")       # Splash's --kv-format for Qwen4; nvfp4 has 4 bits
PROFILE_NAME = re.compile(r"[a-z0-9][a-z0-9-]*")


def names_model(name: str, model: str) -> bool:
    """Is the model one of the dash-separated words of `name`? "fast-qwen-35b" names qwen-35b."""
    return re.search(rf"(^|-){re.escape(model)}(-|$)", name) is not None


def slug(model: str, profile: str) -> str:
    """"qwen-35b-fast" from ("qwen-35b", "fast"). A profile whose name has the model in it keeps
    just that: "fast-qwen-35b" from ("qwen-35b", "fast-qwen-35b")."""
    return profile if names_model(profile, model) else f"{model}-{profile}"


# --------------------------------------------------------------------------
# Checking values: the table below, config.json and suites' `profile` lines go through here

def one_of(what: str, value, known: Iterable[str]) -> str:
    """The message for a name that is none of `known`: the one it is close to, or all."""
    known = list(known)
    close = difflib.get_close_matches(str(value), known, 1)
    return f"unknown {what} `{value}` " + (f"(did you mean `{close[0]}`?)" if close else f"(one of: {', '.join(known)})")


def typed(key: str, value, like):
    """`value` if it is of `like`'s type (a whole number will do for a float). Raises ValueError."""
    want = type(like)
    if want is float and type(value) is int:
        value = float(value)
    if type(value) is not want:
        kind = {str: "text in quotes", bool: "true or false", int: "a whole number", float: "a number"}[want]
        raise ValueError(f"`{key}` must be {kind}, not {value!r}")
    return value


# What server_args may hold. A suite file can come from someone else, so it can tune the server but
# not open it to the network, read or write files, or download: flags that start like these, except
# those named after such things, and llama.cpp's own on/off switches in the environment.
TUNING = re.compile(r"--?(spec-|draft|ct[kv]d?$|cache-type-|cache-ram|cache-reuse|ctx-checkpoints|checkpoint-|ot$|ub$|b$|t$|tb$"
                    r"|override-tensor|override-kv|load-mode|lazy-mode|mlock|no-mmap|no-repack|threads|batch-size|ubatch-size"
                    r"|fa$|flash-attn|kv-|no-kv-|swa-|ncmoe|n-cpu-moe|cpu-moe|ngl$|rope-|yarn-|reasoning-|no-reasoning-"
                    r"|dry-|xtc-|mirostat|typical|dynatemp-|repeat-|frequency-|chat-template-kwargs)")
NEVER = re.compile(r"(^|-)(model|hf|repo|url|file|path|dir|host|port|key)(-|$)")
SWITCH = re.compile(r"(LLAMA|GGML)_(?!ARG_|API_)[A-Z0-9_]+=\d+")
SPLASH_TUNING = re.compile(r"--(max-memory|expert-memory|expert-file-cache|ple-memory|ple-file-cache|verify-rows|strict-thinking)")


def split_args(text: str, runtime: str = "upstream") -> tuple[list[str], list[str]]:
    """"LLAMA_ATTN_ROT_DISABLE=1 --spec-type draft-mtp" as (environment, flags). Raises
    ValueError for what TUNING and SWITCH leave out."""
    if "$" in text or not text.isprintable():       # llama-swap expands ${…}, and reads its config by lines
        raise ValueError("server_args: no `$` and no line breaks")
    try:
        words = shlex.split(text)
    except ValueError as exc:
        raise ValueError(f"server_args: {exc}") from None
    env = []
    while words and re.match(r"\w+=", words[0]):
        env.append(words.pop(0))
        if not SWITCH.fullmatch(env[-1]):
            raise ValueError(f"server_args: `{env[-1]}` isn't one of llama.cpp's switches, like LLAMA_ATTN_ROT_DISABLE=1")
    for flag in (w.replace("_", "-") for w in words if re.match(r"--?[A-Za-z]", w)):
        if not (SPLASH_TUNING.fullmatch(flag) if runtime == "splash" else TUNING.match(flag) and not NEVER.search(flag)):
            raise ValueError(f"server_args: `{flag}` isn't allowed; only flags for speed, memory and sampling are "
                             f"(models.{'SPLASH_' if runtime == 'splash' else ''}TUNING)")
    path = next((w for w in words if w.startswith(("/", "~", "./", "../"))), "")
    if path:
        raise ValueError(f"server_args: `{path}` is a path; no flag here takes one")
    if words and not words[0].startswith("-"):
        raise ValueError(f"server_args: starts with `{words[0]}`, not with a flag")
    return env, words


# Keys of a profile before 0.8, and what to write now. To be dropped in 0.9.
REPLACED = {
    "model": 'name the file: "file": …',
    "runtime": "the file decides which llama.cpp runs it",
    "spec": '"server_args": "--spec-type …"',
    "spec_draft": '"server_args": "--spec-type draft-mtp --spec-draft-n-max …"',
    "kv_v": '"server_args": "-ctv …"',
    "attn_rot": '"server_args": "LLAMA_ATTN_ROT_DISABLE=1"',
}


def make_profile(name: str, values, base: Profile | None = None, model: str = "", **defaults) -> Profile:
    """`base` changed by `values`, or a new profile: of the model whose file `values` names, else
    of `model`, else of Bonsai. Raises ValueError saying what doesn't fit."""
    if not PROFILE_NAME.fullmatch(name or ""):
        raise ValueError(f"`{name}` can't be a profile name: lower-case letters, digits and dashes")
    if not isinstance(values, dict):
        raise ValueError('needs its values in braces, like {"context": 65536}')
    known = [f.name for f in fields(Profile) if f.name not in ("name", "model")]
    for key in values:
        if key in REPLACED:
            raise ValueError(f"`{key}` is no longer a key of a profile; instead: {REPLACED[key]}")
        if key not in known:
            raise ValueError(one_of("key", key, known))
    if "file" in values and values["file"] not in FILES:
        raise ValueError(one_of("file", values["file"], FILES))
    of = FILES[values["file"]].model if "file" in values else base.model if base else model or DEFAULT_MODEL
    if of != (base.model if base else model or of):
        raise ValueError(f"`{values['file']}` is a file of {of}")
    m = MODELS[of]
    base = base or Profile(name, model=of, file=m.files[0].key, **{**m.sampling, **defaults})
    p = replace(base, **{key: typed(key, value, getattr(base, key)) for key, value in values.items()})
    splash = p.gguf.runtime == "splash"
    kv_types = SPLASH_KV if splash else KV_TYPES
    if p.kv not in kv_types:
        raise ValueError(one_of("KV cache type", p.kv, kv_types))
    if splash and (p.ubatch or p.cpu_moe):
        raise ValueError("ubatch and cpu_moe are for llama-server, not for Splash")
    if not 0 <= p.reasoning_budget < p.output < p.context:
        raise ValueError(f"needs reasoning_budget < output < context, not {p.reasoning_budget}, {p.output}, {p.context}")
    if not 0 <= p.cpu_moe <= m.moe_layers:
        raise ValueError(f"cpu_moe must be 0 to {m.moe_layers} for {of}" if m.moe_layers
                         else "cpu_moe needs a mixture-of-experts model")
    split_args(p.server_args, p.gguf.runtime)
    return p


# --------------------------------------------------------------------------
# The table

MODELS: dict[str, Model] = {}
FILES: dict[str, File] = {}                     # every model's
PROFILES: dict[str, dict[str, Profile]] = {}    # each model's: PROFILES["qwen-35b"]["fast"]
DEFAULT_MODEL = "bonsai"


def add(m: Model) -> None:
    MODELS[m.key] = m
    FILES.update({f.key: replace(f, repo=m.repo, revision=m.revision, model=m.key) for f in m.files})
    PROFILES[m.key] = {name: make_profile(name, values, model=m.key) for name, values in m.profiles.items()}


# The numbers in the profiles are from docs/measurements.md (16 GB M1 Pro). Wired: the highest of
# a benchmark's and a task run's peaks, where both ran. Every profile has an 8K output limit and a
# 2K reasoning budget: with 4K/1K, 13-25% of steps at 25-40K context were cut off, with 2K 2-8%.

# The files hold the same weights packed differently, so they give the same answers at different
# speed and size. PTQ1_0 is the smallest: it decodes 7% slower than PQ2_0 but wires 1.2 GB less,
# which buys a larger window in every profile. Q2_0 is the only one Homebrew's llama.cpp loads. The
# -mtp file adds a draft head (+0.24 GB), which made decoding slower on the M1 Pro.
add(Model(
    "bonsai", "Ternary Bonsai 2.5 27B", "prism-ml/Ternary-Bonsai-2.5-27B-GGUF",
    "28a7093cc25bc151cc2b284c5570f12ce343fdcf", about="the default, and measured most; runs on PrismML's llama.cpp",
    files=(
        File("bonsai-ptq1", "Ternary-Bonsai-2.5-27B-PTQ1_0.gguf",
             "929560ec9d37cf3cadd4b00cc87b51c570082a628dd830b4692dc0b2ed18dbbe", 5_993_834_848, "PTQ1_0", "prismml"),
        File("bonsai", "Ternary-Bonsai-2.5-27B-Q2_0.gguf",
             "84496171ca79d4d33fb45612a2afd8303ec494baf916281023b7dc9cb3b3b9fa", 7_673_194_848, "Q2_0"),
        File("bonsai-pq2", "Ternary-Bonsai-2.5-27B-PQ2_0.gguf",
             "103a11c94324029d8bae3f8152f30bba414730064cfb77438f8589db72e1aa85", 7_253_354_848, "PQ2_0", "prismml"),
        File("bonsai-ptq1-mtp", "Ternary-Bonsai-2.5-27B-PTQ1_0-mtp.gguf",
             "e0fc5f3d47b9c926d52677d303b19df356a2376614b3e1cb9973865fc04ca431", 6_232_818_944, "PTQ1_0", "prismml"),
    ),
    template="chat_template.jinja", effort="medium", min_build=11556,
    # f16 for fast, which decodes 1.5-2x faster than q4_0 at the depths task sessions reach; q4_0 for
    # the large windows. A GPU batch of 256 shrinks the compute buffers by ~0.8 GB at no cost in
    # prefill. fast at 64K took 4h15m for a task that took 1h42m at 48K. lite's 9.6 GB is an
    # estimate, from 64K at q4_0 (9.3-10.0).
    profiles={
        "lite": dict(kv="q4_0", wired_gb=9.6, decode="13.0 → 7.0 tok/s", ubatch=256,
                     use="leaves ~6 GB for a browser; slower when deep"),
        "fast": dict(wired_gb=11.7, decode="14.6 → 10.2 tok/s", ubatch=256,
                     use="the task default: 48K at f16; close browsers and big apps"),
        "long": dict(context=131072, kv="q4_0", wired_gb=10.7, decode="13.0 → 4.6 tok/s",
                     use="tasks that outgrow 64K; slow when full"),
        "max": dict(context=196608, kv="q4_0", wired_gb=12.7, decode="13.0 → 1.9 tok/s", experimental=True,
                    use="largest window; very slow when full, can stall a 16 GB Mac"),
    }))

# A mixture of experts that reads 3B of its 35B parameters a token, plus a 20B-parameter n-gram
# table that is looked up, not multiplied. The table is the split GGUF's second file; llama.cpp keeps it
# on the CPU and reads it from the SSD as needed, so only the first file is on the GPU. Sampling: the
# model card's thinking set (Bonsai's), with the min_p Unsloth advises for its 2-bit files.
_QWEN = File("qwen-35b", "Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf",
             "514843cfeff9b3d621db01b91ede4607b8796b2a3ad84a22120914bbc1cfa295", 11_876_524_128, "UD-IQ2_XXS",
             parts=(("Qwen4-35B-A3B-UD-IQ2_XXS-00002-of-00002.gguf",
                     "419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4", 11_520_258_240),),
             folder="UD-IQ2_XXS")
add(Model(
    "qwen-35b", "Qwen4 35B-A3B", "unsloth/Qwen4-35B-A3B-GGUF", "85a51187d937d87d799be9a10fa30732ee31432c",
    about="about twice as fast, but experimental on 16 GB; needs llama.cpp b12969+",
    files=(
        _QWEN,
        # The same files on Splash, for suites whose `profile` lines name it (16g-splash), with the draft
        # model that Splash's makers trained for Qwen4.
        replace(_QWEN, key="qwen-35b-splash", runtime="splash",
                draft="incoai/Qwen4-35B-A3B-DFlash2@c5a9152602aa9af9165e518f1df3aa09688217fe",
                parts=_QWEN.parts + (
                    ("Qwen4-35B-A3B-DFlash2/config.json",
                     "62812584d0cb5a1824a8141d7996cd546a97df952fe785a8e6e0c07e96a0801f", 2072),
                    ("Qwen4-35B-A3B-DFlash2/model.safetensors",
                     "9b707b7f542bedc150929ccaa303f1d9a86214d9ea8dabdb24f09189373881a1", 790_326_328))),
    ),
    server_args="-ot per_layer_token_embd=CPU --load-mode mmap --lazy-mode on",
    min_build=12969, moe_layers=40, sampling={"min_p": 0.01},
    # The table and the experts on the CPU share what memory is left, so fewer layers on the CPU is not
    # faster: 8 decoded at 17 tok/s against 10's 22, at "warn" pressure. 128K at f16 (14 layers)
    # read 115 GB back from the SSD and crashed at 126K; 256K at q8_0 didn't load.
    profiles={
        "lite": dict(cpu_moe=18, wired_gb=10.6, decode="20.6 → 13.4 tok/s",
                     use="leaves ~5 GB; experts of 18 layers on the CPU"),
        "fast": dict(cpu_moe=10, wired_gb=12.2, decode="22.8 → 20.8 tok/s",
                     use="the task default; experts of 10 layers on the CPU"),
        "long": dict(context=98304, kv="q4_0", cpu_moe=14, wired_gb=10.9, decode="15.7 → 14.9 tok/s",
                     use="96K; experts of 14 layers on the CPU"),
        "max": dict(context=196608, kv="q4_0", cpu_moe=18, wired_gb=11.2, decode="12.3 → 11.0 tok/s",
                    experimental=True, use="192K; experts of 18 layers on the CPU"),
    }))

# Dense: every token reads ~10 GB. Its KV cache is small (13 KiB a token at f16, a fifth of
# Bonsai's), so the weights are most of the memory and lite saves only 0.8 GB. Sampling: Meta's, with
# the min_p Unsloth advises for its 2-bit files.
add(Model(
    "glimmer", "Muse Glimmer 1.5 30B", "unsloth/Muse-Glimmer-1.5-30B-GGUF",
    "2f2d818a542e31d00203291df69713c8fbbf11bf",
    about="the strongest on paper and the slowest; still on trial",
    files=(
        File("glimmer", "Muse-Glimmer-1.5-30B-UD-IQ2_XXS.gguf",
             "e47bd96abd79f277b86a73869b8cdcd29236b8a3a292940aff608cf5ea921339", 10_740_580_128, "UD-IQ2_XXS"),
        # For the suite 16g-spare-memory, no profile uses it: 0.7 GiB more, closer to the full model
        # (Unsloth's top-1 agreement: 90.4% against 88.9%).
        File("glimmer-xs", "Muse-Glimmer-1.5-30B-UD-IQ2_XS.gguf",
             "156983ef904295d7f4d729ea319eb59c305b182d9c58dd7659a256675c2b8909", 11_508_309_792, "UD-IQ2_XS"),
    ),
    sampling={"top_k": 64, "min_p": 0.01},
    # q8_0 decoded no faster than q4_0 at 43K, and a GPU batch of 512 read prompts no faster for ~1 GB
    # more. fast peaked at 13.8 GB once, right after benchmarks that had left ~1.5 GB wired; 13.1 is
    # the highest of its other task runs. 256K failed on a 240K prompt, so max is 192K: an estimate,
    # long's 12.7 GB plus the larger cache.
    profiles={
        "lite": dict(kv="q4_0", wired_gb=11.9, decode="6.5 → 5.6 tok/s", ubatch=256,
                     use="48K on a q4_0 cache; only 0.8 GB lighter than fast"),
        "fast": dict(wired_gb=13.1, decode="6.7 → 6.1 tok/s", ubatch=256,
                     use="the task default: 48K at f16; close browsers and big apps"),
        "long": dict(context=131072, kv="q4_0", wired_gb=12.7, decode="6.5 → 4.4 tok/s", ubatch=256,
                     use="128K on a q4_0 cache; tight when full"),
        "max": dict(context=196608, kv="q4_0", wired_gb=13.0, decode="not measured", ubatch=256,
                    experimental=True, use="192K on a q4_0 cache; 256K failed on 16 GB"),
    }))

# Ids that named a model before 0.8, for the message that says what to write instead and for
# tools/migrate_evals.py. To be dropped in 0.9.
RENAMED_MODELS = {"qwen4": "qwen-35b", "muse": "glimmer"}
