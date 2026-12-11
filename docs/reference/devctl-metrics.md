---
title: devctl metrics
sidebar_position: 9
status: built
status_detail: Spec 3
---

# devctl metrics

`./devctl metrics` prints [the metrics](../concepts/metrics.md) of the last merged pull requests, and the status of each Suggested threshold. Only `--post`, inside GitHub Actions, writes ([Spec 3, section 1](../superpowers/specs/2026-10-16-metrics-and-gardening-design.md#1-scope-and-outcome)).

## Synopsis

**Terminal**

```sh
./devctl metrics --help
```

Expected result:

```text
usage: devctl metrics [-h] [--window WINDOW] [--json | --post]

options:
  -h, --help       show this help message and exit
  --window WINDOW  number of merged PRs, at least 1
  --json           print the report as JSON
  --post           post the report to the metrics issue; runs only in GitHub
                   Actions
```

The command needs `origin/<default branch>` in the clone, because it never fetches. It also needs `[github] repository` in `.rapid-ship/project.toml`, a valid [`.rapid-ship/metrics.toml`](metrics-toml.md) and a signed-in `gh`. Agent identity is on when `project.toml` records both Apps.

## Options

- `--window <n>`: count the last `n` merged PRs, an integer of at least 1. The default is `window` in [`.rapid-ship/metrics.toml`](metrics-toml.md#top-level-keys).
- `--json`: print the report as JSON.
- `--post`: post the report as the scheduled Action does. It needs `GITHUB_ACTIONS=true` and `GH_TOKEN`.

The parser refuses a bad option with exit 2. Its message follows the usage line:

- `--window 0`, `--window abc` or `--window 1.5`: `devctl metrics: error: argument --window: use an integer of at least 1`
- `--json --post`: `devctl metrics: error: argument --post: not allowed with argument --json`
- `--post --json`: the same message with `--json` and `--post` swapped

## The window

- The population is the PRs that `<worker slug>[bot]` authored with Agent identity, and every merged PR without it.
- devctl walks the first-parent history of `origin/<default branch>`, newest first, and keeps the PR that merged each commit. It stops after `window` PRs of the population, or at the end of the history.
- The span runs from the oldest PR's merge time to the time of the report.
- `not_fetched` counts the population's merged PRs whose merge commit is missing from the clone or not under `origin/<default branch>`.

## What each metric counts

- `revisions`: the mean Revisions per PR. Review rounds that end on one head commit count once. It needs Agent identity.
- `reverts`: PRs that a later commit reverted. A `This reverts commit <merge commit>` line, a later PR body line `Reverts <repository>#<n>`, or the content check finds them. A whole revert outranks a partial one.
- `red_merges`: PRs whose merge commit's earliest `devctl-check.yml` push run failed or timed out on its first attempt.
- `closed_unmerged`: PRs closed unmerged since the span began. With Agent identity, it counts the Worker App's PRs that neither App closed.
- `corrections`: [ledger entries](corrections-ledger.md#what-the-corrections-metric-counts) dated on or after the span's first UTC day, with their rungs. Agents write them, so the count is a lower bound.
- A project-defined metric counts what its `metrics.toml` source or `devctl_project.metrics()` finds in the span.

A PR is not gardened until `through` in `docs/corrections/last-pass.toml` reaches its merge commit.

## Status of a Suggested threshold

`value` is the known count. `unknown` counts the parts devctl could not read.

- `breached`: `value` is above the limit.
- `ok`: `value + unknown` is within the limit, and the count is complete.
- `unknown`: the metric has no `value`, or an unknown part could change the answer.
- `needs Agent identity`: `revisions` has a threshold and Agent identity is off.
- `-` in the text report, `null` in JSON: the metric has no threshold.

`corrections` is complete only when every PR in the window is gardened.

## Text report

The report holds a title line, a context line, a table, the Corrections note, any notes and a totals line. The table's columns are `metric`, `population`, `value`, `suggested` and `status`.

- The context line reads `Agent identity: on.` or `off.`, then the window line.
- A full window: `Window: the last <size> merged agent PRs, #<oldest> to #<newest>, merged since <date>.` No recorded report had one.
- A short window reads `20 of 30` instead of `the last 30`. Without Agent identity, `PRs` replaces `agent PRs`.
- An empty window: `Window: no merged agent PRs yet.` No window: `Window: unavailable.`, when the allowance ran out first.
- The totals line counts the statuses `breached` and `unknown`.
- The `suggested` column reads `<= <limit>`, written as `metrics.toml` writes the number, or `-`.
- The `value` column shows the count, then `, <n> unknown` for unknown parts. A wholly unknown metric reads `unknown: <reason>`, cut after 500 characters and ended with `...`.
- `revisions` adds `per PR`. `reverts` and `closed_unmerged` list the counted PRs. A partial revert reads `#6 in part: 1 section` or `#5 in part: 1 file`.
- `corrections` adds `(rung <r>: <n>, ...)` for each rung, 1 to 4, that holds entries. Then `, <n> repeats` and `, <n> PRs not gardened` follow, each only above 0. The nouns are singular at 1: `1 repeat`, `1 PR not gardened`. No recorded report held entries.

Two notes can follow the Corrections line:

- `.rapid-ship/gate.toml: devctl no longer reads it; delete it, and carry any threshold worth keeping into .rapid-ship/metrics.toml`
- `<n> merged PRs are not in origin/<branch> yet: run git fetch origin and rerun`

## JSON report

`--json` prints one object with these keys:

- `version` (`1`), `repository` (`owner/name`), `agent_identity` (`true` or `false`) and `generated_at` (UTC, as `YYYY-MM-DDTHH:MM:SSZ`).
- `default_branch`: `name`, and `commit`, the tip of `origin/<name>`. Both are `null` when the allowance ran out first.
- `window`: `size`, `prs` found, `population` (`agent` or `all`), `since` (the oldest merge time, or `null`) and `not_fetched`. It is `null` when the allowance ran out.
- `metrics`: one object for each table row. `notes`: the text report's notes.

A metric object holds:

- `id`, `title`, `kind` (`count`, or `incident` for an incident metric) and `population` (`agent`, `all`, `ledger` or `repository`).
- `value`: the count, or `null` when the whole metric is unknown. `unknown` counts the unknown parts, and `reason` says why `value` is `null`, uncut.
- `items`: what was counted or left unknown. Each has a `state`, `counted` or `unknown`, and an unknown one has a `detail`.
- `threshold`: the limit, or `null`. `status`: `ok`, `breached`, `unknown`, `needs Agent identity` or `null`.

`corrections` adds `by_rung` (keys `1` to `4`), `repeats` (entry files) and `not_gardened` (PR numbers). Items hold these further keys:

- `revisions`: `pr` and `revisions`. `red_merges` and `closed_unmerged`: `pr`. `corrections`: `entry`, the file.
- `reverts`: `pr`, `revert` (`whole` or `partial`) and `commit`. A partial one adds `files` and `sections`, written `<path>:<first>-<last>`.
- Sources of `metrics.toml`, and code `Item`: `label`, `url` and `time`. A deployment adds `detail`, and its `url` is `null`.
- Code `Incident`: `url`, `time` and `cause`, a PR number, a full commit SHA or `null`.

## Exit codes

- `0`: no status reads `breached`. With `--post`, `0` follows every successful post.
- `1`: at least one status reads `breached`.
- `2`: devctl could not build or post the report, or the parser refused the options.

An unknown status never changes the exit code.

## Errors

devctl prints `devctl metrics: <message>` to stderr and exits 2. A settings error lists one problem on each line. `<path>` is a GitHub API path. [The `metrics.toml` reference](metrics-toml.md#errors) lists the loader's messages. A `.rapid-ship/project.toml` that devctl cannot read ends the command the same way. The `devctl_project.metrics()` message says that the project's `metrics()` raised, returned no list or returned an invalid `Metric`. The other messages:

```text
[github] repository is not set in .rapid-ship/project.toml; set it to "owner/name"
--post runs only in GitHub Actions with GH_TOKEN set; run ./devctl metrics without it to read the report
origin/<branch> is missing: run git fetch origin
.rapid-ship/metrics.toml: missing; run rapid-ship sync to add it with the defaults
devctl_project.metrics(): <problem>
cannot run git: <error>
git <command>: <git's message>
cannot read the files that git log --raw lists for <range>: <the first 200 characters of the record, as Python quotes a string>
GitHub refused <path> (HTTP <status>): <message>
GitHub refused <path> (HTTP 401): <message>; check gh auth status
GitHub read <path>: gh could not start; install gh and run gh auth login
GitHub read <path> timed out; check connectivity and rerun
GitHub read <path>: <message>; narrow that item's projection
GitHub read <path>: <message>; inspect the response
GitHub returned invalid JSON for <path>; inspect the response
```

## Unknown reasons

A wholly unknown metric has a `reason`. An unknown part has an item `detail`.

- `needs Agent identity`: `revisions`, with Agent identity off.
- `no merged agent PRs yet`, or `no merged PRs yet`: every metric, in an empty window.
- `GitHub API allowance used up; it resets at <HH:MM> UTC`, or `...; its reset time could not be read`.
- `reverts` items:
  - `its merge commit has no parent in this clone: run git fetch --unshallow and rerun`
  - `the content check was cut short in <path>, where its comparison budget ran out: the PR is neither counted nor cleared`
- A partial clone makes `corrections` unknown, and also a `reverts` item that needs file contents. Those messages end `clone again without --filter and rerun`.
- `red_merges` items: `push run <conclusion>`, `push run pending` or `no push run`. When GitHub answers 404, every item reads `no devctl-check.yml workflow`.
- `closed_unmerged` items: `its last closed event names no actor, or it has no closed event`.
- `corrections` items: [the ledger's format problems](corrections-ledger.md#what-the-corrections-metric-counts), or `git show: <git's message>` when git cannot read the file.
- A deployment `rollbacks` item: `commit <sha7> is not in the local history: run git fetch origin`.
- A `metrics.toml` source that GitHub refuses: the error message. A `created_at` that is missing, or not a time with a zone, reads `GitHub returned a created_at that is not a time; inspect the response`.
- A code metric: `measure ran longer than 60 seconds`, `<ErrorType>: <first line>`, or `measure returned <problem>`.

## API and history limits

- devctl reads 64 items for each page, and halves the page when a reply passes 1 MiB.
- It reads the PRs of each commit it walks, the reviews and push runs of the window's PRs, and every closed PR of the branch. The request count grows with the closed PRs.
- An HTTP 403 or 429 that says `rate limit` ends all reading. devctl reads the reset time, and each metric it stopped is unknown.
- A shallow or partial clone leaves some PRs unknown.
- The content check compares sections that remove a line and change at least three non-blank lines, at a similarity of 0.8 or more. Each PR has 125,000,000 comparison units.

## Post the report

[The Kit's workflow](https://github.com/proxy-hatch/rapid-ship/blob/main/rapid_ship/templates/common/.github/workflows/rapid-ship-metrics.yml) runs `--post` daily at 05:41 UTC and on demand. First `--post` looks for the report issue: the lowest-numbered open issue, not a PR, that `github-actions[bot]` opened with a body starting `<!-- rapid-ship-metrics -->`. A failed lookup stops the post.

1. It appends the Markdown report to the job summary when `GITHUB_STEP_SUMMARY` is set.
2. It replaces the issue's body, or opens an issue titled `rapid-ship metrics`.
3. When a status changed, it comments `Suggested threshold status changed:` and lists each as `- <id>: <previous or none> -> <status> (<value>, at most <limit>)`. A new issue lists only `breached` and `unknown`.
4. It prints the issue's URL, then a line for each changed status, and exits 0.

devctl never retries a write. Each of these messages exits 2. `<line>` is the first line of gh's standard error, or `gh api exited <code>`:

```text
cannot look up the metrics issue: GitHub API allowance used up; it resets at <HH:MM> UTC; nothing was posted
cannot look up the metrics issue: GitHub API allowance used up; its reset time could not be read; nothing was posted
cannot look up the metrics issue: GitHub returned invalid JSON for issues/<n>; nothing was posted
cannot look up the metrics issue: <a GitHub read message of the Errors list>; nothing was posted
cannot append the report to the job summary <path>: <error>; nothing was posted
gh could not start for <METHOD> <path>; install gh
gh api timed out for <METHOD> <path>, so the write may have been applied: check the issue before you rerun the workflow
gh api printed too much for <METHOD> <path>, so the write may have been applied: check the issue before you rerun the workflow
gh api printed no JSON for <METHOD> <path>, so the write may have been applied: check the issue before you rerun the workflow
GitHub's answer names no issue number and URL, so the write may have been applied: check the issue before you rerun the workflow
GitHub refused <METHOD> <path>: <line that says rate limit or HTTP 429>; the API allowance is used up, and the job summary holds this run's report: rerun the workflow after the allowance resets
<line that says HTTP 5xx> for <METHOD> <path>, so the write may have been applied: check the issue before you rerun the workflow
GitHub refused <METHOD> <path>: <line that says HTTP 422>; GitHub may have found the body too large, and the job summary holds this run's report
GitHub refused <METHOD> <path>: <any other line>; check that the workflow grants issues: write, then rerun it
GitHub refused <METHOD> <path>: <line that says rate limit or HTTP 429>; the API allowance is used up<comment tail>
GitHub refused <METHOD> <path>: <line that says HTTP 422>; GitHub may have found the body too large<comment tail>
```

When the refused write is the status-change comment, `<path>` ends with `/comments`. The allowance and body-size messages then end with `<comment tail>` in place of their own endings:

```text
. The issue already holds this run's report, but its status-change comment was not posted, and a rerun does not post it again. The job summary holds this run's report too
```

devctl writes the issue's body before the comment, so when the comment write is refused the body already holds the new statuses. A rerun reads them as the previous statuses and does not post the comment that the refused write left out.

## Example

The run below used the trial's scratch repository, with Agent identity on and four project metrics.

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

The command exited 1 ([the trial's reports](../trials/2026-12-10-metrics-and-gardening.md#exercise-the-reports)). `./devctl metrics --json` over the same state also exited 1. Each excerpt is whole lines of its report. Lines 1 to 16 hold the header and the window:

```json
{
  "version": 1,
  "repository": "proxy-hatch/rs-metrics-trial",
  "generated_at": "2026-12-10T08:50:56Z",
  "default_branch": {
    "name": "main",
    "commit": "f776c8ebb8823324c62ea1e5bc92a381c3444ba7"
  },
  "agent_identity": true,
  "window": {
    "size": 30,
    "prs": 20,
    "population": "agent",
    "since": "2026-12-10T08:35:30Z",
    "not_fetched": 0
  },
```

Lines 41 to 91 hold `reverts`, with two partial reverts:

```json
    {
      "id": "reverts",
      "title": "Reverts",
      "kind": "count",
      "population": "agent",
      "value": 5,
      "unknown": 0,
      "reason": null,
      "items": [
        {
          "pr": 8,
          "state": "counted",
          "revert": "whole",
          "commit": "dfc2292bb68000e0d34cf16970d27af9add9025b"
        },
        {
          "pr": 6,
          "state": "counted",
          "revert": "partial",
          "commit": "33e1e895be2b4ab331c807930586b9da7f624ee3",
          "files": [],
          "sections": [
            "src/rs_metrics_trial/rates.py:16-16"
          ]
        },
        {
          "pr": 5,
          "state": "counted",
          "revert": "partial",
          "commit": "9233f46c7de8bb8362092380214e5b069806989f",
          "files": [
            "src/rs_metrics_trial/taxes.py"
          ],
          "sections": []
        },
        {
          "pr": 4,
          "state": "counted",
          "revert": "whole",
          "commit": "3579e934b3d5c7f9c3e695903afa844a364e427b"
        },
        {
          "pr": 3,
          "state": "counted",
          "revert": "whole",
          "commit": "24c47c4a9cca808baeb5f10120c00f70495fde4a"
        }
      ],
      "threshold": 1,
      "status": "breached"
    },
```

Lines 126 to 144 start `corrections`. Lines 145 to 164 list its 20 PR numbers, which this excerpt leaves out:

```json
    {
      "id": "corrections",
      "title": "Corrections",
      "kind": "count",
      "population": "ledger",
      "value": 0,
      "unknown": 0,
      "reason": null,
      "items": [],
      "threshold": null,
      "status": null,
      "by_rung": {
        "1": 0,
        "2": 0,
        "3": 0,
        "4": 0
      },
      "repeats": [],
      "not_gardened": [
```

Lines 238 to 271 hold the incident metric and the end of the report:

```json
    {
      "id": "incidents",
      "title": "Incidents",
      "kind": "incident",
      "population": "repository",
      "value": 3,
      "unknown": 0,
      "reason": null,
      "items": [
        {
          "url": "https://github.com/proxy-hatch/rs-metrics-trial/issues/30",
          "time": "2026-12-10T08:48:43Z",
          "cause": null,
          "state": "counted"
        },
        {
          "url": "https://github.com/proxy-hatch/rs-metrics-trial/issues/29",
          "time": "2026-12-10T08:48:40Z",
          "cause": "6a05b46dbc8556243a1fa18f4a0850cb81117c5d",
          "state": "counted"
        },
        {
          "url": "https://github.com/proxy-hatch/rs-metrics-trial/issues/28",
          "time": "2026-12-10T08:48:36Z",
          "cause": 25,
          "state": "counted"
        }
      ],
      "threshold": 0,
      "status": "breached"
    }
  ],
  "notes": []
}
```

A second clone of the same state, with Agent identity off, exited 1. Its population is every merged PR:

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

Before the first agent PR merged, the command exited 0 and every row was unknown:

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

Recorded with Kit 0.2.0 on 2026-12-10.

## Not covered

- Whether a run replaced an existing issue's body, how GitHub showed the issue and job summary, and a scheduled run. Each recorded run was a manual dispatch.
- A spent allowance, a shallow or partial clone, a content check out of budget, and a failing code metric. Those reasons come from the code.
- Each exit 2 message. The trial's one `devctl metrics` exit 2 quotes none.
- Merge methods other than squash, the web interface, a stack other than Python, a second account, and a window that filled.
