/** Commands for the front desk: dogs that come, move and go, and those that would like to come. */
import { expectValues, parseArgs, parseNumber, parseText } from '../args.js';
import { parseDate, shortDate } from '../dates.js';
import { parseMedicine } from '../feeding.js';
import { handoverNote } from '../handover.js';
import { waitingList } from '../waiting.js';

const RUN = 'the number of a run';

export const deskCommands = {
  arrive: {
    usage: 'arrive DOG RUN DATE [--food TEXT] [--morning MEDICINE] [--evening MEDICINE]',
    help: 'a dog comes and stays until DATE',
    run(folder, args) {
      const { values, options } = parseArgs(args, ['food', 'morning', 'evening']);
      const [dog, run, due] = expectValues(values, 3);
      const event = { do: 'arrive', dog, run: parseNumber(run, RUN), due: parseDate(due) };
      if ('food' in options) event.food = parseText(options.food, 'the food');
      if ('morning' in options) event.morning = parseMedicine(options.morning);
      if ('evening' in options) event.evening = parseMedicine(options.evening);
      const stay = folder.record(event);
      return [`${stay.dog} is in run ${stay.run} until ${shortDate(stay.due)}. Food: ${stay.food}.`];
    },
  },

  depart: {
    usage: 'depart DOG',
    help: 'a dog goes home; prints the hand-over note',
    run(folder, args) {
      const [dog] = expectValues(parseArgs(args).values, 1);
      const stay = folder.record({ do: 'depart', dog });
      return handoverNote(folder.state, stay);
    },
  },

  move: {
    usage: 'move DOG RUN',
    help: 'a dog changes to another run',
    run(folder, args) {
      const [dog, run] = expectValues(parseArgs(args).values, 2);
      const stay = folder.record({ do: 'move', dog, run: parseNumber(run, RUN) });
      return [`${stay.dog} is now in run ${stay.run}.`];
    },
  },

  extend: {
    usage: 'extend DOG DATE',
    help: 'a dog goes home on another day, later or earlier',
    run(folder, args) {
      const [dog, due] = expectValues(parseArgs(args).values, 2);
      const stay = folder.record({ do: 'extend', dog, due: parseDate(due) });
      return [`${stay.dog} now stays until ${shortDate(stay.due)}.`];
    },
  },

  book: {
    usage: 'book DOG FROM TO',
    help: 'keeps a place for a dog from one date to another',
    run(folder, args) {
      const [dog, from, to] = expectValues(parseArgs(args).values, 3);
      const booking = folder.record({ do: 'book', dog, from: parseDate(from), to: parseDate(to) });
      return [`${booking.dog} is booked from ${shortDate(booking.from)} to ${shortDate(booking.to)}.`];
    },
  },

  cancel: {
    usage: 'cancel DOG',
    help: "takes back a dog's booking",
    run(folder, args) {
      const [dog] = expectValues(parseArgs(args).values, 1);
      const booking = folder.record({ do: 'cancel', dog });
      return [`${booking.dog} is no longer booked from ${shortDate(booking.from)}.`];
    },
  },

  wait: {
    usage: 'wait DOG FROM TO',
    help: 'puts a dog on the waiting list if the house is full',
    run(folder, args) {
      const [dog, from, to] = expectValues(parseArgs(args).values, 3);
      const entry = folder.record({ do: 'wait', dog, from: parseDate(from), to: parseDate(to) });
      return [`${entry.dog} is on the waiting list from ${shortDate(entry.from)} to ${shortDate(entry.to)}.`];
    },
  },

  waiting: {
    usage: 'waiting',
    help: 'the waiting list, and who could have a place now',
    run(folder, args) {
      expectValues(parseArgs(args).values, 0);
      return waitingList(folder.state);
    },
  },

  accept: {
    usage: 'accept DOG',
    help: 'turns an entry of the waiting list into a booking',
    run(folder, args) {
      const [dog] = expectValues(parseArgs(args).values, 1);
      const booking = folder.record({ do: 'accept', dog });
      return [`${booking.dog} is booked from ${shortDate(booking.from)} to ${shortDate(booking.to)}.`];
    },
  },

  nowait: {
    usage: 'nowait DOG',
    help: 'takes a dog off the waiting list',
    run(folder, args) {
      const [dog] = expectValues(parseArgs(args).values, 1);
      const entry = folder.record({ do: 'nowait', dog });
      return [`${entry.dog} is no longer on the waiting list.`];
    },
  },
};
