import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { after, beforeEach, test } from 'node:test';
import { main } from '../src/cli.js';
import { applyEvent } from '../src/events.js';
import { fromSnapshot, toSnapshot } from '../src/snapshot.js';
import { newState } from '../src/state.js';

const base = fs.mkdtempSync(path.join(os.tmpdir(), 'kennel-'));
let folder;
let number = 0;

/** Runs one command in the test's folder. */
function kennel(...args) {
  let out = '';
  let err = '';
  const code = main([folder, ...args], { write: (text) => (out += text) }, { write: (text) => (err += text) });
  return { code, out, err };
}

beforeEach(() => {
  number += 1;
  folder = path.join(base, String(number));
  kennel('init', '2026-03-02', '2', '1');
  kennel('contact', 'Rosa Field', '01632 960001');
  kennel('newdog', 'Pip', 'small', 'Beagle', 'Rosa Field', '2026-12-31');
});

after(() => fs.rmSync(base, { recursive: true }));

test('a state is the same after saving and loading', () => {
  const state = newState('2026-03-02', 2, 1);
  applyEvent(state, { do: 'contact', name: 'Rosa Field', phone: '01632 960001' });
  applyEvent(state, { do: 'dog', name: 'Pip', size: 'small', breed: 'Beagle', contact: 'Rosa Field', vaccinated: '2026-12-31' });
  applyEvent(state, { do: 'arrive', dog: 'Pip', run: 1, due: '2026-03-05' });
  applyEvent(state, { do: 'nofood', dog: 'Pip', date: '2026-03-04', meal: 'evening', reason: null });
  applyEvent(state, { do: 'book', dog: 'Pip', from: '2026-04-01', to: '2026-04-03' });
  const text = JSON.stringify(toSnapshot(state));
  assert.deepEqual(fromSnapshot(JSON.parse(text)), state);
});

test('what was entered is there for the next command', () => {
  assert.equal(kennel('arrive', 'Pip', '1', '2026-03-04', '--food', '1 cup dry').code, 0);
  assert.match(kennel('sheet', 'evening').out, /1 {2}Pip {2}1 cup dry/);
  assert.equal(fs.readFileSync(path.join(folder, 'journal.jsonl'), 'utf8').trim().split('\n').length, 3);
});

test('closing keeps everything and starts a new journal', () => {
  kennel('arrive', 'Pip', '1', '2026-03-04');
  assert.match(kennel('close').out, /Today is now Tuesday 3 March 2026/);
  assert.equal(fs.readFileSync(path.join(folder, 'journal.jsonl'), 'utf8'), '');
  assert.match(kennel('board').out, /1 {2}small {2}Pip/);
});

test('the notes of the evening stay in the folder', () => {
  kennel('arrive', 'Pip', '1', '2026-03-03');
  kennel('close');
  assert.match(kennel('close').out, /Checked out: 1 dog/);
  assert.match(fs.readFileSync(path.join(folder, 'handover', '2026-03-03.txt'), 'utf8'), /^Pip goes home/);
});

test('events of a closed day are not carried out again', () => {
  kennel('arrive', 'Pip', '1', '2026-03-04');
  const journal = fs.readFileSync(path.join(folder, 'journal.jsonl'));
  kennel('close');
  fs.writeFileSync(path.join(folder, 'journal.jsonl'), journal);
  assert.equal(kennel('board').code, 0);
});

test('a refusal changes nothing', () => {
  const before = fs.readFileSync(path.join(folder, 'journal.jsonl'), 'utf8');
  const { code, out, err } = kennel('depart', 'Pip');
  assert.deepEqual([code, out, err], [1, '', 'Pip is not here\n']);
  assert.equal(fs.readFileSync(path.join(folder, 'journal.jsonl'), 'utf8'), before);
});

test('exit codes for wrong commands and missing data', () => {
  assert.equal(kennel('feed').code, 2);
  assert.equal(kennel('arrive', 'Pip', 'one', '2026-03-04').code, 2);
  assert.equal(kennel('arrive', 'Pip', '1', '2026-02-30').code, 2);
  assert.equal(kennel('board', '--big', '1').code, 2);
  assert.equal(kennel('init', '2026-03-02', '2', '1').code, 1);
  folder = path.join(base, 'nowhere');
  assert.equal(kennel('board').code, 3);
});
