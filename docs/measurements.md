# Measurements and design notes

The numbers behind bonsai's defaults, all from one **16 GB Apple M1 Pro**. This is the
notebook, not an introduction: [Models and memory](https://tchekov.github.io/bonsai-mac/concepts.html)
explains the terms, and the first section below has each decision in a few lines.
Speeds are llama-server's own timings. "Wired" is system-wide wired memory from
`vm_stat`, so it includes ~2 GB that macOS wires anyway. Numbers vary from run
to run, and one run is one sample: identical runs have differed by two hours and
35K output tokens. Run `bonsai bench` to measure your own Mac. What the model
gets done with these settings is in [evals/capabilities.md](../evals/capabilities.md).

Bonsai runs on PrismML's PTQ1_0 file and PrismML's llama.cpp (release
prism-b12368), Qwen 35B and Glimmer on Homebrew's llama.cpp (builds 12977 to 13368).
Sections marked *Q2_0* were measured in early December on the older Q2_0 file
with LM Studio's bundled llama.cpp (build 12720), at 7-9 tokens per second; their
ratios still hold, their absolute speeds don't.

## The defaults and why

Each setting, why, and what the other values cost.

- **Model: Bonsai 2.5 on PTQ1_0** (6.0 GB) with PrismML's kernels: 50-60% faster
  than Q2_0 on Homebrew's build, 7% slower than PQ2_0 but 1.2 GB lighter, which
  buys every profile a larger window ([Packings](#packings-and-windows)).
- **Harness: Pi**, the only one since 0.8.0. Pi's prompt is ~4K tokens, Kilo's
  ~15K, which leaves ~39K against ~24K of a 48K window. In `harness-16g` (Q2_0)
  Pi passed 3 of 3 task runs and Kilo 1 of 2, with overlapping times. Kilo needed
  `long` for tasks. Findings below that name Kilo are from when bonsai ran on it.
- **Task profile: `fast`**, which is 48K on an f16
  cache with a GPU batch of 256: 11.7 GB, 14.6 tok/s at 4K and 10.2 at 43K. It did
  the medium problem in 1h42m and 1h23m (44/44 and 43/44). At 64K the same problem
  took 4h15m, with twice the output, a session at 59.6K and memory at "warn"
  ([Models and profiles](#models-and-profiles-16g-profile-design-december-2026)).
  *`lite`* (48K q4_0, 9.0-9.1 GB in `16g-defaults`): ~2.5 GB lighter, the same speed at 4K but 7.0 tok/s
  at 30K; the choice while you use the Mac. *`long`* (128K q4_0, 10.7 GB): 4.6
  tok/s at 60K. *`max`* (192K q4_0, 12.7 GB): 1.9 tok/s at 178K, experimental.
- **Context window: 48K** for tasks with Pi. A session ends a little before it
  fills and the next resumes from the checkpoint; a task that fills it twice gets
  a re-plan session. Larger windows cost memory (f16) or speed (q4_0), and let a
  session that is off track run longer.
- **KV cache: f16 for `fast`, q4_0 for the others.** q4_0 holds 16 KiB per token
  against 64 KiB, so 128K fits in 10.7 GB, but it decodes slower as the context
  grows; f16 hardly slows down. *q8_0* is slower than both; *mixed K/V* types
  leave the GPU's flash-attention path ([Q2_0 benchmarks](#kv-types-and-rejected-configurations-q2_0)).
- **GPU batch (`-ub`): 256 for `lite` and `fast`.** It costs PTQ1_0 no prefill
  (54.7 against 54.5 tok/s) and shrinks the compute buffers, so 64K f16 with it
  wires no more than 48K without it. `long` and `max` keep llama.cpp's 512.
- **Reasoning budget: 2,048 tokens** per step, then "Enough planning. Produce the
  final answer now." It cuts off a few percent of steps, which hold a third of the
  output; *1K* gave the same output per step and more steps, *none* lets a step
  spend the whole output limit thinking ([Reasoning budget](#reasoning-budget-and-output-limits)).
- **Output limit: 8K** per step, reasoning included. No step has reached it.
  With Pi a session's limit reserves the budget plus 2K for the next step, not
  the whole 8K.
- **Effort: high** (`xhigh` in Bonsai's template) for tasks and evals. *medium*
  reasoned as much, and *low* had the longest thinking per step of its pass, so
  neither saves time.
- **Sampling: the model card's thinking set** (temperature 1.0, top_p 0.95,
  top_k 20, min_p 0; Qwen 35B and Glimmer add min_p 0.01). See [Sampling](#sampling).
- **Host caches: `--cache-ram 0`, `--ctx-checkpoints 6`.** The prompt cache never
  served a session again, and 32 checkpoints a slot is 4.7 GiB in swap
  ([Host memory](#host-memory-prompt-cache-and-context-checkpoints)).
- **Task size: one function, one test group or one fix, 10-40 minutes.** With "8-20
  tasks" planners padded a one-function job to 8-10 tasks and took 2-3 times as
  long as one session; sized to the goal it took 2-3 tasks. Since 0.6.0 an
  implementation task adds a first test of its code, so its verify runs it:
  before, sessions whose verify didn't spent their window on throwaway check
  programs.
- **Ending a session: a little before the window is full.** Pi's compaction is off
  for tasks, so a session ends when the next step might not fit (window less the
  2K budget, 2K for the answer and a 2K margin: ~42K on `fast`). At 80% of that,
  bonsai sends one message: mark the task done if it is finished and its check
  passes, else checkpoint the next step. The agent mostly finishes the check it
  is in first; what helps is a side effect ([Steering](#steering-re-reads-the-session)).
- **Memory guard: 1 GB.** A session ends, and the model server pauses for a
  minute, when wired memory comes within 1 GB of the physical memory or the
  kernel reports critical pressure, for two readings 15 s apart. Normal sessions
  stay well below; the guard is for what else wires memory, such as a moving
  wallpaper ([Memory](#memory-swap-and-the-crash)).
- **Tool calls: 10 minutes.** A tool call that runs longer ends the session (Pi
  has no timeout of its own), and the next session is told which command hung.
  A recursive SQL query that never ended once held a session for 8 minutes.
- **Time limits:** `bonsai task` 12 hours per call, eval runs 24 hours, a
  single-session eval with `--no-compact` 4 hours, so the window and not the
  clock ends it on slower Macs.

## Models and profiles (16g-profile-design, December 2026)

`16g-prismml` and `16g-profile-design` benchmarked each packing and each window
on a 16 GB M1 Pro (`16g-prismml/` and `16g-profile-design/` in `evals/benches/legacy/`;
one cold prompt per size, 128 tokens decoded, PrismML's build b12368 for the
PrismML packings, Homebrew's 12977 for Q2_0 and Qwen 35B).

### Packings and windows

**Packings at 48K, f16 cache** (decode tok/s at 4K / 15K / 30K tokens):

| file | decode | prefill | wired |
|---|---|---:|---:|
| Q2_0, Homebrew's llama.cpp | 9.3 / 8.5 / 7.8 | 65 → 56 | 12.4-12.5 |
| Q2_0, PrismML's | 12.2 / 10.9 / 9.7 | 66 → 57 | 12.3-12.8 |
| PQ2_0 | 15.5 / 13.5 / 11.8 | 66 → 57 | 12.0-12.1 |
| PTQ1_0 | 14.3 / 12.8 / 11.2 | 55 → 48 | 10.9-11.8 |
| PTQ1_0 + MTP drafts | 13.2 / 12.0 / 10.5 | 53 → 47 | 11.7-11.8 |
| PTQ1_0 + n-gram drafts | 10.8 / 7.9 / 12.3 | 54 → 48 | 11.0-11.7 |

PrismML's kernels alone make Q2_0 30% faster; PQ2_0 is the fastest packing,
PTQ1_0 7% slower but 1.2 GB lighter. Neither kind of draft pays, even on the
bench prompt that flatters n-gram drafts. The same weights give the same
answers: PQ2_0 did the medium problem in 1h54m (44/44, 5/5 tasks), PTQ1_0 had
44/44 at 4 of 5 tasks after 1.5 h when it was stopped; Q2_0 had taken 3.9 h on
an older bonsai. bonsai uses PTQ1_0: one 6 GB file, and the 1.2 GB buys every
profile a larger window.

**PTQ1_0 by window** (decode tok/s from 4K to the deepest size):

| cell | context | cache | decode | wired |
|---|---:|---|---|---:|
| 48K f16 | 48K | f16 | 14.3 → 11.2 at 30K | 10.9-11.8 |
| 48K f16, GPU batch 256 (`fast`) | 48K | f16 | 14.6 → 11.3 at 30K → 10.2 at 43K | 10.8-11.7 |
| 64K f16, GPU batch 256 | 64K | f16 | 14.5 → 11.3 at 30K → 9.1 at 58K | 11.8-12.0 |
| 64K q4_0 | 64K | q4_0 | 13.0 → 7.0 at 30K → 4.7 at 58K | 9.3-10.0 |
| 128K q4_0 (`long`) | 128K | q4_0 | 13.0 → 4.6 at 60K | 10.6-10.7 |
| 192K q4_0 (`max`) | 192K | q4_0 | 13.0 → 2.8 at 113K → 1.9 at 178K | 12.0-12.6 |

PQ2_0 at the same cache wires ~1.2 GB more (48K q4_0 10.1-10.8, 96K q4_0
11.1-11.8, 128K q4_0 12.0-12.2, 2.9 tok/s at 113K). A GPU batch of 256 costs
PTQ1_0 no prefill (54.7 against 54.5 tok/s) and shrinks the compute buffers, so
64K f16 with it wires no more than 48K without it. q8_0 is still the slowest
cache on PrismML's build (PQ2_0, 64K: 10.9 / 6.2 / 3.9 / 3.0 / 2.3 tok/s at 4K
to 54K), as on upstream ([Q2_0](#kv-types-and-rejected-configurations-q2_0)).

**Qwen 35B** (Homebrew's llama.cpp; decode tok/s, wired GB):

| cell | decode | wired | read back from SSD |
|---|---|---:|---|
| 48K f16, 10 layers on the CPU (Qwen 35B's `fast` until 0.9) | 22.8 → 20.8 at 43K | 12.1-12.2 | ~1 GB a prompt |
| 48K f16, 18 layers (Qwen 35B's `lite`) | 20.6 → 13.4 at 43K | 10.5-10.6 | ~2 GB |
| 48K f16, 8 layers | 16.8 → 15.3 at 43K | 12.4, "warn" | 2-4 GB |
| 16K f16, 6 layers | 26.1-26.7 | 12.1 | <1 GB |
| 128K f16, 14 layers | 7.8-8.3 | 13.4, "warn" | 14-115 GB; the server died at 126K |
| 256K q8_0, 14 layers | – | – | did not load ("Compute error") |

The experts on the CPU and the n-gram table are mapped files, and they are what
macOS evicts when memory runs short. These benchmarks repeated one sentence, which
needs few of the experts, so they hid how much is read back; the next table has
real text. long and max have a q4_0 cache. On the second day those held up:

| cell | decode | wired | read back from SSD |
|---|---|---:|---|
| 96K q4_0, 14 layers (Qwen 35B's `long`) | 15.7 / 14.3 → 14.9 at 88K | 10.9 | ~1.5 GB |
| 192K q4_0, 18 layers (Qwen 35B's `max`) | 12.3 / 11.4 → 11.0 at 178K | 11.1-11.2 | |

**Qwen 35B with real text** (`16g-qwen-prompts` and the first line of `16g-small`, 30 December 2026, 48K,
llama.cpp b13580). Since 0.9 the benchmarks read bonsai's source code. Each cell gives the 4K prompt, then the 31K one:

| cell | reads, tok/s | writes, tok/s | wired | least free | read back from SSD, 31K prompt |
|---|---|---|---:|---:|---:|
| f16, 10 layers on the CPU, 13:43 | 88 / 84 | 17.9 / 16.2 | 11.8 | 1.0 | 112 GB |
| the same, 17:57 | 92 / 97 | 16.9 / 17.3 | 11.8 | 1.1 | 95 GB |
| the same, 18:14 | 147 / 139 | 20.4 / 16.3 | 11.8 | 1.1 | 41 GB |
| the same, GPU batch 2048 | 163 / 160 | 17.3 / 16.2 | 12.0 | 1.0 | 39 GB |
| q4_0, 4 layers | 223 / 224 | 26.5 / 25.6 | 12.0 | 1.0 | 6 GB |
| q4_0, no layers (`fast` since 0.9) | 266 / 249 | 28.6 / 27.3 | 12.7, "warn" | 0.6 | 6 GB |

Real text needs more of the experts than a repeated sentence does. With 10 layers on the CPU they don't all stay in
memory, so macOS reads them from the SSD again and again. On the GPU they are wired, so macOS can't drop them, and
the smaller q4_0 cache makes room for that. The two changes were only measured together. `fast` now has no layers on
the CPU. The price is memory: only 0.6 GB stayed free, and the 40 recorded task runs on the old `fast` wired up to
1 GB more than its benchmarks. That would be about 13.6 GB here, close to the 13.8 GB that a profile should wire at most.
If it gets too tight, 4 layers on the CPU are the way back: about 10% slower, with 1.0 GB free. Each new cell was
measured once and up to 31K, so a nearly full window is open. `lite`, `long` and `max` keep 18, 14 and 18 layers on
the CPU and have no benchmark with real text yet.

**Task runs, second day** (the medium problem, `parson-json-pointer`, Pi):

| profile | result | time | sessions | peak context | output tokens | decode at depth | wired |
|---|---|---|---:|---:|---:|---|---:|
| PTQ1_0 64K f16 | 44/44, hidden tests pass | 4h15m | 6 (1 full) | 59.6K | 113K | 9.6 at 48-64K | 12.4, "warn" |
| PTQ1_0 48K f16 (now `fast`) | 44/44, hidden tests pass | 1h42m | 5 | 34.7K | 54K | 11.0 at 32-40K | 11.5 |
| Qwen 35B's `lite` | make test 448/448; hidden tests crash | 1h13m | 6 | | | 17.2 | 11.1 |

At 64K, T1 took 1h00m (36m at 48K) and the last task 2h28m over two sessions
(7.5m at 48K): its new tests crashed, and the session debugged that up to a
full window at 9.5 tok/s, then the next one again for an hour. One bad task is
partly luck, but the deeper window made it dearer (later nudge, slower decode,
13 of 176 steps at the reasoning budget against 7 of 87) and kept memory at
"warn" with ~1 GB free, and nothing finished sooner for it: `fast` went back to
48K. `lite` keeps 48K (Kilo's prompt needed it) on a q4_0 cache, ~2 GB lighter
and slower when deep. Qwen 35B's crash was a real bug: setting a missing key
added it instead of failing, so the tree owned a value the caller then freed.


## Qwen4 35B-A3B

Qwen4-35B-A3B (3 December 2026, Apache 2.0) is a mixture of experts that reads
3B of its 35B parameters a token: 40 layers, of which 10 keep a KV cache (2
heads of 256, so 20 KiB a token at f16: 48K is 0.94 GiB, a third of
Bonsai's), plus a 20B-parameter n-gram table ("engram") that is
looked up, not multiplied. Its vendor puts it ahead of Qwen3.8-27B, Bonsai's
base, in 10 of 12 benchmarks. On Unsloth's accuracy mix its 2-bit files lose
little: UD-IQ2_XXS 93.6% and UD-IQ2_XS 93.8% against 95.3% for BF16; the
1-bit ones loop (IQ1_S 89.6%). bonsai pins
[Unsloth's UD-IQ2_XXS](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF),
two files: the model (11.9 GB, 11.06 GiB) and the table (IQ4_NL, 11.5 GB, the
same in every quant and the smallest version of it).

**Fitting it.** llama.cpp keeps the table on the CPU and reads it from the SSD
as needed (`-ot per_layer_token_embd=CPU --load-mode mmap --lazy-mode on`, from
Unsloth's guide), so only the first file goes to the GPU. With every layer there,
48K f16 would wire ~14 GB, more than a profile should, so `--n-cpu-moe N` keeps the
experts of the first N layers in ordinary memory and runs them on the CPU
(~0.23 GiB less wired a layer). That memory is a mapped file, not wired, so
macOS can evict it under pressure and read it back from the SSD: slower, but
no stall. The estimate is weights on the GPU + KV cache + 3.0 GiB (what the
Bonsai profiles wire beyond weights and cache: 2.4-3.5). The
one 16 GB M1 Pro report kept every layer on the GPU: it loaded at most 24K with
an f16 cache, ran at 19.4 tok/s, read 164-583 MB/s from the SSD and had 9.5 GB
of swap ([Unsloth discussion 71](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/discussions/71)).
The KV cache wasn't the problem: 24K at f16 is 0.47 GiB.

The profiles that came of it, measured, are under
[Models and profiles](#models-and-profiles-16g-profile-design-december-2026).

The risk is the memory that isn't wired. The experts on the CPU (2.3 GiB on
`fast` until 0.9, none since) and the table's hot rows share the ~3 GB macOS leaves, so a request
may keep reading from the SSD: slower, not a stall. `bonsai bench` warns when
that happens.

**Settings.** It needs llama.cpp b12969 or later (Homebrew's 1.1.1 has it;
LM Studio's bundled build doesn't), and bonsai says so before starting it.
Sampling is the model card's thinking set, as for Bonsai, with min_p 0.01, which
Unsloth advises for its 2-bit and smaller files because they can loop (it also
advises presence_penalty 1.5, left out here because it would push the model away
from repeating identifiers in code). Its template knows the efforts xhigh, high,
low and off, not medium, so the server's default effort is high for it. The
GGUF's own chat template; the 2K reasoning budget, the output limit and the
other server flags are Bonsai's.

**Drafting with its MTP head: slower.** Every Unsloth file carries Qwen 35B's MTP
head, and upstream llama.cpp drafts with it (builds before 13005 fed the head
the wrong hidden input; #33702, #33778). Unsloth recommends 2 tokens a draft
with no probability cut; one M5 24 GB report went from 33 to 43 tok/s at 98K
with 1. On the M1 Pro (`16g-showdown-candidates`, 16 December 2026, build 13368,
Qwen 35B's `fast` with and without; decode tok/s at 4K / 24K / 43K):

| drafts | 4K | 24K | 43K | accepted | wired | read back a prompt |
|---|---:|---:|---:|---:|---:|---|
| none | 21.1 | 22.4 | 20.5 | | 12.1 | 0.7-1.4 GB |
| 2 tokens | 16.9 | 18.3 | 14.2 | 61% | 12.7-12.8, "warn" | 2.7-4.2 GB |
| 1 token | 12.7 | 17.8 | 15.9 | 76% | 12.7-12.8, "warn" | 2.6-4.7 GB |

The easy problem with drafts of 2 passed as before (15/15) but generated at
15.1 tok/s against 19.1 and took 24m30s against 12m54s, its prompts read
slower too (56 s of start-up a session against 21). The drafts are accepted
often enough even on this repeated-paragraph prompt; what costs is memory: the
head's layer and its experts stay on the GPU (+0.6 GB wired), which pushes the
mapped experts and the n-gram table out, so every prompt reads gigabytes back
from the SSD. A newer head (Unsloth updated it on 7 December) wouldn't change
that; on a Mac with more memory it should pay, as on the M5. Without drafts,
build 13368 decodes as 12977 did (22.8 → 20.8); its "Flash Attention over K/V
rows not supported" warning for one layer costs nothing measurable.


## Muse Glimmer 1.5 30B (trial)

Muse Glimmer 1.5 30B (Meta, 18 December 2026, Apache 2.0) is dense: 28B
parameters for text plus a vision encoder bonsai leaves out. Of its 52 layers,
13 keep the whole context and 39 a 2K window, with 2 KV heads of 128, so its
cache is 13 KiB a token at f16: 48K is 0.6 GiB. Meta's numbers at full precision
put it far ahead of Qwen4-35B-A3B (DeepSWE 74.1 against 63.0, Terminal-Bench 34.9
against 21.2). bonsai pins [Unsloth's UD-IQ2_XXS](https://huggingface.co/unsloth/Muse-Glimmer-1.5-30B-GGUF)
(10.7 GB), which Homebrew's llama.cpp runs, with Meta's sampling (temperature
1.0, top_p 0.95, top_k 64) and min_p 0.01.

`16g-glimmer` (19 December 2026; decode tok/s at 4K → deepest, peak wired GB):

| cell | decode | wired |
|---|---|---:|
| `fast`, 48K f16, GPU batch 256 | 6.7 → 6.1 at 43K | 12.5-12.7 |
| 48K f16, GPU batch 512 | 6.7 → 6.4 at 23K | 13.7-13.8 |
| `lite`, 48K q4_0 | 6.5 → 5.6 at 43K | 11.8-11.9 |
| 48K q8_0 | 6.5 → 5.6 at 43K | 13.3 |
| `long`, 128K q4_0 | 6.5 → 4.4 at 113K | 12.2-12.7 |
| `max`, 256K q4_0 | 5.6 at 4K, then failed | 14.1 |

Every token reads the whole file, so it decodes at half Bonsai's speed, and the
weights alone take most of what a 16 GB Mac can wire. On `fast` it did the
medium problem in 1h34m (44/44, 6.9 tok/s, 25K output tokens). Wired memory
peaked at 13.8 GB in its first session, right after the benchmarks, and stayed
at 12.6-12.7 in the other five; the showdown suites' task runs on `fast`
peaked at 12.4-13.1 GB (`16g-defaults` to `16g-hard`, 21-23 December), which
is what the profile now says. The benchmarks after `long` started with 1.3-1.8
GB more wired at idle (3.0-3.5 against 1.7-1.9 GB), so the q8_0, GPU batch 512
and 256K rows overstate their own memory by about that much.

What the profiles took from it: q8_0 decodes no faster than q4_0 and a GPU batch
of 512 reads prompts no faster (57 against 58 tok/s), so `lite` and `long` keep
q4_0 and every profile a batch of 256. `long` works when nearly full, at 4.4
tok/s, but at "warn" pressure and with 17 GB read back from the SSD during its
113K prompt. 256K's 240K prompt failed with a server error (HTTP 500) about 15
minutes in, likely out of GPU memory as Qwen 35B's 256K was; `max` is 192K, an
estimate of ~13.0 GB until a benchmark measures it.

## KV cache quality (q4_0)

A community report on a V100 measured q4_0 KV at +0.16% perplexity over f16 and
retrieval at 8/8 for both up to 128K. That run used Prism's llama.cpp fork, which
rotates the K cache and supports a mean-centring bias. Both llama.cpp builds
bonsai uses now rotate Q, K and V (a Hadamard transform) before a quantized
cache by default; `LLAMA_ATTN_ROT_DISABLE=1` turns that off, and a profile's
`"server_args": "LLAMA_ATTN_ROT_DISABLE=1"` sets it. In practice q4_0 works for agent runs; its main
cost is decode speed at long context, and little of that is the rotation
(`16g-showdown-candidates`, 16 December 2026, one benchmark each, decode tok/s):

| cell | rotation | 4K | deep |
|---|---|---:|---:|
| `lite` (Bonsai PTQ1_0, 48K q4_0, PrismML's build) | on | 13.0 | 7.2 at 28K |
| | off | 13.0 | 7.2 at 28K |
| Qwen 35B's `long` (96K q4_0, Homebrew's build 13368) | on | 18.3 | 16.0 at 60K |
| | off | 21.2 | 17.9 at 60K |

On PrismML's build it costs nothing (its log confirms it was off), so `lite`'s
slowdown when deep is the q4_0 cache itself. Qwen 35B decodes 12-16% faster without
it; turning it off for Qwen 35B's `long` and `max` would first need a task run
to show the answers don't suffer.


## Memory, swap and the crash

macOS has compressed memory and swap files, and both apply only to ordinary CPU
memory such as browser tabs and app heaps. The model weights, KV cache and
compute buffers are Metal-wired and can never be swapped out. With too much of it
the machine can stall or panic. Profiles stay below 13.8 of 16 GB, which leaves
room for what else wires memory (the numbers are below).

- Use a still wallpaper and no Aerial screen saver for long runs. macOS's moving
  wallpaper decodes video on the GPU: before two task runs in December,
  `VTDecoderXPCService` held 3.7-3.9 GB and `WallpaperAerialsExtension` ~0.9 GB,
  and with the model loaded wired memory reached 14.4 and 15.1 GB (every other
  session of those runs: 12.5-12.9 GB). A fullscreen app hides the wallpaper and
  stops the decoding. `bonsai task` and `bonsai eval` warn about it before a run,
  and `bonsai task` pauses the model server when memory gets critical.
- Never run another app with a model loaded (LM Studio, Ollama) next to bonsai.
  Some `lms` CLI commands start the LM Studio service in the background.
- Leave ~2 GB free at idle. Use `lite` when a browser is open.
- Swap and compressor usage persist across model reloads. Reboot for a clean
  baseline before you judge a profile.
- macOS keeps "Pages free" near zero by design. `bonsai status` reports
  available memory (free + inactive + purgeable), and warns by wired memory.

**The warning: from 14 GB wired on 16 GB, critical from 14.5 GB** (`machine.Memory.level`: 2 and
1.5 GB not wired). Up to 0.8.0 bonsai passed on the kernel's level, and `warn` came up in 623 of 917
recorded sessions (68%). The kernel sets it once compressed memory takes up more than half of what
isn't wired
([`VM_PRESSURE_NORMAL_TO_WARNING`](https://github.com/apple-oss-distributions/xnu/blob/main/osfmk/vm/vm_pageout.c)),
and with 11-13 GB wired that takes only 1.5-2.5 GB. Those sessions decoded at a similar speed to
the others: 0.4% slower in the median of 51 comparisons, each within one run and at a similar
context. 485 of the 623 added less than 0.1 GB of swap. The kernel never reported `critical`.

bonsai goes by wired memory. Available memory says little more (correlation -0.95 over the sessions),
and it also falls when other apps fill memory that macOS can swap out. The sessions that wired the
most show where it starts to hurt, by the speed of their first step (about 4K tokens of context):

| wired | profile | first step | the profile's other runs |
|---:|---|---:|---:|
| 13.57 GB (13.84 later) | Muse Glimmer `fast` | 6.76 tok/s | 6.63-6.78 |
| 14.35 GB | Bonsai `long` | 8.30 | 7.72-8.38 |
| 15.06 GB | Bonsai `fast` | 6.14 | 8.78-8.95 |

All three started while macOS's video decoder held 1.6-3.9 GB. The 15.06 GB lasted less than a
minute, judging by the log while the model loaded. After that the session stayed at 12.3-12.7 GB and ran at normal speed.
So the trouble starts somewhere between 14.35 and 15.06 GB, on one sample each. Two early benchmarks were
slow at 13.8 GB already (5 tok/s instead of more than 8), which no run has shown since. What was
wired when a Mac crashed on 9 December isn't known, because the logs were lost.

The memory guard ends a session at 15 GB, in `bonsai task` and `bonsai eval run`. A warning at the
same point would come too late there, so critical starts half a GB earlier, a distance that is chosen
and not measured. A quick rise like the one to 15.06 GB can still skip both warnings. `bonsai code`
and `bonsai bench` have no guard, so the warning is all there is. 2 of the 917 sessions reached 14 GB
and one of them 14.5.

The warning doesn't ask to close other apps in general. macOS can swap out an app's ordinary memory,
and how much the other programs held at the start says little about how much a session wired
(correlation 0.21-0.28 on the four profiles with the most sessions). What adds to it is memory for
the GPU and for video, so `bonsai status` names those, and the video decoder's share if that is 0.5
GB or more.

All of this is from one 16 GB Mac; the same distances on Macs with more memory are a guess. Records
keep the kernel's level as `memory_pressure`, and bonsai's as `memory_level`.

`llama-server` memory-maps the GGUF, so wired memory looks small right after a
load. GPU buffers are wired on the first request, so measure after sending one;
`bonsai bench` does that.

## Host memory: prompt cache and context checkpoints

Wired memory is only half of it. llama-server also keeps two caches in ordinary
memory, which macOS compresses and swaps:

- **Context checkpoints.** The model's 48 linear-attention layers keep a fixed
  state (f32, 48 × 128 × 128 per layer) that cannot be rolled back like a KV
  cache. To step back, for example when Kilo drops the previous turn's reasoning,
  llama-server copies the whole state, 149.6 MiB, 1-3 times per request. The
  default keeps 32 per slot: 4.7 GiB.
- **The prompt cache** (`--cache-ram`, 8 GiB by default). When a request keeps
  less than half of the slot, as every new bonsai session does, the server saves
  the slot first: its KV plus all its checkpoints, 4.4-6.3 GiB per session.

With ~13 GB wired, about 3 GB is left for everything else. Overnight, llama-server
held 7.5 GB of compressed memory and swap reached 6.6 GB; stopping the server
freed 8.3 GB of it. Stopping both Kilo daemons freed 0.6 GB. The cache never paid
off: in 250 requests over 12 sessions it saved 11 finished sessions and served
none of them again. A new session shares only Kilo's prompt with the last one,
and the live slot already holds that.

bonsai-mac therefore runs llama-server with `--cache-ram 0` and
`--ctx-checkpoints 6` (0.9 GiB). Six checkpoints are enough to step back a turn;
a longer jump back means a new prefill.

The sizes in the server log match this exactly. Each evicted cache entry, less
its KV (18 KiB per token at q4_0) and one live state, is a whole number of
149.6 MiB checkpoints:

| evicted entry | session | tokens | checkpoints |
|---:|---|---:|---:|
| 4,521 MiB | T0 | 35,850 | 25 |
| 5,528 MiB | T2 | 42,021 | 31 |
| 5,872 MiB | T3 | 61,602 | 31 |

### Checking memory yourself

`ps` and RSS cannot show this: RSS leaves out compressed and swapped pages, so a
process whose memory went to swap looks small. These do show it:

- `top -l 1 -o cmprs -n 12 -stats pid,command,mem,cmprs`, or Activity Monitor's
  Memory tab with the Compressed Memory column. MEM is the footprint, compressed
  pages included.
- `vm_stat | grep 'stored in compressor'` (16 KiB pages) and
  `sysctl vm.swapusage` for the whole system.
- To find who holds it: note both, stop one suspect, such as another app and then
  the server (`bonsai stop`), wait 30 seconds and look again. What stays belongs to other apps.

Task runs record the model server's footprint per session as
`peak_server_footprint_gb`, and eval runs keep a reading a minute in
`logs/memory-NN.jsonl`. A model server footprint that keeps growing within a
session would point at a leak; in a healthy run it levels off at the KV cache
plus ~0.6 GiB, plus up to 0.9 GiB of checkpoints.


## Power

On a MacBook, bonsai reads the whole Mac's power draw with memory, every 15 seconds,
from the battery controller's telemetry (`ioreg -r -c AppleSmartBattery`, its
`PowerTelemetryData`; no sudo). It is the draw of the whole machine, screen and other
apps included, on the adapter or on battery. The controller reads the draw about once
a second and publishes once a minute: its latest reading (`SystemLoad`, mW), which is a
single moment and can be 15 W off the minute's average, and a running sum of all
readings with their count (`AccumulatedSystemLoad`, `SystemLoadAccumulatorCount`).
bonsai takes the averages from the sums, so peak means the highest one-minute
average. On an M1 Pro running Qwen 35B these matched macmon's `sys_power` within 2 % for
each minute over five minutes, while the latest readings were up to 7 W off.

Each session's summary shows a `power` line (peak, average and the energy used in
Wh), as do the run totals and eval reports; `logs/memory-NN.jsonl` keeps `power_w`, the
latest minute's average, with each reading. The minute under way when a session
starts is left out. A desktop Mac has no battery controller and shows no power line.
Tools that report the chip alone (`sudo powermetrics --samplers cpu_power,gpu_power`,
macmon's `all_power`) read lower: about 16 W of the 27 W in that check.


## Sampling

The profiles use the model card's thinking-mode settings: temperature 1.0,
top_p 0.95, top_k 20, min_p 0, no presence or repetition penalty. Until 2
December 2026 they used 0.7 / 0.8 / 20 / 0, the card's non-thinking set without
its presence penalty of 1.5; one medium run took under 8 hours on the old
settings and 13.9 on the new ones, which one run against one can't tell from
luck. Qwen 35B and Glimmer add min_p 0.01, which Unsloth advises for 2-bit files
because they can loop; Unsloth's presence penalty of 1.5 is left out because it
would push the model away from repeating identifiers in code.

## Reasoning budget and output limits

The output limit includes reasoning tokens, and llama-server does not report
reasoning tokens separately, so a 4,096-token cap could be used up entirely by
thinking (`finish_reason=length`, no answer). The server-side
`--reasoning-budget` fixes this; per-request budgets are ignored. With the
budget message "Enough planning. Produce the final answer now.":

| budget | completion tokens | finish | result |
|---|---:|---|---|
| none | 1,024 | length | no answer |
| 256 | 381 | stop | valid command |
| 1,024 | 1,091 | stop | valid command |

bonsai uses 2,048 for every profile. Until 0.5.0 the 48K profiles had 1,024,
which cut off 13-25% of task steps at 25-40K context; with 2,048, 2-8%. `next-16g`
tried 1,024 again with Pi: the same output per step (523 tokens against 492-584)
and more steps. Set `"reasoning_budget": 0` in a profile to remove the cap.

Bonsai's chat template accepts `low`, `medium` and `xhigh` effort, but Kilo sends
`high`, so the bundled `chat_template.jinja` maps `high` to `xhigh` (the stock
template returns HTTP 400). `bonsai task` and eval runs pass `high`; `bonsai code`
sends none unless you pick one, and the server's `--reasoning-effort medium`
applies (Qwen 35B's and Glimmer's templates know no medium, so theirs is high). About
two thirds of what the model generates is reasoning, and the 11% of steps that
reach the budget hold half of it.

## Steering re-reads the session

llama-server runs with `--no-reasoning-preserve`: the chat template keeps an
assistant turn's reasoning only after the last user message. A task session has
one user message, so its reasoning stays and the prompt cache grows step by step.
A steering message (the context nudge, or `bonsai steer`) is a user message: from
then on every earlier turn is sent without its reasoning, the prompt differs from
the cache right after the system prompt, and the model's recurrent state can't
step back that far, so the server reads the whole session again.

In the 16g-all pass each of the 19 nudges cost 18-30K tokens of prefill, 6-7.5
minutes (2.3 h in all), and shrank the context by 0.7-13.7K (7.6K on average).
That freed room let 5 tasks finish instead of filling their window. A new message
in `bonsai code` with Pi takes the same path (not measured yet).
`--reasoning-preserve` would avoid the re-read and lose the trim; untried.


## Compaction

`bonsai task` never compacts. In the 64K run (Q2_0, Kilo) that removed the first
64K profile, Kilo's prompt and tools took 14,949 tokens and the plan ~3,300;
reading `parson.h` and all of `parson.c` added ~39,000, so compaction triggered
before the first edit, and the summary told the next turn to "re-read full
parson.h and parson.c", which would have looped. Hence fresh sessions per task,
reading line ranges, small tasks, and ending a session before the harness would
compact.

## Cold prefill

Prefill runs at about 55 tok/s on PTQ1_0. Pi's 4K prompt takes about a
minute before the first token; Kilo's 15K took about 4.5 minutes.
Later turns reuse the cached prefix. A full 128K prefill takes 40-45 minutes.

## Ornith 35B-A3B (dropped)

Ornith-1.5 35B-A3B, a mixture of experts at IQ2_XXS (bartowski's GGUF, 10.3 GB,
"very low quality" by bartowski's own table), was tried in 0.6.x and dropped
after one run (`16g-new-models`, 14 December 2026). It was fast, as hoped: 28.6
tok/s at 4K and 25.0 at 32K in the benchmark, about three times Bonsai's speed
then, at 12.4 GB wired. The quality was not: 7 sessions and 2.5 hours on the
first task of the medium problem, which Bonsai finishes in one or two. It pasted
new functions inside an existing function, wrote a test that expects `/a~0b` to
find the key `a~0b` (RFC 6901 decodes it to `a~b`), and 51 of 277 steps hit the
reasoning budget in "wait, let me re-read" loops. Bonsai's 2 bits are trained
into it; Ornith's come from compressing it after training, and at IQ2_XXS that
cost too much. Qwen 35B tests the same idea with a 2-bit file that loses little on
Unsloth's accuracy mix.

## AitherZeal 35B-A3B (didn't load)

[AitherZeal-35B v2](https://huggingface.co/Aitherium/AitherZeal-35B-Orchestrator-v2-PTQ1_0-MoTE)
is Qwen4-35B-A3B with its routed experts trained to ternary weights, in
PrismML's PTQ1_0: 8.8 GiB on the GPU against 11.1 GiB for Qwen 35B's IQ2_XXS. No
llama.cpp loaded it on a Mac on 16 December 2026: upstream runs PTQ1_0 on the CPU
only, PrismML's release lacks Qwen 35B's tokenizer, and on PrismML's Qwen 35B branch
the file fails at its header (`prism.hadamard.block_size` twice). Worth another
look once a llama.cpp release loads it on Metal and the file is fixed.

## Why not MLX

The MLX pack (`prism_hadamard_qwen35`) needs Prism's own Python loader; stock
MLX and LM Studio cannot load it. Community benchmarks put MLX within ±10% of
llama.cpp on Apple Silicon (+11% on an M3 Max, -8% on an M4 Pro). The gain does
not justify maintaining a custom server.

Checked again in December 2026, for Bonsai 2.5: PrismML's demo serves the 27B
MLX pack, text only, through its own loader; mlx-lm 0.32.0 can't load the packs
yet (PrismML's formats page), and has no path for the model's MTP head. In
PrismML's community table the closest pair on one chip is an M4 Pro, Bonsai 2:
PQ2_0 on Metal decodes 20.5 tok/s, MLX 2-bit 18.9. llama.cpp keeps everything
bonsai has built on: llama-swap, the API key, context checkpoints, the
reasoning budget. PrismML's llama.cpp build (next section) gets the faster
kernels without leaving it.


## Speculative decoding and other packings

How bonsai runs several files (`models.MODELS`, `server.swap_config`): a
profile may name another `file` of its model; each llama-swap entry
gets the llama-server that file needs, so one server holds PTQ1_0 profiles on
PrismML's build and Qwen 35B's on Homebrew's. PrismML's build is a pinned release
archive, checked against its SHA-256 and unpacked into
`~/.local/share/bonsai/runtimes/`. Profiles whose file or runtime is missing are
left out of llama-swap's config, and asking for one says which `bonsai setup
--download` fetches it.

A profile's `server_args` turn on speculative decoding (`--spec-type …`):

- `ngram-mod` drafts 48-64 tokens when the last 24 tokens already appeared in the
  context. On this hybrid model a rejected draft means copying and restoring the
  linear-attention state (~150 MiB).
- `draft-mtp` drafts with the model's own head (an `-mtp` file for Bonsai, the
  head in every Qwen 35B file; `--spec-draft-n-max` sets the tokens a draft).

Neither is a default: on the M1 Pro both decoded slower than no drafts, for
Bonsai ([Packings](#packings-and-windows)) and for Qwen 35B
([Qwen 35B](#qwen4-35b-a3b)). Output is the same with and without drafts.
`bonsai bench` records drafted and accepted tokens; its prompt summarises a
repeated paragraph, so its `ngram-mod` numbers overstate what an agent session
gets.

## Q2_0 on upstream llama.cpp (early December 2026)

What the first eval passes (`debug-16g`, `harness-16g`, `local-16g`,
`next-16g`, `hard-16g`, `16g-all`, `16g-breadth`; write-ups in
`evals/passes/legacy/`) found on Q2_0, at 7-9 tok/s. The profiles then were `lite`
and `fast` at 48K, `long` at 96K and `max` at 128K.

### KV types and rejected configurations (Q2_0)

Decode tok/s after one cold prompt (`debug-16g`, host caches off):

| prompt tokens | f16 (`fast`) | q4_0 (`lite`) | q8_0 (64K) |
|---:|---:|---:|---:|
| 3,800 | 8.97 | 8.36 | 7.22 |
| 15,000 | 8.29 | 6.58 | 4.74 |
| 30,000 | 7.61 | 5.36 | 3.21 |
| 43,000 | 7.07 | 4.53 | 2.50 |

- **The slowdown with context is the quantized cache.** f16 hardly slows down;
  q8_0 slows down the most. Prefill speed is the same for all three. In task runs
  q4_0 fell from 6.6 tok/s below 16K to 2.6 above 96K.
- **64K f16** wired 13.8 GB then (with the 7.7 GB file) and was slow. A
  task run with it crashed a Mac; its logs were lost, so the cause isn't known.
  On PTQ1_0 it fits but is slower in tasks.
- **192K q4_0** reached 13.8 GB wired with 7% free.
- **Mixed K/V types** (q8_0 keys, q4_0 values, or f16 with q4_0) leave the GPU
  flash-attention path: prefill fell from 39 to 5 tok/s by 28K tokens, and decode
  was slower than either pure type.
- **The LM Studio app**: Electron overhead, and JIT reloads can request the
  model's full 262K context and run out of memory.

KV cache per token: 64 KiB at f16, 32 KiB at q8_0, 16 KiB at q4_0. Only 16 of the
64 layers use full attention; the linear-attention layers keep a fixed-size
state, which is why the cache is this small.

## What the eval suites showed (December 2026)

On Q2_0, mostly `parson-json-pointer` in the task loop:

- **Wall time is model time.** About 75% generating, 25% reading prompts, under
  a minute in tools. About two thirds of the generated text is reasoning. A
  harness or setting that keeps the context shallow is faster for that reason
  alone.
- **Pi against Kilo** (`harness-16g`, two runs each on `long`): Pi passed both
  (5.9 h and 8.5 h), Kilo one of two (8.9 h with two hidden tests failing, 6.9 h).
  At equal context they decode at the same speed; Pi's sessions stay shallower.
- **f16 at 48K** (now `fast`) was the fastest run of either suite: 44/44 in 3.9 h,
  decoding 21-48% faster than q4_0 at equal depth. `16g-defaults` repeats it.
- **Effort** barely changes how much this model thinks; a 1K reasoning budget
  saved nothing.
- **Memory was not tight** once the host caches were off: wired medians 10.4
  (`lite`) to 12.1 GB (`fast`). Peaks vary by ±0.5 GB between equal
  measurements, so one benchmark is no evidence for a sub-GB saving.
- **Context-full sessions came from work beyond the task.** All ten in the
  December passes ran checks after their verify had passed, or debugged inside a
  test task; in `16g-all`, all five were implementation tasks checking untested
  code with throwaway programs (which found real bugs in four). This led to the
  first test in each implementation task (0.6.0).
- **Plans were too fine for small jobs.** On the one-function problem, planners
  made 8-10 tasks to reach the prompt's "8-20" and took 1h35m-2h15m where one
  session took 48-49 minutes. The prompt now sizes the plan to the goal.

## Overnight runs

`bonsai task` keeps the Mac awake (`caffeinate -i -m`) for as long as it runs.
`caffeinate` does not prevent sleep when the lid closes, so keep the lid open or
use clamshell mode with power and an external display. Plug in the charger.
