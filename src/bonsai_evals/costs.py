"""What a suite's cloud runs may cost, estimated before they start."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .collection import DONE, read_runs
from .report import token_volume
from .suites import Suite


@dataclass
class Estimate:
    low: float                 # US dollars
    high: float
    measured: bool             # from what earlier runs on the same model actually cost


def money(est: Estimate) -> str:
    def one(x: float) -> str:
        return f"${x:.2f}" if x < 10 else f"${x:,.0f}"
    lo, hi = one(est.low), one(est.high)
    return lo if lo == hi else f"{lo}–{hi}"


def estimates(root: Path, suite: Suite) -> dict:
    """A cost estimate for each pending cloud line, by line number; None where there is no basis.

    Best: what finished runs of the same problem, mode and model cost (the service bills it).
    Else: the tokens of finished runs of the same problem and mode on any model, local
    ones included, at the model's `price`. The high end bills every prompt token as
    input; the low end assumes the provider caches everything but each session's new
    context. Another model can need far more or fewer steps: an order of magnitude.
    """
    cloud = [e for e in suite.todo if e.cloud]
    out: dict = {e.line: None for e in cloud}
    if not cloud:
        return out
    runs = [(rdir, info) for rdir, info in read_runs(root)[::-1] if info.get("status") in DONE]
    for e in cloud:
        same = [(rdir, info) for rdir, info in runs if (info.get("problem"), info.get("mode")) == (e.problem, e.mode)]
        paid = [info["metrics"]["cost"] for _, info in same
                if info.get("model") == e.model and (info.get("metrics") or {}).get("cost")]
        if paid:
            mean = sum(paid) / len(paid)
            out[e.line] = Estimate(mean, mean, True)
            continue
        price = suite.price(e)
        volumes = list(filter(None, (token_volume(rdir) for rdir, _ in same))) if price else []
        if volumes:
            prompt, fresh, output = (sum(v[k] for v in volumes) / len(volumes) for k in ("prompt", "fresh", "output"))
            high = (prompt * price.input + output * price.output) / 1e6
            low = high if price.cache_read is None else \
                (fresh * price.input + (prompt - fresh) * price.cache_read + output * price.output) / 1e6
            out[e.line] = Estimate(low, high, False)
    return out


def cost_lines(suite: Suite, est: dict) -> list[str]:
    """What the cloud runs still to go may cost, and how sure that is."""
    cloud = [e for e in suite.todo if e.cloud]
    known = [est[e.line] for e in cloud if est.get(e.line)]
    unknown = [e for e in cloud if not est.get(e.line)]
    lines = []
    if known:
        total = Estimate(sum(x.low for x in known), sum(x.high for x in known), False)
        lines.append(f"estimated cost of {len(known) if unknown else 'the'} cloud run"
                     f"{'s' if len(known) != 1 else ''}: {money(total)}"
                     + (f"; {len(unknown)} more without an estimate" if unknown else ""))
        if any(not x.measured for x in known):
            lines.append("  from the tokens of earlier runs of the same problem and mode at the model's price")
            if any(x.low != x.high for x in known):
                lines.append("  (low: the provider caches the repeated prompt; high: it bills all of it)")
            lines.append("  another model can need far more steps, and single-mode sessions on a bigger window")
            lines.append("  compact later, so take it as an order of magnitude, not a quote")
    no_price = sorted({e.model for e in unknown if not suite.price(e)})
    no_run = sorted({f"{e.problem} {e.mode}" for e in unknown if suite.price(e)})
    if no_price:
        lines.append(f"no price for {', '.join(no_price)} yet, so no estimate")
    if no_run:
        lines.append(f"no finished run to estimate from for: {', '.join(no_run)}")
    return lines
