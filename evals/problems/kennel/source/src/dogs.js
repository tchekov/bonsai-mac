/**
 * The card index. Every dog that was ever here has a card:
 *
 *   { name, size, breed, contact, vaccinated, remarks, weights }
 *
 * `vaccinated` is the last day its vaccinations are good for; for `weights` see
 * weights.js. Two dogs can't have the same
 * name; the second Luna becomes "Luna B".
 */
import { getContact } from './contacts.js';
import { Refusal } from './errors.js';

export function registerDog(state, { name, size, breed, contact, vaccinated }) {
  if (findDog(state, name)) throw new Refusal(`there is already a dog called ${name}; add an initial to the name`);
  const owner = getContact(state, contact);
  const dog = { name, size, breed, contact: owner.name, vaccinated, remarks: [], weights: [] };
  state.dogs.set(name, dog);
  return dog;
}

/** Upper and lower case don't matter when a name is typed. */
function findDog(state, name) {
  const exact = state.dogs.get(name);
  if (exact) return exact;
  const wanted = name.toLowerCase();
  for (const dog of state.dogs.values()) {
    if (dog.name.toLowerCase() === wanted) return dog;
  }
  return null;
}

export function getDog(state, name) {
  const dog = findDog(state, name);
  if (!dog) throw new Refusal(`there is no dog called "${name}" in the card index`);
  return dog;
}

export function setVaccinated(state, { dog: name, until }) {
  const dog = getDog(state, name);
  if (until < dog.vaccinated) {
    throw new Refusal(`${dog.name}'s vaccinations are already good until ${dog.vaccinated}`);
  }
  dog.vaccinated = until;
  return dog;
}

export function addRemark(state, { dog: name, text }) {
  const dog = getDog(state, name);
  dog.remarks.push({ date: state.today, text });
  return dog;
}

export function dogsOf(state, contact) {
  return [...state.dogs.values()].filter((dog) => dog.contact === contact);
}
