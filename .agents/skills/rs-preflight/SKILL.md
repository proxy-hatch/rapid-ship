---
name: rs-preflight
description: "Run a Pre-flight with the owner: review metrics, Alarms, gardening and what holds each Mode before widening it toward Flight. Advisory; no verdict, and it never changes the Mode."
disable-model-invocation: true
---

# Run a Pre-flight

A Pre-flight is an advisory readiness review before the owner widens the Mode toward Flight. In Walk the owner merges every PR. In Flight agents merge the PRs that the merge guard allows, so the owner reads fewer PRs. Metrics, Alarms and incident reports then become the owner's main view of what agents ship.

Each project and team sets these up differently, so rapid-ship cannot ship one setup. This skill reviews this project's own and guides the owner through what is missing. It gates nothing and changes no Mode.

The owner runs it:

- before the first step from Walk toward Flight, once the project has merged PRs to measure;
- before each further step, such as taking a path out of the Protected set;
- after a change in how the project runs, such as a new deploy target, a new monitoring tool or a team joining;
- after an incident, to check that it reached the metrics and the ledger.

Nothing runs it on a schedule.

`$REPO` is `[github] repository` in `.rapid-ship/project.toml`, written `owner/name`. `$DEFAULT` is the default branch's name and `$BRANCH` the name of the settings branch.

## Inputs

- `[escalation] every_pr`, `[github]` and `[kit] optional` in `.rapid-ship/project.toml`, the Protected set in `.github/CODEOWNERS`, and `.rapid-ship/metrics.toml`.
- `./devctl doctor`: the ruleset, CODEOWNERS, both Apps' installations and each Harness's guardrail wiring.
- `./devctl metrics --json`: the window, each value, each unknown with its reason, and the PRs not gardened yet.
- The ledger in `docs/corrections/` and its `last-pass.toml`.
- `README.md` and `ARCHITECTURE.md`, for what the project is and how it runs.
- The owner's answers to what those files leave open.
- The tracker that the Harness reaches, only to propose tasks.

## Steps

### 1. Preconditions

Work in a clean checkout at `origin/<default branch>`, on any branch. Run the full doctor first. It exits 1 when an item is missing and 2 when one is unknown. Both are findings for the review, not failures of it. When doctor prints a `devctl:` error and no items, or its `settings` item is unknown, devctl cannot read this project's settings: stop and show that message and fix.

```sh
git fetch origin
git status --short
./devctl doctor
```

### 2. Context

Read `README.md` and `ARCHITECTURE.md`. Ask the owner only what they leave open:

- whether the project is solo or a team;
- what it ships and where it runs;
- which monitoring, alerting and error tracking exist;
- how incidents are reported today.

When the owner leaves a question open, record the gap in the review.

### 3. Metrics to watch, and why

Run the report. On exit 2, show devctl's message and fix and record the gap. Exit 1 only says that a Suggested threshold is breached; the report is complete.

```sh
./devctl metrics --json
```

For each metric, show its value and say what it tells the owner in Flight:

| Metric | What it tells the owner in Flight |
| --- | --- |
| `revisions` | How often a review posted on GitHub sends an agent's work back. In Flight agents' reviews judge most PRs without the owner, so rising Revisions mean agents' first attempts miss the bar more often. A review whose findings stay inside a Session, or one posted as a comment, is not counted, so a low value can also mean that no change requests are posted |
| `reverts` | Merged work that had to be undone, in whole or in part: what got past review |
| `red_merges` | Merges that broke the default branch although each PR's own check passed |
| `closed_unmerged` | Work a person threw away, often a change scoped too large or specified too loosely. Without Agent identity, devctl cannot tell who closed a PR, so every closed PR counts |
| `corrections` | Where people still hold the bar. Repeats point to a missing rung. Agents report it, so it can miss a Correction |
| Alarms, incidents, deploy rollbacks and failures | What users saw. These matter most once the owner reads fewer PRs |

