---
title: Evidence, not reports
sidebar_position: 2
status: built
status_detail: plans 3 and 5
---

# Evidence, not reports

A pull request earns trust from results that a machine produced and from a section that names them and what they leave out.

## A case

A Worker finishes the `hello` command and opens a pull request. Under its Evidence heading the body says only that the tests pass:

```markdown
## Summary

Adds the `hello` command.

## Evidence

Tests pass.
```

CI runs the full tier of `devctl check` on the pull request. Locally, the same check takes the base from `--base` and the body from a file. This example assumes locked dependencies, gitleaks 8.30.1 on `PATH`, network access, a local `main` and the body saved as `pr-body.md`. `hello_project` is the example's package.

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
    diff cap: 55 of 1,500 counted lines
failed         evidence
    Evidence: list a command you ran with its result, as '- `<command>`: <result>'
    Evidence: add a line starting 'Not covered:' that names what the commands do not show
```

The command exits 1. Fourteen steps passed and `evidence` failed: the body lists no command with a result and no `Not covered:` line.

Recorded with Kit 0.2.0 on 2026-11-12.

## What evidence is

Evidence is a result that a command produced and that someone else can rerun. A report is the agent's own account of its work. `devctl check` produces evidence on every change: one result for each step. The `evidence` step does not make a report true. It makes the report checkable.

## How to read a result

`devctl check` prints one line for each step: a status, then the step's name. Details sit below the step, indented. `--json` prints the same results as data ([Spec 1, section 5](../superpowers/specs/2026-10-14-kit-and-setup-design.md#5-devctl-check)).

| Status | Meaning | Exit code |
| --- | --- | --- |
| `passed` | The step ran and found nothing wrong | 0 |
| `failed` | The step ran and its tool reported a problem. A tool's own error can use the same exit code, so read the details | 1 |
| `blocked` | The step could not run: a tool is missing, times out or exits with an unexpected code, or a settings file is unreadable | 2 |
| `not applicable` (`not_applicable` in `--json`) | The step had nothing to examine | 0 |

The exit code follows the worst status: 2 outranks 1, and 1 outranks 0. A blocked step never counts as passed.

A step that cannot run is blocked. In the same project, an entry in `.rapid-ship/exceptions.toml` lacks its reason, so two steps cannot read the file:

**Terminal**

```sh
./devctl check --tier fast
```

Expected result:

```text
passed         format
passed         lint
passed         map
blocked        exceptions
    .rapid-ship/exceptions.toml [[exception]] #1 reason: required
blocked        file-size
    .rapid-ship/exceptions.toml [[exception]] #1 reason: required
passed         kit
```

The command exits 2.

Recorded with Kit 0.2.0 on 2026-11-12.

The pre-commit hook runs the fast tier: `format`, `lint`, `map`, `exceptions`, `file-size` and `kit`. CI runs the full tier, which adds `types`, `contracts`, `dead-code`, `tests`, `audit`, `secrets`, `workflows`, `diff` and `evidence`. These are the steps of a Python stack.

`diff` and `evidence` need a change. CI's pull request supplies the base and body. Locally, `diff` needs `--base` or `origin`'s default branch, and `evidence` needs `--pr-body`; otherwise they print `not applicable`.

## The Evidence section

The body needs an `## Evidence` heading. Under it the `evidence` step requires:

- a command with its result, in one of two forms:
  - `` - `<command>`: <result> ``;
  - a fenced transcript: a `$ ` command line and at least one line after it;
- a line that starts `Not covered:` and names what the commands do not show.

Two optional parts matter to other steps. `Removed tests:` lists each removed test with its reason, and `Over the diff cap: <reason>` declares an overage that you accepted before the work. The `rs-pr` skill lays the section out.

The step accepts this body, and CI passed two pull requests with sections like it in the [hello-rapid-ship trial](../trials/2026-10-26-hello-rapid-ship.md) of 2026-10-26:

```markdown
## Summary

Adds the `hello` command.

## Evidence

- `./devctl check --tier fast`: exit 0, six steps passed
- `uv run python -m hello_project Ada`: exit 0, printed `Hello, Ada!`

Not covered: the new tests, which only the full tier runs; CI runs it on this pull request.
```

Without the heading, the step prints one message: `add an '## Evidence' section with a command, its result and a 'Not covered:' line`.

Recorded with Kit 0.2.0 on 2026-11-12.

## Who does what

- The Worker lists the commands it ran, in the layout of the `rs-pr` skill.
- CI runs every step on GitHub's merge commit and records the result as the `devctl check` check run on the head commit.
- You and any Reviewer read the section against the change. The step cannot.
- In Flight the merge guard reads `Removed tests:` and `Over the diff cap:`. It leaves a pull request that declares a removed behavioural test or an overage to you.

## What a pass does not prove

- A fast-tier pass, all that the pre-commit hook runs, skips `types`, `tests`, `audit`, `secrets` and the rest of the full tier.
- A `not applicable` step examined nothing. A local run without `--base` and `--pr-body` can exit 0 with `diff` and `evidence` unexamined.
- The `evidence` step checks the form. It runs no command and cannot tell a true result from a false one. It accepts `Not covered: nothing`.
- Passing `tests` shows that the suite passed. `diff` catches an undeclared removed test and an assertion that cannot fail, such as `assert True`, not a test that asserts too little.
- Passing `exceptions` shows that each suppression is listed with a reason, not that the reason is sound.
- No step runs a model, so no step judges whether the change is the right one. Review carries that judgement.

## Next

- [The life of one change](life-of-one-change.md) places the check among the other steps.
- [The four rungs](four-rungs.md) explains why a check covers only part of the bar.
- [Write a PR's Evidence section](../guides/write-a-prs-evidence-section.md) walks through writing one.
- [devctl check](../reference/devctl-check.md) lists every step and option.
