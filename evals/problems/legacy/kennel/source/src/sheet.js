/**
 * The feeding sheet. It goes from run to run, so that whoever carries the bowls can work
 * through it from the first door to the last.
 */
import { longDate } from './dates.js';
import { mealText } from './feeding.js';
import { occupant } from './runs.js';
import { count, table } from './table.js';

const TITLES = { morning: 'Morning feeding', evening: 'Evening feeding' };

export function feedingSheet(state, meal) {
  const rows = [];
  for (const run of state.runs) {
    const stay = occupant(state, run);
    if (!stay || stay.left !== null) continue;
    rows.push([run.no, stay.dog, mealText(stay, state.today, meal), stay.medicine[meal] ?? '-']);
  }
  const title = `${TITLES[meal]}, ${longDate(state.today)}`;
  if (rows.length === 0) return [title, '', 'No dogs in the house.'];
  return [title, '', ...table(['Run', 'Dog', 'Food', 'Medicine'], rows), '', count(rows.length, 'dog')];
}
