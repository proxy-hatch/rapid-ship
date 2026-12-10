import { afterEach, expect, test } from "vitest";
import { cleanup, render, screen } from "@testing-library/react";
import { App } from "./App";

afterEach(cleanup);
test("the app shows the project name", () => {
  const name = "{{project_name}}";
  render(<App />);
  expect(screen.getByRole("heading", { name }).textContent).toBe(name);
});
