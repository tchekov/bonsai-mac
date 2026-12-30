# Running a Coding Agent on a 16 GB Mac
<!-- published: 2026-12-20 | updated: 2026-12-23 | models: bonsai, qwen-35b | round: v1 | until: 2026-12-23 -->

I had already tried to run a coding agent on a local model this summer, without success. Most of the tool calls failed. In December I tried again with Ternary Bonsai 2.5, a 27B model compressed to 1.58 bits per weight, which should just fit on my 16 GB M1 Pro. LM Studio wouldn't load it, so I asked DeepSeek for help and expected a quick configuration job.

After some setup, it worked. The model read code, ran the tests and fixed some of its own mistakes, at about 5 tokens per second. A special moment, because it was the first time a model on my own laptop did something useful.

Then the project grew. I switched from DeepSeek to Claude Opus 5.5, which wrote most of the code, about 15,900 lines of Python and 8,900 lines of tests. I steered and tested, and spent a lot of time polishing the command line and the readme, as if this were a proper software project with users. It's a vibecoded personal project and probably not very novel, but it was a lot of fun. Along the way I collected about 310 hours of test runs, and this post is about what they show. Claude helped me write it.

## How it works

The tool is called bonsai, in lowercase, and it runs Bonsai or another local model behind an existing coding agent. `bonsai code` opens a normal session for small changes. `bonsai task` is for jobs that don't fit into one context window. It first plans the job as a list of small tasks, saves the plan to files, and then starts a fresh session for each task. Claude and I chose this over compaction because summarizing a long session is slow on this hardware, and details get lost.

When a session has used 80% of its context, bonsai asks the model to finish or to save a checkpoint. Bonsai mostly ignores the second part. In 46 sessions that got this message, it saved a checkpoint twice and otherwise kept working on whatever it was checking. The message still helps a little, since older reasoning is dropped from the context at that point, and 28 of the 46 sessions went on to finish their task.

## From 14 hours to one

[Figure reference-job: How long the JSON Pointer job took]

The job I ran most often is adding JSON Pointer, a small standard for addressing values in JSON, to a C library. The first time the task loop completed it, it took almost 14 hours. Bonsai now needs about an hour and a half, and Qwen 35B (Qwen4 35B-A3B), a newer model I added halfway through, needs a bit less than one.

Part of this is speed. Switching the KV cache to f16 took Bonsai from 5 to about 8 tokens per second. PrismML's fork of llama.cpp, which I had skipped on the first day because it seemed like too much effort, took it to 13.

The other part is how much the model writes before it is done. The 14-hour run generated 184,000 tokens, and a recent one 45,000. I'd like to credit my improvements for that, but the 14 hours were also bad luck. The next run, a day later with the same model and cache, took a little over 4 hours. Even identical runs have differed by two hours, so I've become careful about reading much into a single result.

Much of what the models write is thinking out loud. Both use "wait" about once every 200 to 250 words.

