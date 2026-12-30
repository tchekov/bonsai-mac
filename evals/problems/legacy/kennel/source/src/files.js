import fs from 'node:fs';
import path from 'node:path';
import { DataError } from './errors.js';

/** The text of a file, or null if there is none. */
export function readText(file) {
  try {
    return fs.readFileSync(file, 'utf8');
  } catch (error) {
    if (error.code === 'ENOENT') return null;
    throw new DataError(`${file} can't be read: ${error.message}`);
  }
}

/**
 * Replaces a file in one step: the old one stays until the new one is complete, so a
 * power cut leaves one of the two and never half a file.
 */
export function writeText(file, text) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const fresh = `${file}.new`;
  fs.writeFileSync(fresh, text);
  fs.renameSync(fresh, file);
}

export function appendLine(file, line) {
  fs.appendFileSync(file, `${line}\n`);
}

export function parseJson(text, file) {
  try {
    return JSON.parse(text);
  } catch (error) {
    throw new DataError(`${file} is damaged: ${error.message}`);
  }
}
