// The plan on disk: one JSON file, written again after every change and before the answer.

import { existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

export class Store {
  constructor(folder) {
    mkdirSync(folder, { recursive: true });
    this.file = join(folder, 'plan.json');
    this.plan = existsSync(this.file) ? JSON.parse(readFileSync(this.file, 'utf8')) : { shows: {}, slots: {} };
  }

  /** First a new file, then the old name: a killed process never leaves half a plan. */
  save() {
    writeFileSync(`${this.file}.new`, JSON.stringify(this.plan));
    renameSync(`${this.file}.new`, this.file);
  }
}
