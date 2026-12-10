---
task: Validate input
reference: "{{directory}}src/inputs.ts"
enforced_by:
  - "eslint:@typescript-eslint/switch-exhaustiveness-check"
  - "test:{{directory}}src/inputs.test.ts::an unknown value is rejected"
---

# Validate input

Validate input where it enters the program, into typed values: an enum or a union of literals, never a plain string.

This applies to every value that comes from outside the program: a URL parameter, a form field, an environment variable, a stored value or a network response. Parse it once, where it enters, into a type such as `Level`, and pass that type inward. An unknown value stops there with a `UsageError` that lists the allowed values.

The bypass this bans is passing the raw string inward and comparing it later. Once a value is a `Level`, `tsc` rejects a comparison with a value outside the union, such as `level === "verbose"`. ESLint's `@typescript-eslint/switch-exhaustiveness-check` fails a `switch` over a union that misses a member, so a new level cannot go unhandled. A cast such as `text as Level` is the same bypass as passing the string, which review catches.

## Lessons

- `LEVELS` is a readonly tuple, and `Level` comes from it with `(typeof LEVELS)[number]`, so the allowed values are written once, in `LEVELS`.
- `parseLevel` returns the item of `LEVELS` that matched, which already has the type `Level`, so it needs no cast.
- Its `UsageError` lists every allowed value, so the user can fix the input without reading the code.
- `levelRank` has a `case` for every level and no `default`, so adding a level to `LEVELS` fails the lint check until `levelRank` handles it.
- `inputs.test.ts` checks both sides: a rejected value, and `LEVELS.map(levelRank)`, which covers every level in rank order.
