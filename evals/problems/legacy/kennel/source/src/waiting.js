/**
 * The waiting list, for the weeks when the house is full. An entry is { dog, from, to, since }.
 * Nothing happens by itself: the desk looks at the list and calls the owner.
 */
import { addBooking, firstFullNight } from './bookings.js';
import { shortDate } from './dates.js';
import { getDog } from './dogs.js';
import { Refusal } from './errors.js';
import { table } from './table.js';

export function addToWaiting(state, { dog: name, from, to }) {
  const dog = getDog(state, name);
  if (from <= state.today || to <= from) throw new Refusal('those dates are not possible');
  if (state.waiting.some((entry) => entry.dog === dog.name)) throw new Refusal(`${dog.name} is already on the list`);
  if (!firstFullNight(state, dog.size, from, to)) {
    throw new Refusal(`there is a place for ${dog.name}; book it`);
  }
  const entry = { dog: dog.name, from, to, since: state.today };
  state.waiting.push(entry);
  return entry;
}

export function removeFromWaiting(state, { dog: name }) {
  const dog = getDog(state, name);
  const entry = state.waiting.find((candidate) => candidate.dog === dog.name);
  if (!entry) throw new Refusal(`${dog.name} is not on the waiting list`);
  state.waiting = state.waiting.filter((other) => other !== entry);
  return entry;
}

/** The owner said yes: the entry becomes a booking. */
export function bookFromWaiting(state, { dog: name }) {
  const entry = removeFromWaiting(state, { dog: name });
  return addBooking(state, entry);
}

/** Entries whose first day has come are of no use any more. */
export function trimWaiting(state) {
  state.waiting = state.waiting.filter((entry) => entry.from > state.today);
}

export function waitingList(state) {
  if (state.waiting.length === 0) return ['Nobody is waiting.'];
  const rows = state.waiting.map((entry) => {
    const dog = getDog(state, entry.dog);
    const full = firstFullNight(state, dog.size, entry.from, entry.to);
    const contact = state.contacts.get(dog.contact);
    const now = full ? `full on ${shortDate(full)}` : 'there is a place';
    return [dog.name, dog.size, shortDate(entry.from), shortDate(entry.to), now, contact.name, contact.phone];
  });
  return table(['Dog', 'Size', 'From', 'To', 'Now', 'Contact', 'Phone'], rows);
}
