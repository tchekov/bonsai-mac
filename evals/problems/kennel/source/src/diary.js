/**
 * The departure diary: which stays end on which day.
 *
 * The desk and the evening need the departures of one day, and this way nobody has to go
 * through all the stays of a year for it. The diary holds the stay itself, not a few of its
 * details, so whatever changes on a stay shows up here at once.
 */

/** The stays that end on `date`, in the order of their arrival. */
export function departuresOn(state, date) {
  const stays = state.departures.get(date) ?? [];
  return [...stays].sort((a, b) => a.no - b.no);
}

export function enter(state, stay) {
  const stays = state.departures.get(stay.due);
  if (stays) stays.push(stay);
  else state.departures.set(stay.due, [stay]);
}

/** Takes a stay out of the diary: the dog has left, or leaves on another day. */
export function strike(state, stay) {
  const rest = (state.departures.get(stay.due) ?? []).filter((other) => other.no !== stay.no);
  if (rest.length > 0) state.departures.set(stay.due, rest);
  else state.departures.delete(stay.due);
}
