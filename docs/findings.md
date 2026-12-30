# Findings

What the recorded runs showed, beyond the settings in [measurements.md](measurements.md) and the scores in
[evals/capabilities.md](../evals/capabilities.md). Up to 29 December 2026: the runs in `evals/runs/legacy/`, and the "holiday
round" on the 2.0 problems, 24 to 29 December, which has the most in "Large jobs" at the end. Most of it rests on a few runs,
all on one 16 GB M1 Pro.

## Speed

**Qwen 35B slows down when other programs hold memory.** 212 sessions in 27 runs on `fast`, grouped by the
memory that was available:

| available | sessions | writes, tok/s | reads the shared 4K start, tok/s |
|---|---:|---:|---:|
| below 0.85 GB | 50 | 16.2 | 80 |
| 1.0 GB or more | 45 | 18.9 | 108 |

Bonsai and Glimmer don't show this. Only Qwen 35B keeps parts of the model in memory that macOS may evict, which is the
likely cause; the logs don't record reads from the SSD. So compare Qwen settings within one night, with today's
`fast` next to them.

**When the Mac swaps, Qwen 35B writes at half its speed.** On 28 December, during calendar-rules, other programs
needed memory from 17:04 to 20:08, from 21:27 to 21:54 and for a few minutes after 22:00, probably because the maintainer
was using the Mac. macOS held 1 to 5.5 GB in swap, and Qwen wrote 9.8 tokens a second instead of 20.8. Within a minute
after the memory was free again, it was back at its normal speed. That cost about 1.8 of the run's 16 hours. It happened in
4 of 56 recorded Qwen runs, in the other three for 2 to 12 minutes each, and the table above stays the same without that
time. Bonsai wrote at its normal speed for 15 hours with 1 GB or more in swap. So did Glimmer, in the few steps that can be
compared. So the speeds of Qwen's runs leave out the time with 1 GB or more in swap (`src/bonsai_evals/swapping.py`).

