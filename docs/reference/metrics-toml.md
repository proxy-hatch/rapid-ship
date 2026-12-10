---
title: metrics.toml
sidebar_position: 10
status: built
status_detail: Spec 3
---

# metrics.toml

`.rapid-ship/metrics.toml` holds [the Suggested thresholds](../concepts/metrics.md#how-to-read-a-row) and the project-defined metrics that [`./devctl metrics`](devctl-metrics.md) reports ([Spec 3, section 6](../superpowers/specs/2026-10-16-metrics-and-gardening-design.md#6-settings-rapid-shipmetricstoml)).

`rapid-ship init` seeds the file. `rapid-ship sync` adds it to a project that predates it, and never edits an existing copy. The file is in the Protected set, so the owner approves each change. In Walk, CODEOWNERS names the owner for every path. In [Flight](../guides/prepare-for-flight.md), CODEOWNERS names only the Protected set, which lists `/.rapid-ship/`.

`./devctl metrics` reads the copy in the working tree. The scheduled metrics Action reads the default branch's copy.

## The seeded file

The seed states the contract of each key in its comments. The loader accepts the seed as it stands.

```toml
# Suggested thresholds and project-defined metrics for ./devctl metrics.
# Changes need the owner: this file is in the Protected set.
# devctl reports a breach and takes no action. It rejects an unknown key or a value out of range.

window = 30   # integer, at least 1: the last merged PRs counted
              # (agent PRs with Agent identity, every PR without it)

[thresholds]  # upper limits, numbers of at least 0; delete a line to report that metric without one
revisions = 1.0        # mean Revisions per merged PR; needs Agent identity
reverts = 1            # PRs in the window that later commits reverted, in whole or in part
red_merges = 1         # PRs whose merge commit failed devctl check on the default branch
closed_unmerged = 3    # PRs closed without merging during the window's span
# corrections = 10     # Corrections ledger entries dated in the span; agent-reported
# alarms = 0           # a project-defined metric, by its id

# A project-defined metric. source is "issues" or "deployments".
# [[metric]]
# id = "alarms"            # lowercase letters, digits and _; not a basic metric's id
# title = "Alarms"
# source = "issues"        # counts issues with this label opened during the span
# label = "alarm"
#
# [[metric]]
# id = "rollbacks"
# title = "Deploy rollbacks"
# source = "deployments"
# environment = "production"
# count = "rollbacks"      # "rollbacks" (the default) or "failures"
```

The code applies no default of its own. Each value above is seed text, and a key that the file lacks has no value. A missing `window` is an error. A metric without a limit is reported without one.

## Top-level keys

| Key | Type | Default | Rule |
| --- | --- | --- | --- |
| `window` | integer | none; the seed sets 30 | At least 1, with no upper limit. A boolean is refused |
| `thresholds` | table | none | Each key names a metric. Each value is a number of at least 0 |
| `metric` | array of tables | none | One table for each project-defined metric |

Any other key is an error. `./devctl metrics --window <n>` replaces `window` for one run.

## Thresholds

A key is the `id` of a basic metric, of a `[[metric]]` table, or of a metric that `devctl_project.metrics()` returns. The basic ids are `revisions`, `reverts`, `red_merges`, `closed_unmerged` and [`corrections`](corrections-ledger.md#what-the-corrections-metric-counts).

A value is a TOML integer or float of at least 0. A boolean and `nan` are refused.

A threshold is an upper limit: a value above it [reads `breached`](../guides/read-your-metrics.md#2-read-the-table). [Status of a Suggested threshold](devctl-metrics.md#status-of-a-suggested-threshold) lists the other statuses.

Spec 3, section 6, lists four seeded limits: 1.0 Revisions per PR, 1 Revert, 1 red merge and 3 closed-unmerged PRs. It seeds none for `corrections` or for a project-defined metric. The seed matches that table. The code holds no copy of these numbers: the loader returns exactly the limits that the file sets. A project sets its own numbers: the scratch repository of the [2026-12-10 trial](../trials/2026-12-10-metrics-and-gardening.md#limits) set `closed_unmerged = 1`.

## Project-defined metrics

A project-defined metric counts events in the window's span, which runs from the oldest window PR's merge to the report. It belongs to no PR. Its population is `repository`, and its limit sits in `[thresholds]` under its `id`.

A metric is unknown, not zero, when devctl cannot read its source or when the window is empty. A project adds a metric in `metrics.toml` or in code.

The trial's report of 2026-12-10 shows four project-defined rows below the basic metrics. The block omits the report's first two lines and the five basic rows. Each limit in the `suggested` column comes from the scratch repository's file.

```text
metric           population  value                                                      suggested  status
incident_issues  repository  3                                                          <= 3       ok
rollbacks        repository  1                                                          <= 1       ok
deploy_failures  repository  1                                                          <= 0       breached
incidents        repository  3                                                          <= 0       breached
```

### From settings

A `[[metric]]` table defines one metric. A field that the other source reads is an error.

| Field | Type | Needed | Used by | Rule |
| --- | --- | --- | --- | --- |
| `id` | string | always | both | Matches `[a-z][a-z0-9_]*`. It is no basic metric's id, and no other metric has it |
| `title` | string | always | both | Non-empty. The JSON report carries it |
| `source` | string | always | both | `"issues"` or `"deployments"` |
| `label` | string | with `issues` | `issues` | Non-empty |
| `environment` | string | with `deployments` | `deployments` | Non-empty |
| `count` | string | no | `deployments` | `"rollbacks"` (the default) or `"failures"` |

`source = "issues"` counts the issues with `label` that were created from the span's start to the report. It counts open and closed issues. A pull request is not an issue. Each counted issue is an item `#<n>` with its URL. In the trial, a pull request that the agent's note says carried the label `incident` was not counted. The record holds no read-back of that label.

`source = "deployments"` reads GitHub deployments to `environment` that were created in the span:

- `count = "rollbacks"` counts a deployment that reached `success` with a commit that is an ancestor of the previous successful deployment's commit. The previous one may predate the span. The same commit does not count. The item detail reads `older than <sha7> (deployment <id>)`.
- `count = "failures"` counts a deployment whose newest status is `failure` or `error`. The item detail reads `last status <state>`.
- A rollback is unknown when its commit or the previous one is missing from the local history. The item detail reads `commit <sha7> is not in the local history: run git fetch origin`.

In the [trial](../trials/2026-12-10-metrics-and-gardening.md#exercise-deployments-and-incidents), a `success` deployment at an older commit made `rollbacks` read 1. A deployment with the status `failure` made `deploy_failures` read 1.

### From code

`devctl_project.metrics()` returns a list of `Metric` objects. The seed returns an empty list:

```python
def metrics() -> list[Metric]:
    """Return project-defined metrics for ./devctl metrics.

    Each metric must be deterministic and must not run a model; devctl cannot check either. A
    metric that needs a credential other than the GitHub token reads it from the environment.
    """
    return []
```

- A `Metric` has an `id` and a `title`, under the rules of a `[[metric]]` table, and a method `measure(context)`.
- `context` holds `repository`, `since`, `until`, `prs` and `get`. `get` reads GitHub's API and works only while `measure` runs.
- `measure` returns a `MetricResult`. Its `value` is a finite number of at least 0, or `None` with a `reason`. Its `items` are `Item` records, or `Incident` records.
- An `IncidentMetric` accepts only `Incident` records, and the report marks it `"kind": "incident"`. An `Incident` has a `url`, a `time` and an optional `cause`: a PR number, or a commit's full SHA.
- A `time` needs a time zone.
- `measure` has 60 seconds. A metric that raises, runs longer or returns a bad result is unknown, and the rest of the report stands.
- The Action passes no secret but the GitHub token, so a metric that needs another credential is unknown there.
- `rs-garden` reads the records of an incident metric as a source of Corrections.

The [project metrics reference](https://github.com/proxy-hatch/rapid-ship/blob/main/.agents/skills/rs-preflight/references/project-metrics.md) of the `rs-preflight` skill holds a full incident metric.

## Errors

The loader reads the whole file and lists every problem, one on each line, in the order of the file. A missing `window` comes first. `./devctl metrics` prints the lines to standard error and exits 2, and no metric is read. Only the first line has the prefix `devctl metrics: `.

The example runs in a scratch Python repository whose `.rapid-ship/project.toml` sets `[github] repository`. Its `metrics.toml` is this file. It holds two out-of-range values, a misspelled threshold key, an unknown key and two bad tables:

```toml
window = 0
mode = "walk"

[thresholds]
alarm = 0
reverts = -1

[[metric]]
id = "Bad-ID"
title = "Bad"
source = "pagerduty"

[[metric]]
id = "alarms"
title = "Alarms"
source = "issues"
environment = "production"
```

**Terminal**

```sh
./devctl metrics
```

Expected result:

```text
devctl metrics: metrics.toml: window = 0: use an integer of at least 1
metrics.toml: unknown key 'mode'; it accepts window, thresholds, metric
metrics.toml [thresholds] alarm = 0: alarm names no metric; use one of revisions, reverts, red_merges, closed_unmerged, corrections, alarms
metrics.toml [thresholds] reverts = -1: use a number of at least 0
metrics.toml [[metric]] #1: id = "Bad-ID": use lowercase letters, digits and _, starting with a letter
metrics.toml [[metric]] #1: source = "pagerduty": use "issues" or "deployments"
metrics.toml [[metric]] #2: environment is not read by source "issues"; it reads label
metrics.toml [[metric]] #2: label: required
```

The loader runs before devctl reads GitHub, so the example needs no network. The exit code is 2.

`<ids>` in the `names no metric` message lists three groups. They are the basic ids, the valid `[[metric]]` ids in file order, and the ids from `devctl_project.metrics()` in sorted order. The three `unknown key` messages name the keys that `issues`, `deployments` or an unknown `source` read. Every message the loader can print follows, with `<…>` for a value from the file:

```text
.rapid-ship/metrics.toml: missing; run rapid-ship sync to add it with the defaults
metrics.toml: <error from reading or parsing the file>
metrics.toml: window: use an integer of at least 1
metrics.toml: window = <value>: use an integer of at least 1
metrics.toml: unknown key '<key>'; it accepts window, thresholds, metric
metrics.toml: thresholds: expected a table
metrics.toml [thresholds] <key> = <value>: <key> names no metric; use one of <ids>
metrics.toml [thresholds] <key> = <value>: use a number of at least 0
metrics.toml: metric: expected a list of tables
metrics.toml [[metric]] #<n>: expected a table
metrics.toml [[metric]] #<n>: id: use a string
metrics.toml [[metric]] #<n>: id = "<id>": use lowercase letters, digits and _, starting with a letter
metrics.toml [[metric]] #<n>: id = "<id>": <id> is a basic metric; choose another id
metrics.toml [[metric]] #<n>: id = "<id>": another metric already defines <id>; choose another id
metrics.toml [[metric]] #<n>: id = "<id>": devctl_project.metrics() already defines <id>; choose another id
metrics.toml [[metric]] #<n>: title = "<title>": use a non-empty string
metrics.toml [[metric]] #<n>: source = "<source>": use "issues" or "deployments"
metrics.toml [[metric]] #<n>: label is not read by source "deployments"; it reads environment and count
metrics.toml [[metric]] #<n>: label = "<label>": use a non-empty string
metrics.toml [[metric]] #<n>: environment is not read by source "issues"; it reads label
metrics.toml [[metric]] #<n>: environment = "<environment>": use a non-empty string
metrics.toml [[metric]] #<n>: count is not read by source "issues"; it reads label
metrics.toml [[metric]] #<n>: count = "<count>": use "rollbacks" or "failures"
metrics.toml [[metric]] #<n>: unknown key '<key>'; it accepts id, title, source, label
metrics.toml [[metric]] #<n>: unknown key '<key>'; it accepts id, title, source, environment, count
metrics.toml [[metric]] #<n>: unknown key '<key>'; it accepts id, title, source, label, environment, count
metrics.toml [[metric]] #<n>: id: required
metrics.toml [[metric]] #<n>: title: required
metrics.toml [[metric]] #<n>: source: required
metrics.toml [[metric]] #<n>: label: required
metrics.toml [[metric]] #<n>: environment: required
```

`rapid-ship sync` adds the file only to a project whose `.rapid-ship/kit.lock` does not list it, and `rapid-ship init` lists it. If you delete your copy, these commands exit 0, 1 and 2, and the advice in the `missing` message does not restore it:

**Terminal**

```sh
rapid-ship sync --in-place
rapid-ship sync --in-place --revert .rapid-ship/metrics.toml
./devctl metrics
```

Expected result:

```text
Kit is current; nothing to sync.
rapid-ship: cannot revert .rapid-ship/metrics.toml: a seeded Kit file, which the project owns from the start
devctl metrics: .rapid-ship/metrics.toml: missing; run rapid-ship sync to add it with the defaults
```

Restore the file from your Git history or from the seed on this page.

A `devctl_project.metrics()` that raises or returns an invalid `Metric` also stops the report. [Errors](devctl-metrics.md#errors) lists those messages.

## A leftover `gate.toml`

The Kit no longer seeds or reads `.rapid-ship/gate.toml`, and `rapid-ship sync` leaves an existing copy in place. While the file exists, each report carries one note. It appears in the text report, in `notes` of the JSON report and in the posted Markdown:

```text
.rapid-ship/gate.toml: devctl no longer reads it; delete it, and carry any threshold worth keeping into .rapid-ship/metrics.toml
```

The old keys have no effect. `window` and `[thresholds]` replace `[thresholds.promotion]` and `[thresholds.demotion]`. `[escalation] every_pr` in `project.toml` sets the Mode.

Recorded with Kit 0.2.0 on 2026-12-10.

## Not covered

- The trial record gives the length of the scratch repository's `metrics.toml`, 37 lines, but not its text. No recorded run pairs a `[[metric]]` table with its row. The trial wrote the project-defined metrics in its Setup pull request, so adding them after a first report was not exercised.
- The trial created its deployments with `gh api` and its incident issues with `gh issue create`, not with a deploy tool or an incident tool.
- The recorded `/rs-preflight` review offered one settings change, a pull request to `metrics.toml` that sets `incident_issues = 0`. The agent that played the owner answered no, so no recorded run edits the file that way.
- No recorded run has a leftover `gate.toml`.
- The loader example ran offline in a scratch repository on 2026-12-10, not in the trial. The other messages come from the code, not from a run.
- The deleted-seed example ran offline in a scratch Python repository on 2026-12-10, not in the trial, and no run restored the file.
