/**
 * Everything the program knows, as one object:
 *
 *   today        the day that is open, '2026-10-07'
 *   runs         [{ no, size, stay, repair }], in order; `stay` is the number of the stay in it
 *   contacts     Map of name → { name, phone }
 *   dogs         Map of name → the dog's card (dogs.js)
 *   stays        Map of number → stay (stays.js), those that ended included
 *   departures   Map of date → the stays that end on it (diary.js)
 *   bookings     [{ no, dog, from, to }], those still to come
 *   waiting      [{ dog, from, to, since }], dogs we had no place for
 *   roster       [{ date, shift, name }], who works when
 *   log          [{ date, text }], the log book
 *   nextStay, nextBooking   the next free numbers
 */
export const SIZES = ['small', 'large'];

/** A new kennel: the small runs come first, then the large ones. */
export function newState(today, small, large) {
  const runs = [];
  for (let no = 1; no <= small + large; no += 1) {
    runs.push({ no, size: no <= small ? 'small' : 'large', stay: null, repair: null });
  }
  return {
    today,
    runs,
    contacts: new Map(),
    dogs: new Map(),
    stays: new Map(),
    departures: new Map(),
    bookings: [],
    waiting: [],
    roster: [],
    log: [],
    nextStay: 1,
    nextBooking: 1,
  };
}