For each unknown, say what makes it known: Agent identity for `revisions`, `git fetch origin` for PRs not fetched, a gardening pass for PRs not gardened. Say when the window is not full, because a few PRs make every number noisy. Advise waiting for a full window before the first step toward Flight. Compare each Suggested threshold with the project's history, and suggest a change where a default does not fit.

### 4. Alarms and incidents

Guide the setup of this project's signals, one signal at a time:

1. List the signals with the owner: monitoring alerts, uptime probes, error tracking, deploys, incident reports and user reports. A library may have only releases and user reports.
2. For each signal the owner wants counted, choose a route that devctl reads. Most alerting and error-tracking tools can open a GitHub issue with a label, which an `issues` metric counts. Most deploy tools can record a GitHub deployment, which a `deployments` metric counts. A signal that reaches neither needs a code metric in `devctl_project` that reads the tool's API. Propose it as a task.
3. For incidents, guide the owner to build an incident metric in `devctl_project` against the owner's own incident tool, following the owner's own rules for recording an incident and its cause. It returns each incident with its URL and, where one is named, its cause, a PR or a commit. `rs-garden` reads those records for Corrections. Propose it as a task.
4. Give the steps to take in each outside tool: what to connect, and which label or environment to use. The owner makes those changes, or confirms each write first.
5. Check that `./devctl metrics --json` reports each new metric with a value, not unknown. Where the tool can send a test alert, the owner may send one and see it counted, then remove the label from that issue.
6. Suggest a threshold for each new metric, such as 0 Alarms in the window.

[Project-defined metrics](references/project-metrics.md) shows both settings sources and a complete incident metric. A signal that cannot reach GitHub is a gap in the review, not a zero.

To create the label of an `issues` metric, give the owner this command for their terminal. Replace `incident` with the label the owner chose.

**Terminal**

```text
gh api --method POST "repos/$REPO/labels" -f name=incident
```

### 5. Scheduled gardening

Read `docs/corrections/last-pass.toml` and the PRs not gardened yet. Until a pass covers them, the Corrections count is a lower bound. Advise running `rs-garden` on a schedule and before each Pre-flight. How to schedule it is the owner's choice. Check whether the metrics Action is on, meaning `.github/workflows/rapid-ship-metrics.yml` is in `[kit] optional`. Without it, ask how the owner will see the report regularly.

### 6. What still needs the owner

Show `every_pr` and the Protected set from CODEOWNERS. Say what still comes to the owner in Flight. The merge guard denies an agent's merge of each PR that touches the Protected set, and of each PR that declares a removed behavioural test or an overage of the diff cap.

Ask which other kinds of change the owner still wants to see in Flight, such as migrations, public API changes, authentication or billing. Suggest kinds that fit this project from `ARCHITECTURE.md`. When a kind is a set of paths, note that adding them to the Protected set lets the merge guard enforce it, and GitHub too with Agent identity and a ruleset. When no path names a kind, say that nothing in the Kit holds that kind in Flight.

### 7. Agent identity, ruleset and guardrails

From doctor's output, state whether Agent identity is on with both Apps installed, whether the default branch has the ruleset, whether CODEOWNERS matches the Mode, and which Harnesses have wiring. Give the advice for the owner's case from `.agents/skills/rs-setup/references/agent-identity.md`: solo with a public repository or a paid plan, solo with a GitHub Free private repository, or a team.

Explain what holds each Mode here. The merge guard holds it in every setup. In Walk it denies every agent merge. In Flight it denies an agent's merge of a PR that touches the Protected set or declares a removed behavioural test or an overage of the diff cap. With Agent identity and a ruleset, GitHub holds the Mode's CODEOWNERS as well: every PR in Walk, the Protected set in Flight. Say plainly that the merge guard is a guardrail, which a misbehaving agent could get around.

