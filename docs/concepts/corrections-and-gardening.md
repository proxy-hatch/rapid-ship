---
title: Corrections and gardening
sidebar_position: 9
status: built
status_detail: Spec 3
---

# Corrections and gardening

Agents record each Correction in a ledger, a gardening pass finds the repeats, and the owner signs off each prevention.

## A case

A trial followed one mistake, category `float-money`, through a gardening pass in Claude Code, with an agent playing the owner. The [record](../trials/2026-12-10-metrics-and-gardening.md#the-passes-against-the-prepared-list) prints no entry file, so this list gives what it observed.

- **Before.** A seed PR added a session entry, `float-money-1`, as an agent writes after the owner corrects it.
- **Entry.** A Reviewer App thread on `receipts.py` in PR #33 became `float-money-2`: `by: reviewer`, `pr` 33, `path` set, status `proposed`.
- **Repeat.** Both entries share the category. The pass added no second entry for `float-money-1`, moved it to `proposed` and proposed one task, #36.
- **Sign-off.** The pass PR's body said that the status change is Protected and that the owner signs it off.
- **End.** The trial closed the pass PR, #43, without merging, so neither `proposed` status reached `main`.

## What a Correction is

A Correction is a change that a person, a Reviewer or an incident required of an agent's work. The Corrections ledger, the directory `docs/corrections/`, holds one Markdown file for each Correction.

## How the ledger is kept

- **Agent-reported.** Agents write the entries. `rs-garden` writes them from reviews and incident records. An agent that the owner corrected in a Session adds an `open` entry with `source: session`. An advisory Rule in the Kit's root `AGENTS.md` asks for that, and devctl cannot check it. So the `corrections` count is a lower bound.
- **Sign-off.** Adding an entry is not a Protected change. Changing an existing entry, including its status, is, so the owner merges that PR. `rs-garden` adds entries as `open` or `proposed` only. The owner signs off `implemented`, `rejected` and `closed`.
- **Rungs.** Each entry names the rungs that would have prevented the mistake: safe interfaces (1), automated checks (2), judgement (3) and the owner (4). The Four rungs concept page explains them. A task goes on the rung that fits: a safe interface for structural misuse, a check for local or stylistic problems.

## What a gardening pass does

A pass reads what merged since `through` in `last-pass.toml` and records the Corrections that reviews and incident records show. It groups entries by category, and for each repeat (two or more entries, at least one `open`) and severe first Correction it proposes a task. It fixes doc-only drift and opens one PR with the entries, the fixes and a new `last-pass.toml`.

A pass never merges and never pushes to the default branch. It changes a Protected path only with a doc-only fix. It changes no CI, guardrail setting, devctl file, skill, existing Pattern or `exceptions.toml`, and proposes a task instead. It starts, schedules and stops no agent, and answers no Harness prompt meant for the owner.

## Who does what

- The owner or a scheduler starts a pass, and an agent runs it.
- devctl checks each entry's form, counts entries in the `corrections` row and lists changes to existing entries as Protected.
- The owner signs off statuses and merges Protected PRs.

## Limits

- The trial ran each pass once, in Claude Code only. The live Codex passes were not run.
- The pass missed a stale `--quick` command in `README.md` and `AGENTS.md` ([G10](../trials/2026-12-10-metrics-and-gardening.md#g10-the-pass-did-not-find-the-stale---quick-command)). The Session asked before editing `AGENTS.md`, and an agent answered yes, but the edit replaced a template paragraph. Its closing summary said the edit "went through without a prompt", which the recorded ask contradicts. One miss is a result, not proof.
- Not covered: the first pass, a status of `implemented`, `rejected` or `closed`, and a merged pass PR. The trial ran an earlier text of the skill than the Kit now holds ([limits of round 2](../trials/2026-12-10-metrics-and-gardening.md#limits-of-round-2)).

### An unattended pass needs allow rules

[The one unattended pass](../guides/run-a-gardening-pass.md#6-run-the-pass-unattended), `claude -p` in Claude Code 2.1.341, could not start. With no allow rules, it was refused five read-only `Bash` commands at step 1, four of which step 1 prints. It exited 0 and opened no PR, branch, issue or comment ([G14](../trials/2026-12-10-metrics-and-gardening.md#g14-the-unattended-claude--p-pass-could-not-start-with-no-allow-rules)). A refused pass exits 0 and opens nothing, so the owner of a scheduler looks for the pass PR. Not covered: an unattended pass's deferral of a Protected fix.

The skill says that a pass no one watches cannot answer a prompt, so the Harness must allow in advance what the pass needs. The Kit's seeded Claude Code settings hold hooks and no allow rules. The metrics trial observed the refusals and did not test their cause. The [TypeScript trial](../trials/2026-12-10-typescript-and-stacks.md#findings) of the same day read in Claude Code's documentation that a sandboxed command goes through the permission flow. It did not test that cause. An allow rule for each command made its sandboxed headless Session pass.

An owner who wants an unattended pass adds allow rules for step 1's commands to an uncommitted settings file such as `.claude/settings.local.json`. The decision is the owner's, and Claude Code's documentation gives the rule syntax. Step 1 prints these read-only commands, where `$REPO` is `[github] repository` in `.rapid-ship/project.toml`:

```text
git status --short
git rev-parse --is-shallow-repository
git fetch origin
./devctl doctor --settings
gh pr list --repo "$REPO" --state open --limit 200 --json url,files \
  --jq '.[] | select(any(.files[]; .path == "docs/corrections/last-pass.toml")) | .url'
```

Recorded with Kit 0.2.0 on 2026-12-10.

## Next

- [Corrections ledger](../reference/corrections-ledger.md) lists the entry format, the statuses and the Protected changes.
- [Metrics](metrics.md) explains the `corrections` row.
- The guide [Run a gardening pass](../guides/run-a-gardening-pass.md) shows how to run a pass and review its PR.
