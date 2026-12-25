---
title: Why rapid-ship
sidebar_position: 1
status: built
status_detail: the design
---

# Why rapid-ship

rapid-ship gives your coding agents what a senior engineer gives a team: standards to build into, small changes and a quality bar on every change.

## A case

Suppose you ask a coding agent to fix a lint finding. The agent adds a `# noqa` comment, the finding goes away and the change looks finished.

This example assumes a Python project from `rapid-ship init` whose dependencies are locked (`uv lock` has run). `my_project` stands for your package.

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
    src/my_project/build.py:5: suppression S603 needs '# rs-exception: EX-<n>' and an entry in .rapid-ship/exceptions.toml
passed         file-size
passed         kit
```

The command exits 1. The lint step passes, because the comment switches the rule off. The `exceptions` step then fails the change until the suppression carries a marker and `.rapid-ship/exceptions.toml` lists it. Only the owner can approve that file.

Recorded with Kit 0.2.0 on 2026-11-12.

## What rapid-ship is

rapid-ship starts from these observations. Agents can now finish most well-specified tasks, and every major Harness can run a team of them. No Harness supplies standards to build into, changes kept small or a quality bar held on every change. And today agents often make changes too large, which causes bugs. Left alone, they also take shortcuts: they weaken a test, edit the CI that judges them or repeat a mistake.

rapid-ship does for a team of coding agents what a senior engineer does for a team of people. It supplies those three things to a repository and to whichever Harness the owner works in.

The approach follows the owner's *Trust-First Agentic Engineering Playbook*:

- Enforce each rule at the layer that fits its purpose.
- Turn every repeated correction into a rule that prevents it.
- Widen autonomy as measured results support it, which the owner judges.

rapid-ship is for an owner who starts and manages their own Sessions on a GitHub repository. That owner decides on every pull request first and hands over more later. It works with GitHub today, through `gh`. Check [Supported setups](../reference/supported-setups.md) before you install.

| Problem | What rapid-ship supplies |
| --- | --- |
| Agents build without standards | Seeded `AGENTS.md` files, README and ARCHITECTURE skeletons, starter Patterns and tool settings |
| Changes grow too large | A 1,500-line diff cap: `devctl check` fails a larger change unless its pull request declares the overage |
| Agents take shortcuts | Checks for removed tests and unlisted suppressions, guardrails, and the Protected set that needs the owner's approval |
| Mistakes repeat | A rule on the rung that fits: see [The four rungs](../concepts/four-rungs.md) |

## How it works

A repository vendors the **Kit**: devctl, an `AGENTS.md` tree, starter Patterns, guardrail settings, a pre-commit hook, a CI workflow and skills. The `rapid-ship` command writes and updates the Kit. Nothing runs as a service, a daemon, a container or a local database.

rapid-ship holds the bar on each change, whichever Session made it:

- `./devctl check` runs its fast tier in the pre-commit hook and its full tier in CI. The seeded root `AGENTS.md` tells every agent to run it before opening a pull request.
- `devctl hook` connects the Kit's guardrails to a Harness's hook events. Its merge guard decides which pull requests an agent may merge ([Modes](../concepts/modes.md)).
- Agent identity, which is optional, lets agents act as two GitHub Apps instead of as you ([Agent identity](../concepts/agent-identity.md)).

## Who does what

| Who | Does |
| --- | --- |
| The owner | Starts and steers Sessions, chooses the Mode, and merges each pull request that the Mode leaves to them |
| The Harness | Runs the agents, chooses each agent's model, and pushes, opens pull requests, posts reviews and merges within the guardrails |
| rapid-ship | Installs the Kit, seeds the instructions every Session reads, and checks each change with `devctl check` |

rapid-ship sets no cap on how many agents run at once, and its documentation advises at most 3 at once in [Walk](../concepts/modes.md).

## What it is not

- It does not run your agents. Your Harness starts, watches and resumes Sessions ([ADR 0004](../adr/0004-team-management-boundary.md)). rapid-ship names no model and takes no position on your Provider or billing.
- It does not run agents across several Providers.
- It drives no push, review or merge as a step in a flow, and it never moves a project between Modes. You decide. The one push it makes itself is `rapid-ship sync`'s, which you run. Without `--in-place`, `sync` pushes a branch and opens a pull request under your sign-in ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#rapid-ship-sync)).
- It does not stop a determined agent. Guardrails stop habits and mistakes.

The guardrails wire three Harnesses: Claude Code, agy and Codex. Any other Harness gets the instructions, the pre-commit hook and CI, without guardrails. A [trial on 2026-10-23](../trials/2026-10-23-harness-guardrails.md) recorded the expected decision for each call it tried in Claude Code. A CLI-mode [trial on 2026-10-28](../trials/2026-10-28-agy-hook-outside-repository.md#live-cli-mode-acceptance) recorded agy denying a force push. The [hook spike](../trials/2026-10-21-hook-spike.md#answers-step-3) recorded a stand-in hook, not the Kit's, denying a call in Codex CLI 0.163.0. Not covered: a live Codex Session guarded by the Kit's wiring, the merge guard in agy and Codex, and agy's ACP mode.

## Next

- [The journey](the-journey.md) shows what is built and what comes next.
- [The four rungs](../concepts/four-rungs.md) explains where a new rule belongs.
- [Get started](get-started.md) sets up a repository.
