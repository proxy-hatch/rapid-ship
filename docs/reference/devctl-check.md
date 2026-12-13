---
title: devctl check
sidebar_position: 2
status: built
status_detail: plans 2 to 6
---

# devctl check

`devctl check` runs a project's check steps and exits 0, 1 or 2. The pre-commit hook, CI and agents run it ([Spec 1, section 5](../superpowers/specs/2026-10-14-kit-and-setup-design.md#5-devctl-check)).

The examples are those of a Python stack. Every example assumes a new project from `rapid-ship init --stack python`, with Agent identity off. `my_project` stands for the package name. A new project has no `uv.lock` until you run `uv lock`, and until then `./devctl check --tier fast` fails `format` and `lint`.

## Synopsis

```text
./devctl check [-h] [--tier {fast,full}] [--json] [--base REV] [--pr-body PATH] [--install]
```

| Option | Default | Effect |
| --- | --- | --- |
| `-h`, `--help` | Off | Print the help text and exit 0 |
| `--tier {fast,full}` | `full` | `fast` runs the quick steps. `full` adds the slower ones |
| `--json` | Off | Print the results as JSON |
| `--base REV` | Found, as below | Compare the change with this commit |
| `--pr-body PATH` | Found, as below | Read the pull request body from this file |
| `--install` | Off | First run `npm ci --no-audit --no-fund` in each TypeScript stack's directory. It needs a committed `package-lock.json`. A Python stack has none |

`diff` needs a base commit, and `evidence` needs a pull request body. Each prints `not applicable` without one. Without `--base`, a `pull_request` run in GitHub Actions uses the pull request's base. Any other Actions run has none. A run elsewhere uses the merge base of `HEAD` and `origin`'s default branch, when the clone knows it. Without `--pr-body`, only a `pull_request` run has a body: the event's.

## Exit codes

| Exit code | Meaning |
| --- | --- |
| 0 | Every step passed or was not applicable |
| 1 | A step failed, and none was blocked |
| 2 | A step was blocked, or `check` could not start |

