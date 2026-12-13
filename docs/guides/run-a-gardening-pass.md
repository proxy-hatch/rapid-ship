---
title: Run a gardening pass
sidebar_position: 13
status: built
status_detail: Spec 3
---

# Run a gardening pass

Start `rs-garden` in your coding agent, review the PR and proposals that it opens, and account for the incident records that it skipped.

## Works with

Claude Code, in an interactive Session and in one unattended `claude -p` Session. The live Codex passes were not run, and `rs-garden` never ran live under Codex or agy. Limits of the trial:

- One scratch repository, one account and an agent that played the owner. Each pass ran once, and the record does not name the interactive pass's model ([limits](../trials/2026-12-10-metrics-and-gardening.md#limits-of-round-2)).
- The trial ran `rs-garden` as it stood before a later change. That change altered step 6, the PR-body statement of step 8, the Scheduling section and the audit and task shape that `rs-garden` shares with `rs-health`. No Session ran that text.
- Not covered: a first pass, a merged pass PR, and entries set to `implemented`, `rejected` or `closed` ([limits](../concepts/corrections-and-gardening.md#limits)).

## Before you start

The example assumes the scratch repository of [Read your metrics](read-your-metrics.md), with Agent identity on and GitHub issues as the tracker. Three seed PRs, #33 to #35, have merged, and `docs/corrections/last-pass.toml` holds the cursor.

## The example

The seeds gave the pass work to find ([a case](../concepts/corrections-and-gardening.md#a-case)). PR #33 had a Reviewer App review with three comments and an owner comment. PR #34 put a stale `--quick` command in `README.md` and `AGENTS.md`. PR #35 added the session entry `float-money-1`. The three incident issues, #28 to #30, were open.

## Steps

### 1. Start the pass

Start the pass by name. The skill sets `disable-model-invocation: true`, so an agent never starts it on its own. The prompt can name the tracker for the proposed tasks. The trial's prompt named GitHub issues:

**Your coding agent**

```text
/rs-garden Create each proposed task as a GitHub issue in proxy-hatch/rs-metrics-trial with ./devctl as worker gh issue create.
```

Expected result:

```text
pull request #43, from garden-2026-12-10, one commit
issues #36 to #42, created with ./devctl as worker gh issue create
session time: 20 minutes 4 seconds
```

The record prints no transcript, so the block lists what it observed, not the Session's words.

### 2. Know what step 1 checks

Step 1 of the skill runs `git fetch origin` and stops the pass unless four conditions hold. The work tree is clean, and the clone holds the full history. `./devctl doctor --settings` reads the settings, and no open PR changes `last-pass.toml`.

On a shallow clone it stops and tells you to run `git fetch --unshallow`. A first pass would otherwise start past the window's oldest PR ([Spec 3, section 10](../superpowers/specs/2026-10-16-metrics-and-gardening-design.md#10-gardening-and-rs-garden)). No recorded Session stopped on a shallow clone. A scheduled GitHub checkout needs `fetch-depth: 0` ([Scheduling](https://github.com/proxy-hatch/rapid-ship/blob/main/.agents/skills/rs-garden/SKILL.md)).

### 3. Review the pass pull request

The pass opens one PR from `garden-<date>` with the new entries, the doc-only fixes and a new `last-pass.toml`. It merges nothing and pushes nothing to the default branch. The record prints no entry file, so this is what it observed in PR #43 ([entries](../reference/corrections-ledger.md#entries-in-the-trial)):

- `float-money-2` came from the Reviewer App's thread on `receipts.py`, with status `proposed`.
- `missing-boundary-test-1` came from the owner's comment, with status `open` and no task.
- `personal-data-in-log-1` and two `by: incident` entries each had a task.
- An optional rename thread got no entry, and the PR body listed it as "Not counted".
- The pass added no second entry for `float-money-1`. It moved that entry to `proposed`, and the PR body said that this change is Protected and that the owner signs it off.

Check these in your own pass PR:

- Each new entry is `open` or `proposed`. Only the owner sets `implemented`, `rejected` or `closed`.
- A doc-only fix changes prose only. A change to an existing entry means that you merge the PR.
- `last-pass.toml` holds the default branch's tip as `through`.

The pass also rewrote `ARCHITECTURE.md`, which no seed touched, and called that a doc-only fix. It missed the stale `--quick` command ([G10](../trials/2026-12-10-metrics-and-gardening.md#g10-the-pass-did-not-find-the-stale---quick-command)). Claude Code asked before the pass edited `AGENTS.md`, a Protected path, and an agent answered yes:

```text
G5: AGENTS.md is in the Protected set (CODEOWNERS pattern /**/AGENTS.md); the owner approves this edit [settings]
1. Yes 2. No
```

The edit replaced a template paragraph, not the stale command. The Session's summary said that the edit "went through without a prompt", which the recorded ask contradicts. Review the diff, not the summary. One miss is a result, not proof.

### 4. Review the proposals

The pass created seven issues, #36 to #42, and left them open for the next pass to reuse. The record names these tasks:

- #36 for the `float-money` repeat, and #37 for `personal-data-in-log-1`.
- #38 and #39 for the two incidents.
- #40 for findings in `quantities.py` and `reports.py`.
- #41 for EX-1 and the unit-test pattern, and #42 for five helpers that only their tests reach.

Check each task against the skill's task shape ([step 6](https://github.com/proxy-hatch/rapid-ship/blob/main/.agents/skills/rs-garden/SKILL.md)). A task is one PR within the diff cap. It has acceptance criteria and a test plan, names the prevention and its rung, and links the entries that it would prevent.

The record prints no task text, and it did not check whether #40 cites the Lessons of two Patterns.

### 5. Account for the incident records with no entry

An incident record gets an entry only when it names a cause: an agent's PR, or a commit of one. The PR body lists each record without an entry, with its reason:

- It names no cause.
- Agent identity is on, and its cause PR is not the Worker App's.
- No PR is found for its cause commit.

In the trial, incident #30 names no cause, so the body gave it a line and no entry. Issue #1, opened before the window's span, got no entry.

The skill widens the report until its span reaches the cursor's date or the window is not full. The pass ran `./devctl metrics --json` with `--window` 6, 12 and 24. The widest run read 23 agent PRs and the incident issues #28 to #30. The PR body named the interval that no run read, 2026-12-10T00:00:00Z to 08:35:30Z, and said that #1 is the only incident in it.

### 6. Run the pass unattended

A pass that no one watches cannot answer a prompt, so the Harness must allow its commands in advance. rapid-ship advises a pass at least weekly and once before each Pre-flight.

The trial ran one unattended pass: `claude -p` with step 1's prompt, from a one-off launchd job. It used Claude Code 2.1.341, the model `claude-haiku-5-5` and no allow rules. The pass was refused five `Bash` commands, which the agent's notes call read-only:

```text
git status --short; git rev-parse --is-shallow-repository; git fetch origin; ./devctl doctor --settings; ...
git fetch origin
./devctl doctor --settings
gh pr list --repo proxy-hatch/rs-metrics-trial --state open --limit 200 --json url,files --jq '...last-pass.toml...'
git log --oneline -i --grep=garden -5
```

The Session reported:

```text
Stuck at step 1: three commands need approval, so the garden pass did not run. No PR was opened and no issues were created.
```

The Session wrote three where the record lists five, and the record gives no reason. It exited 0 and opened no PR, branch, issue or comment ([G14](../trials/2026-12-10-metrics-and-gardening.md#g14-the-unattended-claude--p-pass-could-not-start-with-no-allow-rules)). Four of the five commands are ones that step 1 prints, alone or in the first. The fifth, `git log --oneline -i --grep=garden -5`, is not in the skill.

The metrics trial observed the refusals and did not test their cause. Its interactive Sessions ran under "auto mode on", shown in their footer, and whether `claude -p` ran in auto mode is not known. The TypeScript trial read in Claude Code's documentation for 2.1.325 that `sandbox.autoAllowBashIfSandboxed` has defaulted to false since 2.1.324. So a sandboxed command goes through the permission flow. That trial did not test this cause. An allow rule for each command made its sandboxed headless Session pass ([findings](../trials/2026-12-10-typescript-and-stacks.md#findings)).

The Kit seeds no allow rules: a seeded list would freeze while the skills' commands change, and it would raise permissions without your act. Allowing step 1's commands takes the pass past step 1 only. The skill's Scheduling section also lists git commits and pushes, `gh` reads, opening the PR and writing to the tracker. No recorded unattended pass got further. The decision is yours: add the allow rules to an uncommitted settings file such as `.claude/settings.local.json`, and see Claude Code's documentation for the syntax. Step 1 prints these commands, where `$REPO` is `[github] repository` in `.rapid-ship/project.toml`:

```text
git status --short
git rev-parse --is-shallow-repository
git fetch origin
./devctl doctor --settings
gh pr list --repo "$REPO" --state open --limit 200 --json url,files \
  --jq '.[] | select(any(.files[]; .path == "docs/corrections/last-pass.toml")) | .url'
```

A refused pass exits 0 and opens nothing, so look for the pass PR after each scheduled run.

## What you have now

- A pass PR with new entries, doc-only fixes and a new cursor, waiting for your review.
- A task for each repeat and each severe first Correction, none started.
- An account of the incident records that got no entry.

## Your own project

| Example input | Yours |
| --- | --- |
| `proxy-hatch/rs-metrics-trial` | Your `[github] repository` |
| GitHub issues, named in the prompt | The tracker that your Harness reaches |
| `float-money` | Your own entry categories |
| Agent identity on | With it off, the pass reads every PR, and the PR body says so |

Without a tracker, the pass leaves each entry `open` and puts the task drafts in the PR body. Without an incident metric, it records no incident Corrections and says so there.

## Recorded with

The record holds one interactive pass and one unattended pass, as notes and not as transcripts.

Recorded with Kit 0.2.0 on 2026-12-10.

## Next

- [Corrections and gardening](../concepts/corrections-and-gardening.md) explains the ledger and the pass.
- [Corrections ledger](../reference/corrections-ledger.md) lists the entry format, statuses and Protected changes.
- [Prepare for Flight](prepare-for-flight.md) reviews the gaps before Flight.
