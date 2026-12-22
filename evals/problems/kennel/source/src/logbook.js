/** The log book: things worth telling the next shift that don't belong to one dog. */
import { addDays, longDate } from './dates.js';

const KEEP_DAYS = 60;

export function writeLog(state, { text }) {
  const entry = { date: state.today, text };
  state.log.push(entry);
  return entry;
}

/** Old entries go when a day is closed; nobody looks at them again. */
export function trimLog(state) {
  const oldest = addDays(state.today, -KEEP_DAYS);
  state.log = state.log.filter((entry) => entry.date >= oldest);
}

export function logPage(state, date) {
  const entries = state.log.filter((entry) => entry.date === date);
  if (entries.length === 0) return [`Nothing in the log book for ${longDate(date)}.`];
  return [longDate(date), ...entries.map((entry) => `  - ${entry.text}`)];
}
