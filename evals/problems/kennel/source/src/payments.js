/**
 * What has been paid. The money is kept on the stay it is for, in pence; a payment can come
 * before the dog goes home, on the day, or weeks later.
 */
import { shortDate } from './dates.js';
import { getDog } from './dogs.js';
import { Refusal, UsageError } from './errors.js';
import { billFor, money } from './prices.js';
import { staysOf } from './stays.js';
import { table } from './table.js';

/** '155' or '155.50' in pence. */
export function parseAmount(text) {
  const match = /^£?(\d{1,5})(?:\.(\d{2}))?$/.exec(text);
  const pence = match ? Number(match[1]) * 100 + Number(match[2] ?? 0) : 0;
  if (pence === 0) throw new UsageError(`"${text}" is not an amount like 155.50`);
  return pence;
}

/** What is still open for a stay. */
export function openAmount(state, stay) {
  return billFor(getDog(state, stay.dog), stay).total - stay.paid;
}

/** The oldest stay that isn't paid gets the money; if there is none, the latest one. */
export function pay(state, { dog: name, amount }) {
  const dog = getDog(state, name);
  const stays = staysOf(state, dog);
  if (stays.length === 0) throw new Refusal(`${dog.name} was never here`);
  const stay = stays.findLast((candidate) => openAmount(state, candidate) > 0) ?? stays[0];
  const open = openAmount(state, stay);
  if (amount > open) {
    throw new Refusal(open > 0 ? `only ${money(open)} is open for ${dog.name}` : `nothing is open for ${dog.name}`);
  }
  stay.paid += amount;
  return stay;
}

/** Stays that ended without being paid in full, the oldest first. */
export function owingList(state) {
  const stays = [...state.stays.values()].filter((stay) => stay.left !== null && openAmount(state, stay) > 0);
  if (stays.length === 0) return ['Everything is paid.'];
  const rows = stays.map((stay) => {
    const contact = state.contacts.get(getDog(state, stay.dog).contact);
    return [shortDate(stay.left), stay.dog, money(openAmount(state, stay)), contact.name, contact.phone];
  });
  const sum = stays.reduce((total, stay) => total + openAmount(state, stay), 0);
  return [...table(['Left', 'Dog', 'Open', 'Contact', 'Phone'], rows), '', `${money(sum)} in all`];
}
