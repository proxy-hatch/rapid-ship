---
name: rs-garden
description: "Run a gardening pass: record new Corrections, find drift, propose prevention tasks and fix doc-only drift in one PR."
disable-model-invocation: true
---

# Garden the repository

Gardening is routine upkeep of this repository's standards, done in passes. A review judges one change. A pass looks across the changes merged since the last pass. It finds what single reviews miss: the same mistake corrected again and again, and instructions, documents, Patterns and settings that no longer match the code.

A pass can run with no person present, so it asks no question. Each step ends on a stated condition. When a step cannot meet its condition, stop, change nothing further and report why (step 9). A failed read is unknown, never empty: stop and report it. Otherwise the pass would move `through` past a PR it never read.

## Outputs

1. New entries in the Corrections ledger, `docs/corrections/`.
2. One PR with those entries, the doc-only fixes and an updated `docs/corrections/last-pass.toml`.
3. Proposed tasks for rule changes, in the backlog of a tracker the Harness reaches. devctl never reads or writes a tracker's tasks, and the Kit has no tracker setting.

## Limits

- Merge nothing, and push nothing to the default branch.
- Add each entry as `status: open` or `status: proposed`. The owner alone sets an entry to `implemented`, `rejected` or `closed`. List each entry that looks ready for the owner's sign-off in the PR body.
- Change a Protected path only with a doc-only fix in the pass PR.
- Change no CI, guardrail setting, devctl file, skill, existing Pattern file, `.rapid-ship/exceptions.toml` or other Protected setting. Propose a task instead.
- Start, schedule or stop no agent. Start no work on a task: each proposed task stays in the backlog.
- Never widen permissions: answer no Harness prompt meant for the owner, change no Harness or guardrail setting, and skip no hook.

A **doc-only fix** changes prose in `README.md`, `ARCHITECTURE.md`, an `AGENTS.md` file or `docs/golden-paths/` to match what the repository already does. It adds, removes or changes no Rule, Pattern, check, setting, skill or code. Anything else is a rule change: propose a task.

Every `AGENTS.md` file is in the Protected set, and a project can protect more paths. Claude Code asks the owner before an agent edits a Protected path, unless `[escalation] protected_edits` is `false`. agy and Codex never ask. A pass that no one watches gets no answer to an ask. When the Harness refuses a Protected edit or waits for an answer, defer the fix as a proposed task and list it in the PR body. Reach that file by no other tool or shell command.

## Placeholders

`$REPO` is `[github] repository` in `.rapid-ship/project.toml`, written `owner/name`. `$DEFAULT` is the default branch's name, `$TIP` its tip commit and `$THROUGH` the commit before the range (step 2). `$DATE` is today's UTC date, `YYYY-MM-DD`. `$N` is a PR number, `$SHA` a commit, `$SINCE` a time, `$CATEGORY` an entry's `category` and `$TITLE` a task's title, as each step says.

## Steps

### 1. Preconditions

The work tree is clean, the clone holds the full history, devctl reads its settings and no earlier pass waits.

```sh
git status --short
git rev-parse --is-shallow-repository
git fetch origin
./devctl doctor --settings
```

`git status --short` must print nothing; otherwise stop and name the changed files. When `git rev-parse --is-shallow-repository` prints `true`, stop and report that the pass needs the full history: the owner runs `git fetch --unshallow` and starts the pass again. When `./devctl doctor --settings` exits 2, stop and pass on its message and fix. Never work around it.

The next command prints the URL of each open PR that changes `docs/corrections/last-pass.toml`. When it prints one, the previous pass still waits: stop and point to that URL.

```sh
gh pr list --repo "$REPO" --state open --limit 200 --json url,files \
  --jq '.[] | select(any(.files[]; .path == "docs/corrections/last-pass.toml")) | .url'
```

### 2. Range

Run the report. Exit 0 and exit 1 both print it, and exit 1 only says that a Suggested threshold is breached. On exit 2, stop and pass on devctl's message and fix.

```sh
./devctl metrics --json
```

In the JSON, `default_branch.name` is `$DEFAULT` and `default_branch.commit` is `$TIP`. That is the tip of the local `origin/$DEFAULT` that the report measured, and the pass covers the range up to it. When either is `null`, the GitHub API allowance ran out before the report named the branch: stop and report the `reason` of any metric.

