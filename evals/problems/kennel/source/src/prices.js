/** What a stay costs. All amounts are whole pence. */
import { nightsBetween } from './dates.js';

const PER_NIGHT = { small: 2400, large: 3100 };
const LONG_STAY = 7;
const LONG_STAY_PERCENT = 10;

export function money(pence) {
  const pounds = Math.floor(pence / 100);
  return `£${pounds}.${String(pence % 100).padStart(2, '0')}`;
}

/**
 * The bill for a stay. A dog that is still here pays up to the day it is due. Seven nights
 * or more are ten percent cheaper.
 */
export function billFor(dog, stay) {
  const nights = Math.max(1, nightsBetween(stay.arrived, stay.left ?? stay.due));
  const full = nights * PER_NIGHT[dog.size];
  const discount = nights >= LONG_STAY ? Math.round((full * LONG_STAY_PERCENT) / 100) : 0;
  return { nights, perNight: PER_NIGHT[dog.size], full, discount, total: full - discount };
}
