/** Figures for the office, always for one month. */
import { addDays, monthName, nextMonth, nightsBetween, shortDate } from './dates.js';
import { getDog } from './dogs.js';
import { billFor, money } from './prices.js';
import { fields } from './table.js';

const later = (a, b) => (a > b ? a : b);
const earlier = (a, b) => (a < b ? a : b);

/** Nights of a stay between two dates; for a dog that is still here, those up to today. */
function nightsWithin(state, stay, from, to) {
  const start = later(stay.arrived, from);
  const end = earlier(stay.left ?? state.today, to);
  return end > start ? nightsBetween(start, end) : 0;
}

export function monthStats(state, month) {
  const from = `${month}-01`;
  const to = nextMonth(month);
  const stays = [...state.stays.values()];
  const nights = stays.reduce((sum, stay) => sum + nightsWithin(state, stay, from, to), 0);
  const arrivals = stays.filter((stay) => stay.arrived >= from && stay.arrived < to).length;
  const left = departuresIn(state, month);
  const places = state.runs.length * nightsBetween(from, to);
  const income = left.reduce((sum, stay) => sum + billFor(getDog(state, stay.dog), stay).total, 0);
  return [
    monthName(month),
    ...fields([
      ['Arrivals', arrivals],
      ['Departures', left.length],
      ['Nights', nights],
      ['Occupancy', `${Math.round((nights * 100) / places)}%`],
      ['Income', money(income)],
      ['Busiest night', busiestNight(state, stays, from, to)],
    ], '  '),
  ];
}

function busiestNight(state, stays, from, to) {
  let best = null;
  for (let night = from; night < to && night < state.today; night = addDays(night, 1)) {
    const dogs = stays.filter((stay) => nightsWithin(state, stay, night, addDays(night, 1)) > 0).length;
    if (dogs > 0 && (best === null || dogs > best.dogs)) best = { night, dogs };
  }
  return best ? `${shortDate(best.night)}, ${best.dogs} dogs` : '-';
}

function departuresIn(state, month) {
  return [...state.stays.values()]
    .filter((stay) => stay.left !== null && stay.left.startsWith(`${month}-`))
    .sort((a, b) => (a.left < b.left ? -1 : a.left > b.left ? 1 : a.no - b.no));
}

/** The stays that ended in a month, for the accountant's spreadsheet. */
export function monthExport(state, month) {
  const lines = ['stay,dog,contact,arrived,left,nights,amount'];
  for (const stay of departuresIn(state, month)) {
    const dog = getDog(state, stay.dog);
    const { nights, total } = billFor(dog, stay);
    const amount = `${Math.floor(total / 100)}.${String(total % 100).padStart(2, '0')}`;
    lines.push([stay.no, dog.name, dog.contact, stay.arrived, stay.left, nights, amount].map(csvField).join(','));
  }
  return lines;
}

function csvField(value) {
  const text = String(value);
  return /[",]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
}
