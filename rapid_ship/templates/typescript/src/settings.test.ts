import { expect, test } from "vitest";
import { loadSettings, type Settings } from "./settings";
import { UsageError } from "./errors";

test("an out-of-range value is rejected", () => {
  expect(() => loadSettings({ VITE_PAGE_SIZE: "101" })).toThrow(UsageError);
});
test("configuration has explicit defaults", () => {
  const settings: Settings = loadSettings({});
  expect(settings).toEqual({ logLevel: "info", pageSize: 20 });
});
test("an unknown log level names its variable and keeps the cause", () => {
  let caught: unknown;
  try {
    loadSettings({ VITE_LOG_LEVEL: "verbose" });
  } catch (error) {
    caught = error;
  }
  expect(caught).toBeInstanceOf(UsageError);
  if (!(caught instanceof UsageError)) throw new Error("Expected a UsageError");
  expect(caught.message).toBe(
    "VITE_LOG_LEVEL is verbose; choose debug, info, warning, error",
  );
  expect(caught.cause).toBeInstanceOf(UsageError);
});
