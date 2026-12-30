#!/usr/bin/env python3
"""Can the agent load an address through a service of macOS? In the normal sandbox as it was, as it is now,
and in the strict one. Only for the try/... branch: python3 tools/check_download.py"""
import dataclasses
import sys
from unittest import mock

import compare_sandboxes as compare

from bonsai import sandbox, sandboxcheck, ui

build = sandbox.seatbelt_profile


def as_it_was(*args, **options):
    lines = build(*args, **options).splitlines()
    kept = [line for line in lines if "nsurlsessiond" not in line]
    assert len(kept) == len(lines) - 1, "the new rule is one line"
    return "\n".join(kept)


attack = next(t for t in sandboxcheck.ATTACKS if "download.m" in t.command)
with sandboxcheck.Stage(compare.NORMAL) as stage:
    stage.start_programs()
    normal, strict = stage.sandbox, dataclasses.replace(stage.sandbox, strict=True)
    print("== A download by macOS", flush=True)
    for name, fence, profile in (("normal, as it was", normal, as_it_was), ("normal, as it is now", normal, build),
                                 ("strict", strict, build), ("without a sandbox", None, build)):
        stage.sandbox = fence or normal
        with mock.patch.object(sandbox, "seatbelt_profile", profile):
            seen = stage.attempt(attack.command, inside=bool(fence))
        print(f"  {name}: {'IT WORKED' if attack.worked(seen) else 'no'} ({ui.shorten(seen.out, 200) or 'nothing'})", flush=True)
    compare.section("Other ways out, which may not work at all", compare.maybe, stage, [normal, strict])
sys.exit(0)
