---
title: Write a PR's Evidence section
sidebar_position: 8
status: built
status_detail: plans 3 and 5
---

# Write a PR's Evidence section

Write the Evidence section of a pull request so that `devctl check` accepts it, and see what the check rejects.

## Works with

A Python stack made by `rapid-ship init`, in a terminal on macOS, with Git, uv, gitleaks 8.30.1 on `PATH` and network access. No Harness is involved. Not covered: a TypeScript stack and any coding agent writing the section. A [trial of 2026-12-10](../trials/2026-12-10-typescript-and-stacks.md#results) recorded CI reading a pull request body: the first run failed `evidence`, and the second passed after one edit.

## Before you start

The example assumes a Python project made with `rapid-ship init --stack python --owner example-owner --name my-project`, and Agent identity is off. `my_project` is its package. The Kit branch is merged into `main`, `uv lock` has run, and `core.hooksPath` is set to `.githooks`.

You are on the branch `add-hello`, which holds one commit off `main`. The commit adds `src/my_project/hello.py` and `tests/test_hello.py`, and it deletes the placeholder test `tests/test_import.py`. The full tier needs gitleaks on `PATH` for `secrets`, and network access for `audit`.

## The example

The commit adds this function as `src/my_project/hello.py`:

```python
"""A greeting."""


def greeting(name: str) -> str:
    """The greeting for a name."""
    return f"Hello, {name}!"
```

It adds these tests as `tests/test_hello.py`:

```python
from my_project.hello import greeting


def test_the_greeting_names_the_person() -> None:
    assert greeting("Ada") == "Hello, Ada!"


def test_the_greeting_keeps_the_name_as_given() -> None:
    assert greeting("ada lovelace") == "Hello, ada lovelace!"
```

It deletes the seeded placeholder test `tests/test_import.py`, which holds `test_package_imports`.

**Terminal**

```sh
git diff --stat main..HEAD
```

Expected result:

```text
 src/my_project/hello.py | 6 ++++++
 tests/test_hello.py     | 9 +++++++++
 tests/test_import.py    | 7 -------
 3 files changed, 15 insertions(+), 7 deletions(-)
```

The agent that opens the pull request writes its Evidence section, following the [`rs-pr` skill](https://github.com/proxy-hatch/rapid-ship/blob/main/rapid_ship/templates/common/.agents/skills/rs-pr/SKILL.md). The `evidence` and `diff` steps check it. CI runs both when a pull request is opened, pushed to, reopened or edited. Locally, `--base` and `--pr-body` give the full tier a base and a body.

## Steps

### 1. Write a first body

Save this body as `pr-body.md` in the project root. Do not commit it.

```markdown
## Summary

Adds the `greeting` function and replaces the placeholder import test.

## Evidence

All tests pass.
```

### 2. Run the full tier with the body

**Terminal**

```sh
./devctl check --tier full --base main --pr-body pr-body.md
```

Expected result:

```text
passed         format
passed         lint
passed         map
passed         exceptions
passed         file-size
passed         kit
passed         types
passed         contracts
passed         dead-code
passed         tests
passed         audit
passed         secrets
passed         workflows
failed         diff
    removed behavioural test tests/test_import.py::test_package_imports: declare it under 'Removed tests:' in the PR's Evidence section
    diff cap: 22 of 1,500 counted lines
failed         evidence
    Evidence: list a command you ran with its result, as '- `<command>`: <result>'
    Evidence: add a line starting 'Not covered:' that names what the commands do not show
```

The command exits 1. Thirteen steps passed, and the two steps that read the body failed. Each message names its fix:

| The message | What to write |
| --- | --- |
| `declare it under 'Removed tests:'` | A `Removed tests:` list with one item for each removed test |
| `list a command you ran with its result` | One item for each command, with its result |
| `add a line starting 'Not covered:'` | A line that names what the commands leave out |

### 3. Fix the body

Replace the body with this one:

```markdown
## Summary

Adds the `greeting` function and replaces the placeholder import test.

## Evidence

- `./devctl check --tier fast`: exit 0, six steps passed
- `uv run pytest -q`: exit 0, `13 passed`

Removed tests:
- `tests/test_import.py::test_package_imports`: replaced by the tests in `tests/test_hello.py`

Not covered: the full tier, which CI runs on this pull request.
```

**Terminal**

```sh
./devctl check --tier full --base main --pr-body pr-body.md
```

Expected result:

```text
passed         format
passed         lint
passed         map
passed         exceptions
passed         file-size
passed         kit
passed         types
passed         contracts
passed         dead-code
passed         tests
passed         audit
passed         secrets
passed         workflows
passed         diff
    removed behavioural test tests/test_import.py::test_package_imports: declared (replaced by the tests in `tests/test_hello.py`)
    diff cap: 22 of 1,500 counted lines
passed         evidence
```

The command exits 0. Each part of the [Evidence section](../concepts/evidence-not-reports.md#the-evidence-section) has a rule, which [Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#evidence) states:

- **A command with its result.** Write ``- `<command>`: <result>``. A fenced transcript also counts: a `$ ` command line and at least one line after it.
- **`Removed tests:`.** List each removed test as ``- `path::name`: reason``. The `diff` step compares the list with the real removals ([Diff policy](../superpowers/specs/2026-10-14-kit-and-setup-design.md#diff-policy)). The test counts as behavioural, because `[tests] unit` lists only `tests/unit/**`.
- **`Not covered:`.** Name what the commands do not show. The line needs text after the colon, and the step accepts `Not covered: nothing`.

### 4. Declare an overage only when the owner agreed

A change that adds and removes more than 1,500 counted lines fails `diff` ([Diff policy](../superpowers/specs/2026-10-14-kit-and-setup-design.md#diff-policy)). The count leaves out `.md`, `.txt` and `.log` files, binary files, Kit-managed files, `kit.lock` and lock files ([the `diff` step](../reference/devctl-check.md#steps)).

A fixture of 1,600 lines shows the failure. Start a second branch from `main` that adds it:

**Terminal**

```sh
git switch -c add-supplier-data main
mkdir tests/fixtures
yes 'acme,100' | head -n 1600 > tests/fixtures/suppliers.csv
git add tests/fixtures
git commit -m "test: add the supplier data"
```

Expected result:

```text
Switched to a new branch 'add-supplier-data'
passed         format
passed         lint
passed         map
passed         exceptions
passed         file-size
passed         kit
[add-supplier-data f474e89] test: add the supplier data
 1 file changed, 1600 insertions(+)
 create mode 100644 tests/fixtures/suppliers.csv
```

The commit hash is the example project's own. Save this body as `supplier-body.md`, so that Step 3's `pr-body.md` stays the body for Step 5. It has no `Over the diff cap:` line:

```markdown
## Summary

Adds the supplier data.

## Evidence

- `./devctl check --tier fast`: exit 0, six steps passed

Not covered: the full tier, which CI runs on this pull request.
```

**Terminal**

```sh
./devctl check --tier full --base main --pr-body supplier-body.md
```

Expected result:

```text
passed         format
passed         lint
passed         map
passed         exceptions
passed         file-size
passed         kit
passed         types
passed         contracts
passed         dead-code
passed         tests
passed         audit
passed         secrets
passed         workflows
failed         diff
    the change adds and removes 1600 counted lines, over the 1,500-line diff cap; split it, or, once the owner accepts the overage, add 'Over the diff cap: <reason>' to the PR's Evidence section
    diff cap: 1600 of 1,500 counted lines
passed         evidence
```

The command exits 1. Add an `Over the diff cap:` line to the Evidence section of `supplier-body.md`, above the `Not covered:` line. Add it only after the owner accepted the overage before the work:

```markdown
Over the diff cap: the fixture is one file of supplier data that splitting would only scatter
```

Run the same command again:

**Terminal**

```sh
./devctl check --tier full --base main --pr-body supplier-body.md
```

Expected result:

```text
passed         format
passed         lint
passed         map
passed         exceptions
passed         file-size
passed         kit
passed         types
passed         contracts
passed         dead-code
passed         tests
passed         audit
passed         secrets
passed         workflows
passed         diff
    diff cap: 1600 counted lines, over 1,500, declared: the fixture is one file of supplier data that splitting would only scatter
passed         evidence
```

The command exits 0. Step 4 is done, so go back to the branch of Step 3:

**Terminal**

```sh
git switch add-hello
```

Expected result:

```text
Switched to branch 'add-hello'
```

### 5. Open the pull request

You can open the pull request yourself and paste `pr-body.md`, or hand the step to your coding agent:

**Your coding agent**

```text
Open a pull request for this branch against main. Write its body as the rs-pr skill says. In the Evidence section, list each command you ran with its exit code and summary line. Declare each removed test under Removed tests: with a reason. End with a Not covered: line.
```

Expected result:

```text
Not covered: no recorded run
```

CI reads the body from the pull request and runs the full tier again whenever someone edits it ([Where `check` runs](../reference/devctl-check.md#where-it-runs)).

## What you have now

- A body that the `evidence` step accepts.
- A removed test that the `diff` step finds declared.
- The rule for an overage, which only the owner can accept.

The check reads the form of the section. It runs none of your commands, so it cannot tell a true result from a false one. [Evidence, not reports](../concepts/evidence-not-reports.md#what-a-pass-does-not-prove) lists what a pass leaves open. In Flight, the merge guard leaves a pull request with a declared removed behavioural test or an overage to the owner ([Modes](../concepts/modes.md)).

## Your own project

| Example input | Yours |
| --- | --- |
| `main` | The base branch of your pull request, passed as `--base` and named in your agent's prompt |
| `pr-body.md` | The body that you will paste into the pull request |
| `./devctl check --tier fast` and `uv run pytest -q` | The commands that you ran, each with its real result |
| `tests/test_import.py::test_package_imports` | Each test that your change removes, as `path::name` |

Without `--base`, [`diff`](../superpowers/specs/2026-10-14-kit-and-setup-design.md#diff-policy) uses the merge base with `origin`'s default branch when the clone knows it. Without `--pr-body`, [`evidence`](../superpowers/specs/2026-10-14-kit-and-setup-design.md#evidence) prints `not applicable`.

## Recorded with

The full-tier outputs of steps 2 and 3 ran in a clean linked worktree of a scratch project, at a committed head. The `diff` and `evidence` lines were printed again by those steps alone, on the files shown above. Step 4 shows two full-tier runs in a clean linked worktree of a scratch project, at the committed head of `add-supplier-data`. The output does not name the body file. The `diff` and `evidence` steps alone printed the same lines with `supplier-body.md`. The output of `git switch add-hello` was recorded on 2026-11-13.

Recorded with Kit 0.2.0 on 2026-11-12.

## Next

- [Evidence, not reports](../concepts/evidence-not-reports.md) explains what the section proves and what it leaves open.
- [devctl check](../reference/devctl-check.md) lists every step and option.
- [Record an exception](record-an-exception.md) covers the other declaration that `devctl check` requires.
