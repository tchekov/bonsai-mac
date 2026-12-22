/** Finding something again without knowing exactly where it is written. */
import { dogsOf } from './dogs.js';
import { findOpenStay } from './stays.js';
import { count, table } from './table.js';

const LIMIT = 20;

/** Dogs and contacts with this word in their name, breed, remarks or phone number. */
export function search(state, word) {
  const wanted = word.toLowerCase();
  const has = (text) => text.toLowerCase().includes(wanted);
  const contacts = [...state.contacts.values()].filter((contact) => has(contact.name) || has(contact.phone));
  const dogs = new Set(contacts.flatMap((contact) => dogsOf(state, contact.name)));
  for (const dog of state.dogs.values()) {
    if (has(dog.name) || has(dog.breed) || dog.remarks.some((remark) => has(remark.text))) dogs.add(dog);
  }
  if (dogs.size === 0) return [`Nothing found for "${word}".`];
  const found = [...dogs].sort((a, b) => a.name.localeCompare(b.name, 'en'));
  const rows = found.slice(0, LIMIT).map((dog) => {
    const stay = findOpenStay(state, dog);
    return [dog.name, dog.breed, stay ? `run ${stay.run}` : '-', dog.contact, state.contacts.get(dog.contact).phone];
  });
  const lines = table(['Dog', 'Breed', 'Here', 'Contact', 'Phone'], rows);
  if (found.length > LIMIT) lines.push('', `and ${count(found.length - LIMIT, 'more dog')}`);
  return lines;
}
