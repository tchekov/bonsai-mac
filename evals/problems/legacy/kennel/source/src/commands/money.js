/** Commands about money: bills, payments and the figures of a month. */
import { expectValues, parseArgs, parseChoice } from '../args.js';
import { parseMonth, shortDate } from '../dates.js';
import { getDog } from '../dogs.js';
import { Refusal } from '../errors.js';
import { LETTER_KINDS, letter } from '../letters.js';
import { openAmount, owingList, parseAmount, pay } from '../payments.js';
import { billFor, money } from '../prices.js';
import { monthExport, monthStats } from '../stats.js';
import { staysOf } from '../stays.js';
import { count, fields } from '../table.js';

export const moneyCommands = {
  bill: {
    usage: 'bill DOG',
    help: 'what the stay costs, or the last one if the dog has left',
    run(folder, args) {
      const [name] = expectValues(parseArgs(args).values, 1);
      const dog = getDog(folder.state, name);
      const [stay] = staysOf(folder.state, dog);
      if (!stay) throw new Refusal(`${dog.name} was never here`);
      const bill = billFor(dog, stay);
      const lines = [[`${count(bill.nights, 'night')} at ${money(bill.perNight)}`, money(bill.full)]];
      if (bill.discount > 0) lines.push(['Long stay', `-${money(bill.discount)}`]);
      lines.push(['Total', money(bill.total)]);
      const open = openAmount(folder.state, stay);
      if (stay.paid > 0) lines.push(['Paid', money(stay.paid)], open < 0 ? ['To give back', money(-open)] : ['Open', money(open)]);
      const end = stay.left ?? stay.due;
      return [`${dog.name}, ${shortDate(stay.arrived)} to ${shortDate(end)}`, ...fields(lines, '  ')];
    },
  },

  pay: {
    usage: 'pay DOG AMOUNT',
    help: 'somebody paid, all or a part',
    run(folder, args) {
      const [dog, amount] = expectValues(parseArgs(args).values, 2);
      const stay = folder.record({ do: 'pay', dog, amount: parseAmount(amount) });
      const open = openAmount(folder.state, stay);
      return [open > 0 ? `Thank you. ${money(open)} is still open for ${stay.dog}.` : `Thank you. ${stay.dog} is paid.`];
    },
  },

  owing: {
    usage: 'owing',
    help: 'stays that are over and not paid',
    run(folder, args) {
      expectValues(parseArgs(args).values, 0);
      return owingList(folder.state);
    },
  },

  letter: {
    usage: 'letter booking|vaccination|payment DOG',
    help: 'a letter to the owner',
    run(folder, args) {
      const [kind, dog] = expectValues(parseArgs(args).values, 2);
      return letter(folder.state, parseChoice(kind, LETTER_KINDS), dog);
    },
  },

  stats: {
    usage: 'stats MONTH',
    help: 'arrivals, nights and income of a month, like 2026-09',
    run(folder, args) {
      const [month] = expectValues(parseArgs(args).values, 1);
      return monthStats(folder.state, parseMonth(month));
    },
  },

  export: {
    usage: 'export MONTH',
    help: 'the stays that ended in a month, as CSV',
    run(folder, args) {
      const [month] = expectValues(parseArgs(args).values, 1);
      return monthExport(folder.state, parseMonth(month));
    },
  },
};
