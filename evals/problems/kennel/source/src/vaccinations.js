/** No dog stays with us without valid vaccinations. */
import { addDays, shortDate } from './dates.js';
import { Refusal } from './errors.js';
import { openStays } from './stays.js';
import { table } from './table.js';

export function requireVaccinated(dog, until) {
  if (dog.vaccinated < until) {
    throw new Refusal(`${dog.name}'s vaccinations end on ${dog.vaccinated}, before ${until}`);
  }
}

/**
 * Dogs whose owners should hear from us: those that are here or booked, with vaccinations
 * that end within `days` days.
 */
export function vaccinationList(state, days) {
  const limit = addDays(state.today, days);
  const here = new Set(openStays(state).map((stay) => stay.dog));
  const booked = new Set(state.bookings.map((booking) => booking.dog));
  const dogs = [...state.dogs.values()]
    .filter((dog) => (here.has(dog.name) || booked.has(dog.name)) && dog.vaccinated <= limit)
    .sort((a, b) => (a.vaccinated < b.vaccinated ? -1 : a.vaccinated > b.vaccinated ? 1 : 0));
  if (dogs.length === 0) return [`No vaccinations end in the next ${days} days.`];
  return table(
    ['Until', 'Dog', '', 'Contact', 'Phone'],
    dogs.map((dog) => {
      const contact = state.contacts.get(dog.contact);
      return [shortDate(dog.vaccinated), dog.name, here.has(dog.name) ? 'here' : 'booked', contact.name, contact.phone];
    }),
  );
}
