/**
 * Dates are strings like '2026-10-07' everywhere in the program. They sort correctly,
 * and nothing depends on the time zone of the computer.
 */
import { UsageError } from './errors.js';

const DAY = 24 * 60 * 60 * 1000;
const WEEKDAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const MONTHS = [
  'January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December',
];

const toTime = (date) => Date.parse(`${date}T00:00:00Z`);
const toDate = (time) => new Date(time).toISOString().slice(0, 10);

export function isDate(text) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(text)) return false;
  const time = toTime(text);
  return !Number.isNaN(time) && toDate(time) === text;
}

/** The date in `text`, or a usage error that names it. */
export function parseDate(text) {
  if (!isDate(text)) throw new UsageError(`"${text}" is not a date like 2026-10-07`);
  return text;
}

/** A month like '2026-09'. */
export function parseMonth(text) {
  if (!isDate(`${text}-01`)) throw new UsageError(`"${text}" is not a month like 2026-09`);
  return text;
}

export function addDays(date, days) {
  return toDate(toTime(date) + days * DAY);
}

/** Nights between two dates: 1 from one day to the next. */
export function nightsBetween(from, to) {
  return Math.round((toTime(to) - toTime(from)) / DAY);
}

/** The first day of the month after `month`. */
export function nextMonth(month) {
  const [year, number] = month.split('-').map(Number);
  return number === 12 ? `${year + 1}-01-01` : `${year}-${String(number + 1).padStart(2, '0')}-01`;
}

/** 'Wednesday 7 October 2026' */
export function longDate(date) {
  const day = new Date(toTime(date));
  return `${WEEKDAYS[day.getUTCDay()]} ${day.getUTCDate()} ${MONTHS[day.getUTCMonth()]} ${day.getUTCFullYear()}`;
}

/** 'Wed 7 Oct' */
export function shortDate(date) {
  const day = new Date(toTime(date));
  return `${WEEKDAYS[day.getUTCDay()].slice(0, 3)} ${day.getUTCDate()} ${MONTHS[day.getUTCMonth()].slice(0, 3)}`;
}

/** 'September 2026' */
export function monthName(month) {
  const [year, number] = month.split('-').map(Number);
  return `${MONTHS[number - 1]} ${year}`;
}
