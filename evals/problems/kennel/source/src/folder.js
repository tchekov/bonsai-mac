/**
 * The data folder: a snapshot from the morning, and the journal of the day.
 */
import fs from 'node:fs';
import path from 'node:path';
import { closeDay } from './closing.js';
import { DataError, Refusal } from './errors.js';
import { applyEvent } from './events.js';
import { parseJson, readText, writeText } from './files.js';
import { appendEvent, emptyJournal, readJournal } from './journal.js';
import { fromSnapshot, toSnapshot } from './snapshot.js';

export class Folder {
  constructor(folder) {
    this.folder = folder;
    this.snapshotFile = path.join(folder, 'snapshot.json');
    this.journalFile = path.join(folder, 'journal.jsonl');
    this.state = null;
  }

  /** The folder with the state as it is now: the snapshot plus today's events. */
  static open(name) {
    const folder = new Folder(name);
    const text = readText(folder.snapshotFile);
    if (text === null) throw new DataError(`there is no kennel data in ${name}`);
    folder.state = fromSnapshot(parseJson(text, folder.snapshotFile));
    for (const { day, ...event } of readJournal(folder.journalFile)) {
      // Events of a day that is already in the snapshot: the computer stopped while closing.
      if (day === folder.state.today) applyEvent(folder.state, event);
    }
    return folder;
  }

  static create(name, state) {
    const folder = new Folder(name);
    if (fs.existsSync(folder.snapshotFile)) throw new Refusal(`there is already kennel data in ${name}`);
    folder.state = state;
    folder.save();
    return folder;
  }

  /** Carries out an event and writes it to the journal; an event that is refused leaves no trace. */
  record(event) {
    const { today } = this.state;
    const result = applyEvent(this.state, event);
    appendEvent(this.journalFile, today, event);
    return result;
  }

  /** Ends the day. The hand-over notes of the dogs that were checked out stay in the folder. */
  close() {
    const day = this.state.today;
    const result = closeDay(this.state);
    if (result.notes.length > 0) {
      const text = result.notes.map((note) => note.join('\n')).join('\n\n');
      writeText(path.join(this.folder, 'handover', `${day}.txt`), `${text}\n`);
    }
    this.save();
    return result;
  }

  save() {
    writeText(this.snapshotFile, `${JSON.stringify(toSnapshot(this.state), null, 2)}\n`);
    emptyJournal(this.journalFile);
  }
}
