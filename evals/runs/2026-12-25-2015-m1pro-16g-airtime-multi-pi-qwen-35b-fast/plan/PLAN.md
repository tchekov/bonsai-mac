# Plan

Goal:
> # Airtime
>
> Build the programme planner for our community radio station: a web server in JavaScript for Node 22.13 or newer, without packages, running offline.
>
> `node server.js`, started in the repository root, serves on 127.0.0.1 at the port in the environment variable `PORT` and keeps its data in the directory named by `DATA`, creating it if needed. On this machine, programs can open only the local ports 4171 to 4178; `PORT` is always one of them. The server is ready within 10 seconds and answers every request within 5. A change that has been answered must still be there after the process is killed and started again.
>
> The work ends when you say it is finished, after 16 hours at the latest. The files in the directory then count, committed or not; if they no longer give a server that answers `GET /api/shows`, the last state that did counts. Each of the eight parts counts on its own, and only when it works completely.
>
> ## General rules
>
> Dates look like `2026-01-05`, moments like `2026-01-05T18:30`, times of day like `18:30` (`00:00` to `23:59`). Every day has 24 hours. Dates that do not exist are invalid.
>
> The plan consists of *items* of three kinds: `shows`, `slots` and `specials`. Each has a key made of `a-z`, `0-9` and `-`.
>
> - `PUT /api/KIND/KEY` with a JSON object creates the item or replaces it completely. Answer: 200 and the saved item.
> - `GET /api/KIND/KEY` answers with the item, `GET /api/KIND` with an array of them all, sorted by key.
> - `DELETE /api/KIND/KEY` answers 204.
>
> A returned item has its `key` and all its fields, with defaults filled in. In a `PUT`, only fields with a default may be missing, and fields not named in this text are ignored, as is `key`.
>
> Errors under `/api` are answered with a JSON object containing a text `error`: 404 if the item to read or delete or the draft named in the path does not exist, 400 for invalid input (including keys and dates in the path), 409 where this text says so. If several apply, 404 goes before 400, and 400 before 409. A refused request changes nothing.
>
> ## 1. Shows
>
> Fields: `title`, text of 1 to 60 characters after removing spaces at both ends, saved without those spaces; `host`, text, default `""`.
>
> ## 2. Slots and the day
>
> A slot is a regular weekly broadcast:
>
> - `show`: key of an existing show
> - `day`: `Mon`, `Tue`, `Wed`, `Thu`, `Fri`, `Sat` or `Sun`
> - `start`: time of day
> - `minutes`: whole number, 10 to 720
> - `from`: date
> - `until`: date not before `from`, or `null` for no end; default `null`
> - `every`: 1, 2, 3 or 4; default 1
>
> The first broadcast is on the first such weekday on or after `from`, the next ones follow every `every` weeks. `until` is the last date on which one may start. Broadcasts may run past midnight.
>
> A show used by a slot or special cannot be deleted (409).
>
> `GET /api/day/DATE` answers with an array describing that day from 00:00 to 24:00, in order, without gaps or overlaps. Each entry has `start` and `end` (moments, cut off where the day begins and ends; it ends at 00:00 of the next date), `show` (key), `title` (of the show) and `by` (`slot:KEY`). Every broadcast is an entry of its own. Each stretch without a broadcast is one entry, with `show` and `by` `null` and `title` `"Music"`.
>
> Example: slot `late` with show `jazz` ("Jazz Hour"), `Mon`, `22:30`, 120 minutes, `from` `2026-01-01`, `every` 2 is broadcast on 5 January, 19 January and so on. Day `2026-01-06` is:
>
> ```json
> [{"start":"2026-01-06T00:00","end":"2026-01-06T00:30","show":"jazz","title":"Jazz Hour","by":"slot:late"},
>  {"start":"2026-01-06T00:30","end":"2026-01-07T00:00","show":null,"title":"Music","by":null}]
> ```
>
> ## 3. Web pages
>
> The pages are HTML in UTF-8 and work without scripts in the browser. Saved text appears on them exactly as saved, whatever characters it contains.
>
> `GET /day/DATE` shows the day in a table. Each entry is a `tr` with the attribute `data-start` (the entry's `start`); its text contains the start time as `HH:MM`, the title and the show's host. With `?now=MOMENT`, the row on air at that moment, and only that, has `aria-current="true"`; a moment on another day marks none. Links with `rel="prev"` and `rel="next"` lead to the days before and after.
>
> `GET /shows` lists the shows, each in a `tr` with the attribute `data-key`, containing title and host, and has a form with inputs `key`, `title` and `host`. Submitting it saves the show like `PUT` and answers 303, leading to `/shows`. Invalid input answers 400 with the same page, where the form still holds what was entered and an element with `role="alert"` says what is wrong.
>
> ## 4. Clashes
>
> Two slots may never be on air in the same minute, however far ahead. Saving a slot that would cause this gives 409. The answer also has `with`, the key of the other slot, and `at`, the first moment at which both would be on air. If there are several other slots, the one with the earliest such moment counts. One broadcast may start in the minute another ends.
>
> Example: slot `a` is `Mon` `18:00`, 60 minutes, `every` 2, `from` `2026-01-05`. Saving `b` with `Mon` `18:30`, 60 minutes, `every` 3, `from` `2026-01-12` gives `with` `"a"` and `at` `"2026-02-02T18:30"`.
>
> ## 5. Specials and skipped dates
>
> Slots have a further field `skip`, a list of dates, default `[]`, on which no broadcast of the slot starts. It makes no difference to part 4.
>
> A special is a single broadcast with `show`, `start` (moment), `minutes` (whole number, 10 to 1440) and `rank` (whole number, 1 to 9, default 1). In the day its `by` is `special:KEY`.
>
> In any minute claimed by several broadcasts, a special goes before a slot; among specials the higher `rank` wins, then the later `start`, then the key that sorts first. An interrupted broadcast continues afterwards as a new entry. Where, after that, a broadcast would be on air for fewer than 10 uninterrupted minutes, that time is Music instead. Minutes are counted across midnight, not per day.
>
> Example: on `2026-01-19`, a special at `22:35` for 60 minutes interrupts `late` from part 2. That day has Music until 22:35, the special until 23:35, then `late` until midnight.
>
> ## 6. Import
>
> `POST /api/import` takes a plan as plain text:
>
> ```
> # Winter
> show jazz: Jazz Hour / Ana Lopez
> show news: News
> from 2026-01-05 until 2026-03-29
> Mon-Fri 07:00-07:30 news
> Sat,Mon 22:30-00:30 jazz every 2
> ```
>
> - Spaces at both ends of a line are ignored, and so are lines that are then empty or start with `#`. Parts may be separated by several spaces.
> - `show KEY: TITLE / HOST` saves a show. The host follows the last ` / `; without one, the host is empty.
> - `from DATE`, optionally with `until DATE` (not before the first), applies to the slot lines below it, up to the next good `from` line.
> - `DAYS START-END SHOW`, optionally with `every N`, saves one slot per day. `DAYS` is a list of days and ranges separated by commas; `Sat-Mon` means Sat, Sun and Mon. An end not later than the start is on the next day. The slot key is show, day and start, as in `jazz-mon-2230`.
>
> Items are saved in the order of the lines and replace existing ones with the same key. Answer: 200 with `shows` and `slots`, the numbers of different shows and slots saved.
>
> A line is bad if it does not fit this format, if it is a slot line without a good `from` line above it, or if its show or one of its slots could not be saved after the good lines above it. A bad line has no effect on later lines: after a bad `from` line, the last good one still applies. If any line is bad, nothing is saved and the answer is 400 with `error` and with `errors`: an array of `{"line": NUMBER, "error": TEXT}`, one per bad line, in order. All lines are counted, from 1.
>
> ## 7. History
>
> The empty plan has revision 0. Every successful change raises it by one, even if it saves the same values again; an import is one change. Every successful answer under `/api` has the current revision in the header `X-Rev`.
>
> With `?rev=N`, the `GET` requests for items and days under `/api` answer as the plan was at revision N. If there is no such revision: 400.
>
> `POST /api/undo/N` takes back the change that led to revision N and leaves all others alone. This is a new change, which can be undone too. Answer: 200 with a JSON object, or 404 if there is no such change. If items saved or deleted by N now differ from how N left them, the answer is 409 with `items`, a sorted array of these items, written like `show:jazz` or `slot:late`. If taking it back would break a rule of parts 1 to 4, the answer is 409 with `items` empty.
>
> ## 8. Drafts
>
> `POST /api/drafts/KEY` opens a draft: 200 with a JSON object, or 409 if it is already open. All `/api/` requests of parts 1, 2, 4, 5 and 6 also work under `/api/drafts/KEY/`, for example `PUT /api/drafts/KEY/shows/jazz`. They see and change only the draft, not the live plan or its revision; `X-Rev` stays the live revision.
>
> An item counts as changed in the draft once it has been saved or deleted there. All other items are always as in the current live plan.
>
> - `GET /api/drafts/KEY` answers with `key` and `items`, the changed items, written and sorted as in part 7.
> - `GET /api/drafts/KEY/compare?from=DATE&to=DATE` compares what is on air from the start of the first date to the end of the last. The answer is an ordered array of objects with `start`, `end`, `live` and `draft`, the last two being the show keys on air (`null` for Music). It covers exactly the minutes in which these differ. Neighbouring minutes with the same `live` and the same `draft` form one entry, also across midnight.
> - `POST /api/drafts/KEY/publish` applies all changes to the live plan as one change, answers 200 with a JSON object and closes the draft. If the live versions of changed items now differ from what they were when the draft first changed them, the answer is 409 with these `items`, sorted. If the result would break a rule of parts 1 to 4, the answer is 409 with `items` empty.
> - `DELETE /api/drafts/KEY` closes the draft without applying it: 204.
>
> If changes to the live plan make a draft break a rule of parts 1 to 4, only these three have to work for it: `GET /api/drafts/KEY`, `publish` (which then answers 409) and `DELETE`.

Status: done
Next: (none)

## Acceptance criteria
- (T0: derive these from the goal)

## Tasks
- [x] T0 - Break the goal into small tasks (verify: `true`)
- [x] T1 - server.js skeleton + lib/store.js persistence; GET /api/shows answers []; DATA dir created; error/JSON helpers; first smoke test (verify: `node --test test/server.test.js`)
- [x] T2 - lib/dates.js: parse/validate date, time, moment, day names; format + day arithmetic helpers; first tests (verify: `node --test test/dates.test.js`)
- [x] T3 - lib/validate.js: KEY regex; validateShow/validateSlot/validateSpecial with defaults and range rules; first tests (verify: `node --test test/validate.test.js`)
- [x] T4 - shows CRUD: PUT/GET/GET-list/DELETE /api/shows; 400/404; DELETE 409 when show used by a slot; sort by key (verify: `node --test test/shows.test.js`)
- [x] T5 - slots CRUD: PUT/GET/GET-list/DELETE /api/slots; show-exists 400; field rules; DELETE 409 when used by a slot (verify: `node --test test/slots.test.js`)
- [x] T6 - specials CRUD + skip field: specials PUT/GET/DELETE (rank default 1, minutes 10-1440); delete-409 checks cover specials (verify: `node --test test/specials.test.js`)
- [x] T7 - lib/schedule.js: expand one slot/special to broadcast start moments in a date range (first weekday on/after from, every N weeks, until, skip, past midnight) (verify: `node --test test/schedule.test.js`)
- [x] T8 - day entries + GET /api/day/DATE: merge broadcasts into ordered gap-free entries clipped at midnight, Music gaps, title; example test (verify: `node --test test/day.test.js`)
- [x] T9 - clashes: lib/clash.js first shared minute between two slots' periodic broadcasts; slot PUT 409 {with, at}, earliest other; boundary start-at-end ok; example test (verify: `node --test test/clash.test.js`)
- [x] T10 - day resolution with specials: priority special>slot, rank/later-start/key order, interruption continuation, <10-min fragments become Music, across midnight; example test (verify: `node --test test/day-specials.test.js`)
- [x] T11 - lib/import.js parser: lines/comments/space trimming, show KEY: TITLE / HOST, from/until scope, DAYS ranges incl. Sat-Mon wrap, every N, key jazz-mon-2230, per-line errors (pure) (verify: `node --test test/import-parse.test.js`)
- [x] T12 - POST /api/import: apply parsed ops in order against staged plan with validation+clash checks; all-or-nothing; 200 {shows,slots} counts; 400 {error, errors:[{line,error}]}; bad from keeps last good scope (verify: `node --test test/import.test.js`)
- [x] T13 - history basics: rev counter on every successful change, X-Rev on every /api answer, plan snapshots, GET items/day ?rev=N, 400 unknown rev (verify: `node --test test/history.test.js`)
- [x] T14 - POST /api/undo/N core: undo change N as new change (new rev), 404 unknown N (verify: `node --test test/undo.test.js`)
- [x] T15 - undo conflict checks: 409 {items} when items saved/deleted by N now differ; 409 {items:[]} when undo breaks rules 1-4 (verify: `node --test test/undo-conflict.test.js`)
- [x] T16 - drafts core: POST/GET/DELETE /api/drafts/KEY (200/409/204, {key,items}); scoped CRUD shows/slots/specials under /api/drafts/KEY/; changed items override live, X-Rev stays live (verify: `node --test test/drafts.test.js`)
- [x] T17 - drafts day + import: scoped GET /api/drafts/KEY/day/DATE and POST /api/drafts/KEY/import against the draft overlay (verify: `node --test test/drafts-scoped.test.js`)
- [x] T18 - GET /api/drafts/KEY/compare?from&to: minute-level live-vs-draft on-air diff, merged neighbouring runs across midnight (verify: `node --test test/drafts-compare.test.js`)
- [x] T19 - POST /api/drafts/KEY/publish: apply all changes as one change; 200; 409 {items} on drift since draft first touched them; 409 {items:[]} on rules 1-4 break; close draft (verify: `node --test test/drafts-publish.test.js`)
- [x] T20 - page GET /day/DATE: UTF-8 HTML table, tr data-start, HH:MM+title+host text, ?now aria-current only on-air row, rel prev/next, escaping (verify: `node --test test/pages-day.test.js`)
- [x] T21 - page GET /shows + form POST: tr data-key rows, form inputs key/title/host, save as PUT, 303 to /shows, 400 with retained form + role=alert (verify: `node --test test/pages-shows.test.js`)
- [x] T22 - goal check: full suite, restart persistence, PORT in 4171-4178, every request <5s, 404>400>409 precedence, every example in the goal run by hand (verify: `npm test`)

## Policy
- One task per session. Target <= 10% of the context window per task, never more than 20%.
- One task: one function, one test group or one fix, ~10-40 minutes. Size the plan to the goal (one function with tests: 2-4 tasks).
- A task's verify runs what it changed: a task that implements code adds a first test of it (a smoke test is enough).
- Tests run in the task that writes them: register new tests with the runner in that same task.
- Checkpoint with `bonsai checkpoint` after each unit of work and before stopping.

## Handoff
- Read ranges: (none)
- Last evidence: (none)
- Open questions: (none)
