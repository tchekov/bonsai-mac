# The data folder

| File | Content |
|---|---|
| `snapshot.json` | everything as it was when today was opened |
| `journal.jsonl` | what was entered today, one event per line |
| `handover/DATE.txt` | the hand-over notes of the dogs that were checked out when that day was closed |

Every command reads the snapshot, carries out the events of the journal and then does its own work. A command that changes something adds one line to the journal. `close` writes a new snapshot and empties the journal, so everything before today is only in the snapshot, as it was at the end: there is no record of single changes on earlier days.

A copy of `snapshot.json` and `journal.jsonl` is a complete backup; the notes in `handover` are only kept for reading.

## snapshot.json

| Field | Content |
|---|---|
| `format` | 3 |
| `today` | the open day |
| `nextStay`, `nextBooking` | the next numbers |
| `runs` | number, size, the number of the stay in it, and the reason if it is under repair |
| `departures` | for each day to come, the stays that end on it |
| `bookings`, `waiting` | bookings and the waiting list |
| `roster`, `log` | shifts from today on, and the log book of the last 60 days |
| `contacts` | name and phone number |
| `dogs` | the card index |
| `stays` | every stay since the program is in use; `left` is empty (`null`) while the dog is here |

Amounts are in pence, weights in grams.
