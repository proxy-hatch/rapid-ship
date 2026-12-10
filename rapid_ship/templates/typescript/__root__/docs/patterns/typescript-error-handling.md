---
task: Report an error
reference: "{{directory}}src/errors.ts"
enforced_by:
  - "eslint:no-empty"
  - "eslint:@typescript-eslint/no-floating-promises"
  - "test:{{directory}}src/errors.test.ts::an error keeps its cause and names the next step"
---

# Report an error

Fail fast and gracefully: stop at the first error, report it with its cause and what to do next, and never hide, swallow or reword it.

This applies wherever code finds a problem or catches an error. When the user can fix the problem, such as a bad setting or an unknown input value, throw `new UsageError(problem, nextStep)` from `{{directory}}src/errors.ts`. When an error found the problem, pass it as the cause: `new UsageError(problem, nextStep, { cause })`. Let every other error propagate unchanged, because it is a bug and its stack trace is the report. Only the entry point handles a `UsageError`: it shows the error's message to the user. Other code catches a `UsageError` only to throw a new one that adds context, with the caught error as its cause.

The bypass this bans is catching an error and carrying on. ESLint flags an empty `catch` block (`no-empty`) and a promise that nothing awaits or handles (`@typescript-eslint/no-floating-promises`). A `catch` that holds only a comment, a fallback value that masks a failure, a `void` in front of a floating promise and a `UsageError` thrown without its cause are the same bypass, which review catches.

## Lessons

- `UsageError` takes the problem and the next step as two arguments, so no caller can leave out what to do. Its message joins them: `VITE_PAGE_SIZE is four; set it to a whole number from 1 to 100`.
- `settings.ts` throws it with `{ cause }` set to the `RangeError` that `wholeNumber` threw. The `cause` property keeps that error, so the message for the user adds to the original error and loses nothing.
- `loadSettings` stops at the first bad value instead of falling back to a default, so the app never runs with a setting the user did not choose.
- Each `catch` in `settings.ts` handles only the error type it expects and rethrows every other error unchanged.
- To name `VITE_LOG_LEVEL`, `settings.ts` throws a new `UsageError` that keeps the next step of the one `parseLevel` threw, and passes that error as its cause. Context goes on top of an error, never in its place.
- `errors.test.ts` checks the exact message and the type of the cause, and `settings.test.ts` checks the cause of an unknown log level, so a change that drops either one fails.
