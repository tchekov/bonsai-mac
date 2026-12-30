# What Bonsai 2.5 can and can't do with bonsai-mac

Given a precise description, it finishes medium-sized coding jobs on its own, but it
needs hours for them. Given a vague one, it does the minimum. Qwen 35B gets similar
scores in less time.

This comes from one 16 GB M1 Pro, between 16 and 20 December 2026. Both models ran the
same jobs unattended, and tests that the agent never saw scored them. **Most cells are
one run.** Identical runs have differed by two hours and a few tests, so read the
numbers as examples, not as rates.

- Models: Ternary Bonsai 2.5 27B (PTQ1_0) and Qwen4 35B-A3B (UD-IQ2_XXS), both on their
  `fast` profile (48K, f16 cache) unless noted, with bonsai 0.6.0 to 0.7.0 and Pi.
- The runs are in `runs/legacy/`, with [a summary](runs/legacy/README.md). They belong to
  the suites `16g-defaults`, `16g-vague-prompt`, `16g-single-session`, `16g-variety`,
  `16g-hard` and `16g-repeats`.
- Five of the prompts (parson, orderdesk-refactor, sqlite-reports) also said how to work,
  which may have helped both models. Newer versions don't, and most of these problems have
  since been [replaced by harder ones](problems/CHANGELOG.md): the results are
  [further down](#harder-problems).

## The task loop (`bonsai task`)

| problem | kind of work | checks | Bonsai | Qwen 35B |
|---|---|---:|---|---|
| parson-array-find | C, one function in a library | 15 | 15/15, 0.5 h | 15/15, 0.3 h |
| parson-json-pointer | C, two functions to a spec (RFC 6901) | 44 | 43/44, 1.4 h | 43/44, 0.9 h |
| parson-json-patch | C, a pointer and six patch operations | 124 | 124/124, 6.5 h | 124, 124, 123, 123; 1.8-5.7 h |
| orderdesk-refactor | Python, a module redesigned as a package | 71 | 71/71, 2.8 h | 53, 71, 71; 1.7-2.7 h |
| sqlite-reports | SQL, twelve reports and a migration | 32 | 30/32, 2.6 h | 32/32 three times, 1.1-1.7 h |
| signup-a11y | HTML, CSS and a JS module, accessibility | 35 | 35/35, 2.6 h | 35/35, 1.6 h |
| semver-tests | writing the tests of an untested module | 50 | 47/50, 2.4 h | 48/50, 2.1 h |
| sales-report | data analysis written up as a report | 25 | 25/25 twice, 2.0-2.4 h | 25/25, 1.1 h |
| ledger-import | a vague request: "sort out the import" | 20 | 13/20, 1.2 h | 17/20, 0.9 h |

## One session (`16g-single-session`, `--no-compact`)

| problem | Bonsai | Qwen 35B |
|---|---|---|
| parson-array-find | 15/15, 21 min | 15/15, 8 min |
| sqlite-reports | 0/32: read the 51 KB seed file whole and filled its context | 32/32, 12 min |
| signup-a11y | 35/35, 29 min | 35/35, 22 min |
| semver-tests | 24/50, context full after 53 min | 50/50, as its context filled |
| sales-report | 25/25, 26 min | 14/25, 21 min |

## Harder problems

Version 2.0 of the problems, one run per cell, 24 to 29 December 2026, on bonsai 0.8.0 and
`fast`. Muse Glimmer 1.5 30B (UD-IQ2_XXS) ran them too. The large jobs ran in the task loop for at most
16 hours, and "finished" means that the model said so:

| large job | milestones or levels | Bonsai | Qwen 35B | Glimmer |
|---|---:|---|---|---|
| waterbook: port eight reports to JavaScript | 8 | 3, time up | 7, finished after 12.8 h | 7, finished after 5.7 h |
| airtime: a web server for a radio station | 8 | 1, time up | 3, finished after 9.3 h | 8, finished after 12.0 h |
| uplink: a codec in C, as small as possible | 8 | 0, time up | no valid run | 5, finished after 8.3 h |
| calendar-rules: eight features for calcurse | 8 | no valid run | 2, time up | 3, time up |

The two runs without a result ended early because of mistakes in bonsai, which 0.9 fixes. In calendar-rules,
a mistake in the checks took one milestone away from Glimmer.

The small ones ran in one session each, with today's checks:

| small job | checks | Bonsai | Qwen 35B | Glimmer |
|---|---:|---|---|---|
| kennel: find and fix a bug | 4 | 0, context full | 0, context full | 0, context full |
| sightings: a request with a wrong assumption | 7 | 6, 32 min | 2, context full | 7, 60 min |
| ledger-import: a vague request | 20 | 14, 29 min | 15, context full | 17, 55 min |
| sales-report: data analysis | 25 | 25, 36 min | 17, context full | 25, 26 min |

Glimmer got the furthest in three of the four large jobs and as far as Qwen in the fourth, although it writes only
6.4 tokens per second, against 11 to 12 for Bonsai and 18 to 20 for Qwen 35B. Three of the large jobs start
with the easy part done [since version 2.1](problems/CHANGELOG.md), so new runs don't compare with these.

## What it does well

- **A precise spec in an existing codebase**, in C, Python, SQL or JavaScript:
  every problem reached a full or near-full score. The misses were mostly a
  clear prompt misread (a column named `id` instead of `member_id`, a validation
  message "corrected" to the wrong one).
- **Design across modules.** orderdesk-refactor passed every structure check
  (one-way imports, files only in the storage layer, the injected clock), with
  later sessions using the interfaces earlier ones wrote.
- **Tests that catch bugs.** semver-tests' suite caught 46 of 49 injected bugs
  in the loop (47/50 with the suite passing on the module).
- **Long jobs, unattended.** The loop carried json-patch through 10 sessions in
  6.5 hours without losing work.
- **One session when the job fits.** signup-a11y and sales-report took about a
  fifth of the loop's time in one session, with the same score.

## Where it struggles

- **Speed.** 11 to 14 tokens per second, most of it reasoning: a medium job
  takes hours. Qwen 35B did the same jobs in 50 to 90% of the time, at similar
  scores, and used a third to two thirds of the energy (json-patch 98-156 Wh
  against 265 Wh; measured since 17 December).
- **Reading whole files.** In one session it read sqlite-reports' 51 KB seed
  file whole (35K tokens) despite the prompt's reading rules, and had no room
  left.
- **Vague requests.** On ledger-import it made the two sample files import
  and stopped there: no handling of bad rows, missing files or a second import,
  README not updated (13 of 20; the samples alone give 11). Qwen 35B did more (17).
- **It doesn't stop when told.** bonsai asks the agent for a checkpoint before the
  context is full, but it finishes the check it is in first. In the December
  development runs, none of the 9 sessions that were asked and then filled their
  context had written one.
- **It debugs its own experiments.** If a task's check doesn't run the new code, the
  agent writes small programs to try it, and then debugs those. Since 0.6.0 every task
  that adds code also adds a first test, which ended this on all problems but
  json-patch.
- **Habits from other systems:** `/tmp`, GNU `sed -i`, C99 in C89 code. The
  prompt names each.

## What a job costs on a 16 GB Mac

- `fast` needed 10.8 to 11.7 GB of wired memory at its peak in the loop, Qwen 35B's
  `fast` 11.9 to 12.6 GB. Leave the Mac alone meanwhile, without a moving wallpaper.
- A job that fits one window can be five times faster as one session (signup-a11y,
  sales-report), but one misstep fills the window and scores nothing. The loop
  pays off once a job doesn't fit, or when you leave it overnight.

## How to give it work

- Describe every behaviour you care about, the way the eval prompts do, and name the
  files that may change.
- Name the command that runs the tests. The checks in the plan build on it.
- Small jobs: `bonsai code`. Jobs larger than one window, or that you leave
  overnight: `bonsai task`.

## Open

- **What the compression costs.** Qwen3.8 27B, the full-precision model Bonsai
  2.5 is compressed from, did the three parson problems in one session each in
  the cloud (`cloud-qwen3.8-27b-kilo`, on Kilo, which bonsai used then): 15/15, 44/44 and 124/124 in 3,
  7 and 20 minutes. Bonsai 2 and DeepSeek V4.1 Flash haven't run yet.
- **Bonsai on large jobs.** It got the least done in the three where it has a valid run. Whether that
  is the model or how the loop splits the work for it, one run each can't say.
