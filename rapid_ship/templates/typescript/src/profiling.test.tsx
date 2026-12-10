import { afterEach, expect, test } from "vitest";
import { cleanup, render } from "@testing-library/react";
import { Profiled, type Sample } from "./profiling";
import { App } from "./App";

afterEach(cleanup);
test("the profiling entry point renders on a small input", () => {
  const samples: Sample[] = [];
  render(
    <Profiled
      id="app"
      onSample={(sample) => {
        samples.push(sample);
      }}
    >
      <App />
    </Profiled>,
  );
  expect(samples.length).toBeGreaterThan(0);
  expect(samples[0]?.id).toBe("app");
});
