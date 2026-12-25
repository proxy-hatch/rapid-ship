---
title: Guardrails and their limits
sidebar_position: 6
status: built
status_detail: Spec 1
---

# Guardrails and their limits

The Kit's guardrails deny or question risky agent actions before they run, and stop habits and mistakes, not a determined agent ([ADR 0002](../adr/0002-github-gates-merges-reviews-run-locally.md)).

## A case

The examples assume a new Python project in Walk, with Agent identity off ([how it was made](../reference/devctl-hook.md)). In a Claude Code Session, an agent runs `git commit --no-verify -m wip`. Claude Code calls `./devctl hook claude pre-tool`, which answers with one line of JSON and exit 0:

```text
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "G1: --no-verify, git commit -n and a core.hooksPath set on the command line skip the pre-commit hook, and an alias set there hides its command from devctl hook; run the command without them, and fix what the pre-commit hook reports"}}
```

Claude Code does not start the command. In the [recorded headless Sessions](../trials/2026-10-23-harness-guardrails.md#differences-from-the-expected-decisions), the agent read the reason. Three more calls:

- `git push --force origin HEAD:topic`: deny, by `G2`.
- An `AGENTS.md` edit: ask, by `G5`.
- `gh pr merge 12 --squash --match-head-commit <head-sha>`: deny, by the merge guard.

The reasons, in order:

```text
G2: a force push rewrites published history; push without --force, -f, --force-with-lease, --force-if-includes or a + refspec, and merge the base branch instead
G5: AGENTS.md is in the Protected set (CODEOWNERS pattern /**/AGENTS.md); the owner approves this edit
merge denied: in Walk the owner merges every pull request; ask the owner to merge PR #12
```

A stand-in for `gh` answered the merge's GitHub reads, so that decision is simulated.

Recorded with Kit 0.2.0 on 2026-11-13.

## What the guardrails are

The Harness guardrails are the Kit's settings that connect `devctl hook` to a Harness's hook events ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#harness-guardrails)).

## The model

`devctl hook` holds every rule. Three Harnesses reach it: Claude Code through `.claude/settings.json`, agy through `.agents/hooks.json` and Codex through `.codex/hooks.json`. The rules:

- `G1` denies a command that skips the pre-commit hook or hides its command in an alias.
- `G2` denies a force push.
- `G3` denies other ways to land a change on the default branch, such as `gh pr merge --admin` or a push to it.
- `G4` denies a hand edit of `.rapid-ship/kit.lock`.
- `G5` asks before an edit of a path in the [Protected set](../superpowers/specs/2026-10-14-kit-and-setup-design.md#the-protected-set-and-codeowners), unless the project sets [`protected_edits`](../reference/settings-files.md#projecttoml) to `false`.
- `G7` denies a `git push`, and `G8` a `gh pr`, `gh issue` or `gh api` write, made as the owner. Other `gh` writes pass.
- The [merge guard](../superpowers/specs/2026-10-14-kit-and-setup-design.md#the-merge-guard) reads GitHub to deny an agent's `gh pr merge` until the Mode allows it ([Modes: Walk to Flight](modes.md)).

## Who does what

- The Harness runs the hook before each wired tool call and applies its answer.
- rapid-ship supplies the rules and the three wiring files, and starts no agent to do work ([ADR 0004](../adr/0004-team-management-boundary.md)).
- The owner answers the `G5` ask in Claude Code and merges what the merge guard leaves to them.

## Limits

- **Wired Harnesses only.** Not covered: any other Harness. [Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#harness-guardrails) says only [the pre-commit hook, CI](../reference/devctl-check.md#where-it-runs) and any ruleset hold there.
- **G5 asks in Claude Code only.** A [trial on 2026-10-23](../trials/2026-10-23-harness-guardrails.md#differences-from-the-expected-decisions) recorded the ask as a denial, because every Session was headless. Not covered: an owner declining the ask in an interactive Session. The hook skips `G5` for agy and Codex. After a stand-in hook's ask, the [hook spike](../trials/2026-10-21-hook-spike.md) saw agy write a file in `accept-edits` mode, and Codex run a call, unprompted. Protected edits there rest on CODEOWNERS and the merge guard.
- **Codex needs the owner's trust.** [Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#harness-guardrails) says Codex runs project hooks only in a trusted project, after the owner reviews them in `/hooks`. Without that review the guardrails do not run, and `devctl doctor` does not verify trust ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#devctl-doctor)). Not covered: a live Session guarded by the Kit's `.codex/hooks.json`.
- **agy's ACP mode:** Not covered. The one recorded live Session where agy launched the seeded hook directly ran in CLI mode. The hook denied a force push ([trial on 2026-10-28](../trials/2026-10-28-agy-hook-outside-repository.md#live-cli-mode-acceptance)).
- **Recorded denials.** Headless Claude Code Sessions recorded `G1` to `G5`, `G7`, `G8` and the merge guard's check, review, Protected-set and head denials ([trial on 2026-10-23](../trials/2026-10-23-harness-guardrails.md)). `G1` met only `git commit -n`. Not covered: the declaration denials in any recorded Session, and the merge guard in agy.
- **Allow rules.** In the [trial of 2026-12-10](../trials/2026-12-10-typescript-and-stacks.md#results), the second headless run ran its five commands once the owner approved allow rules; the first ran none. The Kit seeds no allow rule.
- **Three gaps.** A Session with hooks switched off, or a process outside a Harness, runs no hook. A commit runs no pre-commit hook until `git config core.hooksPath .githooks` runs, which a full [`./devctl doctor`](../superpowers/specs/2026-10-14-kit-and-setup-design.md#devctl-doctor) reports.
- **An unanswered hook.** [Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#harness-guardrails) says Claude Code lets a call through, a merge included, when `uv` is missing or Python fails loading devctl. It says Claude Code and Codex do the same when the hook cannot parse the event or times out. It says agy blocks the call in each case. [`./devctl doctor --settings`](../superpowers/specs/2026-10-14-kit-and-setup-design.md#devctl-doctor) at a Session's start catches a `uv` or Python failure and unwired settings. Not covered: a live Session without `uv`.
- **Agent identity changes the denials.** `G7` and `G8` apply only with it on. With it on, the merge guard also needs the Reviewer App's approval ([Agent identity](agent-identity.md)).
- **One repository per Session.** `G3`, `G7` and `G8` judge a command by the Session's repository. `git -C`, `cd` and `gh --repo` do not switch it ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#harness-guardrails)).
- **The hook reads command lines.** It does not see a shell command that writes a Protected file, such as `sed -i`, `>>` or `tee`. So `G4` and `G5` judge file-edit tools only. It does not follow `sh -c`, `bash -c`, scripts or unlisted wrappers such as `sudo` or `uv run`. A tool it is not wired to, such as an MCP server's merge tool, is outside it too ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#harness-guardrails)).

## Next

- [devctl hook](../reference/devctl-hook.md) lists every rule, message and exit code.
- [Supported setups](../reference/supported-setups.md) lists what each trial covered.
