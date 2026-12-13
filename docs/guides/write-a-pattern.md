---
title: Write a Pattern
sidebar_position: 11
status: built
status_detail: plan 5
---

# Write a Pattern

Write a Pattern that `devctl check` accepts and that names the check enforcing it.

## Works with

A Python stack made by `rapid-ship init`, in a terminal on macOS. No Harness is involved. Not covered: a TypeScript stack, and any coding agent writing the Pattern.

## Before you start

The example assumes a Python project made with `rapid-ship init --stack python --owner example-owner --name my-project`. `my_project` is its package. The Kit branch is merged into `main`, `uv lock` has run, `core.hooksPath` is set to `.githooks`, and Agent identity is off. Every run uses the fast tier.

Agents may add a Pattern. Changing an existing Pattern needs the owner ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#patterns)). The `map` step reads tracked files only ([Map rules](../superpowers/specs/2026-10-14-kit-and-setup-design.md#map-rules)), so you stage every file that the Pattern names.

## The example

Reviewers keep asking contributors to read files through one helper, so that a missing file names its path and the next step. The helper exists as the `read_text` function below. Ruff's PTH123 rule flags the bypass, the built-in `open()`, and a test pins the helper's error.

## Steps

### 1. Choose what enforces the Pattern

A Pattern is worth writing when something fails if someone bypasses it. List that something in `enforced_by`. Each entry is `<kind>:<value>` ([References](../superpowers/specs/2026-10-14-kit-and-setup-design.md#references)):

| Points at | Example | Resolves when |
| --- | --- | --- |
| A rule | `ruff:PTH123` | Ruff selects the rule in `pyproject.toml` |
| A test | `test:tests/test_files.py::test_a_missing_file_names_its_path` | A tracked file holds the test |
| A check | `check:file-size` | The `devctl check` step exists, a step of your own included |

A banned API, an import contract and a type fixture work the same way ([reference kinds](../reference/pattern-format.md#how-references-resolve)). [Turn a review comment into a check](turn-a-review-comment-into-a-check.md) adds a step of your own. Once step 2 has written `src/my_project/files.py` and `tests/test_files.py`, you can hand steps 3 and 4 to your coding agent:

**Your coding agent**

```text
Write a Pattern for the task "Read a text file". Use src/my_project/files.py as the reference. Save it as docs/patterns/read-a-text-file.md, with front matter task, reference and enforced_by. Enforce it with ruff:PTH123 and the test test_a_missing_file_names_its_path in tests/test_files.py. Add a ## Lessons section. Stage the files and run ./devctl check --tier fast.
```

Expected result:

```text
Not covered: no recorded run
```

### 2. Write the reference and its test

Save the reference as `src/my_project/files.py`:

```python
"""Read a text file, or report what to do when that fails."""

from pathlib import Path

from my_project.errors import UsageError


def read_text(path: Path) -> str:
    """The file's text, or a UsageError that names the path and the next step."""
    try:
        return path.read_text(encoding="utf-8")
    except OSError as error:
        raise UsageError(f"cannot read {path}", "check that the file exists") from error
```

Save its test as `tests/test_files.py`:

```python
from pathlib import Path

import pytest

from my_project.errors import UsageError
from my_project.files import read_text


def test_a_file_is_read_as_text(tmp_path: Path) -> None:
    path = tmp_path / "notes.txt"
    path.write_text("hello\n", encoding="utf-8")

    assert read_text(path) == "hello\n"


def test_a_missing_file_names_its_path(tmp_path: Path) -> None:
    missing = tmp_path / "missing.txt"

    with pytest.raises(UsageError, match=r"missing\.txt"):
        read_text(missing)
```

**Terminal**

```sh
uv run pytest -q tests/test_files.py
```

Expected result:

```text
..                                                                       [100%]
2 passed in 0.01s
```

The command exits 0.

### 3. Write the Pattern

Save the Pattern as `docs/patterns/<name>.md`. Here `<name>` is `read-a-text-file`:

```markdown
---
task: Read a text file
reference: src/my_project/files.py
enforced_by:
  - ruff:PTH123
  - test:tests/test_files.py::test_a_missing_file_names_its_path
---
# Read a text file

Read text through `my_project.files.read_text`, so a failure names the path and the next step.

This applies wherever code reads a file that the user names. The bypass this bans is the built-in `open()`, which Ruff flags as PTH123.

## Lessons

- `read_text` takes a `Path`, so a caller cannot pass a bare string.
- It raises a `UsageError` from the `OSError`, so the traceback keeps the cause.
- The message names the path and says what to check next.
```

The text after the front matter states the rule, when it applies and the bypass it bans. The `## Lessons` section says what the reference does right. The [Pattern format](../reference/pattern-format.md#fields) page defines each field.

### 4. Stage the files and run the fast tier

**Terminal**

```sh
git add docs/patterns/read-a-text-file.md src/my_project/files.py tests/test_files.py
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

The command exits 0. The `map` step skips a file that Git does not track ([Map rules](../superpowers/specs/2026-10-14-kit-and-setup-design.md#map-rules)), so an unstaged Pattern prints `passed` without being read. Stage the reference and the test as well.

### 5. Break the Pattern on purpose

First misspell the test name in `enforced_by`, as `test_a_missing_file_names_the_path`, and run the fast tier again.

**Terminal**

```sh
./devctl check --tier fast
```

Expected result:

```text
passed         format
passed         lint
failed         map
    docs/patterns/read-a-text-file.md: test:tests/test_files.py::test_a_missing_file_names_the_path: tests/test_files.py has no test named test_a_missing_file_names_the_path
passed         exceptions
passed         file-size
passed         kit
```

The command exits 1. Restore the name, then delete the `## Lessons` heading and its bullets.

**Terminal**

```sh
./devctl check --tier fast
```

Expected result:

```text
passed         format
passed         lint
failed         map
    docs/patterns/read-a-text-file.md: ## Lessons is missing or empty
passed         exceptions
passed         file-size
passed         kit
```

The command exits 1. Restore the section. A third mistake is a reference that Git does not track. This message comes from its own run, with the reference and the test unstaged:

```text
docs/patterns/read-a-text-file.md: reference names src/my_project/files.py, which is not tracked; stage it with git add
docs/patterns/read-a-text-file.md: test:tests/test_files.py::test_a_missing_file_names_its_path: tests/test_files.py is not tracked; stage it with git add
```

The [Errors table](../reference/pattern-format.md#errors) lists the rest, such as invalid YAML in the front matter.

### 6. Try the bypass

A reference that resolves shows that the rule exists. It does not show that the rule catches the bypass. Write the bypass in `src/my_project/report.py` and run the fast tier:

```python
"""Print a report."""


def load(path: str) -> str:
    """The report text."""
    with open(path, encoding="utf-8") as handle:
        return handle.read()
```

**Terminal**

```sh
./devctl check --tier fast
```

Expected result:

```text
passed         format
failed         lint
    src/my_project/report.py:6:10: PTH123 `open()` should be replaced by `Path.open()`
    Found 1 error.
passed         map
passed         exceptions
passed         file-size
passed         kit
```

The command exits 1. Delete `report.py`.

## What you have now

- A Pattern that `map` validates on every commit. Its reference exists, and each `enforced_by` entry resolves.
- A bypass that fails the `lint` step.
- A new Pattern file. The owner adds its CODEOWNERS line or merges the pull request that adds it, so that later changes to it need the owner ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#patterns)).

## Your own project

| Example input | Yours |
| --- | --- |
| `Read a text file` | The recurring task, in a few words |
| `src/my_project/files.py` | The code that you want others to copy |
| `ruff:PTH123` and the test | What fails when someone bypasses the Pattern |
| `read-a-text-file.md` | A new file name in `docs/patterns/` |

A new Ruff rule or banned API goes in `pyproject.toml`, whose changes the owner merges. Start from the [Starter Patterns](../reference/pattern-format.md#starter-patterns). `rapid-ship init` seeds four for a Python project, with their reference code and tests.

## Recorded with

The outputs come from real runs of the fast tier and of `pytest` in a scratch project made with the options above.

Recorded with Kit 0.2.0 on 2026-11-12.

## Next

- [Pattern format](../reference/pattern-format.md) lists every field, reference kind and error.
- [The four rungs](../concepts/four-rungs.md) explains when a rule needs a Pattern.
- [Turn a review comment into a check](turn-a-review-comment-into-a-check.md) adds a step that a Pattern can name.