Read the cursor, the last pass's `through` commit and `date`, at that tip. When the command fails because the file does not exist, this is the first pass.

```sh
git show "origin/${DEFAULT}:docs/corrections/last-pass.toml"
```

**Later pass.** `$THROUGH` is the cursor's `through`. Count the first-parent commits in the range:

```sh
git rev-list --first-parent --count "$THROUGH..$TIP"
```

When the count is 0 and no incident record is dated since the cursor's `date` (read them as step 4 says), report that there is nothing to garden and stop.

**First pass.** The range starts at or before the oldest PR in the window. The report holds `"window": null` when the GitHub API allowance ran out before the window was built. It holds `window.since` as `null` when no PR has merged. In either case stop and report that the window is unavailable, with the `reason` of any metric.

Otherwise `$SINCE` is `window.since` moved back to 00:00:00Z of the previous UTC day: for a `window.since` of `2026-11-08T04:15:17Z`, `$SINCE` is `2026-11-07T00:00:00Z`. The margin is needed because GitHub can date a squash commit one second before the `merged_at` that `window.since` holds, and `git log --since` drops a commit dated before `$SINCE`. Work the date out yourself, because GNU and BSD `date` differ.

List the first-parent commits since `$SINCE`, newest first, without a commit that has no parent in this clone: the first commit of the repository or, in a shallow clone, which step 1 stops, its oldest commit. The last one, `$SHA`, is the commit that merged the oldest PR of the window or an earlier commit. Step 3 reads the PRs of earlier commits like the others, which does no harm. The parent of `$SHA` is `$THROUGH`:

```sh
git log --first-parent --min-parents=1 --format=%H --since="$SINCE" "$TIP"
git rev-parse "$SHA^"
```

When the listing is empty, no commit since `$SINCE` has a parent in this clone, as in a repository with one commit or a shallow clone: stop and report that the pass cannot find `$THROUGH`.

Create the pass branch at `$TIP`. When the branch exists, stop: an earlier pass today left it.

```sh
git switch -c "garden-$DATE" "$TIP"
```

Done when `$DEFAULT`, `$TIP` and `$THROUGH` are known and the pass branch exists, or when you have reported that there is nothing to garden.

### 3. Corrections from PRs

Read the reviews, review threads and comments of two sets of PRs. The first set is every PR merged in the range. The second is every PR closed unmerged since the cursor's `date`, or on the first pass since the day of `window.since`.

With Agent identity (`"agent_identity": true`), read only PRs that the Worker App opened. Their author is `<worker_app_slug>[bot]`, with the slug from `[github]` in `.rapid-ship/project.toml`. Without Agent identity, read every PR, because agent PRs cannot be told apart. The ledger then includes Corrections of people's work too, and the PR body says so.

List the commits in the range. For each `$SHA`, keep the PR whose `merge_commit_sha` is that commit:

```sh
git log --first-parent --format=%H "$THROUGH..$TIP"
gh api "repos/$REPO/commits/$SHA/pulls" --jq '[.[] | {number, merge_commit_sha, login: .user.login}]'
```

List the PRs closed unmerged. Read pages of 100, newest first, with `&page=2` and so on, until a row's `updated_at` is before the cursor's `date`. Keep each row whose `merged_at` is `null`:

```sh
gh api "repos/$REPO/pulls?state=closed&sort=updated&direction=desc&per_page=100" \
  --jq '[.[] | {number, merged_at, closed_at, updated_at, login: .user.login}]'
```

Read each PR `$N` to the end:

```sh
gh api --paginate "repos/$REPO/pulls/$N/reviews"
gh api --paginate "repos/$REPO/pulls/$N/comments"
gh api --paginate "repos/$REPO/issues/$N/comments"
```

A **Correction** is a change that a person, a Reviewer or an incident required of an agent's work. It is a review comment or request that the agent changed its work for, or an incident whose report names an agent's PR or commit as its cause. A suggestion the agent did not take is no Correction. Nor is a comment its author marked optional, or a question. The Kit prescribes no review format, so judge each case from the whole thread.

Skip each thread, review, comment or incident record whose URL an existing entry already holds as its `source`:

```sh
git grep -h "^source: " -- docs/corrections
```

