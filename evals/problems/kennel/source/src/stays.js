/**
 * The stays, one for each time a dog is with us:
 *
 *   { no, dog, run, arrived, due, left, food, medicine, noFood, paid }
 *
 * `due` is the day the dog goes home, `left` the day it did (null while it is here). For
 * `food`, `medicine` and `noFood` see feeding.js, for `paid` see payments.js.
 */
import { useBooking } from './bookings.js';
import { enter, strike } from './diary.js';
import { getDog } from './dogs.js';
import { Refusal } from './errors.js';
import { usualFood } from './feeding.js';
import { occupy, requireSpace, vacate } from './runs.js';
import { requireVaccinated } from './vaccinations.js';

/** All stays of dogs that are here now, in the order of their arrival. */
export function openStays(state) {
  return [...state.stays.values()].filter((stay) => stay.left === null);
}

/** Every stay of a dog, the latest first. */
export function staysOf(state, dog) {
  return [...state.stays.values()].filter((stay) => stay.dog === dog.name).reverse();
}

export function findOpenStay(state, dog) {
  return openStays(state).find((stay) => stay.dog === dog.name) ?? null;
}

/** The stay of a dog that has to be here. */
export function openStayOf(state, name) {
  const dog = getDog(state, name);
  const stay = findOpenStay(state, dog);
  if (!stay) throw new Refusal(`${dog.name} is not here`);
  return stay;
}

export function arrive(state, { dog: name, run, due, food = null, morning = null, evening = null }) {
  const dog = getDog(state, name);
  if (findOpenStay(state, dog)) throw new Refusal(`${dog.name} is already here`);
  if (due <= state.today) throw new Refusal(`${dog.name} has to stay for at least one night`);
  requireVaccinated(dog, due);
  requireSpace(state, run, dog);
  const stay = {
    no: state.nextStay,
    dog: dog.name,
    run,
    arrived: state.today,
    due,
    left: null,
    food: food ?? usualFood(staysOf(state, dog)),
    medicine: { morning, evening },
    noFood: [],
    paid: 0,
  };
  state.nextStay += 1;
  state.stays.set(stay.no, stay);
  occupy(state, run, stay.no);
  enter(state, stay);
  useBooking(state, dog, due);
  return stay;
}

export function move(state, { dog, run }) {
  const stay = openStayOf(state, dog);
  if (stay.run === run) throw new Refusal(`${stay.dog} is already in run ${run}`);
  requireSpace(state, run, getDog(state, stay.dog));
  vacate(state, stay.run);
  occupy(state, run, stay.no);
  stay.run = run;
  return stay;
}

/** Another day to go home, later or earlier. */
export function extend(state, { dog, due }) {
  const stay = openStayOf(state, dog);
  const card = getDog(state, stay.dog);
  if (due < state.today) throw new Refusal(`${due} is already over`);
  requireVaccinated(card, due);
  strike(state, stay);
  stay.due = due;
  enter(state, stay);
  useBooking(state, card, due);
  return stay;
}

export function depart(state, { dog }) {
  const stay = openStayOf(state, dog);
  checkOut(state, stay);
  return stay;
}

/** The dog goes home: the stay ends, and its run is free for the next one. */
export function checkOut(state, stay) {
  endStay(state, stay.no);
  vacate(state, stay.run);
  strike(state, stay);
}

function endStay(state, no) {
  state.stays.get(no).left = state.today;
}
