import assert from 'node:assert/strict';
import { beforeEach, test } from 'node:test';
import { applyEvent } from '../src/events.js';
import { letter } from '../src/letters.js';
import { logPage, trimLog } from '../src/logbook.js';
import { owingList, parseAmount } from '../src/payments.js';
import { billFor, money } from '../src/prices.js';
import { rosterWeek } from '../src/roster.js';
import { newState } from '../src/state.js';
import { monthExport, monthStats } from '../src/stats.js';
import { parseWeight, weightList } from '../src/weights.js';

let state;
const enter = (event) => applyEvent(state, event);

beforeEach(() => {
  state = newState('2026-03-02', 2, 0);
  enter({ do: 'contact', name: 'Rosa Field', phone: '01632 960001' });
  enter({ do: 'dog', name: 'Pip', size: 'small', breed: 'Beagle', contact: 'Rosa Field', vaccinated: '2026-12-31' });
});

test('seven nights are ten percent cheaper', () => {
  const small = { size: 'small' };
  assert.equal(billFor(small, { arrived: '2026-03-02', due: '2026-03-08', left: null }).total, 14400);
  assert.equal(billFor(small, { arrived: '2026-03-02', due: '2026-03-09', left: null }).total, 15120);
  assert.equal(billFor({ size: 'large' }, { arrived: '2026-03-02', due: '2026-03-09', left: '2026-03-03' }).total, 3100);
  assert.equal(money(15120), '£151.20');
});

test('payments, in parts', () => {
  enter({ do: 'arrive', dog: 'Pip', run: 1, due: '2026-03-05' });
  state.today = '2026-03-05';
  enter({ do: 'depart', dog: 'Pip' });
  assert.match(owingList(state)[1], /£72\.00/);
  enter({ do: 'pay', dog: 'Pip', amount: parseAmount('22') });
  assert.match(owingList(state).at(-1), /£50\.00 in all/);
  assert.match(letter(state, 'payment', 'Pip').join('\n'), /received £22\.00, so £50\.00 is still open/);
  assert.throws(() => enter({ do: 'pay', dog: 'Pip', amount: 5001 }), /only £50\.00/);
  enter({ do: 'pay', dog: 'Pip', amount: parseAmount('50.00') });
  assert.deepEqual(owingList(state), ['Everything is paid.']);
});

test('a confirmation warns about vaccinations', () => {
  enter({ do: 'book', dog: 'Pip', from: '2026-12-28', to: '2027-01-03' });
  const text = letter(state, 'booking', 'Pip').join('\n');
  assert.match(text, /^Dear Rosa Field,/);
  assert.match(text, /6 nights and will come to £144\.00/);
  assert.match(text, /Without new ones/);
});

test('the figures of a month', () => {
  state.today = '2026-02-26';
  enter({ do: 'arrive', dog: 'Pip', run: 1, due: '2026-03-04' });
  state.today = '2026-03-04';
  enter({ do: 'depart', dog: 'Pip' });
  assert.match(monthStats(state, '2026-02').join('\n'), /Arrivals +1\n +Departures +0\n +Nights +3\n/);
  assert.match(monthStats(state, '2026-03').join('\n'), /Departures +1\n +Nights +3\n +Occupancy +5%\n +Income +£144\.00/);
  assert.deepEqual(monthExport(state, '2026-03')[1], '1,Pip,Rosa Field,2026-02-26,2026-03-04,6,144.00');
});

test('a dog that loses weight is marked', () => {
  enter({ do: 'arrive', dog: 'Pip', run: 1, due: '2026-03-09' });
  assert.deepEqual(weightList(state), ['No dog was weighed during its stay.']);
  enter({ do: 'weigh', dog: 'Pip', grams: parseWeight('12') });
  state.today = '2026-03-04';
  enter({ do: 'weigh', dog: 'Pip', grams: parseWeight('11.8') });
  assert.match(weightList(state)[1], /11\.8 kg +Wed 4 Mar +-1\.7%$/);
  enter({ do: 'weigh', dog: 'Pip', grams: parseWeight('11.2') });
  assert.match(weightList(state)[1], /-6\.7% +tell the vet$/);
});

test('three people to a shift', () => {
  for (const name of ['Una', 'Fred', 'Mo']) enter({ do: 'shift', name, date: '2026-03-03', shift: 'early' });
  assert.throws(() => enter({ do: 'shift', name: 'Kit', date: '2026-03-03', shift: 'early' }), /already 3/);
  enter({ do: 'noshift', name: 'Fred', date: '2026-03-03', shift: 'early' });
  assert.match(rosterWeek(state)[2], /^Tue 3 Mar +Una, Mo +nobody yet$/);
});

test('the log book keeps sixty days', () => {
  enter({ do: 'log', text: 'boiler serviced' });
  assert.deepEqual(logPage(state, '2026-03-02').slice(1), ['  - boiler serviced']);
  state.today = '2026-05-01';
  trimLog(state);
  assert.equal(state.log.length, 1);
  state.today = '2026-05-02';
  trimLog(state);
  assert.equal(state.log.length, 0);
});
