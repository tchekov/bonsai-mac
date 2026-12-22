/** Who works when. There are two shifts a day; an entry is { date, shift, name }. */
import { addDays, shortDate } from './dates.js';
import { Refusal } from './errors.js';
import { table } from './table.js';

export const SHIFTS = ['early', 'late'];

const PER_SHIFT = 3;

const inShift = (state, date, shift) =>
  state.roster.filter((entry) => entry.date === date && entry.shift === shift);

export function addShift(state, { name, date, shift }) {
  if (date < state.today) throw new Refusal(`${date} is already over`);
  const team = inShift(state, date, shift);
  if (team.some((entry) => entry.name === name)) throw new Refusal(`${name} already works then`);
  if (team.length >= PER_SHIFT) throw new Refusal(`there are already ${PER_SHIFT} people on that shift`);
  const entry = { date, shift, name };
  state.roster.push(entry);
  return entry;
}

export function removeShift(state, { name, date, shift }) {
  const entry = inShift(state, date, shift).find((candidate) => candidate.name === name);
  if (!entry) throw new Refusal(`${name} doesn't work then`);
  state.roster = state.roster.filter((other) => other !== entry);
  return entry;
}

/** Shifts that are over leave the roster when a day is closed. */
export function trimRoster(state) {
  state.roster = state.roster.filter((entry) => entry.date >= state.today);
}

/** The next seven days, with the shifts nobody has taken yet. */
export function rosterWeek(state) {
  const rows = [];
  for (let i = 0; i < 7; i += 1) {
    const date = addDays(state.today, i);
    const names = SHIFTS.map((shift) => inShift(state, date, shift).map((entry) => entry.name).join(', ') || 'nobody yet');
    rows.push([shortDate(date), ...names]);
  }
  return table(['Day', 'Early', 'Late'], rows);
}
