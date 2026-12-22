/**
 * The end of a day. The dogs that were due today and are still in the book are checked out,
 * since the evening is busy and not every departure gets typed in at the door.
 */
import { missedBookings } from './bookings.js';
import { addDays } from './dates.js';
import { departuresOn } from './diary.js';
import { handoverNote } from './handover.js';
import { trimLog } from './logbook.js';
import { trimRoster } from './roster.js';
import { checkOut } from './stays.js';
import { trimWaiting } from './waiting.js';

/** Closes today and opens tomorrow. Returns what the desk should know about it. */
export function closeDay(state) {
  const closed = state.today;
  const departed = departuresOn(state, closed);
  const notes = departed.map((stay) => handoverNote(state, stay));
  for (const stay of departed) checkOut(state, stay);
  const missed = missedBookings(state);
  state.today = addDays(closed, 1);
  trimLog(state);
  trimRoster(state);
  trimWaiting(state);
  return { closed, opened: state.today, departed, notes, missed };
}
