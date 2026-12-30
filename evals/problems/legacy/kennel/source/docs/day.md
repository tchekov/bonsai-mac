# A day at the kennel

The program keeps the book of one kennel. It always has one day open, called *today*. Today comes from the data and not from the clock of the computer, so it stays the same until somebody closes the day.

## Morning

`sheet morning` prints the feeding sheet. It lists every dog in the house, run by run, with its food and the medicine that goes with the meal. A dog that must not eat is on the sheet too, with `NO FOOD` and the reason. Such a note is for one meal on one date and has no effect on any other.

`due` shows who goes home today and hasn't left yet, with the run to fetch the dog from. `expected` shows who is booked to come. `week` shows both for seven days, by name only.

## During the day

A dog that comes gets a run: `arrive Bella 4 2026-10-11`. The date is the day it goes home. If no food is given, the dog gets what it had at the end of its last stay, or the food of the house the first time.

**Runs.** A run holds one dog. It is taken exactly as long as a dog is staying in it: from the moment the dog arrives or moves in, until it moves out or goes home. A run under repair is neither taken nor free. Large dogs need a large run, small dogs can have either.

`board` shows every run with the dog in it and the day it goes home, `free` only the runs that a dog could go into. Like `sheet` and `due`, they show the situation as it is now, with everything that was entered up to this moment.

**Changes.** `move` puts a dog into another run. `extend` changes the day it goes home, to a later or an earlier one. `food` and `medicine` change what it gets from then on. All of this can be done as often as needed, on any day of the stay.

**Going home.** When a dog is fetched, type `depart` and the name. That ends the stay, frees the run and prints the hand-over note for the owner. The note shows run, food and medicine as they were on the last day, and the remarks that were made during the stay.

## Evening

`sheet evening` prints the second feeding sheet. After that, `close` ends the day:

1. Every dog that was due today and is still in the book is checked out, exactly as with `depart`. In the evening it often happens that a dog has been fetched and nobody typed it in. If a dog is really staying longer, use `extend` before closing.
2. Their hand-over notes are printed, and kept in the folder `handover`.
3. Bookings for today are dropped if the dog didn't come. The program names them.
4. The next day is opened.

A closed day can't be opened again.

## Vaccinations

A dog can only stay as long as its vaccinations are good. `arrive` and `extend` refuse a date after that. `vaccinations` lists the dogs that are here or booked and whose vaccinations end soon.

## Bookings and the waiting list

A booking keeps a place for a dog but not a certain run. It is used up when the dog arrives, or when the dog is still here on the day it begins. The program refuses a booking if the house would be full on one of the nights; runs under repair count as places, because repairs are short. Bookings don't stop `arrive` or `extend`, so look at `week` before you take in a dog that isn't booked. Such a dog can go on the waiting list with `wait`. `waiting` shows which of them could have a place now, and `accept` turns an entry into a booking.

## Money

Small dogs pay £24.00 a night, large dogs £31.00. From seven nights on, the stay is ten percent cheaper. `bill` shows what a stay costs, `pay` enters a payment, and `owing` lists stays that are over and not paid.