[Figure thinking-out-loud: Words and quotes from the models' reasoning]

## Fitting into 16 GB

[Figure memory: Where the memory goes]

macOS takes about 2 GB and Bonsai's weights 5.6 GB. The KV cache and compute buffers come on top. macOS can't move any of this to disk. In the one run that reached 15 GB, the model was about 30% slower until that was over. Bonsai alone stays well below that. Qwen 35B is a mixture-of-experts model and only fits if some of its experts run on the CPU.

On 9 December, a run with a larger context crashed the Mac. The logs weren't saved, so I can't be sure why. My best guess is the moving macOS wallpaper, which had used almost 4 GB of video buffers next to the model in a run the night before. Since then, bonsai warns about the wallpaper and pauses the model when memory gets critical.

## Results

I tested both models on nine jobs, including C features, a Python refactoring, SQL reports, an accessible web form and a data analysis. Each is scored by hidden tests that the model never sees. The appendix describes them all. Most combinations ran only once or twice, so these are examples and not reliable averages.

[Figure scoreboard: Results for all nine jobs]

In the task loop, both models solve nearly everything. Qwen 35B was 1.1 to 2.8 times faster, partly because it generates about 17 tokens per second to Bonsai's 13. The scores vary between runs too. Qwen 35B did the same refactoring three times and passed 53, 71 and 71 of 71 tests.

I also ran the three C jobs on Qwen3.8 27B, the uncompressed model that Bonsai is based on, in the cloud. It got full marks on all three. In the task loop, Bonsai got there as well, on one of them only in the second run. So the compression doesn't seem to cost much on jobs like these. The hardest one, JSON Patch, took 20 minutes in the cloud and 6.5 hours on my Mac.

## One session or many

[Figure one-session-or-loop: Time in one session and in the task loop]

If a job fits into one session, that is up to six times faster than the task loop. If it doesn't fit, the result can be useless. On the SQL reports, Bonsai loaded almost the whole file of sample data into its context, and then the rest of it in the next step. That left little room for the actual work. It spent its last 2,000 tokens thinking about whether a member who never rented a bike belongs in the top five, and then the context was full. It hadn't written any of the twelve reports. In the task loop it passed 30 of 32 checks, and in a single session with a larger context all 32.

[Figure context-use: Context use during the JSON Patch job]

JSON Patch doesn't fit into one 48K session, and the size of the tasks made a difference there. Bonsai planned six large ones and filled its context three times. Qwen 35B planned 14 smaller ones in the run shown here and never filled it, although it came close several times. In an earlier run, Qwen 35B also planned only six, and filled its context twice.

In the run with 14 tasks, Qwen 35B spent 68 minutes on one failing test. After about 20 it wrote "Oh. I think I've got it!!!", which was wrong. The mistake was a missing line in the test it had written itself.

## A vague request

[Figure vague-request: What each run did with the vague request]

Eight of the jobs come with a proper description. The ninth just asks to "sort out the import so people can use it with their real exports" and comes with two sample bank files. Both models got the samples to import. Only Qwen 35B also dealt with broken rows. Neither handled a missing file, or the same file being imported twice. If I want something like that, I have to ask for it.

## Would I use it?

Not at the moment. I built this mostly to play around, and for real work a cloud model is much faster. Maybe I'll use it for light coding at some point. But unlike in the summer, it works. I can start a well-described job in the evening and usually find working code in the morning. The electricity is cheap too. The whole project used about 12 kWh, as much as an old 80 W light bulb in six days.

If I started today, I'd use Qwen 35B. Meta's Muse Glimmer 1.5 30B came out just as I was finishing, and in its first complete run it passed every test of the JSON Pointer job in 1.6 hours, about as long as Bonsai takes.

The code is at [github.com/tchekov/bonsai-mac](https://github.com/tchekov/bonsai-mac). If you try `bonsai eval` on your own Mac, I'd be curious about the results. `bonsai eval share` opens a pull request with them.

## Appendix: evaluation problems

**array-find** (C, easy). Add one search function to parson, a small C library for JSON, with tests. It mostly measures the overhead of the task loop. 15 checks.

**json-pointer** (C, medium). Add RFC 6901 JSON Pointer get and set to parson, in strict C89, with tests for every edge case. This was the first problem and the job I ran most often. 44 checks.

**json-patch** (C, hard). Add JSON Pointer and the whole of RFC 6902 JSON Patch to parson, where a failed patch must leave no trace. It doesn't fit in one context window and is the stress test for the task loop. 124 checks.

**orderdesk** (Python, medium to hard). Restructure a procedural shop module into a package of six modules with abstract classes and injected dependencies, and add JSON storage. The old tests must keep passing unchanged. 71 checks.

**sqlite-reports** (SQL, easy to medium). Write twelve reports for a bike rental's SQLite database, with joins, gaps and window functions, plus a schema migration. The hidden checks also run the reports on a second dataset, so answers tuned to the sample data fail. 32 checks.

**signup-a11y** (HTML, CSS and JavaScript, easy to medium). Fix a signup page that failed an accessibility review, and write its form validation, without frameworks or dependencies. 35 checks.

**semver-tests** (Python, easy to medium). Write the test suite for an untested module for semantic versions and npm-style ranges. It is scored by how many of 49 deliberately planted bugs the tests catch, plus one point for a suite that passes. 50 checks.

**sales-report** (data analysis, easy to medium). Clean a year's worth of messy sales data and calculate key figures, from monthly revenue to repeat customers, then write the report. There's no code to deliver, only answers.json and report.md. 25 checks.

**ledger** (Python, vague). Make a small expense book's CSV import work with people's real bank exports, from a prompt that gives almost no details. 4 checks test the request itself and 16 what a careful developer would also do. 20 checks.

[All figures](../figures/), including those not in this post, with the numbers behind each one.
