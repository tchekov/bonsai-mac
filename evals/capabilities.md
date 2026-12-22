# What Bonsai 2.5 can and can't do with bonsai-mac

Ternary Bonsai 2.5 27B (PTQ1_0) against Qwen4 35B-A3B (UD-IQ2_XXS) on one 16 GB
M1 Pro, in the final round of 16 to 20 December 2026: one pass of
`16g-defaults`, `16g-vague-prompt`, `16g-single-session`, `16g-variety` and
`16g-hard` on each model, then `16g-repeats` for second samples. bonsai 0.6.0
to 0.7.0 with Pi, on each model's `fast` (48K, f16 cache) unless noted. "Can"
means an unattended run passed checks the agent never saw. Most cells are one
run, and identical runs have differed by two hours and a few hidden tests, so
read the numbers as examples, not rates. The runs are in `runs/`, summed up in
[`runs/README.md`](runs/README.md); older results from development are in
`runs/dev/` and `passes/dev/`.

All of it ran on problems v1.0, where five prompts (the three parson problems,
orderdesk-refactor and sqlite-reports) also said how to work, four of them with
cases to test. v1.1 says only what to deliver, so scores on it may be lower; these
runs were not repeated on it ([what changed](problems/CHANGELOG.md)).

## The task loop (`bonsai task`)

| problem | kind of work | checks | Bonsai | Qwen4 |
|---|---|---:|---|---|
| parson-array-find | C, one function in a library | 15 | 15/15, 0.5 h | 15/15, 0.3 h |
| parson-json-pointer | C, two functions to a spec (RFC 6901) | 44 | 43/44, 1.4 h | 43/44, 0.9 h |
| parson-json-patch | C, a pointer and six patch operations | 124 | 124/124, 6.5 h | 124, 124, 123, 123; 1.8-5.7 h |
| orderdesk-refactor | Python, a module redesigned as a package | 71 | 71/71, 2.8 h | 53, 71, 71; 1.7-2.7 h |
| sqlite-reports | SQL, twelve reports and a migration | 32 | 30/32, 2.6 h | 32/32 three times, 1.1-1.7 h |
| signup-a11y | HTML, CSS and a JS module, accessibility | 35 | 35/35, 2.6 h | 35/35, 1.6 h |
| semver-tests | writing the tests of an untested module | 50 | 47/50, 2.4 h | 48/50, 2.1 h |
| sales-report | data analysis written up as a report | 25 | 25/25 twice, 2.0-2.4 h | 25/25, 1.1 h |
| ledger-import-vague | a vague request: "sort out the import" | 20 | 13/20, 1.2 h | 17/20, 0.9 h |

## One session (`16g-single-session`, `--no-compact`)

| problem | Bonsai | Qwen4 |
|---|---|---|
| parson-array-find | 15/15, 21 min | 15/15, 8 min |
| sqlite-reports | 0/32: read the 51 KB seed file whole and filled its context | 32/32, 12 min |
| signup-a11y | 35/35, 29 min | 35/35, 22 min |
| semver-tests | 24/50, context full after 53 min | 50/50, as its context filled |
| sales-report | 25/25, 26 min | 14/25, 21 min |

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
  takes hours. Qwen4 did the same jobs in 50 to 90% of the time, at similar
  scores, and used a third to two thirds of the energy (json-patch 98-156 Wh
  against 265 Wh; measured since 17 December).
- **Reading whole files.** In one session it read sqlite-reports' 51 KB seed
  file whole (35K tokens) despite the prompt's reading rules, and had no room
  left.
- **Vague requests.** On ledger-import-vague it made the two sample files import
  and stopped there: no handling of bad rows, missing files or a second import,
  README not updated (13 of 20; the samples alone give 11). Qwen4 did more (17).
- **It doesn't stop when told.** When a session nears its limit, or a re-plan
  session should only decide, the agent first finishes the check it is in. In
  the December development runs, none of 9 nudged sessions that went on to fill
  their context wrote the checkpoint the nudge asked for.
- **Throwaway checks of untested code.** Given a task whose check doesn't run
  the new code, it writes small programs to try it and debugs those. Since 0.6.0
  each implementation task plans a first test, which ended this on every problem
  but json-patch in the check round.
- **Habits from other systems:** `/tmp`, GNU `sed -i`, C99 in C89 code. The
  prompt names each.

## What a job costs on a 16 GB Mac

- `fast` wired 10.8-11.7 GB at peak in the loop, Qwen4's `fast` 11.9-12.6 GB.
  Leave the Mac otherwise idle and the desktop still.
- A job that fits one window can be five times faster as one session (signup-a11y,
  sales-report), but one misstep fills the window and scores nothing. The loop
  pays off once a job doesn't fit, or when you leave it overnight.

## How to give it work

- Spec every behaviour you will check, the way the eval prompts do, and name the
  files that may change.
- Name the test command: the plan's verify commands build on it.
- Small jobs: `bonsai code`. Jobs larger than one window, or that you leave
  overnight: `bonsai task`.

## Open

- **What the compression costs.** Qwen3.8 27B, the full-precision model Bonsai
  2.5 is compressed from, did the three parson problems in one session each in
  the cloud (`cloud-qwen3.8-27b-kilo`, on Kilo, which bonsai used then): 15/15, 44/44 and 124/124 in 3,
  7 and 20 minutes. Bonsai 2 and DeepSeek V4.1 Flash haven't run yet.
- **Muse Glimmer 1.5 30B** (a trial, `16g-muse`): 44/44 on json-pointer in 1.6 h
  at 6.9 tokens per second, but 13.8 GB wired at the peak, at the edge of a 16 GB
  Mac. One run.
