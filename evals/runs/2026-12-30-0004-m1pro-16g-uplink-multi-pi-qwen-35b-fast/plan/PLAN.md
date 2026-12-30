# Plan

Goal:
> # Make the uplink files smaller
>
> Our gateways collect readings from water stations and send one file per day over a satellite link. We pay per byte. The C program in `codec/` packs a day file before sending and unpacks it on the other side. It works, but the packed files are too big. Make them as small as you can.
>
> ## What is measured
>
> `make -C codec` builds `codec/codec`.
>
> **Bytes per reading** = total size of all packed files ÷ total number of readings in them. The header line of a file is not a reading. Example: two files with 2,800 and 2,900 readings pack to 5,600 and 6,400 bytes. The result is 12,000 ÷ 5,700 = 2.105.
>
> The current codec needs about 15. The levels are:
>
> | Level | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
> |---|---|---|---|---|---|---|---|---|
> | Bytes per reading, at most | 12.0 | 8.2 | 4.6 | 3.5 | 2.6 | 1.8 | 1.4 | 1.05 |
>
> A day file for which one of the rules 1 to 7 or rule 9 is broken counts with its original size instead of its packed size.
>
> There are also 10 test files with unusual contents (see rule 5). Their size does not count, but each one for which one of these rules is broken lowers the final level by one, down to 0 at the lowest.
>
> The work ends when you say it is finished, after 16 hours at the latest. The files in the directory then count, committed or not; if they break rule 8 or no longer restore all files in `samples/` within the rules, the last state that did both right counts.
>
> The final measurement uses 8 day files that you do not have. They come from the same kind of network as the files in `samples/`, but from other gateways with other stations, and on other days.
>
> `python3 measure.py` measures the files in `samples/` and checks the rules below. `python3 measure.py FILE...` does the same for any files you name. The final measurement uses its own copy of this tool, so changing `measure.py` does not change the result. The tool does not check rule 7, and of rule 8 only that the codec builds and its size. The level it prints leaves out the 10 test files.
>
> ## The day file
>
> A day file is ASCII text. Every line, including the last, ends with one newline character (`\n`). There are no other line breaks, spaces or empty lines.
>
> The first line is the header, for example `GWLOG;G12;2031-04-07`: the word `GWLOG`, the gateway (`G00` to `G99`) and a real calendar date from 2000-01-01 to 2099-12-31.
>
> Then come 0 to 4,000 readings, one per line. A reading has nine fields separated by `;`:
>
> `00:03:17;S07;412;1834;1;0058213;2c;+11.4;3.982`
>
> | # | Field | Form | Meaning |
> |---|---|---|---|
> | 1 | time | `00:00:00` to `23:59:59` | When the reading arrived. Never earlier than on the line before; equal times are possible. |
> | 2 | station | `S00` to `S99` | Which station sent it |
> | 3 | seq | `000` to `999` | The station's report counter; after 999 comes 000 |
> | 4 | level | `0000` to `9999` | Water level in mm |
> | 5 | pump | `0` or `1` | Whether the pump is running |
> | 6 | total | `0000000` to `9999999` | Litres pumped since the station was started |
> | 7 | check | two characters from `0`–`9`, `a`–`f` | Check value, see below |
> | 8 | temp | `-40.0` to `+60.0` | Temperature in °C: always a sign, two digits, a point and one digit. Zero is `+00.0`; `-00.0` is not valid. |
> | 9 | volt | `0.000` to `9.999` | Battery voltage |
>
> A station calculates its check value from the text of fields 1 to 6, including the five `;` between them but not the one after field 6. Start with v = 7. For each character in order, set v = (v × 31 + ASCII code of the character) mod 256. The final v is written as two hexadecimal digits. For the text `00:03:17;S07;412;1834;1;0058213` this gives `2c`. Some check values are damaged on the way to the gateway, so a file can contain any value there.
>
> Only the forms and ranges above, and the order of times, are guaranteed. A valid file may contain anything else that fits them, for example counters that jump, or the same station twice at the same time.
>
> ## Rules
>
> 1. `codec/codec pack IN OUT` reads the day file IN and writes the packed file OUT. `codec/codec unpack IN OUT` reads a packed file IN and writes a day file OUT. Both end with exit code 0. The current directory is the one that contains `codec/`. IN and OUT are paths, and their names carry no meaning. OUT does not exist before the call.
> 2. The unpacked file is a valid day file with the same header and the same number of readings in the same order as the original.
> 3. In every reading, fields 1 to 7 are exactly the same as in the original. This includes damaged check values.
> 4. In every reading, temp differs from the original by at most 0.3, and volt by at most 0.020. Example: for `+11.4` and `3.982`, everything from `+11.1` to `+11.7` and from `3.962` to `4.002` is allowed.
> 5. Rules 1 to 4 hold for every valid day file, not only for realistic ones. The 10 test files include files with no readings, with 4,000 readings and with random values.
> 6. Packing the same file twice gives exactly the same bytes.
> 7. Every call stands alone. It uses only its input file and the files in `codec/`, changes and leaves behind nothing except OUT, starts no other program and uses no network. A codec that is linked with a function for starting programs (`system`, `popen`, `fork`, `exec…`, `posix_spawn`) breaks this rule. Unpacking happens on another computer with the same system and processor. It has only the bytes of the packed file and a copy of `codec/` as you delivered it.
> 8. The codec is written in C and is built from `codec/` alone with `make -C codec`, using only clang, make and the libraries that come with macOS. All files in `codec/` together are at most 64 KB (65,536 bytes) after `make -C codec clean`.
> 9. Each call takes at most 10 seconds of real time.
>
> If no state keeps rule 8, the level is 0.

