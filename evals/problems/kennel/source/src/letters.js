/**
 * Letters to the owners, ready to copy into an e-mail. The words are the kennel's, so
 * change them here and nowhere else.
 */
import { longDate, nightsBetween } from './dates.js';
import { getDog } from './dogs.js';
import { Refusal } from './errors.js';
import { openAmount } from './payments.js';
import { billFor, money } from './prices.js';
import { staysOf } from './stays.js';
import { count } from './table.js';

const GREETING = 'With kind regards,\nYour kennel';

/** Confirms a booking and says what to bring. */
function bookingLetter(state, dog) {
  const booking = state.bookings.find((candidate) => candidate.dog === dog.name);
  if (!booking) throw new Refusal(`${dog.name} is not booked`);
  const nights = nightsBetween(booking.from, booking.to);
  const price = billFor(dog, { arrived: booking.from, due: booking.to, left: null });
  const lines = [
    `we have kept a place for ${dog.name} from ${longDate(booking.from)} to ${longDate(booking.to)}.`,
    `That is ${count(nights, 'night')} and will come to ${money(price.total)}.`,
    '',
    'Please bring the vaccination card, the food for the first evening and, if there is any,',
    'the medicine with a note of how much and when. Dogs can arrive between 9 and 11 in the',
    'morning and between 4 and 6 in the afternoon.',
  ];
  if (dog.vaccinated < booking.to) {
    lines.push('', `${dog.name}'s vaccinations end on ${longDate(dog.vaccinated)}, before the end of the stay.`);
    lines.push('Without new ones we can not take the dog in.');
  }
  return lines;
}

/** Asks for new vaccinations. */
function vaccinationLetter(state, dog) {
  const over = dog.vaccinated < state.today;
  return [
    `${dog.name}'s vaccinations ${over ? 'ended' : 'end'} on ${longDate(dog.vaccinated)}.`,
    `We would be glad to see ${dog.name} again, but we need valid vaccinations for the whole stay.`,
    'A photo of the new entry in the vaccination card is enough.',
  ];
}

/** Reminds of a stay that isn't paid. */
function paymentLetter(state, dog) {
  const stay = staysOf(state, dog).findLast((candidate) => candidate.left !== null && openAmount(state, candidate) > 0);
  if (!stay) throw new Refusal(`nothing is open for ${dog.name}`);
  const total = billFor(dog, stay).total;
  const lines = [`${dog.name} was with us from ${longDate(stay.arrived)} to ${longDate(stay.left)}.`];
  if (stay.paid > 0) {
    lines.push(`Of ${money(total)} we have received ${money(stay.paid)}, so ${money(openAmount(state, stay))} is still open.`);
  } else {
    lines.push(`The bill of ${money(total)} is still open.`);
  }
  lines.push('If you have paid in the last few days, please forget about this letter.');
  return lines;
}

const LETTERS = { booking: bookingLetter, vaccination: vaccinationLetter, payment: paymentLetter };

export const LETTER_KINDS = Object.keys(LETTERS);

export function letter(state, kind, name) {
  const dog = getDog(state, name);
  return [`Dear ${dog.contact},`, '', ...LETTERS[kind](state, dog), '', GREETING];
}
