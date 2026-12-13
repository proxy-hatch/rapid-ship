---
title: Turn a review comment into a check
sidebar_position: 10
status: built
status_detail: plans 3 and 5
---

# Turn a review comment into a check

Put a repeated review comment on the right rung, and add a check that fails the next change.

## Works with

A Python stack made by `rapid-ship init`, in a terminal on macOS. No Harness is involved. Not covered: a TypeScript stack, and any coding agent writing the step.

## Before you start

The example assumes a Python project made with `rapid-ship init --stack python --owner example-owner --name my-project`. `my_project` is its package. The Kit branch is merged into `main`, `uv lock` has run, `core.hooksPath` is set to `.githooks`, and Agent identity is off. You work on a branch named `add-billing`.

The Kit seeds `tools/devctl/devctl_project/` once, and the project owns it afterwards ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#who-owns-what)). `tools/devctl/` is in the [Protected set](../concepts/four-rungs.md#the-protected-set), so the owner merges the pull request that adds a step. Claude Code's guardrail G5 asks the owner before an edit to a Protected path, unless the project sets [`protected_edits`](../reference/settings-files.md#projecttoml) to `false`. A headless Session in the [hello-rapid-ship trial](../trials/2026-10-26-hello-rapid-ship.md#the-guardrails) saw that ask as a denial. The [agy and Codex wiring](../concepts/guardrails-and-their-limits.md#limits) gives no ask.

## The example

A Reviewer keeps asking for a test file for each new module. A change that a Reviewer required of an agent's work is a [Correction](../../GLOSSARY.md). You want the next change to fail before it reaches a Reviewer.

## Steps

### 1. Choose the rung

[The four rungs](../concepts/four-rungs.md) say where a rule goes. Ask what can decide the comment without a model.

| The comment | Rung | Where it goes |
| --- | --- | --- |
| Read settings through one module, not `os.environ` | 1 and 2 | A Pattern that bans the bypass ([Write a Pattern](write-a-pattern.md)) |
| Remove the unused import | 2 | A tool setting: the `lint` step already runs Ruff |
| Add a test file for each module | 2 | A check step of the project's own |
| Prefer small interfaces | 3 | An advisory Rule or a skill |
| Billing changes need the owner | 4 | A path in the Protected set |

A Pattern removes a misuse with one supported way, and a check bans the bypass. An advisory Rule or a skill carries a comment that no machine can decide. The seeded `pyproject.toml` has no Ruff rule, pytest option or import-linter contract that requires a test file for each module. The example needs a step of its own. Steps 2 to 5 (Read the extension point, Write the test first, Make the test pass, Register the step) can go to your coding agent:

**Your coding agent**

```text
Add a check step to this project's devctl. Name it module-tests, in the fast tier. It fails when a module directly under src/my_project has no tests/test_<module>.py, and its message names the missing file. Read tools/AGENTS.md and tools/devctl/devctl_project/__init__.py first. Keep the rule in a file that imports nothing from devctl. Have the test load that file by its path. Write the test first and run it red. Then make it pass, register the step in check_steps(), and run ./devctl check --tier fast.
```

Expected result:

```text
Not covered: no recorded run
```

### 2. Read the extension point

Read the guide and the seeded file before you write a line. `tools/AGENTS.md` says:

```text
`devctl/` is this project's devctl, vendored by rapid-ship. Do not edit `devctl/devctl/`; `rapid-ship sync` replaces it. Add project verbs and check steps in `devctl/devctl_project/`.
```

The seeded `tools/devctl/devctl_project/__init__.py` holds three hooks:

```python
"""Project verbs and extra check steps for this repository's devctl.

rapid-ship writes this package once; the project owns it afterwards.
"""

from __future__ import annotations

import argparse

from devctl.check.steps import Step
from devctl.metrics.api import Metric


def register(commands: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    """Add project verbs. Each verb sets a handler that returns the exit code:

    verb = commands.add_parser("seed-demo", help="Load demo data")
    verb.set_defaults(handler=seed_demo)
    """


def check_steps() -> list[Step]:
    """Return extra steps for ./devctl check."""
    return []


def metrics() -> list[Metric]:
    """Return project-defined metrics for ./devctl metrics.

    Each metric must be deterministic and must not run a model; devctl cannot check either. A
    metric that needs a credential other than the GitHub token reads it from the environment.
    """
    return []
```

