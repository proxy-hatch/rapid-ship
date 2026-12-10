---
task: Read configuration
reference: "{{directory}}src/settings.ts"
enforced_by:
  - "eslint:no-restricted-syntax"
  - "test:{{directory}}src/settings.test.ts::an out-of-range value is rejected"
---

# Read configuration

One typed settings module reads configuration. It validates every value, with numeric ranges and allowed values, and documents each one in a short inline comment.

This applies to every value the app takes from its environment. Vite puts each `VITE_` variable into the bundle that the browser downloads, so a setting is never a secret. To add a setting, add a field to `Settings` in `{{directory}}src/settings.ts`, with a comment that names its variable, its allowed values and its default. Then read and check the value in `loadSettings`. Code that needs a setting takes the `Settings`, or the one value it uses, as an argument.

The bypass this bans is reading the environment anywhere else. ESLint's `no-restricted-syntax` rule flags `process.env` and `import.meta.env` in every file except `src/settings.ts`, which an override in `eslint.config.js` exempts. That override is the owner's setting, like the rest of `eslint.config.js`. Another route to the same values, such as destructuring `env` from `import.meta`, is the same bypass, which review catches.

## Lessons

- One `Settings` interface holds every setting, with readonly fields. A reader finds them all in one place, and no code changes one after loading.
- `loadSettings` checks each value as it reads it: `VITE_PAGE_SIZE` must be a whole number from 1 to 100, and `VITE_LOG_LEVEL` one of four levels. The first bad value stops the app with a `UsageError` that names the variable, its value and what to set instead.
- A default passes the same check as a value that the user sets: when a variable is unset, `loadSettings` reads `"20"` or `"info"` through the same code.
- `loadSettings` takes the environment as an argument and reads `import.meta.env` only when it gets none. Tests pass a plain object, so no test sets a variable.
- `VITE_LOG_LEVEL` goes through `parseLevel` from `inputs.ts`, so the allowed levels are written once.
- Each field's comment names its variable, allowed values and default, beside the field it documents.
