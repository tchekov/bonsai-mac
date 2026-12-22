/**
 * Dogs that are announced but not here yet. A booking promises a place, not a certain run.
 */
import { addDays, shortDate } from './dates.js';
import { getDog } from './dogs.js';
import { Refusal } from './errors.js';
import { findOpenStay, openStays } from './stays.js';
import { table } from './table.js';

export function addBooking(state, { dog: name, from, to }) {
  const dog = getDog(state, name);
  if (from <= state.today) throw new Refusal('a booking starts tomorrow at the earliest');
  if (to <= from) throw new Refusal('a booking is for at least one night');
  const earlier = state.bookings.find((booking) => booking.dog === dog.name);
  if (earlier) throw new Refusal(`${dog.name} is already booked from ${earlier.from} to ${earlier.to}`);
  const stay = findOpenStay(state, dog);
  if (stay && stay.due > from) throw new Refusal(`${dog.name} is here until ${stay.due}`);
  const full = firstFullNight(state, dog.size, from, to);
  if (full) throw new Refusal(`there is no place for a ${dog.size} dog on ${shortDate(full)}`);
  const booking = { no: state.nextBooking, dog: dog.name, from, to };
  state.nextBooking += 1;
  state.bookings.push(booking);
  return booking;
}

export function cancelBooking(state, { dog: name }) {
  const dog = getDog(state, name);
  const booking = state.bookings.find((candidate) => candidate.dog === dog.name);
  if (!booking) throw new Refusal(`${dog.name} is not booked`);
  removeBooking(state, booking);
  return booking;
}

/** A dog that stays until `until` doesn't need a booking that begins before that any more. */
export function useBooking(state, dog, until) {
  const booking = state.bookings.find((candidate) => candidate.dog === dog.name && candidate.from < until);
  if (booking) removeBooking(state, booking);
}

/** Takes the bookings of dogs that should have come by today off the list and returns them. */
export function missedBookings(state) {
  const missed = state.bookings.filter((booking) => booking.from <= state.today);
  for (const booking of missed) removeBooking(state, booking);
  return missed;
}

function removeBooking(state, booking) {
  state.bookings = state.bookings.filter((other) => other !== booking);
}

/** Bookings that begin on `date`. */
export function expectedOn(state, date) {
  return state.bookings.filter((booking) => booking.from === date);
}

/**
 * The first night without a place for one more dog, or null. A small dog can sleep in a
 * large run, a large dog only in a large one.
 */
export function firstFullNight(state, size, from, to) {
  const nights = [
    ...openStays(state).map((stay) => ({ dog: stay.dog, from: stay.arrived, to: stay.due })),
    ...state.bookings,
  ];
  const large = state.runs.filter((run) => run.size === 'large').length;
  for (let night = from; night < to; night = addDays(night, 1)) {
    const sleeping = nights.filter((entry) => entry.from <= night && night < entry.to);
    const largeDogs = sleeping.filter((entry) => state.dogs.get(entry.dog).size === 'large').length;
    if (sleeping.length >= state.runs.length || (size === 'large' && largeDogs >= large)) return night;
  }
  return null;
}

export function expectedList(state, date) {
  const bookings = expectedOn(state, date);
  if (bookings.length === 0) return [`No dogs are expected on ${shortDate(date)}.`];
  return table(
    ['Dog', 'Size', 'Until', 'Contact', 'Phone'],
    bookings.map((booking) => {
      const dog = state.dogs.get(booking.dog);
      const contact = state.contacts.get(dog.contact);
      return [dog.name, dog.size, shortDate(booking.to), contact.name, contact.phone];
    }),
  );
}
