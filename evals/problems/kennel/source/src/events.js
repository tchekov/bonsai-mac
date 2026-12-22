/**
 * Everything that can happen between opening and closing a day. A command turns what was
 * typed into one of these events; the next command replays them from the journal.
 */
import { addBooking, cancelBooking } from './bookings.js';
import { saveContact } from './contacts.js';
import { addRemark, registerDog, setVaccinated } from './dogs.js';
import { DataError } from './errors.js';
import { addNoFood, setFood, setMedicine } from './feeding.js';
import { writeLog } from './logbook.js';
import { pay } from './payments.js';
import { addShift, removeShift } from './roster.js';
import { putUnderRepair, repairDone } from './runs.js';
import { arrive, depart, extend, move } from './stays.js';
import { addToWaiting, bookFromWaiting, removeFromWaiting } from './waiting.js';
import { weigh } from './weights.js';

const ACTIONS = {
  arrive,
  depart,
  move,
  extend,
  book: addBooking,
  cancel: cancelBooking,
  wait: addToWaiting,
  nowait: removeFromWaiting,
  accept: bookFromWaiting,
  food: setFood,
  medicine: setMedicine,
  nofood: addNoFood,
  contact: saveContact,
  dog: registerDog,
  vaccinated: setVaccinated,
  remark: addRemark,
  weigh,
  pay,
  log: writeLog,
  shift: addShift,
  noshift: removeShift,
  repair: putUnderRepair,
  ready: repairDone,
};

/** Changes the state; what comes back is for the command to print. */
export function applyEvent(state, event) {
  const action = ACTIONS[event.do];
  if (!action) throw new DataError(`the journal has an unknown event "${event.do}"`);
  return action(state, event);
}
