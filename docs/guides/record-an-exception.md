---
title: Record an exception
sidebar_position: 9
status: built
status_detail: plan 3
---

# Record an exception

Switch one check off for one line with the marker and entry that `devctl check` requires, then remove both again.

## Works with

A Python stack made by `rapid-ship init`, in a terminal on macOS. No Harness is involved. Not covered: a TypeScript stack.

## Before you start

The example assumes a Python project made with `rapid-ship init --stack python --owner example-owner --name my-project`. `my_project` is its package. The Kit branch is merged into `main`, `uv lock` has run, `core.hooksPath` is set to `.githooks`, and Agent identity is off. Every run uses the fast tier. The seeded Ruff settings select the `S` rules, which flag the call below.

Prefer to fix the cause. An exception records a choice that the owner accepted, and nothing counts exceptions ([Exceptions instead of ratchets](../concepts/four-rungs.md#exceptions-instead-of-ratchets)).

## The example

A function runs the project's build tool with arguments that its caller fixes. Ruff flags the call as S603, a subprocess call without a shell. You decide that the call is safe.

## Steps

### 1. See what a bare suppression does

Save this as `src/my_project/build.py`. The `# noqa` comment silences Ruff.

```python
"""Run the project's build tool."""

import subprocess


def build(args: list[str]) -> None:
    """Run the build tool with the arguments the caller fixed."""
    subprocess.run(args, check=True)  # noqa: S603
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
failed         exceptions
    src/my_project/build.py:8: suppression S603 needs '# rs-exception: EX-<n>' and an entry in .rapid-ship/exceptions.toml
passed         file-size
passed         kit
```

The command exits 1. `lint` passes, because `# noqa` silences Ruff. `exceptions` fails, because it requires a record for every suppression, such as a `# noqa` or a pytest `skip`.

### 2. Mark the line

Add `# rs-exception: EX-1` to the same line, as a second comment. The ID is `EX-` and a number from 1. Each ID marks one line.

```python
    subprocess.run(args, check=True)  # noqa: S603  # rs-exception: EX-1
```

One marker covers one rule. A `# noqa` that names several codes counts as one rule, written with its codes sorted, such as `S603,S607` ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#exceptions)).

### 3. Add the entry

Add an entry to `.rapid-ship/exceptions.toml`. That file is in the [Protected set](../concepts/four-rungs.md#the-protected-set), so the owner merges the pull request that changes it. Claude Code's guardrail G5 asks the owner before an edit to a Protected path, unless the project sets [`protected_edits`](../reference/settings-files.md#projecttoml) to `false`. A headless Session in the [hello-rapid-ship trial](../trials/2026-10-26-hello-rapid-ship.md#the-guardrails) saw that ask as a denial. The [agy and Codex wiring](../concepts/guardrails-and-their-limits.md#limits) gives no ask.

```toml
[[exception]]
id = "EX-1"
path = "src/my_project/build.py"
rule = "S603"
reason = "Runs the project's own build tool with arguments that the caller fixes"
remove_when = "The caller no longer passes arguments"
```

All five keys are required text ([Settings files](../reference/settings-files.md#exceptionstoml)). `path` is the file from the repository root, and `rule` is the rule that the line suppresses. `reason` says why the code is safe. `remove_when` names the condition that ends the exception.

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
```

The command exits 0.

### 4. Remove the exception

When `remove_when` holds, change the code so that the line needs no suppression. Here the build always runs one target, so the code fixes the arguments:

```python
"""Run the project's build tool."""

import subprocess


def build() -> None:
    """Run the build target."""
    subprocess.run(["/usr/bin/make", "build"], check=True)
```

Run the fast tier with the entry still in place.

**Terminal**

```sh
./devctl check --tier fast
```

Expected result:

```text
passed         format
passed         lint
passed         map
failed         exceptions
    EX-1 is stale: no suppression carries it; delete the entry
passed         file-size
passed         kit
```

The command exits 1. An entry that no suppression carries fails as stale ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#exceptions)), so the file cannot collect dead exceptions. Delete the entry and run the command again. It exits 0 and prints six `passed` lines.

### 5. Record a file-size exception

The `file-size` step caps a source file under `[map] source_roots` at 500 lines. An over-cap file needs an entry with `rule = "file-size"` and no marker, because no line carries a suppression ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#exceptions)). This command writes a generated table of 524 lines:

**Terminal**

```sh
{ echo '"""A price table generated from the supplier list."""'; echo; echo 'PRICES: list[int] = ['; yes '    100,' | head -n 520; echo ']'; } > src/my_project/tables.py
./devctl check --tier fast
```

Expected result:

```text
passed         format
passed         lint
passed         map
passed         exceptions
failed         file-size
    src/my_project/tables.py: 524 lines exceeds the 500-line cap; split the file or add a file-size exception
passed         kit
```

The command exits 1. Add an entry with the next unused ID, such as this one:

```toml
[[exception]]
id = "EX-2"
path = "src/my_project/tables.py"
rule = "file-size"
reason = "A table generated from the supplier list; splitting it would scatter the rows"
remove_when = "The table is generated at build time and no longer committed"
```

Run the fast tier again. It exits 0 and prints six `passed` lines. The entry fails as stale once the file is within the cap. Write the table again with 397 rows, which gives 401 lines:

**Terminal**

```sh
{ echo '"""A price table generated from the supplier list."""'; echo; echo 'PRICES: list[int] = ['; yes '    100,' | head -n 397; echo ']'; } > src/my_project/tables.py
./devctl check --tier fast
```

Expected result:

```text
passed         format
passed         lint
passed         map
passed         exceptions
failed         file-size
    EX-2: src/my_project/tables.py is within the 500-line cap or gone; delete this file-size exception
passed         kit
```

The command exits 1. Delete the entry to finish.

## What you have now

- A suppression that the check accepts, because the owner can see it and merges the pull request that adds it.
- An exception that you removed, with its entry, when its condition ended.
- A file-size exception, and the failure that tells you to delete it.

## Your own project

| Example input | Yours |
| --- | --- |
| `src/my_project/build.py`, line 8 | The file and line that carry your suppression |
| `S603` | The rule that the failing `exceptions` step names |
| `EX-1` and `EX-2` | The next IDs that `exceptions.toml` does not use |
| The `reason` and `remove_when` texts | Your own reason and removal condition |

The `exceptions` step names `import` for `# type: ignore[import]`, `no-cover` for `# pragma: no cover`, and `skip` and `skipif` for pytest.

The `file-size` step reads only files under `[map] source_roots`, so a project whose code lives elsewhere lists those directories there.

Ask the owner before you add a suppression. In Walk, the owner merges every pull request. In Flight, the merge guard leaves a pull request that changes `.rapid-ship/` to the owner ([Modes](../concepts/modes.md)). Each ID appears once: a second line with `EX-1` fails with `EX-1 is used on 2 lines; each ID is used once`.

## Recorded with

The outputs come from real runs of the fast tier in a scratch project made with the options above.

Recorded with Kit 0.2.0 on 2026-11-12.

## Next

- [Settings files](../reference/settings-files.md#exceptionstoml) lists the keys of an entry and its errors.
- [The four rungs](../concepts/four-rungs.md) explains why rapid-ship keeps exceptions and no ratchets.
- [devctl check](../reference/devctl-check.md#steps) lists the `exceptions` and `file-size` steps.