A blocked step never counts as passed, so 2 outranks 1 ([Spec 1, Output and exit codes](../superpowers/specs/2026-10-14-kit-and-setup-design.md#output-and-exit-codes)). An error inside a step blocks that step only. When `check` cannot start, it runs no step and prints `devctl check: <reason>` to stderr. The examples below show four reasons.

Each step ends `passed`, `failed`, `blocked` or `not applicable`. [Evidence, not reports](../concepts/evidence-not-reports.md#how-to-read-a-result) defines them.

`format`, `lint`, `types`, `contracts` and `tests` each run one tool. Exit 0 passes. The tool's finding code fails: 1, also 5 for `pytest` and 2 for `tsc`. Any other code, a timeout after 30 minutes or a missing tool blocks the step.

## Steps

`full`, the default, is CI's tier and includes the fast steps ([Spec 1, Steps](../superpowers/specs/2026-10-14-kit-and-setup-design.md#steps)). Steps run in the order below, with stacks sorted by directory. A project's own steps from `devctl_project` run last.

*Python* and *TypeScript* steps run once in each stack of that kind. *All* steps run once at the repository root, and are all that an `agnostic` stack runs.

| Step | Tier | Stack | Fails when | Settings |
| --- | --- | --- | --- | --- |
| `install` | fast | TypeScript | Only with `--install`. Never fails. Blocked without `package-lock.json`, or when `npm ci` exits non-zero | None |
| `format` | fast | Python | `ruff format --check .` would change a file | `[tool.ruff]` |
| `lint` | fast | Python | `ruff check` reports a finding | `[tool.ruff.lint]` |
| `format` | fast | TypeScript | `prettier --check .` would change a file | `.prettierrc.json`, `.prettierignore` |
| `lint` | fast | TypeScript | `eslint --max-warnings 0 .` reports a finding | `eslint.config.js` |
| [`map`](../superpowers/specs/2026-10-14-kit-and-setup-design.md#map-rules) | fast | All | A map rule breaks: guide links, coverage or reachability, [Pattern](pattern-format.md) fields, Rule endings, skill layout, root documents or Corrections ledger entries | `[map]` |
| `exceptions` | fast | All | A suppression, such as `# noqa`, `eslint-disable`, `@ts-expect-error` or a test `skip`, lacks an `rs-exception: EX-<n>` marker with a matching entry | `exceptions.toml`, `[kit] exclude` |
| `file-size` | fast | All | A source file under `[map] source_roots` has over 500 lines and no `file-size` exception, or the exception is stale. Not applicable without `source_roots` | `[map] source_roots`, `exceptions.toml`, `[kit] exclude` |
| `kit` | fast | All | `kit.lock` is unreadable, or a managed file that `[kit] exclude` does not cover is missing | `[kit] exclude` |
| `types` | full | Python | `mypy` fails | `[tool.mypy]` |
| `contracts` | full | Python | `lint-imports` fails, for a broken contract or its own error | `[tool.importlinter]` |
| [`dead-code`](../superpowers/specs/2026-10-14-kit-and-setup-design.md#dead-code) | full | Python | `vulture` or `deptry` reports unused code or dependencies, or an import that no dependency covers | `[tool.vulture]`, `[tool.deptry]` |
| `tests` | full | Python | `pytest` fails or collects no tests | `[tool.pytest.ini_options]` |
| `audit` | full | Python | `pip-audit` finds a known vulnerability in the locked dependencies | None |
| `types` | full | TypeScript | `tsc --noEmit` reports an error | `tsconfig.json` |
| `dead-code` | full | TypeScript | `knip` reports unused code or dependencies, or an unlisted dependency, binary or unresolved import | `knip.jsonc` |
| `tests` | full | TypeScript | `vitest run` fails | `vite.config.ts` |
| `audit` | full | TypeScript | `npm audit --json` finds a known vulnerability. Blocked without `package-lock.json` | None |
| `secrets` | full | All | `gitleaks` finds a secret in the change's commits, or in the whole history without a base. It scans no uncommitted change | `.gitleaks.toml`, `.gitleaksignore` |
| `workflows` | full | All | `zizmor` reports a finding in a GitHub Actions workflow. Not applicable without one | `zizmor.yml`, `zizmor.yaml`, `.github/zizmor.yml`, `.github/zizmor.yaml` |
| [`diff`](../superpowers/specs/2026-10-14-kit-and-setup-design.md#diff-policy) | full | All | An undeclared removed test, an assertion that cannot fail, or a new `autouse` fixture without an exception | `[tests] unit`, `[kit] exclude` |
| [`evidence`](../superpowers/specs/2026-10-14-kit-and-setup-design.md#evidence) | full | All | The body lacks an `## Evidence` section, a command with its result or a `Not covered:` line that has text | None |

Five steps have more conditions than the table shows:

- `exceptions` also fails when an entry in `exceptions.toml` matches no suppression.
- The Python `dead-code` is blocked when `[dependency-groups] dev` lacks `vulture` or `deptry`, or `[tool.vulture] paths` is unset.
- `secrets` is blocked when `gitleaks` is not on `PATH`.
- `diff` also fails when a changed test file does not parse at head. It fails a change over 1,500 counted lines without a declared overage. It lists Protected paths without failing on them.
- `evidence` also fails on an unreadable `Removed tests:` item. A command is a ``- `cmd`: result`` item, or a fenced transcript that starts with `$ ` and shows at least one more line.

`[map]`, `[kit]` and `[tests]` are in `.rapid-ship/project.toml`, beside `exceptions.toml` ([Settings files](settings-files.md#projecttoml)). The `[tool.…]` and `[dependency-groups]` tables are in the stack's `pyproject.toml` ([Spec 1, Python guardrail settings](../superpowers/specs/2026-10-14-kit-and-setup-design.md#python-guardrail-settings)). Ruff, mypy, pytest and import-linter can also read these files:

- `ruff.toml` and `.ruff.toml`
- `mypy.ini` and `.mypy.ini`
- `pytest.ini`, `.pytest.ini`, `pytest.toml` and `.pytest.toml`
- `setup.cfg`, `tox.ini` and `.importlinter`

zizmor reads its settings file at the repository root or in `.github/`. gitleaks reads its two files at the root only. The Protected set lists every settings file named here, because a settings file can switch its check off.

Python steps read `uv.lock` through `uv … --locked`, so each stack needs its lock. Besides `npm`, TypeScript steps run the tools in `node_modules/.bin`. `map` reads only tracked files, staged ones included. `diff` leaves `.md`, `.txt`, `.log`, binary, Kit-managed and lock files out of its count.

`file-size` counts `.py` and `.pyi` files in a Python stack, `.ts` and `.tsx` in a TypeScript one, any UTF-8 text file in an agnostic one. It skips managed Kit files that `[kit] exclude` does not cover.

The full tier needs network access: `audit` is blocked while the network is unreachable. `workflows` and a Python stack's `audit` run through `uv tool run --isolated`; a TypeScript stack's `audit` and `install` run npm. In a sandbox that stopped uv writing its tools directory, the [hello-rapid-ship trial](../trials/2026-10-26-hello-rapid-ship.md#the-worker) recorded `audit` and `workflows` blocked. A writable `UV_TOOL_DIR` cleared it.

In the sandboxed headless Session of the [trial of 2026-12-10](../trials/2026-12-10-typescript-and-stacks.md#results), the full check with `--install` passed 20 steps. The owner had allowed writes to `~/.cache/uv` and `~/.npm` and seven network domains, among them `registry.npmjs.org`. Its `excludedCommands` listed `gh *`, `./devctl as *` and `./devctl doctor *`, and uv's tools directory stayed read-only.

## Several stacks

Each stack's own steps run in its directory with its tools and settings ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#several-stacks)). Unless the project has one stack at the root, a step's name ends with its directory, so a failure names its stack. Two stacks in one directory add the stack's name: `lint (., python)`.

This example assumes two Python stacks, made with `rapid-ship init --stack python=backend --stack python=worker`. Each is locked with `uv lock` in its directory, and `worker/` holds an unused import:

**Terminal**

```sh
./devctl check --tier fast
```

Expected result:

```text
passed         format (backend)
passed         lint (backend)
passed         format (worker)
failed         lint (worker)
    src/my_project/extra.py:1:8: F401 [*] `os` imported but unused
    Found 1 error.
    [*] 1 fixable with `--fix`.
passed         map
passed         exceptions
passed         file-size
passed         kit
```

The command exits 1. The path is relative to `worker/`, where the tool runs.

Recorded with Kit 0.2.0 on 2026-11-12.

## Output

Text output is one line per step: its status, then its name, with details indented below. `--json` prints a list of objects with `name`, `status` and `details`. Its `status` is the raw value, so a step with nothing to examine is `not_applicable`, where the text says `not applicable`.

This example assumes a locked Python project with `source_roots = []` under `[map]`, so `file-size` has nothing to examine:

**Terminal**

```sh
./devctl check --tier fast --json
```

Expected result:

```json
[
  {
    "name": "format",
    "status": "passed",
    "details": []
  },
  {
    "name": "lint",
    "status": "passed",
    "details": []
  },
  {
    "name": "map",
    "status": "passed",
    "details": []
  },
  {
    "name": "exceptions",
    "status": "passed",
    "details": []
  },
  {
    "name": "file-size",
    "status": "not_applicable",
    "details": [
      "no [map] source_roots"
    ]
  },
  {
    "name": "kit",
    "status": "passed",
    "details": []
  }
]
```

The command exits 0.

Recorded with Kit 0.2.0 on 2026-11-12.

## Where it runs

`check` runs in these places ([Spec 1, Where check runs](../superpowers/specs/2026-10-14-kit-and-setup-design.md#where-check-runs)):

| Where | Tier | How |
| --- | --- | --- |
| The pre-commit hook | `fast` | [`.githooks/pre-commit`](https://github.com/proxy-hatch/rapid-ship/blob/main/rapid_ship/templates/common/.githooks/pre-commit) runs `./devctl check --tier fast`, but only when `core.hooksPath` is `.githooks`. `git commit --no-verify` skips the hook |
| CI | `full` | [`.github/workflows/devctl-check.yml`](https://github.com/proxy-hatch/rapid-ship/blob/main/rapid_ship/templates/common/.github/workflows/devctl-check.yml) runs `./devctl check --tier full --install` in a job named `devctl check` |
| By hand | Either | The seeded root guide asks each agent to run it, and fix what it reports, before it opens a pull request |

`rapid-ship init` leaves `core.hooksPath` unset. The `rs-setup` skill's Checks step names `git config core.hooksPath .githooks`.

CI starts when a pull request is opened, pushed to, reopened or edited, and when `main` or `master` gets a push. CI runs every night and on demand. A push to any other branch that has no pull request starts nothing.

For a pull request, `actions/checkout` checks out GitHub's merge commit ([`check/__init__.py`](https://github.com/proxy-hatch/rapid-ship/blob/main/tools/devctl/devctl/check/__init__.py)). The steps run on the merge of the base and the head, not on the head commit. GitHub records the result as a check run named `devctl check` on the head commit, which the merge guard reads ([`merge_guard_github.py`](https://github.com/proxy-hatch/rapid-ship/blob/main/tools/devctl/devctl/merge_guard_github.py)).

The [hello-rapid-ship trial](../trials/2026-10-26-hello-rapid-ship.md) recorded the hook passing six steps ([step 3](../trials/2026-10-26-hello-rapid-ship.md#3-setup-by-hand)) and CI passing all 15 ([step 8](../trials/2026-10-26-hello-rapid-ship.md#8-the-setup-pr)). It used a Python project, with Kit 0.2.0 on 2026-10-26.

## Examples

In a new project, before `uv lock`:

**Terminal**

```sh
./devctl check --tier fast
```

Expected result:

```text
failed         format
    Using CPython 3.15.2
    Creating virtual environment at: .venv
    error: Unable to find lockfile at `uv.lock`, but `--locked` was provided. To create a lockfile, run `uv lock` or `uv sync` without the flag.
failed         lint
    error: Unable to find lockfile at `uv.lock`, but `--locked` was provided. To create a lockfile, run `uv lock` or `uv sync` without the flag.
passed         map
passed         exceptions
passed         file-size
passed         kit
```

The command exits 1. The `Using CPython` line names your own interpreter. It and the `Creating virtual environment` line appear only on the first `uv run` in a project. After `uv lock`, the fast tier passes six steps and exits 0.

`check` exits 2 and runs no step when it cannot start, so these examples need no lock. Run them in a scratch project, because the third needs `every_pr = "yes"` written into `.rapid-ship/project.toml`. The fourth runs from a directory outside any Git work tree:

**Terminal**

```sh
./devctl check --tier fast --base nonsense
./devctl check --tier fast --pr-body missing.md
./devctl check --tier fast   # with every_pr = "yes" in .rapid-ship/project.toml
(cd ~/not-a-repo && ~/work/my-project/devctl check --tier fast)
```

Expected result:

```text
devctl check: --base nonsense is not a commit
devctl check: cannot read the PR body: [Errno 2] No such file or directory: 'missing.md'
devctl check: .rapid-ship/project.toml [escalation] every_pr: expected true or false
devctl check: git rev-parse: fatal: not a git repository (or any of the parent directories): .git
```

Each command exits 2 and prints its line to stderr.

Recorded with Kit 0.2.0 on 2026-11-12.

## Not covered

- More than one TypeScript stack. The [trial of 2026-12-10](../trials/2026-12-10-typescript-and-stacks.md#results) ran the fast tier (8 steps) and the full tier with `--install` (20 steps, `diff` and `evidence` not applicable).
- The full tier. Its rows come from the code. [Evidence, not reports](../concepts/evidence-not-reports.md) records one run of all 15 steps.

## Next

See [devctl doctor and devctl as](devctl-doctor-and-as.md).
