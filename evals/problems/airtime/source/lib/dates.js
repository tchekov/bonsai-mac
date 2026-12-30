// Dates and moments. Inside the program a moment is a number: minutes since 1970-01-01T00:00.
// Every day has 24 hours, so UTC does the arithmetic and no time zone is ever involved.

export const DAY = 24 * 60;
export const WEEKDAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];

/** Minutes for `2026-01-05`, or null if there is no such date. */
export function parseDate(text) {
  if (typeof text !== 'string' || !/^\d{4}-\d\d-\d\d$/.test(text)) return null;
  const ms = Date.parse(`${text}T00:00:00Z`);
  if (Number.isNaN(ms) || new Date(ms).toISOString().slice(0, 10) !== text) return null;
  return ms / 60000;
}

/** Minutes after midnight for `18:30`, or null. */
export function parseTime(text) {
  if (typeof text !== 'string' || !/^([01]\d|2[0-3]):[0-5]\d$/.test(text)) return null;
  return Number(text.slice(0, 2)) * 60 + Number(text.slice(3));
}

/** Minutes for `2026-01-05T18:30`, or null. */
export function parseMoment(text) {
  if (typeof text !== 'string' || text[10] !== 'T') return null;
  const date = parseDate(text.slice(0, 10));
  const time = parseTime(text.slice(11));
  return date === null || time === null ? null : date + time;
}

export const formatMoment = (minutes) => new Date(minutes * 60000).toISOString().slice(0, 16);
export const formatDate = (minutes) => formatMoment(minutes).slice(0, 10);

/** 0 for Monday to 6 for Sunday; 1970-01-01 was a Thursday. */
export const weekday = (date) => (((date / DAY + 3) % 7) + 7) % 7;
