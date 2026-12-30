/** Commands that have to do with the house and the people who work there. */
import { expectValues, parseArgs, parseChoice, parseNumber, parseText } from '../args.js';
import { longDate, parseDate, shortDate } from '../dates.js';
import { logPage } from '../logbook.js';
import { rosterWeek, SHIFTS } from '../roster.js';
import { count } from '../table.js';

const RUN = 'the number of a run';

function shiftEvent(name, args) {
  const [person, date, shift] = expectValues(parseArgs(args).values, 3);
  return { do: name, name: parseText(person, 'the name'), date: parseDate(date), shift: parseChoice(shift, SHIFTS) };
}

export const houseCommands = {
  repair: {
    usage: 'repair RUN REASON',
    help: 'closes an empty run for repairs',
    run(folder, args) {
      const [no, reason] = expectValues(parseArgs(args).values, 2);
      const run = folder.record({ do: 'repair', run: parseNumber(no, RUN), reason: parseText(reason, 'the reason') });
      return [`Run ${run.no} is under repair: ${run.repair}.`];
    },
  },

  ready: {
    usage: 'ready RUN',
    help: 'a run can be used again',
    run(folder, args) {
      const [no] = expectValues(parseArgs(args).values, 1);
      const run = folder.record({ do: 'ready', run: parseNumber(no, RUN) });
      return [`Run ${run.no} can be used again.`];
    },
  },

  log: {
    usage: 'log TEXT',
    help: 'writes something into the log book',
    run(folder, args) {
      const [text] = expectValues(parseArgs(args).values, 1);
      folder.record({ do: 'log', text: parseText(text, 'the text') });
      return ['Written into the log book.'];
    },
  },

  logbook: {
    usage: 'logbook [DATE]',
    help: 'what is in the log book for today or DATE',
    run(folder, args) {
      const [date] = expectValues(parseArgs(args).values, 0, 1);
      return logPage(folder.state, date === undefined ? folder.state.today : parseDate(date));
    },
  },

  shift: {
    usage: 'shift NAME DATE early|late',
    help: 'somebody works on that day',
    run(folder, args) {
      const { name, date, shift } = folder.record(shiftEvent('shift', args));
      return [`${name} works on ${shortDate(date)}, ${shift}.`];
    },
  },

  noshift: {
    usage: 'noshift NAME DATE early|late',
    help: 'somebody does not work on that day after all',
    run(folder, args) {
      const { name, date, shift } = folder.record(shiftEvent('noshift', args));
      return [`${name} no longer works on ${shortDate(date)}, ${shift}.`];
    },
  },

  roster: {
    usage: 'roster',
    help: 'who works in the next seven days',
    run(folder, args) {
      expectValues(parseArgs(args).values, 0);
      return rosterWeek(folder.state);
    },
  },

  close: {
    usage: 'close',
    help: 'ends the day and opens the next one',
    run(folder, args) {
      expectValues(parseArgs(args).values, 0);
      const { closed, opened, notes, missed } = folder.close();
      const lines = [`${longDate(closed)} is closed.`];
      for (const booking of missed) lines.push(`${booking.dog} was booked but did not come.`);
      if (notes.length > 0) lines.push(`Checked out: ${count(notes.length, 'dog')}. Hand-over notes:`);
      for (const note of notes) lines.push('', ...note);
      lines.push('', `Today is now ${longDate(opened)}.`);
      return lines;
    },
  },
};