Write one entry per Correction in `docs/corrections/`, in the format of `docs/corrections/README.md`, with `status: open`. Choose each entry's rungs and prevention by the ladder: safe interfaces (1), automated checks (2), judgement (3), the owner (4). Where the review already names a rung or a prevention, start from it. When the mistake repeats an entry already in the ledger, reuse that entry's `category`, so that step 5 finds the repeat.

Done when every PR above is read to the end, and each Correction in it has an entry or a reason to skip it.

### 4. Corrections from incidents

The project has an incident metric when a metric in the report has `"kind": "incident"`. When none has, record no incident Corrections and say so in the PR body.

Such a metric lists its incident records in `items`, each with `url`, `time` and `cause`. Read the records dated since the cursor's `date`, or on the first pass since `window.since`. The metric returns only the records in the report's span, which starts at `window.since`. Two cases leave a gap:

- The report holds `"window": null`, or the metric's `value` is `null`. The metric is unknown, with its `reason`, for example because the GitHub API allowance ran out.
- `window.since` is later than the start of the cursor's `date`. Run the report again with `--window` set to twice `window.size`, and repeat with twice each new `window.size`, until `window.since` is no later than that start. Stop widening when `window.prs` is below `window.size`: the window is not full, and a larger one cannot help.

To widen from a `window.size` of 30, run:

```sh
./devctl metrics --json --window 60
```

Use the widest run that read the metric, and list in the PR body the interval that no run covered.

A `cause` is a PR number or a full commit SHA. When it names an agent PR, or a commit of one, write one entry with `by: incident` and the record's URL as `source`. Find the PR of a commit with the `commits/$SHA/pulls` command of step 3. With Agent identity, the PR's author must be the Worker App. Without it, any PR counts.

```sh
gh api "repos/$REPO/pulls/$N" --jq '{number, login: .user.login}'
```

A record gets no entry when it names no cause, when Agent identity is on and the PR's author is not the Worker App, or when no PR is found for its cause commit. List each such record in the PR body with its reason.

Done when each incident record in reach has an entry or a line in the PR body.

### 5. Repeats

Group the whole ledger by `category`, with each entry's `status`. Steps 3 and 4 wrote entries that nothing stages before step 8, so the command reads untracked files too:

```sh
git grep -n --untracked -e "^category: " -e "^status: " -- docs/corrections
```

Two or more entries in one category, at least one of them `open`, are a repeat. A new entry in a category whose earlier entries are `implemented` means that the prevention did not hold. Say so in the PR body.

Done when each repeat is listed.

### 6. Proposals

Propose one task for each repeat, and for each severe first Correction. A Correction is severe when it risks data loss, exposure or a security hole, or when it came from an incident. Propose each task on the rung that fits: a safe interface for structural misuse, a check for local or stylistic problems, or both. Propose a skill or an advisory Rule only when neither can carry the fix. For a prevention that did not hold, propose a task that moves the fix to a rung that can hold it.

A task follows the task shape in `.agents/skills/rs-health/references/proposed-task.md`: one PR within the diff cap, with acceptance criteria, a test plan and the tasks it waits on. It names the prevention and its rung, and links the entries it would prevent. Its acceptance criteria include setting those entries to `implemented`, with `prevented_by`. That change is Protected, so the owner signs it off. The acceptance criteria also include the run that shows the prevention catches the mistake. In that run, the new or changed check or test fails on the corrected code's original form and passes on the fix. `.agents/skills/rs-health/references/proposed-task.md` defines the run, and says which preventions have no such run.

Create the tasks in the tracker that the Harness reaches. When it reaches more than one, use the one that the owner's request or the scheduler's prompt names. When it reaches none, or reaches several and nothing names one, leave the entries `open` and put each task draft in the PR body. Before creating a task, search the tracker for an open task of the same category, and reuse it when one exists. For GitHub issues, write the task to `garden-task.md`, then run:

```sh
gh issue list --repo "$REPO" --state open --search "$CATEGORY"
./devctl as worker gh issue create --repo "$REPO" --title "$TITLE" --body-file garden-task.md
```

Without Agent identity, create the issue with `gh issue create` and the same options. Each entry that a task covers gets `status: proposed` and `task:` with the task's URL. That also holds for an existing entry. Changing an existing entry makes the pass PR Protected, which the PR body says.

