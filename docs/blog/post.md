# From 14 Hours to Under an Hour: Running a Coding Agent on a 16 GB Mac
<!-- published: 2026-12-20 | updated: 2026-12-21 -->

It started with a model LM Studio wouldn't load. Ternary Bonsai 2.5 is a 27B model squeezed down to 1.58 bits per weight, small enough for my 16 GB M1 Pro, at least on paper. LM Studio disagreed, so I asked DeepSeek for help. I expected a quick configuration job. Three weeks and 235 commits later, I have a harness, an eval suite and a laptop that works night shifts.

[Figure 01: From 14 hours to under one]

The first finished run of my reference job, adding JSON Pointer to a small C library, took almost 14 hours. Today Bonsai does the same job in about an hour and a half, and Qwen4, which came out halfway through, does it in under one. This post is about how that happened, and what a 16 GB Mac can do as an unattended coding agent.

## Happy at 5 tokens per second

At first, 5 tokens per second of actual useful agent work felt like magic. A model on my own laptop was reading code, running tests and fixing its own mistakes. Slowly, sure, but it worked. So I left the engine alone and tuned the task system instead, night after night.

Somewhere along the way, I switched from DeepSeek to Opus 5.5, and the project got a lot more fun. It was my first real vibecoding project. Opus wrote most of the code: 15,700 lines of Python and another 7,600 lines of tests. So you could say that one AI built the lab while another was the test subject. My part was steering, testing, and cheering the agent on at 1 a.m. while it got stuck on the same task again and again.

[Figure 02: From 5 tokens per second to 18]

Looking back, the big jumps came from the engine. An f16 KV cache took Bonsai from 5 to about 8 tokens per second, and PrismML's llama.cpp fork, which I had skipped on day one as too much effort, took it to 13. Lesson learned: measure the engine before you tune the prompts.

## What bonsai does

`bonsai code` is for quick changes in a single session. `bonsai task` is for jobs bigger than one context window: a planning session splits the goal into tasks and writes them to files, and each task gets a fresh session that reads the plan. Claude and I chose that over compaction on purpose. A summary written by a 2-bit model is lossy and slow, while a plan in a file is exact.

At 80% context, bonsai nudges the agent to wrap up and save a checkpoint. In 23 nudged sessions, it never once did: it always wanted to finish one more check first. Annoying, until I noticed that in at least four of them, that check found a real bug. And the nudge pays off anyway: dropping old thinking traces freed enough room for five tasks to finish.

## Fitting into 16 GB

[Figure 05: Fitting into 16 GB]

macOS wants about 2 GB, Bonsai's weights take 5.6 GB, and then come the KV cache and the compute buffers. Past about 13.3 GB of wired memory, everything slows down sharply. Bonsai fits comfortably, even at 192K context. Qwen4, a mixture-of-experts model, only fits by keeping some experts on the CPU and paging them in from the SSD, close to that cliff.

And the cliff is easy to hit. At one point, my moving wallpaper was using 3.7–3.9 GB of video buffers while the model was running. That's when I added a memory watchdog to bonsai.

[Figure 04: Speed falls with context]

The counterintuitive part: the full-size f16 cache is the fastest. The quantized caches save memory but slow down much faster as the prompt grows. q8_0 was oddly bad, and q4_0 did better but was still too slow. A quantized cache would buy a longer context, but with the task loop I never needed one, so f16 became the default.

## The night shift

