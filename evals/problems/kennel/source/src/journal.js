/**
 * The journal: what was entered since the day was opened, one event per line. The snapshot
 * stays as it was in the morning, so nothing that was typed is lost if the computer stops.
 */
import { appendLine, parseJson, readText, writeText } from './files.js';

export function readJournal(file) {
  const lines = (readText(file) ?? '').split('\n').filter((line) => line.trim() !== '');
  return lines.map((line, i) => parseJson(line, `${file}, line ${i + 1}`));
}

export function appendEvent(file, day, event) {
  appendLine(file, JSON.stringify({ day, ...event }));
}

export function emptyJournal(file) {
  writeText(file, '');
}
