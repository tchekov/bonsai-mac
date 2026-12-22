/** Commands for the card index: owners, dogs and their vaccinations. */
import { expectValues, parseArgs, parseChoice, parseNumber, parseText } from '../args.js';
import { parseDate } from '../dates.js';
import { SIZES } from '../state.js';
import { vaccinationList } from '../vaccinations.js';

export const registerCommands = {
  contact: {
    usage: 'contact NAME PHONE',
    help: 'a new contact, or a new phone number',
    run(folder, args) {
      const [name, phone] = expectValues(parseArgs(args).values, 2);
      const event = { do: 'contact', name: parseText(name, 'the name'), phone: parseText(phone, 'the phone number') };
      const contact = folder.record(event);
      return [`${contact.name}, ${contact.phone}`];
    },
  },

  newdog: {
    usage: 'newdog NAME small|large BREED CONTACT VACCINATED-UNTIL',
    help: 'a card for a dog that was never here',
    run(folder, args) {
      const [name, size, breed, contact, vaccinated] = expectValues(parseArgs(args).values, 5);
      const dog = folder.record({
        do: 'dog',
        name: parseText(name, 'the name'),
        size: parseChoice(size, SIZES),
        breed: parseText(breed, 'the breed'),
        contact,
        vaccinated: parseDate(vaccinated),
      });
      return [`${dog.name} has a card now.`];
    },
  },

  vaccinated: {
    usage: 'vaccinated DOG DATE',
    help: "a dog's vaccinations are now good until DATE",
    run(folder, args) {
      const [name, until] = expectValues(parseArgs(args).values, 2);
      const dog = folder.record({ do: 'vaccinated', dog: name, until: parseDate(until) });
      return [`${dog.name}'s vaccinations are good until ${dog.vaccinated}.`];
    },
  },

  vaccinations: {
    usage: 'vaccinations [DAYS]',
    help: 'dogs here or booked whose vaccinations end soon (30 days)',
    run(folder, args) {
      const [days = '30'] = expectValues(parseArgs(args).values, 0, 1);
      return vaccinationList(folder.state, parseNumber(days, 'a number of days'));
    },
  },
};
