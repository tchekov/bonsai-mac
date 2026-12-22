/** The board at the front desk, and the lists that go with it. */
import { expectedOn } from './bookings.js';
import { contactLine } from './contacts.js';
import { addDays, longDate, shortDate } from './dates.js';
import { departuresOn } from './diary.js';
import { getDog } from './dogs.js';
import { freeRuns, isFree, occupant } from './runs.js';
import { table } from './table.js';

/** Every run and what is in it. */
export function board(state) {
  const rows = state.runs.map((run) => {
    if (isFree(run)) return [run.no, run.size, 'free'];
    if (run.repair !== null) return [run.no, run.size, `repair: ${run.repair}`];
    const stay = occupant(state, run);
    return [run.no, run.size, stay.dog, shortDate(stay.due)];
  });
  return [longDate(state.today), '', ...table(['Run', 'Size', 'Dog', 'Until'], rows)];
}

/** The runs a dog could move into right now. */
export function freeList(state, size = null) {
  const runs = freeRuns(state, size);
  if (runs.length === 0) return [size ? `No ${size} run is free.` : 'No run is free.'];
  return table(['Run', 'Size'], runs.map((run) => [run.no, run.size]));
}

/** Who goes home on a day and hasn't left yet, with the run to fetch the dog from. */
export function dueList(state, date) {
  const stays = departuresOn(state, date);
  if (stays.length === 0) return [`No dogs go home on ${shortDate(date)}.`];
  return table(
    ['Dog', 'Run', 'Medicine', 'Contact'],
    stays.map((stay) => {
      const medicine = stay.medicine.morning || stay.medicine.evening ? 'give back' : '-';
      return [stay.dog, stay.run, medicine, contactLine(state, getDog(state, stay.dog).contact)];
    }),
  );
}

/** Arrivals and departures of the next seven days. */
export function week(state) {
  const names = (list) => list.map((entry) => entry.dog).join(', ') || '-';
  const rows = [];
  for (let i = 0; i < 7; i += 1) {
    const date = addDays(state.today, i);
    rows.push([shortDate(date), names(expectedOn(state, date)), names(departuresOn(state, date))]);
  }
  return table(['Day', 'Expected', 'Going home'], rows);
}
