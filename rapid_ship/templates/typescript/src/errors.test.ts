import { expect, test } from "vitest";
import { UsageError } from "./errors";
import { loadSettings } from "./settings";

test("an error keeps its cause and names the next step", () => {
  let caught: unknown;
  try {
    loadSettings({ VITE_PAGE_SIZE: "four" });
  } catch (error) {
    caught = error;
  }
  expect(caught).toBeInstanceOf(UsageError);
  if (!(caught instanceof UsageError)) throw new Error("Expected a UsageError");
  expect(caught.message).toBe(
    "VITE_PAGE_SIZE is four; set it to a whole number from 1 to 100",
  );
  expect(caught.cause).toBeInstanceOf(RangeError);
});