State which Harnesses carry the merge guard. The Kit wires `devctl hook` into Claude Code, agy and Codex. G5, the ask before an agent edits a Protected path, is one of its rules. G5 asks only in Claude Code, and not when `[escalation] protected_edits` is `false`. agy and Codex run without G5. Doctor probes each wiring's command but cannot see whether the Harness trusts it. The owner trusts a changed hook in the Harness: in Codex through `/hooks`, and in agy for each new worktree.

A Harness without wiring runs no merge guard, so only the pre-commit hook, CI and any ruleset hold there. In such a Harness, unless Agent identity and a ruleset hold Walk, Walk rests on the Pull requests section of the root `AGENTS.md` and the owner's instruction, which are advice.

Without Agent identity, say that Revisions stay unknown. Say also that in Flight a solo owner merges a Protected-set PR, which their own account opened, through the admin bypass in GitHub's web interface.

### 8. The review

Show the owner, area by area, what is in place, what is missing and the advice. End with the list of gaps. Give no verdict: whether and when to widen the Mode is the owner's call.

### 9. Agreed changes

With the owner's yes, open one PR with the changes they agreed to. The changes are thresholds and project-defined metrics in `.rapid-ship/metrics.toml`, and the metrics Action, `.github/workflows/rapid-ship-metrics.yml`, named in `[kit] optional` and installed with `rapid-ship sync --in-place`. All of these files are in the Protected set, so the owner approves and merges the PR. Propose a task in the tracker for each change that needs code.

Read `<kit_version>` from `.rapid-ship/kit.lock`. Make the branch, edit the settings, install the Action and commit. Run `./devctl check` before the commit and fix what it reports.

```sh
git switch -c "$BRANCH" "origin/$DEFAULT"
# Edit .rapid-ship/metrics.toml and .rapid-ship/project.toml here.
uvx --from "git+https://github.com/proxy-hatch/rapid-ship@v<kit_version>" rapid-ship sync --in-place
./devctl check
git add .rapid-ship .github
git commit -m "chore: set the metrics thresholds"
```

Write the PR body to `preflight-pr.md` with the Evidence section that `rs-pr` shows.

With Agent identity, a PR that adds the Action under `.github/workflows/` is the exception: neither App may push it. For that PR, push nothing and open no PR yourself. Keep `preflight-pr.md`, and give the owner these commands to push the branch and open the PR in a terminal:

**Terminal**

```text
git push -u origin "$BRANCH"
gh pr create --repo "$REPO" --base "$DEFAULT" --head "$BRANCH" --title "chore: set the metrics thresholds" --body-file preflight-pr.md
```

For every other PR with Agent identity, the Worker App pushes and opens the PR, and you then delete the body file:

```sh
./devctl as worker push
./devctl as worker gh pr create --repo "$REPO" --base "$DEFAULT" --head "$BRANCH" \
  --title "chore: set the metrics thresholds" --body-file preflight-pr.md
rm -f preflight-pr.md
```

Without Agent identity, push with `git push -u origin "$BRANCH"`, open the PR with `gh pr create` and the same options, and then delete `preflight-pr.md` with `rm -f`.

### 10. Next

When the owner decides to widen the Mode, say what that takes. It takes one Protected PR that sets `every_pr = false` in `.rapid-ship/project.toml`. In `.github/CODEOWNERS`, the same PR removes the `*` line and uncomments the Protected set, with any paths the owner keeps.

The owner makes that PR, by hand or through any Session, and merges it. `./devctl doctor` then checks that CODEOWNERS and the ruleset match the Mode. A step back toward Walk is the reverse PR.

## Outputs

The review, in the conversation; optionally one PR with the agreed settings; optionally proposed tasks in the tracker. Keep no record of a review beyond the conversation and that PR.

## Never

- Give no ready or not-ready verdict, and gate no Mode change.
- Change no `[escalation]` setting, CODEOWNERS line, ruleset or Mode.
- Merge no PR.
- Make no write outside the repository, such as creating a label or connecting a tool, without stating it and getting the owner's yes.
- Ask for no credential, and write none to a file, a command line or output.
- Start, schedule or stop no agent.
