# Hidden checks for airtime

`run.py <part>` is one milestone, or for `shows` and `slots`, which the starting material has, a guard. Each scenario in `cases/<part>.json` gets a new copy of
the working copy (without `node_modules`), a new `node server.js` and an empty data
directory, and is played over HTTP. Nothing looks at the source or the data files. The last
line is `92 passed, 1 failed`. All eight parts take about 6 seconds with the reference.

| file | what it is |
|---|---|
| `run.py` | the checks and `working` (do `shows` and `slots` pass?) |
| `cases/<part>.json` | the scenarios: requests, page views, submitted forms, restarts, and the expected answers |
| `cases/combined.json` | what the parts do together, such as undoing an import. The prompt states it; the report shows it, but it doesn't count |
| `simple.py` | the planner a second time, as simple as possible: it decides every minute separately. The expected answers come from it |
| `make_cases.py` | made the cases; also compares a planner with `simple.py` on random requests |
| `variants.py` | 62 planners with one deliberate mistake each |
| `reference.patch` | a correct planner, 669 lines |

## Local connections

The checks need to listen and connect on 127.0.0.1, and so does the agent, to try its own
server. On Linux the check sandbox has a loopback of its own. On macOS both sandboxes open
only the ports in `"local_ports"` of `problem.json`, on 127.0.0.1; this is not tried on a Mac
yet. That list is the only place for them, apart from one sentence of the prompt. A port that
is taken is skipped.

No server outlives its check. `run.py` kills the server's process group after each scenario.
If the check itself is stopped, a second process notices and does the same.

## On a new Mac, or after a macOS update

```sh
bonsai eval check airtime
```

The checks need Node 22.13 or newer. The servers get `TZ=Europe/Berlin` on every machine,
because a planner that counts in local time is wrong only where clocks change.

## What has been tried

On Linux only:

- The reference passes both guards and reaches all six milestones, the starting material only the guards.
- The reference was written from the prompt alone and agrees with `simple.py` on more than
  8,000 random requests.
- Two check runs on the same state print the same text.
- Each mistake in `variants.py` costs its own part and no other, with the exceptions below.
- One capable cloud agent saw only the prompt and `source/`. It passed all checks at the
  first try, in 6 minutes and with 860 lines. That was from nothing, as in v2.0, where the
  best local model had all parts after 10 hours, and two others got 3 and 1 of the 8. No model has
  started from the planner that is there since v2.1.

What that agent had to guess is either in the prompt now or not tested: what an invalid `now`
on a page gives, empty imports and publishing an empty draft, `?rev` within a draft, tabs and
Windows line ends, letters outside the basic plane in the length of a title, `to` before `from`.

## Independence

Every part needs shows to be saved, and every part from the second on plain slots.
`make_cases.py` stops when a scenario contains what belongs to another part:

- Outside `clashes`, slots stay a minute or more apart in every week, so that a wrong rule for
  clashes refuses none of them.
- `pages`, `history` and `drafts` have no broadcast past midnight; only `specials` has special
  broadcasts; no piece of a day lasts 10 minutes or less outside `specials`.
- Clocks change only in `slots`. Restarts are only in `shows`, `history` and `drafts`.
- The order of lists, keys with wrong characters and dates that don't exist are tried in one
  part each, and for the rest in `combined`.

What costs more than one part, because the prompt states the rule there too:

| mistake | parts |
|---|---|
| changes aren't saved, or too late | `shows`, `history`, `drafts` |
| what began the day before is forgotten | `slots`, `specials` |
| a slot may not start in the minute another ends | `clashes`, `drafts` (two slots that meet at midnight) |
| undoing and publishing don't check the rules | `history`, `drafts` |

## Changing something

```sh
python3 make_cases.py
python3 make_cases.py fuzz <planner> 1 10
python3 variants.py
```

The first takes 20 seconds, the last a minute. `fuzz` plays 10 rounds from seed 1.

A change in `source/` changes the commit in `problem.json`. Expectations that are easy to get
wrong are written by hand in `make_cases.py` as well, and have to agree with `simple.py`.
