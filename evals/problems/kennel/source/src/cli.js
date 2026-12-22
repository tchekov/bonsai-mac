/**
 * The command line: `kennel.js FOLDER COMMAND …`.
 *
 * Exit codes: 0 done, 1 refused by a rule of the kennel, 2 typed wrong, 3 data can't be read.
 */
import { expectValues, parseArgs } from './args.js';
import { careCommands } from './commands/care.js';
import { deskCommands } from './commands/desk.js';
import { houseCommands } from './commands/house.js';
import { listCommands } from './commands/lists.js';
import { moneyCommands } from './commands/money.js';
import { registerCommands } from './commands/register.js';
import { longDate, parseDate } from './dates.js';
import { UsageError } from './errors.js';
import { Folder } from './folder.js';
import { newState } from './state.js';

const GROUPS = [
  ['Front desk', deskCommands],
  ['Looking after the dogs', careCommands],
  ['Lists', listCommands],
  ['Card index', registerCommands],
  ['Money', moneyCommands],
  ['House', houseCommands],
];

const INIT = {
  usage: 'init DATE SMALL LARGE',
  help: 'a new data folder with that many small and large runs',
};

function findCommand(name) {
  for (const [, commands] of GROUPS) {
    if (Object.hasOwn(commands, name)) return commands[name];
  }
  throw new UsageError(`there is no command "${name}"; see kennel.js help`);
}

function helpText() {
  const lines = ['kennel.js FOLDER COMMAND …'];
  const all = [...GROUPS, ['Setting up', { init: INIT }]];
  for (const [title, commands] of all) {
    lines.push('', title);
    for (const { usage, help } of Object.values(commands)) lines.push(`  ${usage}`, `      ${help}`);
  }
  return lines;
}

function init(name, args) {
  const [date, small, large] = expectValues(parseArgs(args).values, 3);
  const numbers = [small, large].map((text) => {
    if (!/^\d{1,3}$/.test(text)) throw new UsageError(`"${text}" is not a number of runs`);
    return Number(text);
  });
  const { state } = Folder.create(name, newState(parseDate(date), ...numbers));
  return [`${state.runs.length} runs. Today is ${longDate(state.today)}.`];
}

function execute(args) {
  if (args.length === 0 || args[0] === 'help' || args[0] === '--help') return helpText();
  const [name, command, ...rest] = args;
  if (command === undefined) throw new UsageError('which command? See kennel.js help');
  if (command === 'init') return init(name, rest);
  const { run, usage } = findCommand(command);
  try {
    return run(Folder.open(name), rest);
  } catch (error) {
    if (error instanceof UsageError) error.message += `\nusage: ${usage}`;
    throw error;
  }
}

/** Runs one command and returns the exit code. */
export function main(args, out, err) {
  try {
    out.write(`${execute(args).join('\n')}\n`);
    return 0;
  } catch (error) {
    if (!error.exitCode) throw error;
    err.write(`${error.message}\n`);
    return error.exitCode;
  }
}
