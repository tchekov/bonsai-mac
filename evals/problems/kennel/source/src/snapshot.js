/**
 * The state as one JSON file. It is written when a day is closed and read by every command.
 * See docs/files.md.
 */
import { DataError } from './errors.js';

export const FORMAT = 3;

export function toSnapshot(state) {
  const days = [...state.departures.keys()].sort();
  return {
    format: FORMAT,
    today: state.today,
    nextStay: state.nextStay,
    nextBooking: state.nextBooking,
    runs: state.runs,
    departures: Object.fromEntries(days.map((day) => [day, state.departures.get(day)])),
    bookings: state.bookings,
    waiting: state.waiting,
    roster: state.roster,
    log: state.log,
    contacts: [...state.contacts.values()],
    dogs: [...state.dogs.values()],
    stays: [...state.stays.values()],
  };
}

export function fromSnapshot(data) {
  if (data.format !== FORMAT) {
    throw new DataError(`the snapshot has format ${data.format}, this program reads format ${FORMAT}`);
  }
  return {
    today: data.today,
    nextStay: data.nextStay,
    nextBooking: data.nextBooking,
    runs: data.runs,
    departures: new Map(Object.entries(data.departures)),
    bookings: data.bookings,
    waiting: data.waiting,
    roster: data.roster,
    log: data.log,
    contacts: new Map(data.contacts.map((contact) => [contact.name, contact])),
    dogs: new Map(data.dogs.map((dog) => [dog.name, dog])),
    stays: new Map(data.stays.map((stay) => [stay.no, stay])),
  };
}
