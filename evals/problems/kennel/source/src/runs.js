/**
 * The runs. A run holds one dog, and `stay` is the number of the stay that is in it.
 */
import { Refusal } from './errors.js';

export function getRun(state, no) {
  const run = state.runs.find((candidate) => candidate.no === no);
  if (!run) throw new Refusal(`there is no run ${no}`);
  return run;
}

export function isFree(run) {
  return run.stay === null && run.repair === null;
}

export function freeRuns(state, size = null) {
  return state.runs.filter((run) => isFree(run) && (size === null || run.size === size));
}

/** The stay in a run, or null. */
export function occupant(state, run) {
  return run.stay === null ? null : state.stays.get(run.stay);
}

/** Can this dog go into this run? If not, the refusal says why. */
export function requireSpace(state, no, dog) {
  const run = getRun(state, no);
  if (run.repair !== null) throw new Refusal(`run ${no} is under repair: ${run.repair}`);
  if (run.stay !== null) throw new Refusal(`run ${no} is taken by ${occupant(state, run).dog}`);
  if (dog.size === 'large' && run.size === 'small') {
    throw new Refusal(`run ${no} is too small for ${dog.name}`);
  }
  return run;
}

export function occupy(state, no, stayNo) {
  getRun(state, no).stay = stayNo;
}

export function vacate(state, no) {
  getRun(state, no).stay = null;
}

export function putUnderRepair(state, { run: no, reason }) {
  const run = getRun(state, no);
  if (run.stay !== null) {
    throw new Refusal(`${occupant(state, run).dog} is in run ${no}; move the dog first`);
  }
  run.repair = reason;
  return run;
}

export function repairDone(state, { run: no }) {
  const run = getRun(state, no);
  if (run.repair === null) throw new Refusal(`run ${no} is not under repair`);
  run.repair = null;
  return run;
}
