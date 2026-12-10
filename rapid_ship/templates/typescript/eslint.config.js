// Guardrail settings from rapid-ship. Changes need the owner (Protected set).
import js from "@eslint/js";
import { defineConfig, globalIgnores } from "eslint/config";
import tseslint from "typescript-eslint";
import reactHooks from "eslint-plugin-react-hooks";
import globals from "globals";

export default defineConfig([
  globalIgnores(["dist", "coverage"]),
  js.configs.recommended,
  tseslint.configs.strictTypeChecked,
  reactHooks.configs.flat.recommended,
  {
    languageOptions: {
      globals: globals.browser,
      parserOptions: { projectService: true },
    },
    linterOptions: { reportUnusedDisableDirectives: "error" },
    rules: {
      "no-restricted-syntax": [
        "error",
        {
          selector:
            "MemberExpression[object.name='process'][property.name='env']",
          message:
            "Use loadSettings; see docs/patterns/typescript-configuration.md",
        },
        {
          selector:
            "MemberExpression[object.type='MetaProperty'][object.meta.name='import'][property.name='env']",
          message:
            "Use loadSettings; see docs/patterns/typescript-configuration.md",
        },
      ],
      complexity: ["error", 10],
      "no-console": "error",
      "@typescript-eslint/switch-exhaustiveness-check": "error",
      "@typescript-eslint/ban-ts-comment": [
        "error",
        {
          "ts-ignore": true,
          "ts-nocheck": true,
          "ts-expect-error": "allow-with-description",
        },
      ],
      // Patterns add entries here, one per banned import.
      "no-restricted-imports": ["error", { paths: [], patterns: [] }],
    },
  },
  // The one module that reads the environment.
  { files: ["src/settings.ts"], rules: { "no-restricted-syntax": "off" } },
  // tsconfig.json leaves out the JavaScript files, so they are linted without types.
  { files: ["**/*.js"], extends: [tseslint.configs.disableTypeChecked] },
]);
