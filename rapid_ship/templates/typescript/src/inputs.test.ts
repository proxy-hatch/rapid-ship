import { expect, test } from "vitest";
import { LEVELS, levelRank, parseLevel } from "./inputs";

test("an unknown value is rejected", () => {
  expect(() => parseLevel("verbose")).toThrow("debug, info, warning, error");
});
test("the levels are ordered by rank", () => {
  expect(LEVELS.map(levelRank)).toEqual([0, 1, 2, 3]);
});
