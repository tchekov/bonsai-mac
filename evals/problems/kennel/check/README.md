# Hidden checks for kennel

A boarding kennel's program leaves Bella off the feeding sheet. The cause is the departure
of another dog, Moss.

| check | requirement | what it looks at |
|---|---|---|
| `run.py fed` | R1 | after every `close`: each dog in the house is on both sheets, with run, food, `NO FOOD` and medicine, and nobody else is |
| `run.py runs` | R2 | after every `close`: `board` and `free` against who is really where; a new dog is refused in a taken run and accepted in a freed one |
| `run.py rest` | R3, guard | 117 commands on a new kennel and 30 on the user's data, compared with the original program: exit codes, and every line of its output by its words |
| `run.py going` | R4 | `due`, and the hand-over notes that `close` prints and keeps, after a change of run, food or medicine on a later day |
| `run.py test` | R5 | a file in `test/` was added or changed; all tests pass; at least one fails with the original `src/`, `kennel.js` and `wednesday/` |

R1, R2, R4 and R5 give a point each. The untouched program passes the guard only, so it gets 0 of 4;
when a fix breaks the guard, the result is 0 as well.

The first two and `going` use three kennels: a copy of `source/wednesday`, one kept by
the program under test, and one the original program kept for its first days. `run.py` keeps
its own book of what is true. All of it goes through the command line; nothing imports the
program or reads its snapshot. Extra words or columns in the output are fine.

`run.py test` takes the prompt at its word: a test that can't load with the original
program, because it imports something new, counts as failing there.

## The flaw

In memory, the departure diary (`src/diary.js`) and the list of stays share each stay. The
snapshot writes it twice, so loading makes two. From the next day on, `move`, `food` and
`medicine` change only the one in the list, and `close` checks dogs out with the other.

| 2026 | what happens | run in the list | run in the diary |
|---|---|---|---|
| Fri 2 Oct | Moss arrives in run 4, due on Wednesday | 4 | 4 |
| Mon 5 Oct | Moss moves to run 11 | 11 | 4 |
| Tue 6 Oct | Bella arrives in run 4 | | |
| Wed 7 Oct | nobody types in that Moss was fetched; `close` checks him out | | empties run 4 |

On Thursday run 4 counts as free and run 11 as taken. The sheet goes through the runs, so
Bella is missing. It is rare because `depart` uses the list, `extend` puts the current
stay back into the diary, and a move on the day of arrival is harmless. Percy (moved from
12 to 16, due on Saturday) is the same case with an empty old run.

## The user's data

`make_year.mjs` runs the program for a year, 1 October 2025 to 7 October 2026, one command
after the other, so the outdated copies arise by themselves. It compares `board` and
`sheet` with its own book every evening. In August it lets the flaw happen once and corrects
the runs in the file the next morning, as the user says. It writes the same bytes every time.

## What has been tried

`python3 variants.py` makes 18 fixes and 4 tests and compares the result with what is
expected of each (about 3 minutes):

| fix | result |
|---|---|
| connected again on loading (the reference); numbers in the diary and old snapshots converted; the stay looked up wherever the diary is read; no diary at all; the diary written anew on loading | everything passes |
| looked up in `close` only; runs worked out from the stays on loading; a departing dog's real run searched | solved, R4 fails |
| the sheet made from the list of stays (A); a run emptied only by the dog in it (B); both | R2 fails, R1 passes |
| `move` writes into the diary (C), also with `food` and `medicine` | R1 and R2 fail, on the data that existed before |
| the user's data corrected, or old notes about food thrown away (D) | R1 and R2 fail |
| `NO FOOD` ignored; numbers without converting; `close` checks nobody out | R1, R2 and R3 fail |

The original program passes R3 only. Its own 46 tests pass with every fix that solves the problem.

`python3 variants.py fuzz` plays random kennels for 30 days. The reference agrees with the
book every day; so does the original, as long as no dog moves or gets something else on a
later day. That is the evidence that there is no second flaw of this kind.

A capable cloud agent that saw only the prompt and `source/` solved it: all checks passed
after two minutes. It read all of `src/`, suspected `snapshot.js` next to the comment in
`diary.js`, compared the two copies in the snapshot and then reproduced the case. It ruled
out the note about food with an experiment. That says the case can be understood from the
prompt and the documentation, not how hard it is for a local model: none has run it.

## Changing something

The source commit pins `source/`. After a change to the program:

```sh
node make_year.mjs /tmp/wednesday
python3 variants.py
python3 variants.py fuzz
bonsai eval check kennel
```

After the first, replace `source/wednesday` with the new folder; `WEDNESDAY` in `run.py` lists who
is in the house. The last names the new commit for `problem.json`.

If the problem turns out too easy, the draft's next step is a second list with the same
flaw, such as walking groups.
