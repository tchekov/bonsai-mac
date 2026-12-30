/** The hand-over note: what the owner gets with the dog, and what the next visit starts from. */
import { contactLine } from './contacts.js';
import { longDate, nightsBetween, shortDate } from './dates.js';
import { getDog } from './dogs.js';
import { medicineText } from './feeding.js';
import { count, fields } from './table.js';

/** The lines of the note for a stay that ends today. */
export function handoverNote(state, stay) {
  const dog = getDog(state, stay.dog);
  const nights = count(nightsBetween(stay.arrived, state.today), 'night');
  const lines = [
    ['Stay', `${shortDate(stay.arrived)} to ${shortDate(state.today)}, ${nights}`],
    ['Run', stay.run],
    ['Food', stay.food],
    ['Medicine', medicineText(stay)],
    ['Contact', contactLine(state, dog.contact)],
  ];
  const remarks = dog.remarks.filter((remark) => remark.date >= stay.arrived);
  for (const remark of remarks) lines.push(['Remark', `${remark.text} (${shortDate(remark.date)})`]);
  return [`${dog.name} goes home, ${longDate(state.today)}`, ...fields(lines, '  ')];
}
