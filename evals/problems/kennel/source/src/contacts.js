/** The people the dogs belong to. */
import { Refusal } from './errors.js';

/** A new contact, or a new phone number for one we have. */
export function saveContact(state, { name, phone }) {
  const known = state.contacts.get(name);
  if (known) {
    known.phone = phone;
    return known;
  }
  const contact = { name, phone };
  state.contacts.set(name, contact);
  return contact;
}

export function getContact(state, name) {
  const contact = state.contacts.get(name);
  if (!contact) throw new Refusal(`there is no contact "${name}"`);
  return contact;
}

/** 'Ann Example, 01632 960123' */
export function contactLine(state, name) {
  const contact = getContact(state, name);
  return `${contact.name}, ${contact.phone}`;
}
