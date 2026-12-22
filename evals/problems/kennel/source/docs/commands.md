# Commands

```
node kennel.js FOLDER COMMAND …
```

Texts with spaces go in quotes. Dates are written `2026-10-07`, months `2026-10`. Upper and lower case don't matter in the names of dogs.

| Exit code | Meaning |
|---|---|
| 0 | done |
| 1 | refused, because a rule of the kennel is against it; nothing was changed |
| 2 | typed wrong; nothing was changed |
| 3 | the data can't be read |

The reason for a refusal goes to standard error.

## Front desk

| Command | |
|---|---|
| `arrive DOG RUN DATE` | a dog comes and stays until DATE; options `--food TEXT`, `--morning MEDICINE`, `--evening MEDICINE` |
| `depart DOG` | a dog goes home; prints the hand-over note |
| `move DOG RUN` | a dog changes to another run |
| `extend DOG DATE` | a dog goes home on another day, later or earlier |
| `book DOG FROM TO` | keeps a place for a dog |
| `cancel DOG` | takes back a booking |
| `wait DOG FROM TO` | puts a dog on the waiting list if the house is full |
| `waiting` | the waiting list |
| `accept DOG` | turns an entry of the waiting list into a booking |
| `nowait DOG` | takes a dog off the waiting list |

## Looking after the dogs

| Command | |
|---|---|
| `sheet morning` or `sheet evening` | today's feeding sheet |
| `food DOG TEXT` | changes what a dog gets, for both meals |
| `medicine DOG morning TEXT` | medicine with the morning meal; `evening` for the other one, `none` as the text ends it |
| `nofood DOG DATE morning REASON` | a dog must not have this one meal; the reason can be left out |
| `remark DOG TEXT` | writes something on a dog's card |
| `weigh DOG KILOS` | writes down what a dog weighs today |
| `weights` | the dogs that were weighed during their stay, with a mark for those that lost too much |

## Lists

| Command | |
|---|---|
| `board` | every run and the dog in it |
| `free`, `free small`, `free large` | the runs that are free |
| `due`, `due DATE` | the dogs that go home |
| `expected`, `expected DATE` | the dogs that are booked to come |
| `week` | who comes and goes in the next seven days |
| `dog DOG` | a dog's card |
| `history DOG` | a dog's earlier stays |
| `find WORD` | looks in names, breeds, remarks and phone numbers |

## Card index

| Command | |
|---|---|
| `contact NAME PHONE` | a new contact, or a new phone number |
| `newdog NAME small BREED CONTACT DATE` | a card for a new dog, `small` or `large`; its vaccinations are good until DATE |
| `vaccinated DOG DATE` | new vaccinations |
| `vaccinations`, `vaccinations DAYS` | vaccinations that end in the next 30, or DAYS, days |

## Money

| Command | |
|---|---|
| `bill DOG` | what the stay costs, or the last one if the dog has left |
| `pay DOG AMOUNT` | somebody paid, all or a part |
| `owing` | stays that are over and not paid |
| `letter booking DOG` | a letter to the owner; also `vaccination` and `payment` |
| `stats MONTH` | arrivals, nights and income |
| `export MONTH` | the stays that ended in a month, as CSV |

## House

| Command | |
|---|---|
| `repair RUN REASON` | closes an empty run |
| `ready RUN` | the run can be used again |
| `log TEXT`, `logbook`, `logbook DATE` | the log book |
| `shift NAME DATE early`, `noshift NAME DATE early` | who works when; the other shift is `late` |
| `roster` | the next seven days |
| `close` | ends the day and opens the next one |

`init DATE SMALL LARGE` makes a new data folder with that many small and large runs.
