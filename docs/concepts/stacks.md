---
title: Stacks
sidebar_position: 7
status: built
status_detail: plan 6
---

# Stacks

A repository can hold several stacks, each with one directory, and `devctl check` runs each stack's tools in that directory.

## A case

A repository holds a Python backend in `backend` and a TypeScript frontend in `frontend`. Without `--stack`, `init` writes nothing and proposes the stacks it found. The run was recorded in a scratch repository whose one commit holds only `backend/pyproject.toml`, `frontend/package.json` and `frontend/tsconfig.json`; `example-owner` and `my-project` are placeholders.

**Terminal**

```sh
rapid-ship init --owner example-owner --name my-project --repository example-owner/my-project
```

Expected result:

```text
rapid-ship: init wrote nothing: confirm the stacks first. It found these stack roots:
  python in backend (backend/pyproject.toml)
  typescript in frontend (frontend/package.json, frontend/tsconfig.json)
Confirm them with the owner, or ask the owner for the stacks, then run init again with:
  --stack python=backend --stack typescript=frontend
```

The command exits 2. The next run was recorded in a new, empty repository; `...` cuts 180 of its 183 created paths.

**Terminal**

```sh
rapid-ship init --stack python=backend --stack typescript=frontend --owner example-owner --name my-project --repository example-owner/my-project
```

Expected result:

```text
Vendored the python (backend), typescript (frontend) Kit 1.0.0 for my-project (package my_project).
Created:
  .agents/devctl
  .agents/hooks.json
  ...
  .rapid-ship/kit.lock
The repository had no commits, so init made an empty first commit, 40da623c18dc, on main.
Committed the Kit as 95eeba8dbe2e on rapid-ship/init, a new branch from main.
Next: push main from your own terminal, because the Kit's guardrails deny an agent's push to the default branch; then open a pull request from rapid-ship/init. The rs-setup skill in your coding agent does that.
```

The command exits 0. `backend/` and `frontend/` hold 15 and 22 files, in these directories:

**Terminal**

```sh
git ls-tree -r -d --name-only HEAD -- backend frontend
```

Expected result:

```text
backend
backend/src
backend/src/my_project
backend/tests
frontend
frontend/src
```

