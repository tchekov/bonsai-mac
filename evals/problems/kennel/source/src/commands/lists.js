/** Commands that only show something. */
import { expectValues, parseArgs, parseChoice } from '../args.js';
import { board, dueList, freeList, week } from '../board.js';
import { expectedList } from '../bookings.js';
import { dogCard, historyOf } from '../cards.js';
import { parseDate } from '../dates.js';
import { search } from '../search.js';
import { SIZES } from '../state.js';

export const listCommands = {
  board: {
    usage: 'board',
    help: 'every run and the dog in it',
    run(folder, args) {
      expectValues(parseArgs(args).values, 0);
      return board(folder.state);
    },
  },

  free: {
    usage: 'free [small|large]',
    help: 'the runs that are free',
    run(folder, args) {
      const [size] = expectValues(parseArgs(args).values, 0, 1);
      return freeList(folder.state, size === undefined ? null : parseChoice(size, SIZES));
    },
  },

  due: {
    usage: 'due [DATE]',
    help: 'the dogs that go home, today or on DATE',
    run(folder, args) {
      const [date] = expectValues(parseArgs(args).values, 0, 1);
      return dueList(folder.state, date === undefined ? folder.state.today : parseDate(date));
    },
  },

  expected: {
    usage: 'expected [DATE]',
    help: 'the dogs that are booked to come, today or on DATE',
    run(folder, args) {
      const [date] = expectValues(parseArgs(args).values, 0, 1);
      return expectedList(folder.state, date === undefined ? folder.state.today : parseDate(date));
    },
  },

  week: {
    usage: 'week',
    help: 'who comes and who goes in the next seven days',
    run(folder, args) {
      expectValues(parseArgs(args).values, 0);
      return week(folder.state);
    },
  },

  dog: {
    usage: 'dog DOG',
    help: "a dog's card",
    run(folder, args) {
      const [name] = expectValues(parseArgs(args).values, 1);
      return dogCard(folder.state, name);
    },
  },

  history: {
    usage: 'history DOG',
    help: "a dog's earlier stays",
    run(folder, args) {
      const [name] = expectValues(parseArgs(args).values, 1);
      return historyOf(folder.state, name);
    },
  },

  find: {
    usage: 'find WORD',
    help: 'looks for a word in names, breeds, remarks and phone numbers',
    run(folder, args) {
      const [word] = expectValues(parseArgs(args).values, 1);
      return search(folder.state, word);
    },
  },
};
