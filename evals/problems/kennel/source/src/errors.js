/** Something the kennel's rules don't allow, such as a second dog in a run. Exit code 1. */
export class Refusal extends Error {
  exitCode = 1;
}

/** A command that was typed wrong. Exit code 2. */
export class UsageError extends Error {
  exitCode = 2;
}

/** A data folder that can't be read. Exit code 3. */
export class DataError extends Error {
  exitCode = 3;
}
