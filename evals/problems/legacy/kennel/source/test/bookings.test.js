import assert from 'node:assert/strict';
import { beforeEach, test } from 'node:test';
import { expectedList } from '../src/bookings.js';
import { closeDay } from '../src/closing.js';
import { applyEvent } from '../src/events.js';
import { newState } from '../src/state.js';
import { waitingList } from '../src/waiting.js';

let state;
const enter = (event) => applyEvent(state, event);

beforeEach(() => {
  state = newState('2026-03-02', 1, 1);
  enter({ do: 'contact', name: 'Rosa Field', phone: '01632 960001' });
  for (const [name, size] of [['Pip', 'small'], ['Otto', 'large'], ['Nell', 'small'], ['Bruno', 'large']]) {
    enter({ do: 'dog', name, size, breed: 'Mixed', contact: 'Rosa Field', vaccinated: '2026-12-31' });
  }
});

test('a booked dog is expected on its day', () => {
  enter({ do: 'book', dog: 'Pip', from: '2026-03-04', to: '2026-03-06' });
  assert.match(expectedList(state, '2026-03-04')[1], /^Pip/);
  assert.deepEqual(expectedList(state, '2026-03-05'), ['No dogs are expected on Thu 5 Mar.']);
});

test('the booking is used up when the dog arrives', () => {
  enter({ do: 'book', dog: 'Pip', from: '2026-03-03', to: '2026-03-06' });
  closeDay(state);
  enter({ do: 'arrive', dog: 'Pip', run: 1, due: '2026-03-06' });
  assert.equal(state.bookings.length, 0);
});

test('a booking for a later visit stays', () => {
  enter({ do: 'book', dog: 'Pip', from: '2026-04-03', to: '2026-04-06' });
  enter({ do: 'arrive', dog: 'Pip', run: 1, due: '2026-03-06' });
  assert.equal(state.bookings.length, 1);
});

test('no more bookings than places', () => {
  enter({ do: 'arrive', dog: 'Otto', run: 2, due: '2026-03-06' });
  assert.throws(() => enter({ do: 'book', dog: 'Bruno', from: '2026-03-05', to: '2026-03-08' }), /no place for a large dog/);
  enter({ do: 'book', dog: 'Bruno', from: '2026-03-06', to: '2026-03-08' });
  enter({ do: 'book', dog: 'Pip', from: '2026-03-05', to: '2026-03-08' });
  assert.throws(() => enter({ do: 'book', dog: 'Nell', from: '2026-03-07', to: '2026-03-09' }), /Sat 7 Mar/);
});

test('a dog that does not come loses its booking', () => {
  enter({ do: 'book', dog: 'Pip', from: '2026-03-03', to: '2026-03-06' });
  assert.equal(closeDay(state).missed.length, 0);
  assert.deepEqual(closeDay(state).missed.map((booking) => booking.dog), ['Pip']);
  assert.equal(state.bookings.length, 0);
});

test('from the waiting list to a booking', () => {
  assert.throws(() => enter({ do: 'wait', dog: 'Bruno', from: '2026-03-04', to: '2026-03-06' }), /book it/);
  enter({ do: 'arrive', dog: 'Otto', run: 2, due: '2026-03-06' });
  enter({ do: 'wait', dog: 'Bruno', from: '2026-03-04', to: '2026-03-06' });
  assert.match(waitingList(state)[1], /full on Wed 4 Mar/);
  enter({ do: 'depart', dog: 'Otto' });
  assert.match(waitingList(state)[1], /there is a place/);
  enter({ do: 'accept', dog: 'Bruno' });
  assert.equal(state.waiting.length, 0);
  assert.equal(state.bookings[0].dog, 'Bruno');
});
