"""What every run checks and prepares before its first session.

Shared by `bonsai code`, `bonsai task`, eval runs and suites: the target model is known,
and for a local profile the model server runs, serves that profile and has it loaded; for a
cloud model its gateway is up (cloud.py). When a local model can't load,
explain_server_failure() shows why, as far as bonsai can tell.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from . import cloud, machine, runners, server, ui
from .config import Settings
from .models import PROVIDER, Profile


@dataclass
class Target:
    """What a run talks to: a local bonsai profile, or a cloud model (cloud.py)."""
    model_ref: str                # provider/model as the harness names it, e.g. bonsai/bonsai-qwen-35b-fast
    name: str                     # model and profile ("qwen-35b · fast"), or the cloud model's id
    label: str                    # the model in the banner: "Qwen4 35B-A3B · UD-IQ2_XXS", "qwen/… on openrouter.ai"
    context: int = 0
    profile: Profile | None = None
    cloud: cloud.CloudModel | None = None
    gateway: cloud.Gateway | None = None     # up between ensure_target and close

    @classmethod
    def local(cls, p: Profile) -> "Target":
        return cls(p.model_ref, p.tag, f"{p.model_name} {ui.DOT} {p.quant}", p.context, p)

    @classmethod
    def of_cloud(cls, m: cloud.CloudModel, settings: Settings) -> "Target":
        # Pi takes OpenRouter's billed cost and its reasoning setting from this provider name
        provider = "openrouter" if cloud.is_openrouter(settings) else PROVIDER
        return cls(f"{provider}/{m.id}", m.name, f"{m.name} on {cloud.host(settings)}", m.context, cloud=m)

    @property
    def window(self) -> Profile | cloud.CloudModel:
        """What says how much a session holds: `context`, `output` and `reasoning_budget`."""
        found = self.profile or self.cloud
        assert found is not None
        return found

    def close(self) -> None:
        """End a cloud model's gateway, if one is up."""
        if self.gateway is not None:
            self.gateway.stop()
            self.gateway = None

    @property
    def model(self) -> str:
        """The model, short: "bonsai", "qwen-35b", or a cloud model's id."""
        return self.profile.model if self.profile else self.name

    @property
    def profile_label(self) -> str:
        """The profile in the banner: "fast (48K · f16 KV)"; "" for a cloud model."""
        return f"{self.profile.name} ({self.profile.label})" if self.profile else ""

    def banner_rows(self) -> list[tuple[str, str]]:
        """("model", "Ternary Bonsai 2.5 27B · PTQ1_0"), ("profile", "fast (48K · f16 KV)")."""
        rows = [("model", self.label)]
        if self.profile:
            rows.append(("profile", self.profile_label))
        elif self.cloud:
            price = self.cloud.price
            rows.append(("window", ui.ctx(self.context) + (
                f" {ui.DOT} ${price.input:g} in, ${price.output:g} out per million tokens" if price else "")))
        return rows


def resolve_target(settings: Settings, profile: str = "", model: str = "", default_profile: str = "",
                   announce: bool = True) -> Target:
    """--model wins (a local one, or a cloud model the service knows), else a local profile."""
    if model and profile:
        ui.fail("use either `--profile` (a local model) or `--model` with a cloud model, not both")
        raise SystemExit(2)
    if not model:
        return Target.local(settings.profile(profile or default_profile or settings.default_task_profile()))
    if settings.profile_for_model(model):
        return Target.local(settings.profile_for_model(model))
    try:
        target = Target.of_cloud(cloud.look_up(settings, model), settings)
    except cloud.CloudError as exc:
        raise _stop(exc) from None
    if announce:
        ui.info(f"using {model}: prompts, code and command output go to {cloud.host(settings)} and the "
                "model's provider, and the run costs money")
    return target


def _stop(exc: cloud.CloudError) -> SystemExit:
    ui.fail(str(exc))
    if exc.hint:
        ui.hint(exc.hint)
    return SystemExit(1)


def require_cloud(settings: Settings, target: Target) -> None:
    """A cloud run needs the service's key: stop before anything starts if there is none."""
    if target.cloud is not None:
        try:
            cloud.require_key(settings)
        except cloud.CloudError as exc:
            raise _stop(exc) from None


def ensure_target(settings: Settings, target: Target) -> None:
    """The model answers: the local server runs with the profile loaded, or a cloud model's
    gateway is up (Target.close ends it)."""
    if target.profile is not None:
        if target.profile.experimental:
            warn_experimental(target.profile)
        ensure_server(settings, target.profile)
    elif target.cloud is not None:
        if target.gateway is not None and target.gateway.is_up():
            return
        target.close()
        try:
            target.gateway = cloud.Gateway(settings, target.cloud).start()
        except cloud.CloudError as exc:
            raise _stop(exc) from None


VIDEO_WARN_GB = 0.5   # the wallpaper's video decoding holds this much or more: say so


def check_wallpaper() -> bool:
    """A moving wallpaper's video buffers alone took two runs past 14 GB on a 16 GB Mac
    (machine.VIDEO_PROGRAMS). Says so if they are there now; False then."""
    video = machine.video_memory()
    if video < VIDEO_WARN_GB:
        return True
    ui.warn(f"macOS's moving wallpaper or screen saver holds {video:.1f} GB for decoding video")
    ui.hint("choose a still wallpaper (System Settings → Wallpaper) and no Aerial screen saver, or keep "
            "a fullscreen app in front; the model needs that memory")
    return False