[Figure 03: The Mac's night shift]

All of this took 286 machine-hours of eval runs, mostly while I slept, and every morning brought a fresh batch of data.

The eval has nine jobs, each scored by hidden tests the agent never sees, and they cover different kinds of work: adding features to a C library; refactoring a Python module into a package; writing tests for an untested module; twelve SQL reports; making a web form accessible; analysing a messy sales export; and one deliberately vague request. The appendix has a short description of each.

Both models got the same Mac, the same harness and 48K of context. Every problem ran in the task loop, and five of them also in a single session. Most problem/mode combinations have only one or two runs, so treat these as examples rather than reliable averages. Qwen4's three runs on the same refactoring job scored 53, 71 and 71 out of 71.

## Results

[Figure 18: The scoreboard]

Qwen4 was 1.1 to 2.8 times faster on every problem. In the task loop, both solve nearly everything; the difference is time. Most score gaps are a check or two, and second runs flipped some: Qwen4's one-session stumble on the sales report didn't repeat, and Bonsai's second json-pointer run passed all 44.

[Figure 09: Why Qwen4 finishes sooner]

Raw speed gives Qwen4 a lead of about a third on every problem, roughly 17 against 13 tokens per second. Everything else comes down to how many tokens each model needed, and that swings both ways.

[Figure 10: One session or the task loop]

When a job fits, one session is up to six times faster than the loop. When it doesn't, it fails hard. On sqlite-reports, Bonsai's single session read the whole 51K-character seed file in its second step and ran out before writing a single report: 0 of 32. On semver-tests it filled up at 24 of 50. In the task loop, the same model scored 30 and 47, partly because task sessions are told to search first and read in small pieces. With more room, one session can work: at 96K, Qwen4 did the refactoring job in 43 minutes instead of about two hours, and at 128K, Bonsai passed all 32 checks on sqlite-reports (one run each).

[Figure 12: Anatomy of the hard problem]

On the hard problem, Bonsai planned seven big tasks that kept hitting the wrap-up nudge and filled the context three times. Qwen4 cut the same job into 15 small ones and almost never got near the limit.

## The vague request

[Figure 15: What a vague request gets]

The prompt simply asks to "sort out the import so people can use it with their real exports", and provides two sample bank files. Four checks test exactly that, and sixteen test what a careful developer would do too, so the bare minimum scores 11 of 20. Both models made the files import. Only Qwen4 also handled bad rows, for 15 to 18 against Bonsai's 13 and 14. No run handled a missing file or a duplicate import—the sort of edge cases a human developer would think about before writing code.

## What compression costs

[Figure 17: Bonsai next to its full-precision original]

Bonsai is compressed from Qwen3.8 27B, so I ran the original in the cloud on the three C problems, and it got full marks on each in 3 to 21 minutes. On the problems all three models ran in one session, Bonsai used no more tokens than the full-precision original and matched its scores; only its first json-pointer run missed one check. So the ternary weights seem to cost little in capability. Running them on my Mac only cost time: JSON Patch took 20 minutes in the cloud and 6.5 hours locally.

## The electricity bill

[Figure 16: The whole project, about 12 kWh]

The whole project used about 12 kWh. An old 80 W light bulb burns through that in about six days, so three weeks of coding around the clock cost less than a week of leaving the hallway light on. Qwen4 draws 27 W for the whole Mac, compared with Bonsai's 40 W. With its lower power draw and higher speed, JSON Patch took about 100 Wh instead of 270.

## Next up

Just as I was wrapping up, Meta released Muse Glimmer 1.5 30B. It's dense, and its sliding-window layers keep the cache at a fifth of Bonsai's size per token. Its first trial run got full marks on json-pointer in 1.6 hours: slower than both, but without a single failed test.

## So?

A 16 GB Mac can do real coding jobs unattended overnight. It won't win any races, but it doesn't have to: you go to bed with a goal and wake up to (usually) working code. Qwen4 is the pick today. The durable part is the harness and the eval, not any one model. Plug in the next one, and the morning tells you what it can do.

The code is at [github.com/tchekov/bonsai-mac](https://github.com/tchekov/bonsai-mac). If you run `bonsai eval` on your own Mac, I'd love to see the results: `bonsai eval share` opens a pull request with them.

## Appendix: evaluation problems

**array-find** (C, easy). Add one search function to parson, a small C library for JSON, with tests. It mostly measures the overhead of the task loop. 15 checks.

**json-pointer** (C, medium). Add RFC 6901 JSON Pointer get and set to parson, in strict C89, with tests for every edge case. This was the first problem and is the reference job in the first figure. 44 checks.

**json-patch** (C, hard). Add JSON Pointer and the whole of RFC 6902 JSON Patch to parson, where a failed patch must leave no trace. It doesn't fit in one context window and is the stress test for the task loop. 124 checks.

**orderdesk** (Python, medium to hard). Restructure a procedural shop module into a package of six modules with abstract classes and injected dependencies, and add JSON storage. The old tests must keep passing unchanged. 71 checks.

**sqlite-reports** (SQL, easy to medium). Write twelve reports for a bike rental's SQLite database, with joins, gaps and window functions, plus a schema migration. The hidden checks also run the reports on a second dataset, so answers tuned to the sample data fail. 32 checks.

**signup-a11y** (HTML, CSS and JavaScript, easy to medium). Fix a signup page that failed an accessibility review, and write its form validation, without frameworks or dependencies. 35 checks.

**semver-tests** (Python, easy to medium). Write the test suite for an untested module for semantic versions and npm-style ranges. It is scored by how many of 49 deliberately planted bugs the tests catch, plus one point for a suite that passes. 50 checks.

**sales-report** (data analysis, easy to medium). Clean a year's worth of messy sales data and calculate key figures, from monthly revenue to repeat customers, then write the report. There's no code to deliver, only answers.json and report.md. 25 checks.

**ledger** (Python, vague). Make a small expense book's CSV import work with people's real bank exports, from a prompt that gives almost no details. 4 checks test the request itself and 16 what a careful developer would also do. 20 checks.

[All figures](../figures/), including those not in this post, with the numbers behind each one.
