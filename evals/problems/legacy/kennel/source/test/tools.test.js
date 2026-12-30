import assert from 'node:assert/strict';
import { test } from 'node:test';
import { parseArgs } from '../src/args.js';
import { addDays, isDate, longDate, nextMonth, nightsBetween, shortDate } from '../src/dates.js';
import { fields, table } from '../src/table.js';

test('dates', () => {
  assert.ok(isDate('2028-02-29'));
  assert.ok(!isDate('2026-02-29'));
  assert.ok(!isDate('2026-2-9'));
  assert.equal(addDays('2026-12-31', 1), '2027-01-01');
  assert.equal(nightsBetween('2026-03-28', '2026-03-30'), 2);
  assert.equal(nextMonth('2026-12'), '2027-01-01');
  assert.equal(longDate('2026-03-02'), 'Monday 2 March 2026');
  assert.equal(shortDate('2026-03-02'), 'Mon 2 Mar');
});

test('options can stand anywhere', () => {
  assert.deepEqual(parseArgs(['Pip', '--food', 'a b', '3', '--morning=x'], ['food', 'morning']), {
    values: ['Pip', '3'],
    options: { food: 'a b', morning: 'x' },
  });
  assert.throws(() => parseArgs(['--food'], ['food']), /needs a value/);
  assert.throws(() => parseArgs(['--size', '3'], ['food']), /no option --size/);
});

test('tables', () => {
  assert.deepEqual(table(['No', 'Name'], [[1, 'a'], [12, 'bcdef']]), ['No  Name', ' 1  a', '12  bcdef']);
  assert.deepEqual(fields([['A', 1], ['Long', 'x']], '  '), ['  A     1', '  Long  x']);
});
