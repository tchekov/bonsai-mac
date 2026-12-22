/**
 * The scales. Dogs that are away from home sometimes stop eating, so the older ones and the
 * nervous ones are weighed every few days. Weights are kept on the dog's card, in grams.
 */
import { shortDate } from './dates.js';
import { getDog } from './dogs.js';
import { UsageError } from './errors.js';
import { openStays } from './stays.js';
import { table } from './table.js';

const KEEP = 12;
const WORRY_PERCENT = 5;

/** '23.4' in grams. */
export function parseWeight(text) {
  const match = /^(\d{1,3})(?:\.(\d))?$/.exec(text);
  const grams = match ? Number(match[1]) * 1000 + Number(match[2] ?? 0) * 100 : 0;
  if (grams === 0) throw new UsageError(`"${text}" is not a weight like 23.4`);
  return grams;
}

export const kilos = (grams) => `${(grams / 1000).toFixed(1)} kg`;

/** Only one weight a day counts, the last one. */
export function weigh(state, { dog: name, grams }) {
  const dog = getDog(state, name);
  const earlier = dog.weights.filter((entry) => entry.date !== state.today);
  dog.weights = [...earlier, { date: state.today, grams }].slice(-KEEP);
  return dog;
}

/** How much a dog lost since `date`, in percent of what it weighed first; 0 if it gained. */
export function lossSince(dog, date) {
  const during = dog.weights.filter((entry) => entry.date >= date);
  if (during.length < 2) return 0;
  const [first, last] = [during[0].grams, during.at(-1).grams];
  return first > last ? Math.round(((first - last) * 1000) / first) / 10 : 0;
}

/** The weights of the dogs that are here, with a mark for those that lost too much. */
export function weightList(state) {
  const rows = [];
  for (const stay of openStays(state)) {
    const dog = getDog(state, stay.dog);
    const last = dog.weights.at(-1);
    if (!last || last.date < stay.arrived) continue;
    const loss = lossSince(dog, stay.arrived);
    const note = loss >= WORRY_PERCENT ? 'tell the vet' : '';
    rows.push([dog.name, kilos(last.grams), shortDate(last.date), loss > 0 ? `-${loss}%` : '', note]);
  }
  if (rows.length === 0) return ['No dog was weighed during its stay.'];
  return table(['Dog', 'Weight', 'On', 'Lost', ''], rows);
}
