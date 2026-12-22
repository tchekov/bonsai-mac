import assert from 'node:assert/strict';
import { beforeEach, test } from 'node:test';
import { closeDay } from '../src/closing.js';
import { applyEvent } from '../src/events.js';
import { freeRuns } from '../src/runs.js';
import { newState } from '../src/state.js';

let state;
const enter = (event) => applyEvent(state, event);
const freeNumbers = () => freeRuns(state).map((run) => run.no);

beforeEach(() => {
  state = newState('2026-03-02', 2, 2);
  enter({ do: 'contact', name: 'Rosa Field', phone: '01632 960001' });
  for (const [name, size] of [['Pip', 'small'], ['Otto', 'large'], ['Nell', 'small']]) {
    enter({ do: 'dog', name, size, breed: 'Mixed', contact: 'Rosa Field', vaccinated: '2026-12-31' });
  }
});

test('a dog that arrives takes its run', () => {
  enter({ do: 'arrive', dog: 'Pip', run: 2, due: '2026-03-05' });
  assert.deepEqual(freeNumbers(), [1, 3, 4]);
});

test('a run holds one dog', () => {
  enter({ do: 'arrive', dog: 'Pip', run: 2, due: '2026-03-05' });
  assert.throws(() => enter({ do: 'arrive', dog: 'Nell', run: 2, due: '2026-03-05' }), /taken by Pip/);
});

test('a large dog needs a large run', () => {
  assert.throws(() => enter({ do: 'arrive', dog: 'Otto', run: 1, due: '2026-03-05' }), /too small/);
  enter({ do: 'arrive', dog: 'Otto', run: 3, due: '2026-03-05' });
});

test('a dog can only be here once', () => {
  enter({ do: 'arrive', dog: 'Pip', run: 1, due: '2026-03-05' });
  assert.throws(() => enter({ do: 'arrive', dog: 'pip', run: 2, due: '2026-03-05' }), /already here/);
});

test('a stay is at least one night', () => {
  assert.throws(() => enter({ do: 'arrive', dog: 'Pip', run: 1, due: '2026-03-02' }), /one night/);
});

test('a dog that moves frees its old run', () => {
  enter({ do: 'arrive', dog: 'Pip', run: 1, due: '2026-03-05' });
  enter({ do: 'move', dog: 'Pip', run: 4 });
  assert.deepEqual(freeNumbers(), [1, 2, 3]);
  assert.throws(() => enter({ do: 'move', dog: 'Pip', run: 4 }), /already in run 4/);
});

test('a dog that departs frees its run', () => {
  enter({ do: 'arrive', dog: 'Pip', run: 1, due: '2026-03-05' });
  enter({ do: 'move', dog: 'Pip', run: 4 });
  enter({ do: 'depart', dog: 'Pip' });
  assert.deepEqual(freeNumbers(), [1, 2, 3, 4]);
  assert.throws(() => enter({ do: 'depart', dog: 'Pip' }), /not here/);
});

test('the food of the last stay is used again', () => {
  enter({ do: 'arrive', dog: 'Pip', run: 1, due: '2026-03-05', food: '1 tin beef' });
  enter({ do: 'depart', dog: 'Pip' });
  const stay = enter({ do: 'arrive', dog: 'Pip', run: 1, due: '2026-03-05' });
  assert.equal(stay.food, '1 tin beef');
});

test('no dog stays longer than its vaccinations', () => {
  assert.throws(() => enter({ do: 'arrive', dog: 'Pip', run: 1, due: '2027-01-02' }), /vaccinations end/);
  enter({ do: 'arrive', dog: 'Pip', run: 1, due: '2026-03-05' });
  assert.throws(() => enter({ do: 'extend', dog: 'Pip', due: '2027-01-02' }), /vaccinations end/);
});

test('closing checks out the dogs that are due', () => {
  enter({ do: 'arrive', dog: 'Pip', run: 1, due: '2026-03-03' });
  enter({ do: 'arrive', dog: 'Otto', run: 3, due: '2026-03-04' });
  assert.equal(closeDay(state).notes.length, 0);
  const { notes, opened } = closeDay(state);
  assert.equal(opened, '2026-03-04');
  assert.equal(notes.length, 1);
  assert.match(notes[0][0], /^Pip goes home/);
  assert.deepEqual(freeNumbers(), [1, 2, 4]);
});

test('a longer stay is not checked out on the old day', () => {
  enter({ do: 'arrive', dog: 'Pip', run: 1, due: '2026-03-03' });
  enter({ do: 'extend', dog: 'Pip', due: '2026-03-04' });
  closeDay(state);
  assert.equal(closeDay(state).notes.length, 0);
  assert.equal(closeDay(state).notes.length, 1);
});

test('a run under repair takes no dog', () => {
  enter({ do: 'repair', run: 2, reason: 'latch' });
  assert.deepEqual(freeNumbers(), [1, 3, 4]);
  assert.throws(() => enter({ do: 'arrive', dog: 'Pip', run: 2, due: '2026-03-05' }), /under repair/);
  enter({ do: 'ready', run: 2 });
  enter({ do: 'arrive', dog: 'Pip', run: 2, due: '2026-03-05' });
  assert.throws(() => enter({ do: 'repair', run: 2, reason: 'latch' }), /move the dog/);
});
