---
title: The four rungs
sidebar_position: 3
status: built
status_detail: plans 3 and 5
---

# The four rungs

Every rule in a rapid-ship repository sits on one of four rungs, and a new rule belongs on the rung that fits its purpose.

## A case

An agent needs a setting, so it reads the environment where it stands:

```python
import os


def api_url() -> str:
    return os.environ.get("API_URL", "")
```

The examples assume a Python project from `rapid-ship init` whose dependencies are locked (`uv lock` has run). `my_project` stands for your package.

**Terminal**

```sh
./devctl check --tier fast
```

Expected result:

```text
passed         format
failed         lint
    src/my_project/endpoint.py:5:12: TID251 `os.environ` is banned: read configuration through my_project.settings; see docs/patterns/python-configuration.md
    Found 1 error.
passed         map
passed         exceptions
passed         file-size
passed         kit
```

The command exits 1. The message names the one supported way to read configuration and the Pattern that explains it.

Recorded with Kit 0.2.0 on 2026-11-12.

## What the rungs are

A rule goes on the rung that fits its purpose, and one bad pattern can need more than one rung ([design](../superpowers/specs/2026-10-14-rapid-ship-design.md#how-the-bar-is-held)).

| Rung | What it is | Example |
| --- | --- | --- |
| 1. Safe interfaces | One supported way to do a recurring task, with the bypass banned | Configuration is read only through `settings`; `os.environ` is banned elsewhere |
| 2. Automated checks | `devctl check`, which the pre-commit hook and CI run | Lint, types, static analysis, dead code, tests, import contracts, the diff policy |
| 3. Judgement | Skills, advisory Rules and review | "Prefer deep modules with small interfaces" |
| 4. The owner | Human approval | Changes to CI, guardrails, skills or settings |

In the case above, rungs 1 and 2 work together. The `settings` module is the safe interface, and Ruff's banned-API rule is the check that removes the bypass.

## How to choose a rung

1. If one supported way can remove the misuse, write a Pattern: a reference implementation, the bypass it bans and the check that enforces it. This is rung 1 with rung 2.
2. If a machine can decide the problem without a model, add or tighten a check. A check suits local or stylistic problems, such as line length.
3. If neither can carry the rule, write an advisory Rule or a skill. This is rung 3.
4. If the owner must decide each time, add the path to the Protected set. This is rung 4, and the owner makes that change.

Every Rule in an `AGENTS.md` ends with `enforced by: <reference>` or `advisory`, so each Rule says whether a check enforces it. The `map` step fails a Rule without one: `end the rule with 'enforced by: <reference>' or 'advisory'`.

## Exceptions instead of ratchets

rapid-ship keeps no ratchets. Nothing is counted, so removing one suppression cannot pay for adding another. An unsafe pattern is prohibited. A legitimate exception is an entry in `.rapid-ship/exceptions.toml` ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#exceptions)).

To record one, mark the suppressed line and list it:

```python
subprocess.run(args, check=True)  # noqa: S603  # rs-exception: EX-1
```

```toml
[[exception]]
id = "EX-1"
path = "src/my_project/build.py"
rule = "S603"
reason = "Runs the project's own build tool with arguments that the caller fixes"
remove_when = "The build tool has a Python API"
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
```

The command exits 0. An entry that no suppression carries fails as stale, so the file cannot collect dead exceptions.

Recorded with Kit 0.2.0 on 2026-11-12.

## Who does what

- Agents may add a Pattern. Changing an existing Pattern needs the owner.
- An added suppression needs an edit to `.rapid-ship/exceptions.toml`, a Protected file, so the owner approves every exception.
- The owner approves each change to the Protected set and merges that pull request.
- rapid-ship supplies the starter Patterns, `devctl check`, the guardrails and the merge guard.

## The Protected set

The Protected set is the kinds of change that need the owner's approval in every Mode. The Kit's CODEOWNERS file lists it, commented out in Walk and active in Flight:

- CI and hooks: `.github/` and `.githooks/`.
- devctl: `devctl` and `tools/devctl/`.
- Skills, instructions and Harness wiring: `.agents/`, `.claude/`, `.codex/`, every `AGENTS.md` and every `CLAUDE.md`.
- rapid-ship's settings, exceptions and lock: `.rapid-ship/`.
- Each existing Pattern file, and `docs/corrections/README.md`.
- The check tools' settings files, such as `pyproject.toml`, `.gitleaks.toml` and `zizmor.yml`, because a settings file can switch its check off.

The owner can add paths, such as migrations or a public API. The merge guard denies an agent's merge of a pull request that touches the set. It reads CODEOWNERS from the pull request's base branch, never its head, so a pull request cannot exempt itself.

- **Claude Code:** a guardrail asks before an edit to a Protected path, unless the project sets [`protected_edits`](../reference/settings-files.md#projecttoml) to `false`. A [trial on 2026-10-23](../trials/2026-10-23-harness-guardrails.md#differences-from-the-expected-decisions) recorded the ask as a denial in headless Sessions. Not covered: an owner declining the ask in an interactive Session.
- **agy:** the wiring omits that guardrail. In a [spike on 2026-10-26](../trials/2026-10-21-hook-spike.md), agy in `accept-edits` mode wrote a file without a prompt when a hook asked. Not covered: the merge guard in agy, and agy's ACP mode.
- **Codex:** the wiring omits that guardrail. In the [hook spike](../trials/2026-10-21-hook-spike.md#answers-step-3), Codex ran a call unprompted after a stand-in hook asked. Not covered: the merge guard in Codex, and a live Session guarded by the Kit's wiring.

## Limits

- Rung 3 is advice. How closely an agent follows its instructions is up to its Harness.
- `devctl check` covers only what a machine can decide without a model. Judgement stays on rung 3.
- A misbehaving agent can bypass the guardrails. The hook reads command lines, so a script or a tool it does not see gets past it.

## Next

- [Modes: Walk to Flight](modes.md) shows how the Protected set shapes each Mode.
- [Write a Pattern](../guides/write-a-pattern.md) and [Record an exception](../guides/record-an-exception.md) cover the two tasks.
- [Pattern format](../reference/pattern-format.md) is the reference for a Pattern file.
