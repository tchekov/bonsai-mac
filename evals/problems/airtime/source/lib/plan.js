// The plan: shows and slots, the rules for saving them, and what is on air on a day.

import { DAY, WEEKDAYS, formatMoment, parseDate, parseTime, weekday } from './dates.js';

export class Refusal extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

const invalid = (message) => new Refusal(400, message);

const byKey = (a, b) => (a.key < b.key ? -1 : a.key > b.key ? 1 : 0);

/** All items of a kind ("shows"), sorted by key. */
export const items = (plan, kind) => Object.values(plan[kind]).sort(byKey);

function whole(value, low, high, field) {
  if (!Number.isInteger(value) || value < low || value > high) {
    throw invalid(`${field} must be a whole number from ${low} to ${high}`);
  }
}

function valid(value, parse, field) {
  if (parse(value) === null) throw invalid(`${field} is not valid`);
}

const READ = {
  shows(plan, key, { title, host = '' }) {
    if (typeof title !== 'string') throw invalid('title must be a text');
    const trimmed = title.replace(/^ +| +$/g, '');
    if (trimmed.length < 1 || trimmed.length > 60) throw invalid('title must have 1 to 60 characters');
    if (typeof host !== 'string') throw invalid('host must be a text');
    return { key, title: trimmed, host };
  },
  slots(plan, key, { show, day, start, minutes, from, until = null, every = 1 }) {
    if (typeof show !== 'string' || !Object.hasOwn(plan.shows, show)) throw invalid('show is not the key of a show');
    if (!WEEKDAYS.includes(day)) throw invalid('day must be one of Mon, Tue, Wed, Thu, Fri, Sat, Sun');
    valid(start, parseTime, 'start');
    whole(minutes, 10, 720, 'minutes');
    valid(from, parseDate, 'from');
    if (until !== null) {
      valid(until, parseDate, 'until');
      if (until < from) throw invalid('until is before from');
    }
    whole(every, 1, 4, 'every');
    return { key, show, day, start, minutes, from, until, every };
  },
};

/** Save an item from a request and return it. */
export function save(plan, kind, key, body) {
  if (!/^[a-z0-9-]+$/.test(key)) throw invalid('a key is made of a-z, 0-9 and -');
  if (body === null || typeof body !== 'object' || Array.isArray(body)) throw invalid('a JSON object is needed');
  const item = READ[kind](plan, key, body);
  plan[kind][key] = item;
  return item;
}

export function find(plan, kind, key) {
  if (!Object.hasOwn(plan[kind], key)) throw new Refusal(404, `there is no ${key} in ${kind}`);
  return plan[kind][key];
}

export function remove(plan, kind, key) {
  find(plan, kind, key);
  if (kind === 'shows' && items(plan, 'slots').some((slot) => slot.show === key)) {
    throw new Refusal(409, `show ${key} is still used`);
  }
  delete plan[kind][key];
}

/** The broadcasts of a slot that are on air at some time between two moments. */
function broadcasts(slot, begin, end) {
  const from = parseDate(slot.from);
  const first = from + ((WEEKDAYS.indexOf(slot.day) - weekday(from) + 7) % 7) * DAY + parseTime(slot.start);
  const last = slot.until === null ? Infinity : parseDate(slot.until) + DAY - 1;
  const step = slot.every * 7 * DAY;
  const found = [];
  let start = first + Math.max(0, Math.floor((begin - slot.minutes - first) / step)) * step;
  for (; start < end && start <= last; start += step) {
    if (start + slot.minutes > begin) found.push({ start, end: start + slot.minutes, slot });
  }
  return found;
}

/** The entries of one day, from 00:00 to 24:00. */
export function dayEntries(plan, date) {
  const [begin, end] = [date, date + DAY];
  const entries = [];
  const add = (from, to, slot) => entries.push({
    start: formatMoment(from),
    end: formatMoment(to),
    show: slot ? slot.show : null,
    title: slot ? plan.shows[slot.show].title : 'Music',
    by: slot ? `slot:${slot.key}` : null,
  });
  let at = begin;
  const all = items(plan, 'slots').flatMap((slot) => broadcasts(slot, begin, end)).sort((a, b) => a.start - b.start);
  for (const broadcast of all) {
    if (broadcast.start > at) add(at, broadcast.start, null);
    const [from, to] = [Math.max(broadcast.start, at), Math.min(broadcast.end, end)];
    if (to > from) add(from, to, broadcast.slot);
    at = Math.max(at, to);
  }
  if (at < end) add(at, end, null);
  return entries;
}
