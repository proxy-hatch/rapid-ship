---
title: Set up a Python backend and a TypeScript frontend
sidebar_position: 4
status: built
status_detail: plan 6
---

# Set up a Python backend and a TypeScript frontend

Set up one repository with a Python backend and a TypeScript frontend, then check both stacks.

## Works with

Claude Code on macOS, in Walk, in a new private repository on the GitHub Free plan. The saved run used a Python stack in `backend` and a TypeScript stack in `frontend`, with Agent identity on and both Apps recorded. Not covered: agy and Codex Sessions in this repository, a third stack, two TypeScript stacks, and the full tier for two Python stacks. Also not covered: a repository on a paid plan with this layout.

## Before you start

The example assumes a new, empty private repository that you own, with `main` as its base branch. It assumes Walk and Agent identity on, with both Apps already created ([the identity guide](give-your-agents-their-own-github-identity.md)).

You need uv, gitleaks 8.30.1, the GitHub CLI and Claude Code, as [Get started](../start/get-started.md#before-you-start) checks. A TypeScript stack also needs Node.js 24.15.0 or later in major 24, and npm.

**Terminal**

```sh
node --version
npm --version
```

Expected result:

```text
v24.19.0
11.17.0
```

Each command exits 0. The output shows the versions of the recorded run.

## The example

You create a private repository with a Python backend in `backend` and a TypeScript frontend in `frontend`. `init` vendors the Kit. `rs-setup` installs both stacks and finishes Setup. You merge the Setup pull request and check the result.

## Steps

### 1. Vendor the Kit with two stacks

Create the repository and clone it as [Get started](../start/get-started.md#1-create-the-repository-and-vendor-the-kit) shows, with `--private` in place of `--public`. Then run `init` with one `--stack` for each stack.

**Terminal**

```sh
uvx --from git+https://github.com/proxy-hatch/rapid-ship@v1.0.0 rapid-ship init --stack python=backend --stack typescript=frontend
```

Expected result:

```text
Vendored the python (backend), typescript (frontend) Kit 0.2.0 for <name> (package <package>).
…
CODEOWNERS has no owner line and [github] code_owner is empty; rs-setup writes both.
The repository had no commits, so init made an empty first commit, <hash>, on main.
Committed the Kit as <hash> on rapid-ship/init, a new branch from main.
Next: push main from your own terminal, because the Kit's guardrails deny an agent's push to the default branch; then open a pull request from rapid-ship/init. The rs-setup skill in your coding agent does that.
```

The command exits 0, and the `…` line stands for the list of created paths. The saved run gave no `--owner`, so `rs-setup` wrote the code owner. `--owner <you>` fills it at `init`.

`backend/` holds 15 of the created files and `frontend/` holds 22. The shared files stay at the root:

| Where | What `init` created there |
| --- | --- |
| `backend/` | `pyproject.toml`, `.gitignore`, the package in `src/<package>/` with four starter modules, five tests in `tests/`, and an `AGENTS.md` in `backend/`, `src/` and `tests/`. |
| `frontend/` | `package.json`, `tsconfig.json`, `eslint.config.js`, `knip.jsonc`, `vite.config.ts`, `index.html`, Prettier and Git settings, eleven files in `src/`, and two `AGENTS.md` guides. |
| Root | `.rapid-ship/`, `.github/`, `AGENTS.md`, `ARCHITECTURE.md`, `devctl`, `tools/devctl/` and `docs/patterns/`. |
| Eight starter Patterns in `docs/patterns/` | `python-configuration.md`, `python-error-handling.md`, `python-input-validation.md`, `python-performance.md`, `typescript-configuration.md`, `typescript-error-handling.md`, `typescript-input-validation.md`, `typescript-performance.md` |

### 2. Run rs-setup

`rs-setup` reads both stacks from `.rapid-ship/project.toml`. Its step 4 runs `uv sync` in each Python stack and `npm install` in each TypeScript stack, then `./devctl check`. The installs come first because a fresh two-stack repository fails or blocks its first fast check ([Stacks](../concepts/stacks.md#a-case) records the output).

Start Claude Code in the clone and invoke the skill by name. Answer its decisions as [Set up a repository with rs-setup](set-up-a-repository-with-rs-setup.md) describes. At its GitHub step it waits until `main` exists on GitHub, so [push it from your terminal](../start/get-started.md#3-push-main-then-let-rs-setup-finish-github).

**Your coding agent**

```text
/rs-setup
```

Expected result:

```text
Resolved 24 packages in 1.55s
…
Prepared 2 packages in 4.19s
Installed 22 packages in 93ms
…
added 242 packages, and audited 243 packages in 28s
65 packages are looking for funding
…
found 0 vulnerabilities
```

The agent's wording differs from run to run.

In the saved run, the Session ran `uv sync` in `backend/` and `npm install` in `frontend/`. The block excerpts both outputs, and each `…` stands for lines left out. Both commands exited 0 and wrote `backend/uv.lock` and `frontend/package-lock.json`. The Setup pull request commits both locks.

### 3. Merge the Setup pull request

The Session commits Setup and gives you the push and pull-request commands, as [Get started](../start/get-started.md#4-merge-the-setup-pr) shows. The saved Setup pull request held 185 files. Its check, `./devctl check --base main --pr-body <file>`, passed with `diff cap: 907 of 1,500 counted lines`. In Walk you merge it.

### 4. Run the full check on main

Update `main`, then run the check:

**Terminal**

```sh
./devctl check
```

Expected result:

```text
passed         format (backend)
passed         lint (backend)
passed         format (frontend)
passed         lint (frontend)
passed         map
passed         exceptions
passed         file-size
passed         kit
passed         types (backend)
passed         contracts (backend)
passed         dead-code (backend)
passed         tests (backend)
passed         audit (backend)
passed         types (frontend)
passed         dead-code (frontend)
passed         tests (frontend)
passed         audit (frontend)
passed         secrets
passed         workflows
passed         diff
    diff cap: 0 of 1,500 counted lines
not applicable evidence
    not a pull request
```

The command exits 0. A step that runs once per stack ends with its directory. The steps without a suffix run once, at the root ([devctl check](../reference/devctl-check.md#several-stacks)).

### 5. Run doctor

**Terminal**

```sh
./devctl doctor
```

Expected result:

```text
ok  toolchain  node: node v24.19.0, which frontend/package.json names (>=24.15.0 <25)
ok  toolchain  npm: 11.17.0
…
ok  guardrails  Python guardrail settings (backend): meets the Python guardrail floor
ok  guardrails  TypeScript guardrail settings (frontend): meets the TypeScript guardrail floor
ok  guardrails  tools/devctl exclusions: no pyproject.toml, so no uv workspace
…
missing  github  ruleset: rulesets need a public repository or a paid GitHub plan (GitHub returned 403)
…
doctor: 24 ok, 1 missing, 0 unknown
```

The command exits 1 because of the `missing` line. The excerpt starts after six lines, and each `…` stands for lines left out, including four Agent identity lines.

The gap is the ruleset. GitHub Free offers no rulesets on a private repository. The skill records the 403 that names this limit as a gap and explains that the merge guard enforces agent merges. The Setup pull request body says: "GitHub refuses rulesets on private repositories on the Free plan (HTTP 403)…"

## What you have now

- `main` holds the Kit for both stacks, both lock files and three project documents.
- The full check passes on `main` in 20 steps. Thirteen name their stack, and seven run once at the root.
- Doctor shows one gap, the ruleset that a private repository on the Free plan cannot have.

## Your own project

| Example input | Yours |
| --- | --- |
| `--stack python=backend --stack typescript=frontend` | One `--stack NAME=DIRECTORY` for each stack, with NAME `python` or `typescript`. `agnostic` stands alone at the root. |
| `backend/uv.lock` and `frontend/package-lock.json` | The lock of each stack. `init` writes none, so run `uv sync` and `npm install` there and commit both. |
| Node.js 24.19.0 | A version that your `package.json` `engines.node` allows. The seed names `>=24.15.0 <25`. |
| A private repository on the Free plan | A public repository gets the ruleset, and its doctor line reads `ok` ([Get started](../start/get-started.md#4-merge-the-setup-pr)). |

Two new stacks cannot share a directory, because both would write the same file ([Stacks](../concepts/stacks.md#limits)). [Settings files](../reference/settings-files.md#projecttoml) describes the `[[stack]]` tables that `init` writes.

## Recorded with

The [trial of 2026-12-10](../trials/2026-12-10-rs-setup-and-rs-health.md) recorded every output on this page. Account, repository and App names in the output are replaced with placeholders. The saved run used a checkout, not the tag, so its `init` line names Kit 0.2.0.

Recorded with Kit 0.2.0 on 2026-12-10.

## Next

- [Turn on the guardrails in Claude Code, agy and Codex](turn-on-the-guardrails-in-claude-code-agy-and-codex.md) covers the hook and the sandbox.
- [Give your agents their own GitHub identity](give-your-agents-their-own-github-identity.md) covers the Apps that this run recorded.
