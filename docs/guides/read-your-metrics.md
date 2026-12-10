---
title: Read your metrics
sidebar_position: 12
status: built
status_detail: Spec 3
---

# Read your metrics

Read a `./devctl metrics` report, set Suggested thresholds, count your project's own signals and opt into a scheduled report on GitHub.

## Works with

A Python stack made by `rapid-ship init`, in a terminal on macOS with `gh` signed in. No Harness is involved. The trial had these limits:

- One account, one public repository, one run and an agent that played the owner. Its window held 20 of 30 PRs and never filled ([limits](../concepts/metrics.md#limits)).
- Every recorded run of the Action was a manual dispatch, so no scheduled run was observed ([not covered](../reference/devctl-metrics.md#not-covered)).
- It wrote its project-defined metrics in its Setup pull request and made its deployments and incident issues with `gh` ([not covered](../reference/metrics-toml.md#not-covered)).
- Not covered: a stack other than Python, a second account, a window that filled and merge methods other than squash ([not covered](../reference/devctl-metrics.md#not-covered)).

## Before you start

The example assumes a Python project made with `rapid-ship init --stack python`, whose `[github] repository` is `proxy-hatch/rs-metrics-trial`. Its window is 30, and Agent identity is on except in step 3.

Run `git fetch origin` before each report, because devctl reads `origin/main` and never fetches.

## The example

The trial's scratch repository held 20 merged agent PRs, #3 to #26. The trial had prepared reverted PRs, two PRs that broke `main` together, closed PRs, deployments and three incident issues.

## Steps

### 1. Run the report

**Terminal**

```sh
./devctl metrics
```

Expected result:

```text
rapid-ship metrics for proxy-hatch/rs-metrics-trial at 2026-12-10 08:49 UTC
Agent identity: on. Window: 20 of 30 merged agent PRs, #3 to #26, merged since 2026-12-10.

metric           population  value                                                      suggested  status
revisions        agent PRs   0.1 per PR                                                 <= 1.0     ok
reverts          agent PRs   5 (#8, #6 in part: 1 section, #5 in part: 1 file, #4, #3)  <= 1       breached
red_merges       agent PRs   1                                                          <= 1       ok
closed_unmerged  agent PRs   1 (#12)                                                    <= 1       ok
corrections      ledger      0, 20 PRs not gardened                                     -          -
incident_issues  repository  3                                                          <= 3       ok
rollbacks        repository  1                                                          <= 1       ok
deploy_failures  repository  1                                                          <= 0       breached
incidents        repository  3                                                          <= 0       breached

Corrections are agent-reported: agents write the ledger entries they count.
3 Suggested threshold breached and 0 unknown. rapid-ship takes no action.
```

The command exited 1 because a threshold is breached ([the trial's reports](../trials/2026-12-10-metrics-and-gardening.md#exercise-the-reports)). Exit 0 means no breach, and exit 2 means no report ([exit codes](../reference/devctl-metrics.md#exit-codes)).

Before the first agent PR merged, the same command exited 0 and every row was unknown:

```text
rapid-ship metrics for proxy-hatch/rs-metrics-trial at 2026-12-10 08:29 UTC
Agent identity: on. Window: no merged agent PRs yet.

metric           population  value                             suggested  status
revisions        agent PRs   unknown: no merged agent PRs yet  <= 1.0     unknown
reverts          agent PRs   unknown: no merged agent PRs yet  <= 1       unknown
red_merges       agent PRs   unknown: no merged agent PRs yet  <= 1       unknown
closed_unmerged  agent PRs   unknown: no merged agent PRs yet  <= 1       unknown
corrections      ledger      unknown: no merged agent PRs yet  -          -
incident_issues  repository  unknown: no merged agent PRs yet  <= 3       unknown
rollbacks        repository  unknown: no merged agent PRs yet  <= 1       unknown
deploy_failures  repository  unknown: no merged agent PRs yet  <= 0       unknown
incidents        repository  unknown: no merged agent PRs yet  <= 0       unknown

Corrections are agent-reported: agents write the ledger entries they count.
0 Suggested threshold breached and 8 unknown. rapid-ship takes no action.
```

### 2. Read the table

Start with the context line. `20 of 30` means that the window allows 30 PRs and the repository had 20.

Then read each row. `population` says what it counts, `value` is the count, and `suggested` is your limit, or `-` when you set none. [What each metric counts](../reference/devctl-metrics.md#what-each-metric-counts) is in the reference.

- `revisions` is the mean number of Revisions per PR, 0.1 here: review rounds that ended in changes requested.
- `reverts` counts PRs that a later commit reverted. `#6 in part: 1 section` marks a partial revert. The value 5 exceeds the limit 1.
- `red_merges` counts PRs whose merge commit's first push run of `devctl check` failed or timed out, here #25.
- `closed_unmerged` counts #12, closed with the owner's sign-in, and skips #13, closed by the Worker App.
- `corrections` counts ledger entries, which agents write, so it is a lower bound. `20 PRs not gardened` says that no gardening pass has reached those PRs.
- The last four rows are the project's own, which step 5 adds.

A row is `breached` when the value is above the limit. It is `ok` when the value plus every unknown part stays within it, and `unknown` otherwise ([statuses](../reference/devctl-metrics.md#status-of-a-suggested-threshold)). devctl reports a breach and takes no action: it blocks no merge.

The content check counted #8 as reverted, though a later PR only moved the file that #8 added. It missed #9, which a later PR reverted by hand ([limits](../concepts/metrics.md#limits)).

### 3. See the same repository without Agent identity

Without Agent identity, devctl cannot select the PRs that the Worker App authored, so it counts every merged PR. The trial set these four lines of the `[github]` table in `.rapid-ship/project.toml` in a second clone and committed nothing:

```toml
worker_app_id = 0
worker_app_slug = ""
reviewer_app_id = 0
reviewer_app_slug = ""
```

**Terminal**

```sh
./devctl metrics
```

Expected result:

```text
rapid-ship metrics for proxy-hatch/rs-metrics-trial at 2026-12-10 08:51 UTC
Agent identity: off. Window: 22 of 30 merged PRs, #2 to #26, merged since 2026-12-10.

metric           population  value                                                      suggested  status
revisions        all PRs     unknown: needs Agent identity                              <= 1.0     needs Agent identity
reverts          all PRs     5 (#8, #6 in part: 1 section, #5 in part: 1 file, #4, #3)  <= 1       breached
red_merges       all PRs     1                                                          <= 1       ok
closed_unmerged  all PRs     2 (#13, #12)                                               <= 1       breached
corrections      ledger      0, 22 PRs not gardened                                     -          -
incident_issues  repository  3                                                          <= 3       ok
rollbacks        repository  1                                                          <= 1       ok
deploy_failures  repository  1                                                          <= 0       breached
incidents        repository  3                                                          <= 0       breached

Corrections are agent-reported: agents write the ledger entries they count.
4 Suggested threshold breached and 0 unknown. rapid-ship takes no action.
```

The command exited 1. If your project has no Agent identity, this is your report. It differs from step 1 in three ways:

- The rows count `all PRs`, and the window holds 22: two merged PRs that the Worker App did not author join it.
- `revisions` reads `needs Agent identity`, because devctl cannot select the agents' PRs.
- `closed_unmerged` counts #13 too, so it reads `breached`, and the totals rise from 3 to 4.

[The concept page](../concepts/metrics.md#a-case) explains each change. Discard the edit when you finish.

### 4. Set a Suggested threshold

A Suggested threshold is an upper limit that you record for a metric. The seed sets four: 1.0 Revisions per PR, 1 Revert, 1 red merge and 3 closed-unmerged PRs ([the seeded file](../reference/metrics-toml.md#the-seeded-file)). The scratch repository lowered `closed_unmerged` to 1 in the `[thresholds]` table of `.rapid-ship/metrics.toml` ([limits](../trials/2026-12-10-metrics-and-gardening.md#limits)):

```toml
closed_unmerged = 1
```

Delete a line to report a metric without a limit. The file is in the Protected set, so the owner merges the PR that changes it.

With the limit at 1, one counted PR reads `ok` and two read `breached`, as these lines of steps 1 and 3 show:

```text
closed_unmerged  agent PRs   1 (#12)                                                    <= 1       ok
closed_unmerged  all PRs     2 (#13, #12)                                               <= 1       breached
```

### 5. Add your project's signals

A project-defined metric counts events from the oldest window PR's merge to the report, and its population reads `repository`. Two settings sources need no code: `issues` counts issues with a label, and `deployments` counts rollbacks or failures to an environment. The seed shows one of each ([fields](../reference/metrics-toml.md#from-settings)):

```toml
[[metric]]
id = "alarms"
title = "Alarms"
source = "issues"
label = "alarm"

[[metric]]
id = "rollbacks"
title = "Deploy rollbacks"
source = "deployments"
environment = "production"
count = "rollbacks"
```

Add a limit for each `id` under `[thresholds]`. An incident metric is a code metric that also records each incident's cause, a PR or a commit. [The `rs-preflight` reference](https://github.com/proxy-hatch/rapid-ship/blob/main/.agents/skills/rs-preflight/references/project-metrics.md) holds a full one.

The trial's report has four project rows. The trial's plan prepared its `incidents` row as a code metric in `tools/devctl/devctl_project/__init__.py`. The record lists that file among those that Setup wrote and does not print its code. The record does not print the trial's own tables, so no recorded run pairs a table with its row:

```text
metric           population  value                                                      suggested  status
incident_issues  repository  3                                                          <= 3       ok
rollbacks        repository  1                                                          <= 1       ok
deploy_failures  repository  1                                                          <= 0       breached
incidents        repository  3                                                          <= 0       breached
```

- The three incident issues, #28 to #30, carried the label `incident`. #1, opened before the span, was not counted ([the record](../trials/2026-12-10-metrics-and-gardening.md#prepare)).
- A deployment to `production` at an older commit made `rollbacks` read 1. A deployment with the status `failure` made `deploy_failures` read 1.
- A PR, #27, that an agent's note says carried the label `incident` was not counted, because a PR is not an issue.

An empty source is not zero. A metric that devctl cannot read reads `unknown`.

### 6. Opt into the Action and read its issue

The Action posts the report on a schedule. Name its workflow in `[kit] optional` of `.rapid-ship/project.toml`:

```toml
[kit]
optional = [".github/workflows/rapid-ship-metrics.yml"]
```

Then run `rapid-ship sync --in-place`. In the trial it printed `Added:` and the workflow's path, and `git status` listed `.rapid-ship/kit.lock` and `.rapid-ship/project.toml` as modified and the workflow as new. Neither App may push a workflow, so the owner's sign-in pushed the branch and merged the PR ([the Action exercise](../trials/2026-12-10-metrics-and-gardening.md#exercise-the-action)).

The workflow runs daily at 05:41 UTC and on demand ([the workflow](https://github.com/proxy-hatch/rapid-ship/blob/main/rapid_ship/templates/common/.github/workflows/rapid-ship-metrics.yml)). The trial started each run with `gh workflow run rapid-ship-metrics.yml --ref main`. No scheduled run came due: the next was 1,246 minutes after the first dispatch, and the trial ended sooner.

The first run opened one issue, #32, by `github-actions[bot]`. devctl titles that issue `rapid-ship metrics`. The record's one comment, set out as lines:

```text
Suggested threshold status changed:
reverts: none -> breached (5 (#8, #6 in part: 1 section, #5 in part: 1 file, #4, #3), at most 1)
deploy_failures: none -> breached (1, at most 0)
incidents: none -> breached (3, at most 0)
```

A comment appears only when a status changes, and a new issue's comment lists only `breached` and `unknown` rows ([the post](../reference/devctl-metrics.md#post-the-report)). A second run with nothing changed found the same issue and still one comment. The record did not read the issue's body, so whether that run replaced it is not covered.

Then the trial closed a third PR, #14, unmerged, and ran the workflow a third time. The same issue gained a second comment:

```text
Suggested threshold status changed:
closed_unmerged: ok -> breached (2 (#14, #12), at most 1)
```

devctl writes a blank line after the heading and a `-` before each change, so each comment is a Markdown list. The record prints neither, and how GitHub showed the issue is not covered ([not covered](../reference/devctl-metrics.md#not-covered)).

Closing the issue stops nothing: devctl looks only at open issues, so the next run opens a new one. The trial left the issue open, so this comes from the code. An agent's note lists the first run's token permissions: Actions read, Contents read, Deployments read, Issues write, Metadata read, PullRequests read.

## What you have now

- A report that you can read row by row, with and without Agent identity.
- A limit in `.rapid-ship/metrics.toml` that turns a count into a status.
- Rows for your project's own signals, and a scheduled report on GitHub.

## Your own project

| Example input | Yours |
| --- | --- |
| `proxy-hatch/rs-metrics-trial` | Your `[github] repository` |
| 20 of 30 merged agent PRs | Your merged PRs, up to `window` |
| `closed_unmerged = 1` | A limit that fits your history |
| The `incident` label and `production` | Your label and environment |

Start with the seed's limits, and change one when your history shows that it does not fit. Run `./devctl metrics --window 60` to widen one report ([limits](../reference/devctl-metrics.md#api-and-history-limits)).

## Recorded with

The outputs come from one scratch repository, one run of each report and the Action's three manual runs.

Recorded with Kit 0.2.0 on 2026-12-10.

## Next

- [devctl metrics](../reference/devctl-metrics.md) lists the options, JSON fields, errors and exit codes.
- [metrics.toml](../reference/metrics-toml.md) lists every key and its validation rule.
- [Metrics](../concepts/metrics.md) explains populations, windows and unknown values.
- [Run a gardening pass](run-a-gardening-pass.md) fills the `corrections` row.
- [Prepare for Flight](prepare-for-flight.md) reviews these metrics with your coding agent.