The [lock](../reference/settings-files.md#kitlock) records both stacks:

**Terminal**

```sh
head -n 10 .rapid-ship/kit.lock
```

Expected result:

```text
# Written by rapid-ship. To own or drop a Kit file, list it under [kit] exclude in project.toml.
kit_version = "1.0.0"

[[stack]]
name = "python"
directory = "backend"

[[stack]]
name = "typescript"
directory = "frontend"
```

`init` writes neither `backend/uv.lock` nor `frontend/package-lock.json`, so the first fast check fails or blocks. `...` replaces the detail lines of `format (backend)` and `map`:

**Terminal**

```sh
./devctl check --tier fast
```

Expected result:

```text
failed         format (backend)
    ...
failed         lint (backend)
    error: Unable to find lockfile at `uv.lock`, but `--locked` was provided. To create a lockfile, run `uv lock` or `uv sync` without the flag.
blocked        format (frontend)
    cannot run prettier in frontend: prettier is not installed; run npm install there and commit package-lock.json
blocked        lint (frontend)
    cannot run eslint in frontend: eslint is not installed; run npm install there and commit package-lock.json
failed         map
    ...
passed         exceptions
passed         file-size
passed         kit
```

The command exits 2. `map` failed because it needs the frontend's ESLint to resolve `eslint:` entries.

Recorded with Kit 1.0.0 on 2026-12-13.

## What a stack is

A [Stack](../../GLOSSARY.md) is a language toolchain with its own check steps, settings and starter Patterns. It is `python`, `typescript` or `agnostic`, and has one directory, the root by default.

- Repeat `--stack NAME[=DIRECTORY]` for each stack ([`init`](../reference/rapid-ship-cli.md#init)).
- `agnostic` stands alone at the root and runs no language steps.
- Two stacks can share a directory, which then gets one guide.

## How the checks run

`devctl` reads the `[[stack]]` tables of [`project.toml`](../reference/settings-files.md#projecttoml). [`devctl check`](../reference/devctl-check.md#several-stacks) then runs steps of two kinds:

| Runs | Fast tier | Full tier only |
| --- | --- | --- |
| Once, at the root | `map`, `exceptions`, `file-size`, `kit` | `secrets`, `workflows`, `diff`, `evidence` |
| For each stack, in its directory | `format`, `lint` | `types`, `dead-code`, `tests`, `audit`, and `contracts` for Python only |

With one stack at the root, a step keeps its plain name. Otherwise its name carries the stack's directory, as in `lint (frontend)`, and the stack when two stacks share it.

A failed step makes the run exit 1. A blocked step, which never counts as passed, makes it exit 2, even when another step failed.

A file belongs to the innermost stack whose directory holds it, and to both stacks when they share one. `file-size` counts a file by its stack's source extensions, such as `.py` or `.ts`. `exceptions` reads a suppression in its stack's form.

A Pattern's `enforced_by` entry, such as `eslint:no-empty`, resolves against the stacks that own the Pattern's reference file, or every stack when none does. A Rule's entry does the same for its guide. Two matching stacks make it ambiguous: `map` fails, naming each directory and a qualified step such as `check:lint (backend)`.

## Who does what

- The owner confirms the stacks and their directories.
- `rapid-ship` writes each stack's files in its directory and records the stacks in the lock.
- `devctl` runs the steps, in a Session or in CI.

## What TypeScript needs

Without `--install`, `devctl` installs nothing for a TypeScript stack. A missing tool blocks its step and the message names the fix; `map` fails instead. The message says `run npm ci there` with a `package-lock.json`, and `run npm install there and commit package-lock.json` without one.

`./devctl check --install` first runs `npm ci --no-audit --no-fund` in each TypeScript stack's directory, as the step `install (frontend)`. CI runs `./devctl check --tier full --install`, and sets up Node.js 24 only when a `package-lock.json` exists.

The seeded `package.json` sets `engines.node` to `>=24.15.0 <25`. `./devctl doctor` requires an installed Node.js of that major version, at least that version, and reads `npm --version`. `./devctl doctor --settings` checks neither.

## Covered and Not covered

The [trial of 2026-12-10](../trials/2026-12-10-typescript-and-stacks.md#results) ran a Python backend and a TypeScript frontend. Its local runs used macOS, Node.js 24.19.0, npm 11.17.0 and headless Claude Code Sessions.

Covered:

- `init` without `--stack` exited 2 and wrote nothing in a repository with both projects. In an empty one, `init` set up both stacks.
- After both locks were written and the frontend was built, the full check passed, with `diff` and `evidence` not applicable.
- The hosted check passed all 22 steps on its second run; the first failed `evidence`.
- On Claude Code 2.1.325, a Session ran none of its five commands, because each needed approval. After the owner approved an allow rule for each, a Session on 2.1.341 ran all five. The Kit seeds no allow rule: its `.claude/settings.json` holds only the hook.

Not covered:

- Codex or agy running a TypeScript stack.
- Local runs on Linux or Windows.
- More than one TypeScript stack.
- A live run of a TypeScript stack at the root, or of two stacks in one directory.

## Limits

`init` detects only a directory with `pyproject.toml`, or with `package.json` and `tsconfig.json`. It skips hidden directories and directories such as `node_modules`.

Two new skeletons cannot share a directory, because both write the same file. This run was recorded in a new, empty repository:

**Terminal**

```sh
rapid-ship init --stack python --stack typescript --owner example-owner --name my-project --repository example-owner/my-project
```

Expected result:

```text
rapid-ship: python and typescript both write .gitignore; give one stack its own directory
```

The command exits 2 and writes nothing.

Recorded with Kit 0.2.0 on 2026-12-10.

## Next

- [devctl check](../reference/devctl-check.md#several-stacks) and [rapid-ship CLI](../reference/rapid-ship-cli.md#init) document the steps and `init`.
- [Settings files](../reference/settings-files.md#projecttoml) and [Supported setups](../reference/supported-setups.md) cover the `[[stack]]` tables and recorded setups.
- [Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#several-stacks) is the design of several stacks.