def memory_notes(profile: Profile | None) -> None:
    """Before a local run: what could push wired memory over the cliff. A profile that wires
    13 GB or more needs an otherwise idle Mac. `lite` is the profile to use while working."""
    if profile is None:
        return
    check_wallpaper()
    if profile.wired_gb >= 13:
        ui.hint(f"{profile.tag} wires ~{profile.wired_gb:.1f} GB: close browsers and other big apps"
                + (", or use `-p lite` while you work on this Mac"
                   if not profile.experimental else ""))


def warn_experimental(profile: Profile) -> None:
    ui.warn(f"profile {profile.tag} is experimental: ~{profile.wired_gb:.1f} GB wired leaves "
            "little for macOS and the agent")
    ui.hint("on a 16 GB Mac expect swap and slowdowns, and possibly a stall; close other apps, "
            "or use `long` for unattended runs")


def ensure_server(settings: Settings, profile: Profile, load: bool = True) -> None:
    """Make sure llama-swap answers and (optionally) the profile is loaded."""
    def servable():
        why = server.unavailable(settings, profile)   # a missing file or PrismML's build: say which
        if why:
            ui.fail(why)
            raise SystemExit(1)

    server.trim_log(server.log_file())
    gone = server.missing_files() if server.is_up(settings) and server.current_mode() else []
    if gone:
        servable()
        restart_server(settings, f"it refers to {ui.home_path(gone[0])}, which is gone "
                                 "(bonsai or llama.cpp reinstalled?)", "with the current files")
    if not server.is_up(settings):
        servable()
        with ui.Spinner("starting the model server") as sp:
            try:
                server.start_detached(settings)
            except server.ServerError as exc:
                sp.failed(str(exc))
                raise SystemExit(1)
            sp.update(text=f"model server on {settings.base_url}")
    served = server.served_models(settings)
    if served and profile.model_id not in served:   # a profile added since it started (config.json, a suite)
        servable()
        restart_server(settings, f"it doesn't serve profile {profile.tag} yet", f"with profile {profile.tag}")
    if not load:
        return
    if any(r.get("model") == profile.model_id and r.get("state") == "ready"
           for r in server.running_models(settings)):
        return
    with ui.Spinner(f"loading {profile.tag}") as sp:
        sp.update(detail="cold start can take ~40 s; swapping profiles ~6 s")
        try:
            server.load_model(settings, profile.model_id)
        except server.ServerError as exc:
            sp.failed(str(exc))
            explain_server_failure()
            raise SystemExit(1)
        sp.update(text=f"{profile.tag} loaded", detail="")


SERVER_GONE = "upstream command exited prematurely"   # llama-swap: the model process ended while answering


def explain_server_failure() -> None:
    """The model process ended or wouldn't start: show why, as far as bonsai can tell."""
    others = runners.local_runs()
    if others:
        o = others[0]
        ui.warn(f"another run uses the model server: {ui.home_path(o['project'])} "
                f"({o.get('profile') or 'local'}, pid {o['pid']}); a different profile there unloads this one")
    procs = server.model_processes()
    if procs:
        ui.hint("model processes running: " + ", ".join(f"{name} (pid {pid}, {gb:.1f} GB)" for pid, gb, name in procs))
        ui.hint("one left over from an earlier server holds memory (and maybe its port): `bonsai stop` ends it")
    tail = server.log_tail(10)
    if tail:
        ui.hint(f"the server log ends with ({ui.home_path(server.log_file())}):")
        for line in tail:
            ui.hint("  " + ui.shorten(line, ui.width() - 6))
    else:
        ui.hint(f"server log: {ui.home_path(server.log_file())}")
    users = machine.memory_hogs(4)
    if users:
        ui.hint("most memory now: " + ", ".join(f"{name} {gb:.1f} GB" for name, gb in users))
    ui.hint("free memory (close browsers), or use a smaller profile: `-p lite`")


def _pinned(settings: Settings, model_id: str) -> str:
    """The profile a pinned server serves, as messages name it ("qwen-35b · fast")."""
    p = settings.profile_for_model(model_id)
    return p.tag if p else f"`{model_id}`"


def restart_server(settings: Settings, problem: str, result: str) -> None:
    """Restart the model server because of `problem`, unless a run depends on it or bonsai
    didn't start it in its default mode (then stop with a hint)."""
    mode = server.current_mode()
    other = next((Path(r["project"]) for r in runners.local_runs()), None)
    why = ("it was not started by `bonsai start`" if mode is None else
           f"it is pinned to {_pinned(settings, mode)} (`bonsai start --pin`)" if mode != "all" else
           f"another run uses it ({ui.home_path(other)})" if other else "")
    if why:
        ui.fail(f"the model server needs a restart: {problem}; but {why}")
        ui.hint("restart it when that's done: `bonsai start --restart`")
        raise SystemExit(1)
    with ui.Spinner(f"restarting the model server: {problem}") as sp:
        try:
            server.stop(settings)
            server.start_detached(settings)
        except server.ServerError as exc:
            sp.failed(str(exc))
            raise SystemExit(1)
        sp.update(text=f"model server restarted {result}")
