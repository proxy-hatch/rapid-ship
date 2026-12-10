import { UsageError } from "./errors";
import { parseLevel, type Level } from "./inputs";

export interface Settings {
  // VITE_LOG_LEVEL: debug, info, warning or error; default info
  readonly logLevel: Level;
  // VITE_PAGE_SIZE: items per page, a whole number from 1 to 100; default 20
  readonly pageSize: number;
}

// Reads and checks every setting; the first bad value throws a UsageError.
// env is import.meta.env unless the caller, such as a test, passes one.
export function loadSettings(
  env: Readonly<Record<string, string | undefined>> = import.meta.env,
): Settings {
  return {
    logLevel: logLevel(env.VITE_LOG_LEVEL ?? "info"),
    pageSize: pageSize(env.VITE_PAGE_SIZE ?? "20"),
  };
}

function logLevel(text: string): Level {
  try {
    return parseLevel(text);
  } catch (cause) {
    if (!(cause instanceof UsageError)) throw cause;
    // Add the variable's name on top of parseLevel's error, never in its place.
    throw new UsageError(`VITE_LOG_LEVEL is ${text}`, cause.nextStep, {
      cause,
    });
  }
}

function pageSize(text: string): number {
  try {
    return wholeNumber(text, 1, 100);
  } catch (cause) {
    if (!(cause instanceof RangeError)) throw cause;
    throw new UsageError(
      `VITE_PAGE_SIZE is ${text}`,
      "set it to a whole number from 1 to 100",
      { cause },
    );
  }
}

function wholeNumber(text: string, minimum: number, maximum: number): number {
  const value = Number(text);
  if (!/^\d+$/.test(text) || value < minimum || value > maximum) {
    throw new RangeError(
      `${text} is not a whole number from ${String(minimum)} to ${String(maximum)}`,
    );
  }
  return value;
}
