import { UsageError } from './errors.js';

/**
 * Splits what was typed after a command into values and options.
 *
 *   parseArgs(['Bella', '4', '--food', '1 cup dry'], ['food'])
 *   → { values: ['Bella', '4'], options: { food: '1 cup dry' } }
 *
 * Every option takes a value, as `--food TEXT` or `--food=TEXT`.
 */
export function parseArgs(args, known = []) {
  const values = [];
  const options = {};
  for (let i = 0; i < args.length; i += 1) {
    const arg = args[i];
    if (!arg.startsWith('--')) {
      values.push(arg);
      continue;
    }
    const equals = arg.indexOf('=');
    const name = equals < 0 ? arg.slice(2) : arg.slice(2, equals);
    if (!known.includes(name)) throw new UsageError(`there is no option --${name} here`);
    if (name in options) throw new UsageError(`--${name} is there twice`);
    if (equals >= 0) {
      options[name] = arg.slice(equals + 1);
    } else {
      i += 1;
      if (i >= args.length) throw new UsageError(`--${name} needs a value`);
      options[name] = args[i];
    }
  }
  return { values, options };
}

/** Checks how many values there are; `most` may be left out if it is the same as `least`. */
export function expectValues(values, least, most = least) {
  if (values.length < least) throw new UsageError('something is missing');
  if (values.length > most) throw new UsageError(`"${values[most]}" is too much`);
  return values;
}

/** A whole number from 1 up. */
export function parseNumber(text, what) {
  if (!/^[1-9]\d{0,5}$/.test(text)) throw new UsageError(`"${text}" is not ${what}`);
  return Number(text);
}

export function parseChoice(text, choices) {
  if (!choices.includes(text)) throw new UsageError(`"${text}" should be ${choices.join(' or ')}`);
  return text;
}

/** Free text on one line, without the spaces around it. */
export function parseText(text, what) {
  const clean = text.replace(/\s+/g, ' ').trim();
  if (!clean) throw new UsageError(`${what} is empty`);
  if (clean.length > 120) throw new UsageError(`${what} is longer than 120 characters`);
  return clean;
}
