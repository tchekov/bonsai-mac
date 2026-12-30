# Decisions

What was decided about bonsai, what was tried and dropped, and why. Look here before you suggest a change: the idea
may have been tried. New evidence is a good reason to bring it up again.

The reason for each default (model, window, cache, limits) is in
[measurements.md](measurements.md#the-defaults-and-why), and what the runs showed is in [findings.md](findings.md).

## Decided

- **The question behind the evals:** what is the hardest job a local model can finish with the task loop on a 16 GB
  Mac? Every model gets the same runs.
- **Large jobs have a time limit, and the easy part is done for the model.** In the first round on the 2.0 problems they
  ran for up to 16 hours, 38 to 50 per model, and the first hours went into routine work. Now three suites have at most
  4, 8 and 16 hours. A long run's report also says how far it was after 3 hours.
- **Milestones and the share of hidden tests have the same weight.** Milestones alone hide a near miss. The tests alone
  mislead too: one missing error text made 13 of the 16 failures in the last two parts of
  Qwen 35B's airtime run. Each milestone weighs the same.
- **bonsai stays small.** It runs models and coding agents. Notes, documents, text recognition and speech belong in
  programs of their own, which can use its model server.
- **Python 3.9 and the standard library only.** Apple's Command Line Tools bring that version, so there is nothing else to
  install.
- **Eval results stay in this repository** for now, although a clone gets larger with every round.
- **A figure is a question, not a picture.** It has one function, one name and one number, and is drawn from several sets of
  runs: a page per eval round, and the write-up. Old looks are only in git. The rules are in
  [tools/figures/README.md](../tools/figures/README.md#versions-copies-and-replacements).
- **A task that the agent blocks itself** doesn't count towards the three failed tasks in a row that end a run.
- **The check against the goal has a list, and bonsai counts what is open.** The agent isn't asked if it needs another
  session: in the first round on the 2.0 problems it stopped with room left and missed parts of the goal. Not evaluated
  yet.
- **A session that was cut off goes on in its conversation,** also in the task loop. Every task still gets a session of its
  own, and the plan still carries everything. But a new session on a task that the one before hadn't finished took 10
  to 12 steps to its first edit, 12 minutes for Qwen 35B and 19 to 20 for Glimmer and Bonsai (medians of 61 sessions,
  most of them after a full context). Reading 15K tokens again takes 1 to 5 minutes, estimated from benchmarks. No run
  has shown the gain yet.
- **A task's tree follows from the plan and its logs.** Nothing about it is saved, so it is the same in `bonsai task`,
  `watch` and `status`. The three local models have one species each.
- **The garden is opt-in.** `bonsai garden` needs a note about every task, which looks like logging. So it is off until
  someone types yes, `-y` doesn't count, and the goal is never in the notes. Eval runs are in the repository anyway, so
  `bonsai eval garden` needs none. A run that you end before its first task is done gets no tree. In December those were
  18 of the 19 runs in which no task was done.

## Tried or looked at, and dropped

| idea | why not |
|---|---|
| a goal check for each heading of the goal | it fits goals written like the eval prompts, and many goals have no headings |
| a session that only plans the goal checks | a whole extra session, also for small jobs |
| no message at 80% of the context (the "nudge") | before it existed, 10 of 11 Bonsai sessions that got that far with work left filled their window; since then 22 of 40 finished on the same two problems. Other parts of the prompt changed too, so this is a hint and no proof |
| a nudge that says "mark it done, later tasks test the rest" | nobody followed it, and in at least 4 sessions the check they went on with found a real bug |
| Qwen 35B's loop on `long`, for speed | on the one day both ran, it wrote 19.2 tokens a second on `long` and 19.6 on `fast`, and in the loop it rarely fills its context |
| saving time on start-up, waiting and checks | 0.1 to 0.5% of the time for Bonsai and Glimmer, 3.2% for Qwen 35B, most of it from hanging commands in two runs |
| a spare copy of the plan, in case a session ends while the agent writes it | never seen in a real run, and planning again is affordable |
| saving time on failed edits | at most 1% of the time |
| models that are too big | Nemotron-Labs Cascade 3, Recursive Flint 1.1, North Mini Code and Mistral's 2026 models have no file that fits next to a 48K window; gpt-oss 20B leaves no room for a context |
| OpenCode, Goose, Crush, Hermes Agent | no sign that they suit a small model in a 48K window better than Pi. Read about, not tried |
| MLX, speculative decoding, Ornith, AitherZeal, mixed cache types | see [measurements.md](measurements.md) |
| finishing the paused second tries of the 2.0 jobs | up to 48 hours for problems that have changed |
| calendar-rules in 3 hours | the next feature after tags and masking took Glimmer more than 5 hours |
| a short job per part instead of a large one | it no longer shows if a model keeps its own program in order |
| ending a run when nothing gets better for a while | in Qwen 35B's waterbook run, more than 4 hours passed before the next real gain |
| task trees with more and finer branches, or in braille dots | they looked worse than simple shapes in quarter blocks |
| a garden as a calendar, a row per project or a hill | the calendar showed only 29 of 115 trees, most projects would have one or two, and the hill had no room for names |
| another starting point for each suite | medium and large runs of the same job couldn't be compared |

## Left as it is on purpose

- **Plan repairs in the task loop.** They mattered in 1 of 98 runs, but they are short.
- **The guards for memory and compaction.** They never fired in those runs. They protect the Mac.
- **`bonsai setup` without a terminal** answers its questions with the default, which installs.

## Not tried yet

In the order in which they look worthwhile. The gains are calculated from old runs of smaller jobs.

1. **More server checkpoints on `fast`** (`--ctx-checkpoints 10 --checkpoint-min-step 2048`): about 7% less time for Qwen 35B
   and 6% for Glimmer, for 0.25 to 0.3 GB more memory. The reason is in [findings.md](findings.md).
2. **Starting without a plan,** and planning only if one session isn't enough: 20 to 35% less time on small jobs, nothing on
   large ones. Don't build it before it is measured how much the final check against the goal finds, and whether one session is
   as good as the loop on small jobs.
3. **A nudge that doesn't make the server read the session again** (`--reasoning-preserve`): about 3%. The suite
   `16g-nudge-reread` tries it.
4. **Going on with the next task in the same session** while there is room: 2 to 5% for Qwen 35B and Glimmer.
