/** Everything about one dog on one page. */
import { getContact } from './contacts.js';
import { shortDate } from './dates.js';
import { dogsOf, getDog } from './dogs.js';
import { medicineText } from './feeding.js';
import { findOpenStay, staysOf } from './stays.js';
import { fields, table } from './table.js';
import { kilos } from './weights.js';

const HISTORY = 10;

export function dogCard(state, name) {
  const dog = getDog(state, name);
  const contact = getContact(state, dog.contact);
  const others = dogsOf(state, contact.name).filter((other) => other !== dog);
  const lines = [
    ['Breed', `${dog.breed}, ${dog.size}`],
    ['Contact', `${contact.name}, ${contact.phone}`],
    ['Vaccinated', `until ${dog.vaccinated}`],
  ];
  if (others.length > 0) lines.push(['Same contact', others.map((other) => other.name).join(', ')]);
  const booking = state.bookings.find((candidate) => candidate.dog === dog.name);
  if (booking) lines.push(['Booked', `${booking.from} to ${booking.to}`]);
  lines.push(...stayLines(state, findOpenStay(state, dog)));
  const weight = dog.weights.at(-1);
  if (weight) lines.push(['Weight', `${kilos(weight.grams)} on ${weight.date}`]);
  for (const remark of dog.remarks.slice(-HISTORY)) lines.push(['Remark', `${remark.date}: ${remark.text}`]);
  return [dog.name, ...fields(lines, '  ')];
}

function stayLines(state, stay) {
  if (!stay) return [['Here', 'no']];
  const lines = [
    ['Here', `in run ${stay.run}, ${shortDate(stay.arrived)} to ${shortDate(stay.due)}`],
    ['Food', stay.food],
    ['Medicine', medicineText(stay)],
  ];
  const upcoming = stay.noFood.filter((note) => note.date >= state.today);
  for (const { date, meal, reason } of upcoming) {
    lines.push(['No food', `${shortDate(date)}, ${meal}${reason ? ` (${reason})` : ''}`]);
  }
  return lines;
}

/** Earlier stays, the latest first. */
export function historyOf(state, name) {
  const dog = getDog(state, name);
  const stays = staysOf(state, dog).filter((stay) => stay.left !== null);
  if (stays.length === 0) return [`${dog.name} has no earlier stays.`];
  return table(
    ['Stay', 'From', 'To', 'Run', 'Food'],
    stays.slice(0, HISTORY).map((stay) => [stay.no, stay.arrived, stay.left, stay.run, stay.food]),
  );
}
