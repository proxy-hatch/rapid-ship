// Guardrail settings from rapid-ship. Changes need the owner (Protected set).
import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  // allowOnly: false fails a run that holds a focused test (.only), also outside CI.
  test: { environment: "jsdom", allowOnly: false },
});
