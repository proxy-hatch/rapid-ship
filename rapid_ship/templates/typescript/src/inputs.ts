import { UsageError } from "./errors";

export const LEVELS = ["debug", "info", "warning", "error"] as const;
export type Level = (typeof LEVELS)[number];
export function parseLevel(text: string): Level {
  for (const level of LEVELS) if (text === level) return level;
  throw new UsageError(
    `Unknown log level ${text}`,
    `choose ${LEVELS.join(", ")}`,
  );
}
export function levelRank(level: Level): number {
  switch (level) {
    case "debug":
      return 0;
    case "info":
      return 1;
    case "warning":
      return 2;
    case "error":
      return 3;
  }
}