Done when each repeat and each severe first Correction has a task URL in its entries or a draft in the PR body.

### 7. Drift

Run each item of the shared audit, `.agents/skills/rs-health/references/audit.md`, over the files changed in the range. The audit names the base rule and the starter Patterns.

```sh
git diff --name-only "$THROUGH" "$TIP"
```

Fix doc-only drift on the pass branch. Propose a task for everything else, as step 6 does. When merged work in the range adds a kind of feature that `docs/golden-paths/` lacks, propose a task for a golden path of that kind. That task fixes no format or location for the golden path and adds no command or check.

Done when each audit item has run over each changed file, and each finding is fixed or proposed.

### 8. The pass PR

Write `docs/corrections/last-pass.toml`. Set `through` to `$TIP` as a quoted 40-character SHA, and `date` to `$DATE` as an unquoted TOML date. The map step reads tracked files, so stage the ledger and each doc-only fix by its path: write each fix's path in place of `<path>`, or drop `<path>` when the pass made no doc-only fix. Run the fast check, and fix every failure in a file this pass wrote. When another file fails it, stop and report it.

```sh
git add docs/corrections <path>
./devctl check --tier fast
git commit -m "docs: garden the repository, $DATE" -m "Range: $THROUGH..$TIP"
```

Write the PR body to `garden-pr.md` as `rs-pr` lays it out. It states:

- the range, the new entries and the repeats with their proposals;
- the drift, with where each item went, and each prevention that did not hold;
- each incident record that got no entry, with its reason, and each interval that no run read;
- each Protected fix deferred as a task, and each task draft when the Harness reaches no tracker;
- the entries that look ready for the owner's sign-off. An entry whose prevention has landed looks ready only when the PR that landed it shows the run in its Evidence section, or its task says that the prevention has no such run. `.agents/skills/rs-health/references/proposed-task.md` defines the run.

It ends with an `## Evidence` section that lists `./devctl check --tier fast` with its exit code and summary line, and a `Not covered:` line.

Push the branch and open one PR against `$DEFAULT`, then delete the body files:

```sh
./devctl as worker push
./devctl as worker gh pr create --repo "$REPO" --base "$DEFAULT" --head "garden-$DATE" \
  --title "docs: garden the repository, $DATE" --body-file garden-pr.md
rm -f garden-pr.md garden-task.md
```

Without Agent identity, push with `git push -u origin "garden-$DATE"` and open the PR with `gh pr create` and the same options. When a push or the PR creation fails, stop there. Keep the branch and `garden-pr.md`, finish step 9, and give the owner these commands:

**Terminal**

```text
git push -u origin "garden-$DATE"
gh pr create --repo "$REPO" --base "$DEFAULT" --head "garden-$DATE" --title "docs: garden the repository, $DATE" --body-file garden-pr.md
```

Done when the PR exists, or the owner holds these commands.

### 9. Report

Report to whoever ran the pass: the PR, the tasks proposed and anything skipped or deferred, each with its reason.

## Scheduling

rapid-ship advises running this pass on a schedule, at least weekly, and once before each Pre-flight. The owner chooses the scheduler: any scheduler that can start a Harness with no person present will do. Its prompt names this skill, which is user-invoked.

A pass that no one watches cannot answer a prompt. The Harness must therefore allow in advance what the pass needs: git commits and pushes, `gh` reads, opening the PR and writing to the tracker.

A scheduled checkout must hold the full history, because step 1 stops every pass in a shallow clone. In a GitHub Action, set `fetch-depth: 0` on the checkout step: the `git fetch --unshallow` that the stop names is for a clone that the owner holds. Step 3 lists first-parent commits, where GitHub puts a squash or merge commit. Step 3 therefore never reads a PR that joined `$DEFAULT` only through the second parent of another merge, whatever the PR's date. One example is a local merge that pulls a branch of PR merges into `$DEFAULT`.

One option carries a warning. A Harness's own GitHub Action on a `schedule` needs a model credential stored as a repository secret. A branch pushed to the same repository can edit a workflow and read that secret, so treat the option as a short-term workaround. It has two more limits. A PR opened with `GITHUB_TOKEN` starts no workflow, so `devctl check` does not run on the pass PR. The Apps' private keys stay in the owner's Keychain, so the pass cannot act as the Worker App.
