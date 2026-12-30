import assert from 'node:assert/strict';
import { beforeEach, test } from 'node:test';
import { board, dueList, freeList, week } from '../src/board.js';
import { dogCard, historyOf } from '../src/cards.js';
import { closeDay } from '../src/closing.js';
import { applyEvent } from '../src/events.js';
import { handoverNote } from '../src/handover.js';
import { search } from '../src/search.js';
import { feedingSheet } from '../src/sheet.js';
import { newState } from '../src/state.js';
import { vaccinationList } from '../src/vaccinations.js';

let state;
const enter = (event) => applyEvent(state, event);

beforeEach(() => {
  state = newState('2026-03-02', 2, 1);
  enter({ do: 'contact', name: 'Rosa Field', phone: '01632 960001' });
  enter({ do: 'contact', name: 'Ivor Lane', phone: '01632 960002' });
  enter({ do: 'dog', name: 'Pip', size: 'small', breed: 'Beagle', contact: 'Rosa Field', vaccinated: '2026-12-31' });
  enter({ do: 'dog', name: 'Otto', size: 'large', breed: 'Boxer', contact: 'Ivor Lane', vaccinated: '2026-03-20' });
  enter({ do: 'arrive', dog: 'Pip', run: 2, due: '2026-03-05', food: '1 cup dry', morning: '1 tablet' });
});

test('the feeding sheet goes from run to run', () => {
  enter({ do: 'arrive', dog: 'Otto', run: 3, due: '2026-03-06', food: '3 cups dry' });
  assert.deepEqual(feedingSheet(state, 'morning'), [
    'Morning feeding, Monday 2 March 2026',
    '',
    'Run  Dog   Food        Medicine',
    '  2  Pip   1 cup dry   1 tablet',
    '  3  Otto  3 cups dry  -',
    '',
    '2 dogs',
  ]);
});

test('medicine is only on the sheet of its meal', () => {
  assert.ok(!feedingSheet(state, 'evening').join('\n').includes('tablet'));
  enter({ do: 'medicine', dog: 'Pip', meal: 'evening', medicine: '5 drops' });
  assert.ok(feedingSheet(state, 'evening').join('\n').includes('5 drops'));
});

test('a dog that must not eat stays on the sheet', () => {
  enter({ do: 'nofood', dog: 'Pip', date: '2026-03-03', meal: 'morning', reason: 'blood test' });
  assert.match(feedingSheet(state, 'morning')[3], /1 cup dry/);
  closeDay(state);
  assert.match(feedingSheet(state, 'morning')[3], /2 {2}Pip {2}NO FOOD \(blood test\) {2}1 tablet/);
  assert.match(feedingSheet(state, 'evening')[3], /1 cup dry/);
  closeDay(state);
  assert.match(feedingSheet(state, 'morning')[3], /1 cup dry/);
});

test('the board shows every run', () => {
  enter({ do: 'repair', run: 1, reason: 'latch' });
  assert.deepEqual(board(state).slice(3), [
    '  1  small  repair: latch',
    '  2  small  Pip            Thu 5 Mar',
    '  3  large  free',
  ]);
});

test('free runs, all or of one size', () => {
  assert.deepEqual(freeList(state).slice(1), ['  1  small', '  3  large']);
  assert.deepEqual(freeList(state, 'large').slice(1), ['  3  large']);
  enter({ do: 'repair', run: 3, reason: 'door' });
  assert.deepEqual(freeList(state, 'large'), ['No large run is free.']);
});

test('the departures of a day', () => {
  assert.match(dueList(state, '2026-03-05')[1], /^Pip +2 +give back +Rosa Field, 01632 960001$/);
  enter({ do: 'extend', dog: 'Pip', due: '2026-03-07' });
  assert.deepEqual(dueList(state, '2026-03-05'), ['No dogs go home on Thu 5 Mar.']);
  assert.match(dueList(state, '2026-03-07')[1], /^Pip/);
});

test('the week shows who comes and who goes', () => {
  enter({ do: 'book', dog: 'Otto', from: '2026-03-04', to: '2026-03-08' });
  const lines = week(state);
  assert.equal(lines.length, 8);
  assert.match(lines[3], /^Wed 4 Mar +Otto +-$/);
  assert.match(lines[4], /^Thu 5 Mar +- +Pip$/);
});

test('the hand-over note', () => {
  enter({ do: 'remark', dog: 'Pip', text: 'likes the blue ball' });
  const stay = enter({ do: 'depart', dog: 'Pip' });
  const note = handoverNote(state, stay).join('\n');
  assert.match(note, /^Pip goes home, Monday 2 March 2026\n/);
  assert.match(note, /Run +2\n/);
  assert.match(note, /Medicine +morning: 1 tablet\n/);
  assert.match(note, /Remark +likes the blue ball/);
});

test("a dog's card and its earlier stays", () => {
  assert.match(dogCard(state, 'pip').join('\n'), /Here +in run 2, Mon 2 Mar to Thu 5 Mar/);
  assert.deepEqual(historyOf(state, 'Pip'), ['Pip has no earlier stays.']);
  enter({ do: 'depart', dog: 'Pip' });
  assert.match(dogCard(state, 'pip').join('\n'), /Here +no/);
  assert.match(historyOf(state, 'Pip')[1], /2026-03-02 +2026-03-02 +2 +1 cup dry/);
});

test('search finds names, breeds and phone numbers', () => {
  assert.match(search(state, 'beag')[1], /^Pip .*run 2/);
  assert.match(search(state, '960002')[1], /^Otto/);
  assert.deepEqual(search(state, 'poodle'), ['Nothing found for "poodle".']);
});

test('vaccinations that end soon', () => {
  assert.deepEqual(vaccinationList(state, 30), ['No vaccinations end in the next 30 days.']);
  enter({ do: 'book', dog: 'Otto', from: '2026-03-04', to: '2026-03-08' });
  assert.match(vaccinationList(state, 30)[1], /^Fri 20 Mar +Otto +booked/);
});