**It reads prompts more slowly than the benchmarks say:** 86 tok/s for requests of 2,000 tokens or more in sessions,
against 230 to 260. In the holiday round's small jobs it was 90 to 120. The benchmarks' prompt repeated one sentence until
bonsai 0.9. With real text they say 84 to 147 for the same settings, and show why: macOS read 41 to 112 GB of experts back
from the SSD during one 31K prompt. Bonsai has no such gap (53 to 56 and about 55). With every layer on the
GPU and a q4_0 cache, a benchmark read 249 and wrote 27 tok/s after that prompt, so `fast` uses that since 0.9
([measurements.md](measurements.md#models-and-profiles-16g-profile-design-december-2026)). The recorded runs already pointed
that way, though the rows other than `fast` are few requests on few problems:

| layers with experts on the CPU | cache | requests | tok/s |
|---:|---|---:|---:|
| 18 (`lite`) | f16 | 16 | 61 |
| 14 (`long`) | q4_0 | 17 | 86 |
| 10 (`fast` until 0.9) | f16 | 580 | 86 |
| 8 | f16 | 12 | 99 |

**Qwen 35B and Glimmer read the same first 4K tokens again in nearly every session of the loop:** 188 of 189 and 65 of 65
since llama.cpp build 13368, at about 43 and 66 seconds each. They can only go back to a saved checkpoint, bonsai allows
six, and the oldest goes first, which is the one after the shared start. Bonsai's sessions start warm.

**The same job on the same model varies a lot.** Qwen 35B's json-patch took 1.8 to 5.7 hours.

## Quality

**"Finished" mostly means "my own tests pass".** 16 of 45 finished loop runs failed a hidden check. In 10 of the 16, the last
session edited nothing and ran its own green tests again.

**The same setup gets different scores.** Of 10 setups with two or more finished runs, 6 got different scores: 53 and 71 of
71, 14 and 25 of 25, the others one or two tests apart. Some repeats used a newer bonsai. The 14 (sales-report) comes from one
decision about duplicates in the data, which today's checks accept.

**A full score doesn't mean a correct program.** Five local json-patch solutions with 123 or 124 of 124 got 200,000 random inputs
on Linux, many of them odd on purpose. Each had a mistake that the hidden tests miss:

| solution | input it gets wrong | what happens |
|---|---|---|
| Bonsai, 2026-12-18-1810 | move the whole document into itself | reads past the end of a string |
| Qwen 35B, 2026-12-19-0325 | remove list item 18446744073709551616 | removes the first item |
| Qwen 35B, 2026-12-19-1244 | move a list item into itself | puts it into the next item |
| Qwen 35B, 2026-12-20-0225 | move the document onto itself | fails, should change nothing |
| Qwen 35B, 2026-12-21-0548 | change a key that contains `~` | can't find the key |

**Memory errors are the most common reason why C jobs fail:** 10 of the 17 that failed a hidden check, out of 41. On a Mac, the
address sanitizer doesn't report leaks, and agents take its silence as proof: in 4 of the 10 it had been used. Rebuilt on
Linux, where it does report them, 8 of the 10 showed the leak. `leaks --atExit -- <program>` finds them on a Mac, also
inside bonsai's sandbox, but not on a build with the address sanitizer.

**The goal check stopped too early.** It is the last task of a plan and compares the result with the goal. Three of the five in the
holiday round found nothing, and all three jobs failed hidden checks. Since bonsai 0.9 it works through a list. Whether that
finds more hasn't been measured.

**A clean-up can lose data and say it didn't.** In sightings, Bonsai put 242 corrected entries back to the state before their
correction and told the user that nothing was lost. Glimmer kept the corrections. One run each.

**More work before the first edit didn't go with better scores.** Bonsai wrote more before its first change than Qwen 35B on
13 of 13 jobs, and passed more hidden tests on none of 14.

## Context

**Sessions in the loop rarely filled their window on medium-sized jobs. On large ones, more than a third did.** On `fast`, the
context was full at the end of:

| | single sessions, up to 23 December | the holiday round's small jobs | the loop, up to 23 December | the loop on the large jobs |
|---|---:|---:|---:|---:|
| Qwen 35B | 2 of 6 | 4 of 4 | 2 of 255 | 36 of 102 |
| Bonsai | 3 of 6 | 1 of 4 | 7 of 138 | 36 of 65 |
| Glimmer | 2 of 5 | 1 of 4 | 0 of 80 | 32 of 109 |

30 of Glimmer's 32 are from one job, calendar-rules. 4 of the 7 full single sessions of the first column still had the full
score. In Qwen 35B's two, the work was done early and checking it filled the rest.

**A printed program ended 25 of the 276 sessions on the large jobs,** 22 of them in Glimmer's calendar-rules. Its test helper is a
compiled program that looks like a script by its name. Since 0.9 the agent sees one line instead of the binary data.

**9 of the 276 sessions lost their last edit or command,** because Pi kept 4K tokens free on top of what bonsai keeps free. That is
fixed in 0.9.

**macOS's `uniq` counts "€4.80" and "4.80" as the same line,** because it compares by the sorting rules of the language setting. 4
of 8 finished sales-report runs counted duplicates that way and got 25 instead of 24, without a warning. Since 0.9 the agent's
commands run with `LC_COLLATE=C`, which gives the right count.

## The problems themselves

**Two checks in ledger-import told models nothing:** a missing file, and importing the same file twice, failed in all 11 local
runs. The prompt asks for neither, and version 2.1 of the problems drops them.

**In ledger-import, every finished loop run missed amounts with a euro sign,** 6 of 6, and all 4 single sessions read
them. One loop run even dropped such rows without a word and said "imported 0 entries". The loop runs are from bonsai 0.6 and 0.7,
before the check against the goal, so a run on today's version could differ.

**48K is too small for kennel in one session.** All three models filled the window before they changed a file. All three had
found the cause of the bug by then. The problem is retired.

**sales-report hardly tells models apart any more.** With today's checks, every recorded run that wrote both files has 25 of 25.

**The parson problems are close to "right or wrong".** Misses on json-pointer are one test of 44 each, except for one crash, so a
difference of one test between two models is mostly chance.

## Large jobs

From the holiday round: four jobs of up to 16 hours, one run per model and job. Hours until a part was done:

| | Glimmer | Qwen 35B | Bonsai |
|---|---:|---:|---:|
| waterbook, first two reports | 1.0 | 1.3 | 3.0 |
| airtime, shows and slots | 2.9 | 2.0 | slots never |
| uplink, a history per station (level 3) | 5.9 | no valid run | never |
| calendar-rules, tags and masking | 6.9 | 7.3 | no valid run |

**Milestones don't come evenly.** In airtime, Glimmer had all eight after 9.7 hours. Qwen 35B had two after 2 hours and the
third after 9.1, although most tests of the other parts passed at the end.

**The first hours bring the most.** Over 10 runs, a model gained 5.2 milestones or levels per 10 hours in the first four hours, then
2.7, 2.0 and 1.0 in the next blocks of four.

**A test script of the agent can use up the Mac's memory.** In uplink, three Python scripts that Bonsai wrote to test its code ran
away. Swap grew to 18 to 24 GB, until macOS ended each one after about 5 minutes. The run went on. bonsai watches wired memory, not
what the agent's own programs use.

**Some misses are close:** 5 of the 38 milestones that weren't reached failed only one or two tests.
