/**
 * What a dog gets, morning and evening:
 *
 *   food       one text for both meals, '1 cup dry'
 *   medicine   { morning, evening }, a text or null for each
 *   noFood     [{ date, meal, reason }], meals the dog must not have
 */
import { parseText } from './args.js';
import { Refusal } from './errors.js';
import { openStayOf } from './stays.js';

export const MEALS = ['morning', 'evening'];

const HOUSE_FOOD = '1 cup house dry';

/** What a dog had the last time, or the food of the house. `stays`: the latest first. */
export function usualFood(stays) {
  return stays.length > 0 ? stays[0].food : HOUSE_FOOD;
}

export function setFood(state, { dog, food }) {
  const stay = openStayOf(state, dog);
  stay.food = food;
  return stay;
}

/** A medicine as it was typed; `none` is no medicine. */
export function parseMedicine(text) {
  return text === 'none' ? null : parseText(text, 'the medicine');
}

/** Medicine for one meal; null takes it off the sheet. */
export function setMedicine(state, { dog, meal, medicine }) {
  const stay = openStayOf(state, dog);
  stay.medicine[meal] = medicine;
  return stay;
}

export function addNoFood(state, { dog, date, meal, reason }) {
  const stay = openStayOf(state, dog);
  if (date < state.today) throw new Refusal(`${date} is already over`);
  if (date > stay.due) throw new Refusal(`${stay.dog} goes home on ${stay.due}`);
  if (noFoodNote(stay, date, meal)) throw new Refusal(`${stay.dog} already has a note for that meal`);
  stay.noFood.push({ date, meal, reason });
  return stay;
}

/** The note that keeps a dog from this one meal, or null. */
export function noFoodNote(stay, date, meal) {
  return stay.noFood.find((note) => note.date === date && note.meal === meal) ?? null;
}

/** What goes into the bowl, as the sheet shows it. */
export function mealText(stay, date, meal) {
  const note = noFoodNote(stay, date, meal);
  if (!note) return stay.food;
  return note.reason ? `NO FOOD (${note.reason})` : 'NO FOOD';
}

export function medicineText(stay) {
  const given = MEALS.filter((meal) => stay.medicine[meal]).map((meal) => `${meal}: ${stay.medicine[meal]}`);
  return given.length > 0 ? given.join('; ') : 'none';
}
