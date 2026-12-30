/**
 * Plain text tables for the screen and the printer.
 *
 *   table(['Run', 'Dog'], [[4, 'Bella'], [11, 'Moss']])
 *
 * Columns whose values are all numbers are aligned to the right.
 */
export function table(headers, rows) {
  const cells = rows.map((row) => headers.map((_, i) => String(row[i] ?? '')));
  const widths = headers.map((header, i) => Math.max(header.length, ...cells.map((row) => row[i].length)));
  const numeric = headers.map((_, i) => rows.length > 0 && rows.every((row) => typeof row[i] === 'number'));
  const line = (row) =>
    row
      .map((cell, i) => (numeric[i] ? cell.padStart(widths[i]) : cell.padEnd(widths[i])))
      .join('  ')
      .trimEnd();
  return [line(headers), ...cells.map(line)];
}

/** Lines like 'Food      1 cup dry', with the values in one column. */
export function fields(pairs, indent = '') {
  const width = Math.max(...pairs.map(([name]) => name.length));
  return pairs.map(([name, value]) => `${indent}${name.padEnd(width)}  ${value}`.trimEnd());
}

/** '1 dog', '2 dogs' */
export function count(number, word) {
  return `${number} ${word}${number === 1 ? '' : 's'}`;
}
