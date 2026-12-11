---
title: Metrics
sidebar_position: 8
status: built
status_detail: Spec 3
---

# Metrics

`./devctl metrics` counts how agents' pull requests held up and compares each count with a Suggested threshold, and rapid-ship takes no action on the result.

## A case

A [trial](../trials/2026-12-10-metrics-and-gardening.md#exercise-the-reports) reported its scratch repository, `proxy-hatch/rs-metrics-trial`, twice from the same state: with Agent identity on, then off. Both runs of `./devctl metrics` exited 1, because a threshold was breached.

The blocks show whole lines of each report. The rows of `red_merges` and the four project-defined metrics are left out. They kept their values, and `red_merges` changed only its population label.

With Agent identity on:

```text
Agent identity: on. Window: 20 of 30 merged agent PRs, #3 to #26, merged since 2026-12-10.
metric           population  value                                                      suggested  status
revisions        agent PRs   0.1 per PR                                                 <= 1.0     ok
reverts          agent PRs   5 (#8, #6 in part: 1 section, #5 in part: 1 file, #4, #3)  <= 1       breached
closed_unmerged  agent PRs   1 (#12)                                                    <= 1       ok
corrections      ledger      0, 20 PRs not gardened                                     -          -
3 Suggested threshold breached and 0 unknown. rapid-ship takes no action.
```

With Agent identity off:

```text
Agent identity: off. Window: 22 of 30 merged PRs, #2 to #26, merged since 2026-12-10.
metric           population  value                                                      suggested  status
revisions        all PRs     unknown: needs Agent identity                              <= 1.0     needs Agent identity
reverts          all PRs     5 (#8, #6 in part: 1 section, #5 in part: 1 file, #4, #3)  <= 1       breached
closed_unmerged  all PRs     2 (#13, #12)                                               <= 1       breached
corrections      ledger      0, 22 PRs not gardened                                     -          -
4 Suggested threshold breached and 0 unknown. rapid-ship takes no action.
```

Recorded with Kit 0.2.0 on 2026-12-10.

Four things changed:

- **Population and window.** Without Agent identity, GitHub cannot tell an agent's PR from a person's, so the rows that counted `agent PRs` now count `all PRs`. Two merged PRs that the Worker App did not author join the window, which now reaches back to #2.
- **An unknown value.** `revisions` was 0.1 per PR. Without Agent identity devctl cannot select the agents' PRs, so it does not guess: the row reads `needs Agent identity`.
- **A different count.** With Agent identity, `closed_unmerged` skips #13, which the Worker App closed, and counts #12, which an agent closed with the owner's sign-in. Without it, both count, so the status changes from `ok` to `breached`.
- **The totals.** Breached thresholds rise from 3 to 4. The row that needs Agent identity counts as neither breached nor unknown.

## What a metric is

A metric is a count over the window's PRs, the ledger or the repository. The basic metrics are `revisions`, `reverts`, `red_merges`, `closed_unmerged` and `corrections`. A project can define more, as the trial did for incidents and deploys. The report shows one row for each metric. The [reference](../reference/devctl-metrics.md#what-each-metric-counts) says what each one counts.

## How to read a row

- **Population.** What the row counts. `agent PRs` are the merged PRs that the Worker App authored, and `all PRs` is every merged PR. `ledger` counts [Corrections](corrections-and-gardening.md#what-a-correction-is) ledger entries, and `repository` counts events that belong to no PR.
- **Window.** The most recent `window` merged PRs of the population. `20 of 30` means devctl found 20 PRs where the window allows up to 30, because the history ended. Counting PRs, not weeks, judges a quiet month and a busy one on the same number of PRs.
- **Suggested threshold.** An upper limit that the owner records for a metric. The `suggested` column shows it, such as `<= 1`, or `-` when there is none. A row is `breached` when the value is above the limit. It is `ok` when the value plus every unknown part stays within it, and `unknown` otherwise.
- **Unknown is not zero.** A part that devctl cannot read stays unknown. The value ends with `, <n> unknown`, or the whole value reads `unknown: <reason>`. Before the first agent PR merged, every row of the [trial's report](../trials/2026-12-10-metrics-and-gardening.md#exercise-gate-and-empty-window) read `unknown: no merged agent PRs yet`, and the command exited 0. An unknown status never changes the exit code.
- **Zero is not proof.** In the case, `0` in `corrections` counts ledger entries. `20 PRs not gardened` says that a gardening pass had not yet reached those PRs, so the zero is a lower bound. `corrections` cannot read `ok` until every PR in the window is gardened.
- **Same state, same numbers.** Except `corrections`, which counts the entries that agents write, every basic metric comes from GitHub's API and the local git history. devctl uses no model. [Spec 3](../superpowers/specs/2026-10-16-metrics-and-gardening-design.md#2-where-the-numbers-come-from) says that two runs over the same GitHub state and git history give the same numbers. A terminal run changes nothing.

## Who does what

- The owner records each Suggested threshold in `.rapid-ship/metrics.toml`, which is in the Protected set, and decides what a breach means. rapid-ship has no gate into Flight ([ADR 0004](../adr/0004-team-management-boundary.md)).
- devctl counts. Its merge guard, hook and check steps read no metric, so a breach blocks no merge and denies no command.
- Agents open the PRs that the `agent PRs` rows count. They also write the ledger entries that `corrections` counts.

## Limits

- The trial had one account, one public repository and one run ([Limits](../trials/2026-12-10-metrics-and-gardening.md#limits)). An agent played the owner throughout ([trial record](../trials/2026-12-10-metrics-and-gardening.md)). Not covered: a second account or repository.
- The trial's window held 20 of the 30 agent PRs it allows, so it was never full ([Limits](../trials/2026-12-10-metrics-and-gardening.md#limits)).
- Corrections are agent-reported. An agent that writes no entry adds none, so the count is a lower bound ([the Corrections metric](../reference/corrections-ledger.md#what-the-corrections-metric-counts)).
- The content check for reverts counted #8 as reverted, though a later PR only moved the file that #8 added. It did not count #9, which a later PR reverted by hand. The `reverts` row above includes #8 and omits #9 ([the check against the prepared list](../trials/2026-12-10-metrics-and-gardening.md#reverts-the-content-check-against-the-prepared-list)).

## Next

- [devctl metrics](../reference/devctl-metrics.md) lists the options, the report's fields, the exit codes and the errors.
- [metrics.toml](../reference/metrics-toml.md) sets the window, the Suggested thresholds and the project-defined metrics.
- [Corrections ledger](../reference/corrections-ledger.md) describes the entries that the `corrections` row counts.
- [Corrections and gardening](corrections-and-gardening.md) explains how agents record Corrections and how a gardening pass finds repeats.
- The guide [Read your metrics](../guides/read-your-metrics.md) applies this page to your own project.
