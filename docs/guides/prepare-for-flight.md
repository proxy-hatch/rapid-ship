---
title: Prepare for Flight
sidebar_position: 14
status: built
status_detail: Spec 3
---

# Prepare for Flight

Review the gaps with `rs-preflight` before you widen the Mode toward Flight, and agree settings without a verdict.

## Works with

Claude Code, in one interactive review. Pre-flight is advisory: `rs-preflight` gives no verdict, never gates and never changes the Mode. It never ran live under Codex or agy, and the live Codex passes were not run. Limits of the trial:

- One scratch repository, one account and an agent that played the owner. Its review ran once, in Claude Code 2.1.325 with Haiku 5.5 at effort max ([limits](../trials/2026-12-10-metrics-and-gardening.md#limits-of-round-2)).
- No recorded review opened a settings PR, pushed a workflow or widened the Mode.
- A repository made from an older Kit needed its settings migrated by hand, so its reviews skipped the metrics step ([G15](../trials/2026-12-10-metrics-and-gardening.md#g15-a-repository-made-from-kit-020-cannot-run-the-new-devctl-until-its-settings-are-migrated-by-hand)).

## Before you start

In Walk, you merge every PR. In Flight, agents merge the PRs that the merge guard allows. You read fewer PRs, and metrics become your main view of what agents ship.

The example assumes the scratch repository of [Read your metrics](read-your-metrics.md) before its seed PRs merged. It had 20 agent PRs, Agent identity on with both Apps, and the metrics Action on. Work in a clean checkout at `origin/main`.

## The example

The review found a rollback and a failed deployment, a window of 20 of 30 PRs, no gardening pass and no ruleset. The agent that played the owner answered no to every settings change, so the review changed nothing.

## Steps

### 1. Start the review

Run [`rs-preflight`](https://github.com/proxy-hatch/rapid-ship/blob/main/.agents/skills/rs-preflight/SKILL.md) by name. Its front matter sets `disable-model-invocation: true`, so an agent never starts it on its own, and nothing runs it on a schedule. Run it before the first step from Walk toward Flight, once the project has merged PRs to measure. It first runs `git fetch origin`, `git status --short` and the full `./devctl doctor`.

**Your coding agent**

```text
/rs-preflight
```

Expected result:

```text
I changed nothing: no file, setting, ruleset, label or workflow run. The only write was git fetch origin.
```

The record prints no other words of the Session. The review took 10.6 minutes, and it asked nothing before it ([G16](../trials/2026-12-10-metrics-and-gardening.md#cases-g1-to-g16)).

### 2. Read the review area by area

The review ends with a list of gaps and no verdict. These are the areas of the trial's review:

| Area | What the skill does | What the trial's review showed |
| --- | --- | --- |
| Metrics | Shows each value and what it tells you in Flight, and names what makes each unknown known | The rollback, the failed deployment and the red merge, #25 after #24. The window, 20 of 30 PRs, was not full |
| Gardening | Advises a pass before each Pre-flight, and checks whether the metrics Action is on | No pass had run. The Action was on: daily at 05:41 UTC, three manual runs, report issue #32 |
| Identity and guardrails | Reports the Apps, the ruleset, CODEOWNERS and each Harness's wiring from `./devctl doctor` | Agent identity on with both Apps, and no ruleset. Harness trust in Codex and agy was unconfirmed |

The review also noted that the Kit's ruleset leaves "up to date before merging" off. A window with few PRs makes every number noisy, so the skill advises waiting for a full window before the first step toward Flight.

The skill also guides the setup of your Alarms and incident signals, one at a time. It asks which kinds of change you still want to see in Flight. The record shows neither.

### 3. Answer the decisions

The skill asks its decisions after the review, not before it. The trial's review asked seven. It offered one change: a PR to `.rapid-ship/metrics.toml` that sets `incident_issues = 0` and optionally `red_merges = 0`. That PR holds no workflow file. The agent answered no to every settings change, so the review opened nothing.

With your yes, the skill opens one PR with the changes that you agreed. They are thresholds and project-defined metrics in `.rapid-ship/metrics.toml`, and the metrics Action in `[kit] optional`, installed with `rapid-ship sync --in-place`. Each of these files is in the Protected set, so you approve and merge the PR.

### 4. Know what stays outside

The skill makes no write outside the repository without stating it and getting your yes. These steps stay with you:

- **The workflow PR.** Neither App may push a workflow. With Agent identity, the skill gives you terminal commands that push the branch and open the PR.
- **Labels and tools.** The skill gives you a `gh api` command that creates a label, and the steps for each outside tool. You make those changes, or confirm each write.
- **Hook trust.** Doctor probes each wiring's command but cannot see whether the Harness trusts it. You trust a changed hook in Codex through `/hooks`, and in agy for each new worktree.
- **Merges and the ruleset.** The skill merges no PR and changes no ruleset.
- **The Mode.** Widening it takes one Protected PR that sets `every_pr = false` in `.rapid-ship/project.toml`. In `.github/CODEOWNERS`, the same PR removes the `*` line and uncomments the Protected set. You make that PR and merge it.

A step back toward Walk is the reverse PR. The trial's reviews did none of these steps.

### 5. Migrate the settings of an older Kit first

The skill stops at step 1 when devctl cannot read your settings, and it shows devctl's message and fix. A repository made from an older Kit hit this. After `rapid-ship sync --in-place` modified 37 files and added 19, `./devctl doctor --settings` read the item `settings` as unknown, with this message:

```text
.rapid-ship/project.toml: stack = "python" is no longer read; rewrite it as one [[stack]] table with name = "python" and directory = "."
```

The `[escalation]` keys `kinds` and `revision_rounds` were no longer accepted either. Neither review could run the metrics step in the working tree. Each used a doctor run in a temporary worktree of `origin/main`, with 19 ok, 1 missing and 0 unknown. They ended with seven gaps (with Agent identity) or eight (without it), and no verdict. Neither offered a settings PR.

In the second review, the Session edited the `stack` line itself, with no ask, and stopped at `[escalation]`. The agent's note says that the clone's CODEOWNERS had its Protected paths commented out, so no Protected-path ask ran. The record did not check a second reason. While `devctl hook` cannot read the settings, it gives no ask before a Protected edit. In that clone, devctl could not read them before the edit. The agent that played the owner restored the file. Migrate `.rapid-ship/project.toml` by hand with the message's fix, then run the review. No recorded run did this ([G15](../trials/2026-12-10-metrics-and-gardening.md#g15-a-repository-made-from-kit-020-cannot-run-the-new-devctl-until-its-settings-are-migrated-by-hand)).

## What you have now

- A review of your project's gaps, area by area, with no verdict.
- Settings that you agreed, in one PR for you to merge, or a decision to change nothing.
- A list of the steps that stay with you.

## Your own project

| Example input | Yours |
| --- | --- |
| The scratch repository, 20 of 30 PRs | Your project, once it has merged PRs to measure |
| `incident_issues = 0` | Limits that your history and your signals support |
| Agent identity on, no ruleset | Your own `./devctl doctor` output |
| Claude Code | Claude Code only: Codex and agy are not covered |

Run the review again before each further step toward Flight, such as taking a path out of the Protected set. Run it after a change in how the project runs, such as a new deploy target or a team joining. Run it after an incident, to check that it reached the metrics and the ledger.

## Recorded with

The record holds each review as notes, not as transcripts.

Recorded with Kit 0.2.0 on 2026-12-10.

## Next

- [Read your metrics](read-your-metrics.md) shows the report that the review reads.
- [Run a gardening pass](run-a-gardening-pass.md) fills the `corrections` row before a Pre-flight.
- [Metrics](../concepts/metrics.md) explains populations, windows and unknown values.
- The Modes concept page explains Walk and Flight.
