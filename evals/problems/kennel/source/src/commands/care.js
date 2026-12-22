/** Commands for the people who look after the dogs. */
import { expectValues, parseArgs, parseChoice, parseText } from '../args.js';
import { parseDate, shortDate } from '../dates.js';
import { MEALS, parseMedicine } from '../feeding.js';
import { feedingSheet } from '../sheet.js';
import { kilos, parseWeight, weightList } from '../weights.js';

export const careCommands = {
  sheet: {
    usage: 'sheet morning|evening',
    help: "today's feeding sheet",
    run(folder, args) {
      const [meal] = expectValues(parseArgs(args).values, 1);
      return feedingSheet(folder.state, parseChoice(meal, MEALS));
    },
  },

  food: {
    usage: 'food DOG TEXT',
    help: 'changes what a dog gets from now on',
    run(folder, args) {
      const [dog, food] = expectValues(parseArgs(args).values, 2);
      const stay = folder.record({ do: 'food', dog, food: parseText(food, 'the food') });
      return [`${stay.dog} now gets ${stay.food}.`];
    },
  },

  medicine: {
    usage: 'medicine DOG morning|evening TEXT|none',
    help: 'sets the medicine that goes with a meal, or ends it',
    run(folder, args) {
      const [dog, mealName, text] = expectValues(parseArgs(args).values, 3);
      const meal = parseChoice(mealName, MEALS);
      const medicine = parseMedicine(text);
      const stay = folder.record({ do: 'medicine', dog, meal, medicine });
      return [medicine ? `${stay.dog} gets ${medicine} in the ${meal}.` : `${stay.dog} gets no medicine in the ${meal}.`];
    },
  },

  nofood: {
    usage: 'nofood DOG DATE morning|evening [REASON]',
    help: 'a dog must not have one meal',
    run(folder, args) {
      const [dog, date, mealName, reason] = expectValues(parseArgs(args).values, 3, 4);
      const event = { do: 'nofood', dog, date: parseDate(date), meal: parseChoice(mealName, MEALS), reason: null };
      if (reason !== undefined) event.reason = parseText(reason, 'the reason');
      const stay = folder.record(event);
      return [`No food for ${stay.dog} on ${shortDate(date)}, ${mealName}.`];
    },
  },

  remark: {
    usage: 'remark DOG TEXT',
    help: "writes something on a dog's card",
    run(folder, args) {
      const [dog, text] = expectValues(parseArgs(args).values, 2);
      const card = folder.record({ do: 'remark', dog, text: parseText(text, 'the remark') });
      return [`Written on ${card.name}'s card.`];
    },
  },

  weigh: {
    usage: 'weigh DOG KILOS',
    help: 'writes down what a dog weighs today',
    run(folder, args) {
      const [name, weight] = expectValues(parseArgs(args).values, 2);
      const dog = folder.record({ do: 'weigh', dog: name, grams: parseWeight(weight) });
      return [`${dog.name} weighs ${kilos(dog.weights.at(-1).grams)}.`];
    },
  },

  weights: {
    usage: 'weights',
    help: 'the dogs that were weighed during their stay',
    run(folder, args) {
      expectValues(parseArgs(args).values, 0);
      return weightList(folder.state);
    },
  },
};