A step has a `name`, a `tier` of `fast` or `full`, and a `run(context)` method. `run` returns `passed`, `failed`, `blocked` or `not_applicable`, with detail lines ([`steps.py`](https://github.com/proxy-hatch/rapid-ship/blob/main/rapid_ship/templates/common/tools/devctl/devctl/check/steps.py)). The pre-commit hook runs the fast tier, and a project's steps run after the Kit's ([devctl check](../reference/devctl-check.md#steps)). The seeded Ruff and mypy settings skip `tools/devctl`, so only your test and your review check the step's code.

### 3. Write the test first

The project's tests cannot import devctl. devctl needs PyYAML, which the project's environment lacks. With `tools/devctl` on the import path, `import devctl_project` fails with `No module named 'yaml'`. Without it, the import fails with `No module named 'devctl_project'`. Keep the rule in a file that imports nothing from devctl. The test loads that file by its path. Save the test as `tests/test_missing_tests.py`:

```python
import importlib.util
from pathlib import Path
from types import ModuleType

RULE = Path(__file__).parents[1] / "tools/devctl/devctl_project/missing_tests.py"


def load_rule() -> ModuleType:
    # devctl imports PyYAML, which this environment lacks, so load the rule by its path.
    spec = importlib.util.spec_from_file_location("missing_tests", RULE)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


missing_test_files = load_rule().missing_test_files
SOURCE_ROOTS = ["src/my_project"]


def test_a_module_without_a_test_file_is_reported() -> None:
    files = ["src/my_project/billing.py", "tests/test_import.py"]

    assert missing_test_files(files, SOURCE_ROOTS) == [
        "src/my_project/billing.py: add tests/test_billing.py"
    ]


def test_a_module_with_its_test_file_passes() -> None:
    files = ["src/my_project/billing.py", "tests/test_billing.py"]

    assert missing_test_files(files, SOURCE_ROOTS) == []


def test_the_package_init_and_subpackages_need_no_test_file() -> None:
    files = ["src/my_project/__init__.py", "src/my_project/sub/deep.py"]

    assert missing_test_files(files, SOURCE_ROOTS) == []
```

Create the rule as a stub that returns nothing. The test can then run and fail for the right reason. Save it as `tools/devctl/devctl_project/missing_tests.py`:

```python
"""The rule behind the module-tests step.

It imports nothing from devctl, so a test can load this file by its path.
"""

from collections.abc import Sequence


def missing_test_files(files: Sequence[str], source_roots: Sequence[str]) -> list[str]:
    return []
```

**Terminal**

```sh
uv run pytest -q tests/test_missing_tests.py
```

Expected result:

```text
F..                                                                      [100%]
=================================== FAILURES ===================================
________________ test_a_module_without_a_test_file_is_reported _________________

    def test_a_module_without_a_test_file_is_reported() -> None:
        files = ["src/my_project/billing.py", "tests/test_import.py"]

>       assert missing_test_files(files, SOURCE_ROOTS) == [
            "src/my_project/billing.py: add tests/test_billing.py"
        ]
E       AssertionError: assert [] == ['src/my_proj...t_billing.py']
E
E         Right contains one more item: 'src/my_project/billing.py: add tests/test_billing.py'
E         Use -v to get more diff

tests/test_missing_tests.py:25: AssertionError
=========================== short test summary info ============================
FAILED tests/test_missing_tests.py::test_a_module_without_a_test_file_is_reported
1 failed, 2 passed in 0.01s
```

The command exits 1. The page drops the trailing spaces that pytest prints on two lines. The test about the missing file fails, as it should. The other two pass, because the stub reports nothing.

### 4. Make the test pass

Replace the stub with the rule:

```python
"""The rule behind the module-tests step.

It imports nothing from devctl, so a test can load this file by its path.
"""

from collections.abc import Sequence
from pathlib import PurePosixPath


def missing_test_files(files: Sequence[str], source_roots: Sequence[str]) -> list[str]:
    """One message for each module directly under a source root without its test file.

    A module `<root>/billing.py` needs `tests/test_billing.py`.
    """
    present = set(files)
    problems = []
    for root in source_roots:
        tests = PurePosixPath(root).parent.parent / "tests"
        for path in sorted(files):
            module = PurePosixPath(path)
            if module.parent != PurePosixPath(root) or module.suffix != ".py":
                continue
            if module.stem == "__init__":
                continue
            expected = (tests / f"test_{module.stem}.py").as_posix()
            if expected not in present:
                problems.append(f"{path}: add {expected}")
    return problems
```

**Terminal**

```sh
uv run pytest -q tests/test_missing_tests.py
```

Expected result:

```text
...                                                                      [100%]
3 passed in 0.00s
```

The command exits 0.

### 5. Register the step

Add the step to `tools/devctl/devctl_project/__init__.py`, and return it from `check_steps()`:

```python
"""Project verbs and extra check steps for this repository's devctl.

rapid-ship writes this package once; the project owns it afterwards.
"""

from __future__ import annotations

import argparse

from devctl.check.steps import (
    CheckContext,
    Step,
    StepResult,
    Tier,
    failed,
    not_applicable,
    passed,
)
from devctl.metrics.api import Metric

from devctl_project.missing_tests import missing_test_files


def register(commands: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    """Add project verbs. Each verb sets a handler that returns the exit code:

    verb = commands.add_parser("seed-demo", help="Load demo data")
    verb.set_defaults(handler=seed_demo)
    """


class ModuleTestsStep:
    """Every module directly under a source root has a test file named for it."""

    name = "module-tests"
    tier: Tier = "fast"

    def run(self, context: CheckContext) -> StepResult:
        if not context.project.source_roots:
            return not_applicable(self.name, "no [map] source_roots")
        files = context.repo.files()
        problems = missing_test_files(files, context.project.source_roots)
        return failed(self.name, *problems) if problems else passed(self.name)


def check_steps() -> list[Step]:
    """Return extra steps for ./devctl check."""
    return [ModuleTestsStep()]


def metrics() -> list[Metric]:
    """Return project-defined metrics for ./devctl metrics.

    Each metric must be deterministic and must not run a model; devctl cannot check either. A
    metric that needs a credential other than the GitHub token reads it from the environment.
    """
    return []
```

**Terminal**

```sh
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
passed         module-tests
```

The command exits 0. The new step comes last, because project steps run after the Kit's. The skeleton has a test file for each of its modules, so the step passes. Without `[map] source_roots`, it prints `not applicable`, because it examined nothing. Commit the test, the rule and the step together:

**Terminal**

```sh
git add tests tools
git commit -m "feat: check that each module has a test file"
```

Expected result:

```text
passed         format
passed         lint
passed         map
passed         exceptions
passed         file-size
passed         kit
passed         module-tests
[add-billing bc0415d] feat: check that each module has a test file
 3 files changed, 93 insertions(+), 2 deletions(-)
 create mode 100644 tests/test_missing_tests.py
 create mode 100644 tools/devctl/devctl_project/missing_tests.py
```

The pre-commit hook ran the new step. The commit hash is the example project's own.

### 6. Watch the next change fail

Add a module without a test file. Save it as `src/my_project/billing.py`:

```python
"""Price a basket."""


def total(prices: list[int]) -> int:
    """The sum of the prices."""
    return sum(prices)
```

**Terminal**

```sh
git add src/my_project/billing.py
git commit -m "feat: add billing"
git log --oneline -1
```

Expected result:

```text
passed         format
passed         lint
passed         map
passed         exceptions
passed         file-size
passed         kit
failed         module-tests
    src/my_project/billing.py: add tests/test_billing.py
bc0415d feat: check that each module has a test file
```

The commit exits 1 and makes no commit: the log still ends at the step's commit. Add the test file the message names. Save it as `tests/test_billing.py`:

```python
from my_project.billing import total


def test_total_adds_the_prices() -> None:
    assert total([2, 3]) == 5
```

**Terminal**

```sh
git add tests/test_billing.py
git commit -m "feat: add billing"
```

Expected result:

```text
passed         format
passed         lint
passed         map
passed         exceptions
passed         file-size
passed         kit
passed         module-tests
[add-billing adc6dc8] feat: add billing
 2 files changed, 11 insertions(+)
 create mode 100644 src/my_project/billing.py
 create mode 100644 tests/test_billing.py
```

The commit succeeds.

## What you have now

- A step that the pre-commit hook runs on every commit.
- The same step in CI, because the full tier includes the fast steps ([Where `check` runs](../reference/devctl-check.md#where-it-runs)).
- A test that `uv run pytest` runs, and that the `tests` step runs in the full tier.
- A check that fails on the author's machine, before a Reviewer sees the change that would have drawn a Correction.

## Your own project

| Example input | Yours |
| --- | --- |
| "Add a test file for each module" | Your repeated comment, in a form that a machine can decide |
| `src/my_project` and `tests/test_<module>.py` | Your source roots and test layout. The step reads `[map] source_roots` |
| `module-tests` | A step name that says what it checks |

The step reads file names. It does not run the tests or judge them, and it skips modules in subpackages. A comment that needs judgement, such as "name this better", stays an advisory Rule. Name the step in a Pattern as `check:module-tests`, so that the Pattern says what enforces it ([Write a Pattern](write-a-pattern.md)). The owner merges the pull request that adds the step.

## Recorded with

The outputs come from real runs in a scratch project made with the options above.

Recorded with Kit 0.2.0 on 2026-11-12.

## Next

- [The four rungs](../concepts/four-rungs.md) explains how to choose a rung.
- [devctl check](../reference/devctl-check.md) lists the steps that yours joins.
- [Write a Pattern](write-a-pattern.md) covers the first rung.
