# Hidden checks for uplink

`run.py level` builds a copy of `codec/`, packs 8 day files the agent never sees and
unpacks them in new folders. The last line is `level 5 of 8: 2.041 bytes per reading`.
Ten more files count only for correctness: each one that isn't restored within the
rules costs a level.

| file | what it is |
|---|---|
| `run.py` | the check, and `working` (does the codec build and restore the samples?) |
| `size/`, `rules/` | the hidden day files; `../source/samples/` has the visible ones |
| `make_days.py` | made all of them, from fixed seeds; `floor` says what they cost at least |
| `reference.patch` | the best packer, step 8: 0.923 bytes per reading on the hidden files |
| `ladder.c` | seven weaker packers, steps 1 to 7 |
| `calibrate.py` | what each step reaches, on 50 other gateways too, and the thresholds that follow |
| `variants.py` | 17 faulty packers: does each error cost what the prompt says? |

Evaluators only: the agent must not see how the days are made, nor this file.

## On a new Mac

```sh
bonsai eval check uplink                                # level 0, then level 8 with 0.923
python3 evals/problems/uplink/check/variants.py         # half a minute
python3 evals/problems/uplink/check/calibrate.py        # a minute
```

The reference does its own arithmetic instead of calling `exp`, so its files should have
the same size on every computer. zlib only matters for files it can't model.

## The thresholds

Bytes per reading. A threshold lies about a third of the way from its step up to the best
result that shouldn't reach it, rounded.

| level | at most | step | samples | hidden | 50 gateways |
|---|---|---|---|---|---|
| | | 0: whole text with zlib (the starting material) | 14.778 | 14.680 | 14.674 |
| 1 | 12.0 | 1: columns with zlib, check value only where damaged | 10.613 | 10.435 | 10.451 |
| 2 | 8.2 | 2: the same with bzip2, temp and volt in coarser steps | 7.773 | 7.659 | 7.668 |
| 3 | 4.6 | 3: differences per station, in binary | 4.270 | 4.256 | 4.247 |
| 4 | 3.5 | 4: check value only where damaged | 3.111 | 3.097 | 3.082 |
| 5 | 2.6 | 5: tolerances used, line order rebuilt from the times | 2.419 | 2.342 | 2.352 |
| 6 | 1.8 | 6: own arithmetic coder, simple predictions | 1.607 | 1.516 | 1.532 |
| 7 | 1.4 | 7: one field predicts another | 1.333 | 1.245 | 1.256 |
| 8 | 1.05 | 8: what stations share: rain, temperature, sun | 0.928 | 0.923 | 0.909 |

Standard compressors alone (samples): bzip2 on the whole text 11.55, LZMA 9.08, LZMA on
columns 7.71, with check rule and tolerances 5.40. So a stronger compressor gives level 1,
columns level 2, and level 3 needs a history per station. That is why level 3 is at 4.6
and not at 5.4, a third of the way from step 3 to step 2.

Every step reaches its own level on the samples, the hidden files and the 50 gateways
together. The samples are up to 7% harder than the hidden files, so an agent just above a
threshold can land a level higher than `measure.py` says.

`make_days.py floor` adds up only what is drawn at random for every reading: 0.64 to 0.73.
Nobody gets there, since stations and weather have to be learned from the same file.

## What has been tried

On Linux: every packer above under the address and undefined-behaviour sanitizers, two
check runs with identical output, the checks on Python 3.9 and 3.13, and two cloud agents
that saw only `source/`. Both reached level 8 with their first working version, after about
5 minutes: 0.965 on the hidden files. The second got to 0.92 on the samples with 100 seconds
of parameter search. So the scale has no room for a strong cloud model; the exact bytes per
reading in the last line still tell them apart. No local model has run it.

## How the days are made

Fifteen to 25 stations per gateway, each reporting every ten minutes at its own second.

| field | how |
|---|---|
| time | the station's second plus 0 to 3 s delay (50, 25, 15, 10%); 1% of reports are lost |
| level | slow inflow, plus rain that reaches all stations with their own delay and strength, minus pumping, plus noise of 2 mm; in steps of 1, 2 or 5 mm |
| pump | on above one level, off below another, per station |
| total | the pump's rate times the seconds it ran, noise of 3 litres |
| check | 1% replaced by a random value |
| temp | the day's weather plus a number per station, noise of 0.08 °C |
| volt | sun times a gain per station, less while pumping, noise of 4 mV |

## What an error costs

`variants.py` confirms the prompt: a crash on one size file turns level 8 into level 2, a
rule file costs one level, and an error in every file, a codec that is too large, doesn't
build or uses `system` gives level 0.

Rule 7 is only partly enforced, because macOS doesn't start a sandbox inside bonsai's:

- Every call gets a new folder with a copy of the built codec, and all folders are deleted
  before the first file is unpacked, from its bytes alone.
- New or changed files in that folder, `$HOME` or `$TMPDIR` count as left behind. A file
  written elsewhere isn't noticed, but less than 0.5 bytes per reading is refused as
  impossible.
- `nm` shows if the codec is linked with `system`, `fork` and the like. The network is
  closed by bonsai's sandbox.

## Changing something

The commit in `problem.json` pins `source/`. After a change to the generator:

```sh
python3 make_days.py samples
python3 make_days.py hidden
python3 calibrate.py
python3 variants.py
```

`TASK.md` in `source/` has to stay the same text as `PROMPT.md`; `tests/test_uplink.py`
checks that and that the stored files are the generator's.
