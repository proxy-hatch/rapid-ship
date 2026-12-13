---
title: Pattern format
sidebar_position: 6
status: built
status_detail: plans 2 to 6
---

# Pattern format

A Pattern file names the one supported way to do a recurring task, its reference code and the checks that enforce it.

The examples assume a Python project from `rapid-ship init --stack python --name my-project`, so `my_project` is its package. They also assume you ran `uv lock` in it. Until then the fast tier fails `format` and `lint`.

## Where Pattern files live

- Each Pattern is one Markdown file in `docs/patterns/` at the repository root, also when a stack lives in a subdirectory. The `README.md` there defines the format and is not a Pattern.
- The `map` step of `./devctl check`, which the fast tier includes, validates every other `.md` file in that directory and its subdirectories. It reads only files that Git tracks, and staged files count.
- Agents may add a Pattern. Changing an existing one needs the owner, because CODEOWNERS lists each Pattern file ([Spec 1, section 4](../superpowers/specs/2026-10-14-kit-and-setup-design.md#patterns)).
- Golden paths, which show how to build a bigger feature, are a separate thing with no check: see [Golden paths](../golden-paths/README.md).

## Fields

A Pattern starts with YAML front matter and holds a `## Lessons` section.

| Part | Rule |
| --- | --- |
| `task` | The recurring task in a few words. It is not empty |
| `reference` | The path of the reference implementation: a tracked file, or a directory that holds one |
| `enforced_by` | A list of at least one reference to the check that enforces the Pattern. Each must resolve |
| `## Lessons` | A level-two heading titled `Lessons` whose section is not empty. It says what the reference does right |

The text between the two states the rule, when it applies and the bypass it bans. No step checks it. The `## Lessons` section ends at the next heading of level one or two, so a later section, such as `## Notes`, is allowed.

## How references resolve

A reference is `<kind>:<value>` ([Spec 1, References](../superpowers/specs/2026-10-14-kit-and-setup-design.md#references)).

| Reference | Resolves when |
| --- | --- |
| `check:<step>` | The `devctl check` step exists |
| `test:<path>::<name>` in a `.py` file | A tracked file holds the test: `test_x`, or `TestA::test_x` inside a class |
| `test:<path>::<name>` in a Vitest file | `<name>` is the title chain, `describe` titles first, as in `outer > inner > test` |
| `test:<path>::<name>` in any other file | A tracked file holds `<name>` as a whole word |
| `ruff:<code>` | Ruff selects the rule in `pyproject.toml` |
| `banned:<module.member>` | The member is in Ruff's `banned-api` table |
| `contract:<name>` | An import-linter contract has that name |
| `eslint:<rule>` | Git tracks the stack's `package.json`, `tsconfig.json` and ESLint configuration, and ESLint reports the rule as an error |
| `type:<path>` for a `.py` or `.pyi` file | Git tracks the file, `[tool.mypy] files` covers it and `[tool.mypy] exclude` does not match it |
| `type:<path>` for a `.ts`, `.tsx`, `.mts` or `.cts` file | Git tracks the file and the stack's `tsconfig.json`, and `tsc --listFilesOnly` lists the file |

A Vitest file's name ends `.test` or `.spec`, then a JavaScript or TypeScript extension. The `ruff`, `banned` and `contract` kinds, and `type` for a Python file, read `pyproject.toml` in the stack's directory. `eslint:` and `type:` for a TypeScript file run the stack's ESLint and `tsc`, so `map` fails them before `npm install` ([Stacks](../concepts/stacks.md#a-case) shows it).

## A valid Pattern

```markdown
---
task: Read configuration
reference: src/my_project/settings.py
enforced_by:
  - test:tests/test_settings.py::test_an_out_of_range_value_is_rejected
---
# Read configuration

One typed settings module reads configuration.

## Lessons

- One frozen dataclass holds every setting, so a reader finds them in one place.
```

Save the Pattern as `docs/patterns/<name>.md`, here `read-configuration.md`, and stage it with `git add`. The `map` step skips a file that Git does not track, so an untracked file prints `passed` without being read.

**Terminal**

```sh
git add docs/patterns
./devctl check --tier fast
```

Expected result:

```text
passed         format
passed         lint
passed         map
passed         exceptions
passed         file-size
passed         kit
```

The command exits 0.

Recorded with Kit 0.2.0 on 2026-11-12.

## Errors

Each message starts with the Pattern file's path ([Spec 1, Map rules](../superpowers/specs/2026-10-14-kit-and-setup-design.md#map-rules)).

| What is wrong | Message after the path |
| --- | --- |
| No front matter | `no front matter; start the file with --- and the keys task, reference and enforced_by` |
| Front matter never closed | `front matter is not closed with ---` |
| Invalid YAML in the front matter | The YAML parser's own text on one line, as in the first example below |
| Front matter that is not a mapping, such as a list | `front matter must be a mapping` |
| `task` blank or missing | `task is missing or empty` |
| `reference` blank or missing | `reference is missing or empty` |
| `reference` is not on disk | `reference names <path>, which does not exist` |
| `reference` is not tracked | `reference names <path>, which is` and a reason from the second table below |
| `enforced_by` missing, empty, not a list, or holding a blank or non-text item, such as `check: map` with a space | `enforced_by is missing or empty` |
| An entry that is not `<kind>:<value>` | `<entry>: write <kind>:<value>` |
| An unknown kind | `<entry>: unknown reference kind <kind>` |
| A kind with no stack to read it | `<entry>: unknown reference kind <kind> for <holder>` |
| A `type:` file outside `[tool.mypy] files` | `<entry>: [tool.mypy] files does not cover <path> in pyproject.toml` |
| A `type:` file that `[tool.mypy] exclude` matches | `<entry>: [tool.mypy] exclude matches <path> in pyproject.toml` |
| A `test:` file that does not parse | `<entry>: <path> does not parse: <Python's message> (line <n>)` |
| Any other entry that does not resolve | `<entry>: <reason>`, as in the output below |
| `## Lessons` blank or missing | `## Lessons is missing or empty` |

In `enforced_by`, an item such as `check: map`, with a space after the colon, is a YAML mapping, not text. Write `check:map`.

`<holder>` is the Pattern's `reference`, or the Pattern file when `reference` does not exist. Two examples of a kind with no stack are `eslint:no-console` in a Python project, and `type:README.md`, whose file is neither Python nor TypeScript.

A second colon in a value, as in `task: Read: configuration`, is invalid YAML. Quote the value, as in `task: "Read: configuration"`. Set the `task` line of `docs/patterns/read-configuration.md`, the valid Pattern above, to `task: Read: configuration`. The first command stages the file, because the `map` step skips a file that Git does not track. The step prints the parser's text on one line, and its line number counts from the line after the opening `---`:

**Terminal**

```sh
git add docs/patterns
./devctl check --tier fast
```

Expected result:

```text
passed         format
passed         lint
failed         map
    docs/patterns/read-configuration.md: mapping values are not allowed here in "<unicode string>", line 1, column 11: task: Read: configuration ^
passed         exceptions
passed         file-size
passed         kit
```

The command exits 1.

A `reference` that is not tracked has one of four causes:

| Cause | Text after `which is` |
| --- | --- |
| The file or directory is untracked. An untracked symlink on the path replaces `it` | `not tracked; stage it with git add` |
| The name differs in case from the tracked path, on a file system that ignores case | `not tracked in that case; git tracks <path>, so make the two names' case match` |
| A `.gitignore` rule ignores it | The longer text below this table |
| A symlink on the path leads out of the repository | `not tracked, because it resolves outside the repository` |

For a `.gitignore` rule, the text after `which is` reads:

```text
not tracked, and git add cannot stage it; if git check-ignore -v <path> names a .gitignore rule, narrow or remove that rule, then stage it
```

The `map` step lists the errors of every Pattern file together. It first lists the front matter, `reference` and `enforced_by` errors, then, file by file, the `task` and `## Lessons` errors. Here 19 broken Patterns are staged, each named for what is wrong. `notes/draft.py` exists, but Git does not track it:

**Terminal**

```sh
git add docs/patterns
./devctl check --tier fast
```

Expected result:

```text
passed         format
passed         lint
failed         map
    docs/patterns/bad-banned.md: banned:os.system: os.system is not in [tool.ruff.lint.flake8-tidy-imports.banned-api] in pyproject.toml
    docs/patterns/bad-check.md: check:nonesuch: no devctl check step is named nonesuch
    docs/patterns/bad-contract.md: contract:nonesuch: no [[tool.importlinter.contracts]] entry is named nonesuch in pyproject.toml
    docs/patterns/bad-front-matter-not-closed.md: front matter is not closed with ---
    docs/patterns/bad-no-enforced-by.md: enforced_by is missing or empty
    docs/patterns/bad-no-front-matter.md: no front matter; start the file with --- and the keys task, reference and enforced_by
    docs/patterns/bad-no-kind-value.md: banned: write <kind>:<value>
    docs/patterns/bad-no-reference.md: reference is missing or empty
    docs/patterns/bad-reference-missing.md: reference names src/my_project/nothing.py, which does not exist
    docs/patterns/bad-reference-untracked.md: reference names notes/draft.py, which is not tracked; stage it with git add
    docs/patterns/bad-ruff.md: ruff:Z999: Ruff does not select Z999 in pyproject.toml
    docs/patterns/bad-test-file.md: test:tests/nope.py::test_x: tests/nope.py is not a file
    docs/patterns/bad-test-missing.md: test:tests/test_settings.py::test_does_not_exist: tests/test_settings.py has no test named test_does_not_exist
    docs/patterns/bad-test-no-name.md: test:tests/test_settings.py: write test:<path>::<name>
    docs/patterns/bad-type.md: type:src/my_project/nothing.py: src/my_project/nothing.py is not a file
    docs/patterns/bad-unknown-kind.md: style:tabs: unknown reference kind style
    docs/patterns/bad-empty-lessons.md: ## Lessons is missing or empty
    docs/patterns/bad-no-lessons.md: ## Lessons is missing or empty
    docs/patterns/bad-no-task.md: task is missing or empty
passed         exceptions
passed         file-size
passed         kit
```

The command exits 1. Exit 2 means a step could not run, for example `map` when Git cannot list the tracked files.

Recorded with Kit 0.2.0 on 2026-11-12.

## Starter Patterns

`rapid-ship init` seeds four Patterns for a Python stack and four for a TypeScript stack, with their reference code and tests. For a stack in a subdirectory, the `reference` and test paths sit under that directory.

For a Python stack:

| File | `task` | `reference` | `enforced_by` |
| --- | --- | --- | --- |
| `python-error-handling.md` | Report an error | `src/<package>/errors.py` | `ruff:BLE001`, `ruff:S110`, a test |
| `python-configuration.md` | Read configuration | `src/<package>/settings.py` | `banned:os.environ`, `banned:os.getenv`, a test |
| `python-input-validation.md` | Validate input | `src/<package>/inputs.py` | `type:tests/test_inputs.py`, a test |
| `python-performance.md` | Find slow code | `src/<package>/profiling.py` | a test |

For a TypeScript stack:

| File | `task` | `reference` | `enforced_by` |
| --- | --- | --- | --- |
| `typescript-error-handling.md` | Report an error | `src/errors.ts` | `eslint:no-empty`, `eslint:@typescript-eslint/no-floating-promises`, `test:src/errors.test.ts::an error keeps its cause and names the next step` |
| `typescript-configuration.md` | Read configuration | `src/settings.ts` | `eslint:no-restricted-syntax`, `test:src/settings.test.ts::an out-of-range value is rejected` |
| `typescript-input-validation.md` | Validate input | `src/inputs.ts` | `eslint:@typescript-eslint/switch-exhaustiveness-check`, `test:src/inputs.test.ts::an unknown value is rejected` |
| `typescript-performance.md` | Find slow code | `src/profiling.tsx` | `test:src/profiling.test.tsx::the profiling entry point renders on a small input` |

`init` writes the Python ones only where the stack's directory has no `pyproject.toml`, and the TypeScript ones only where it has no `package.json`. `sync` never adds them.

The [trial of 2026-12-10](../trials/2026-12-10-typescript-and-stacks.md#results) ran the fast tier, `map` included, on a new project with a Python and a TypeScript stack. Its 8 steps passed.

## Not covered

- More than one TypeScript stack.
- Several stacks of one kind: no run records how a reference resolves there. The code calls two matching stacks ambiguous ([Stacks](../concepts/stacks.md#how-the-checks-run)).

## Next

See [Write a Pattern](../guides/write-a-pattern.md), [The four rungs](../concepts/four-rungs.md) and [devctl check](devctl-check.md).
