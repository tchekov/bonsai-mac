# Hidden checks for calendar-rules

`run.py <feature>` is one milestone, or for `tags` and `mask`, which the starting material has,
a guard: it copies only `src/` to a new folder, builds
it once with this problem's `Makefile` and `config.h`, and runs the feature's
hidden cases. Standard output, exit status and the files `apts` and `todo` have to
match the stored result; iCalendar exports are compared by content, in any order.
The last line is `28 passed, 0 failed`.

| file | what it is |
|---|---|
| `run.py` | the checks, `working` (does `-Q` answer for `example/`, and do `tags` and `mask` pass?), `existing` (calcurse's own tests, not scored) and `original` |
| `cases/<feature>.json` | 237 cases with commands and results; `combined.json` has those that need two features |
| `by_hand.py`, `make_cases.py` | made them: 129 by hand, 108 random with fixed seeds |
| `model.py` | the results: a model of the finished program in Python, written by an agent that saw only the prompt |
| `reference.patch` | a correct solution in C, about 1,000 new lines on top of tags and masking |
| `variants.py` | 63 deliberately wrong solutions |

The model and the reference were written apart, and `make_cases.py` stops where
they disagree. Seven cases use nothing new; for them it also asks the untouched
calcurse.

## On a new Mac, or after a macOS update

```sh
(cd evals/problems/calendar-rules/source && python3 ../check/run.py original)
bonsai eval check calendar-rules
```

The first tests the untouched calcurse and should end with `7 passed`. The second tests the
reference in the macOS sandbox.

## What has been tried

On Linux: the reference, also with the address and undefined-behaviour sanitizers;
the start, which passes the two guards and reaches no milestone; the 63 mistakes; two runs with identical
output; a clock set 500 days ahead; Python 3.9 and 3.13. A milestone takes about
2 seconds with 4 cores.

In v2.0 all eight features were to be added. One capable cloud agent that saw only that
prompt and that source had them after 17 minutes, and passes every case. Reference, model and that
solution also agree on 4,800 further random calendars. So the task can be solved
as described, and strong cloud models will reach the end of the scale. Of three
local models with 16 hours, one reached tags, masking and free time, one tags and
masking, and one stopped after 2 hours without a plan. Tags and masking took 7 hours
each time, so since v2.1 they are done at the start. No model has run that version yet.

## Independence

Every milestone counts on its own. Cases that need two features, such as free time on a closed
day, are in `cases/combined.json`: the prompt states the rule and the report shows them, but they don't
count. Up to v2.0 they were skipped until the other feature worked, so finishing one milestone
could cost another. 7 and 8 are built on the moves of 5 and are not reached without them.

`variants.py` confirms it: each of the 63 mistakes fails its own milestone and
no other, except where its list names a second one. Four mistakes show up only in
`combined`. A mistake in a guard may fail anything, because nothing counts without the guards.

## Kept out of the cases

Existing bugs and limits of calcurse 4.9.1, left as they are in `source/`:

- `-Q` lists one occurrence of an item per day. Of a daily appointment that runs
  past midnight, last night's end is missing. Such items appear only in
  `--free` and `--conflicts`.
- A description that begins with `>` or `{` is read as a note or a rule after
  saving. An event with a number other than 1 loses it in an iCalendar round trip.
- `--days` with a negative number leaves out repeating appointments.
- Rules with lists of weekdays or months are not used at all.
- `%n` prints `(null)` for an item without a note.
- An export to pcal depends on the current year for some rules.

What the prompt leaves open, or answers only for a very careful reader:

- options shortened to a beginning that `--free`, `--filter-tag` or `--conflicts`
  make ambiguous; `--mask` with commands that write; impossible tag names
- two moves of the same date, a move to the rule's own start written in the file,
  `-G` or the hash for moves that are not sorted in the file
- names in `CATEGORIES` with a blank after the comma or an escaped comma
- overrides that differ in type (whole day or not) or in their alarm, two
  overrides for one date, two items with the same `UID`
- imports with entries that calcurse skips: it exits with 1 and saves the rest

## Changing something

The source commit pins `source/`. After a change to the prompt or the reference,
with built binaries of the reference and of the untouched source:

```sh
python3 make_cases.py cases <reference> <original>
python3 make_cases.py fuzz <reference> 1000
python3 variants.py
```