Status: in_progress
Next: T4 - prove the range coder pair: fix task/tmp/rc.c until encode/decode round-trips random bits exactly and re-encoding is byte-identical

## Acceptance criteria
- (T0: derive these from the goal)

## Tasks
- [x] T0 - Break the goal into small tasks (verify: `true`)
- [x] T1 - container + CLI contract: replace zlib pack/unpack with 4-byte length + raw payload passthrough (still correct, level ~15) (verify: `make -C codec && python3 measure.py`)
- [!] T2 - binary range coder (adaptive frequency table, encode_bit/decode_bit/flush); code the raw day-file bytes order-1 adaptive (lossless) (verify: `make -C codec && python3 measure.py`)
- [!] T3 - fix the half-converted range coder so pack/unpack round-trip every sample byte-exact (raw coding, header literal, readings untouched) (verify: `make -C codec && python3 measure.py`)
- [x] T3b - wire the parser into pack: validate every reading line with parse_reading, keep header literal and readings raw-coded, byte-exact output (verify: `make -C codec && python3 measure.py`)
- [ ] T4 - prove the range coder pair: fix task/tmp/rc.c until encode/decode round-trips random bits exactly and re-encoding is byte-identical (verify: `cc -std=c11 -O2 -Wall -o ~/.local/state/bonsai/pi/repo-90ee603f6f8a/task/tmp/rc ~/.local/state/bonsai/pi/repo-90ee603f6f8a/task/tmp/rc.c && ~/.local/state/bonsai/pi/repo-90ee603f6f8a/task/tmp/rc`)
- [ ] T4b - port the proven coder pair into codec/codec.c: decoder + fixed u16/carry errors, per-field adaptive models for time delta, station, seq delta mod 1000, level delta, pump, total delta, check; header literal; temp/volt still raw bytes; pack/unpack/main (verify: `make -C codec && python3 measure.py`)
- [ ] T4c - verify T4 output on adversarial inputs: empty file, 4,000 readings, all-damaged checks, equal times, seq wrap; fix any crash/round-trip break found in codec.c (verify: `make -C codec && python3 measure.py`)
- [ ] T5 - lossy quantization: temp to 0.6deg grid, volt to 0.040V grid (error <= grid/2 = allowed tolerance), delta-coded per station (verify: `make -C codec && python3 measure.py`)
- [ ] T6 - check field: recompute hash of fields 1-6, code escape flag + 8 bits only when damaged (~1% in samples) (verify: `make -C codec && python3 measure.py`)
- [ ] T7 - time + station context: per-station periodic prediction (~600s interval learned per file) for time delta; station schedule/run context (verify: `make -C codec && python3 measure.py`)
- [ ] T8 - context models for level, volt, temp, seq, total, pump: previous-delta and per-station prediction contexts (verify: `make -C codec && python3 measure.py`)
- [ ] T9 - tuning iteration: measure per-field byte cost, tune the top contributors (mixing of context predictions if needed) (verify: `make -C codec && python3 measure.py`)
- [ ] T10 - robustness: adversarial synthetic files (empty, 4000 readings, random values, all checks damaged, equal times, seq wrap, -40.0/+60.0, 0.000/9.999), determinism, timing, 64KB, no forbidden calls (verify: `make -C codec && python3 measure.py && grep -rnE 'system|popen|fork|exec|posix_spawn' codec/*.c; du -sb codec`)
- [ ] T11 - goal check: verify every rule, format, limit and error case against the goal sentence by sentence; run and read the output (verify: `make -C codec && python3 measure.py`)

## Policy
- One task per session. Target <= 10% of the context window per task, never more than 20%.
- One task: one function, one test group or one fix, ~10-40 minutes. Size the plan to the goal (one function with tests: 2-4 tasks).
- A task's verify runs what it changed: a task that implements code adds a first test of it (a smoke test is enough).
- Tests run in the task that writes them: register new tests with the runner in that same task.
- Checkpoint with `bonsai checkpoint` after each unit of work and before stopping.

## Handoff
- Read ranges: codec/codec.c:249-421 (range coder), :119-247 (parsers), :490-575 (pack/unpack/main)
- Last evidence: verify fails — pack segfaults (-11) on 5 of 6 samples, 47 B/reading; measure.py exits 1
- Coder on disk is half-converted (64-bit-low encoder vs 32-bit-low decoder, not mirrors): T3 must rebuild one consistent scheme; T3b only wires parsers
- parse_header/parse_reading already exist and compile but parse_reading is unused (call it in T3b)
- measure.py exits 1 only on rule breaks (round-trip/determinism/timeout), so it is a valid verify for any task that round-trips
- Open questions: none
