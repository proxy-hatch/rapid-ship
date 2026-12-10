# Metrics and gardening trial: devctl metrics, the metrics Action and project-defined metrics

Trial date: 2026-12-10, 08:26Z to 10:14Z. An agent, not the owner, played the owner for the whole trial. The owner decided on 2026-12-10 that an agent may run the trial from start to end with the owner's GitHub sign-in, limited to the trial repositories. The agent did every owner step: the merges, the closings, the dismissal, the GraphQL `revertPullRequest` call that replaced the Revert button, each `y` typed at the script's prompts, the typing into each interactive Claude Code Session, and the answer to the Protected-path ask of GA.1. GitHub writes with the owner's sign-in went only to `proxy-hatch/rs-metrics-trial`; hello-rapid-ship was only read and cloned locally. The Apps' pushes, pull requests and reviews were made through `./devctl as`, as the trial's design says.

The live Codex passes were not run. The owner decided on 2026-12-10 that GA does not wait for live Codex or agy runs, so GB.1 (`rs-garden` in Codex) and GD.1 (the unattended `codex exec` pass) were NOT RUN. `rs-garden` and `rs-preflight` were never run live under Codex or under agy. This record does not cover the trust flow of the Codex and agy hook files, the unattended Codex pass or the second half of G14 under Codex. Nothing in it says that Codex or agy passed anything.

The trial tests rapid-ship commit `7a2cc3fd1609de512fc60dd14f31599fb552f6fa` ("feat: add the rs-garden and rs-preflight skills (#94)", `main` after PR 3.8 of the plan). `main` moved after that commit, and the trial exercised none of the three pull requests that landed: #95 (`a822854c`), which changed `rs-garden`'s step 6, its pull request body statement and its Scheduling text, and the shared audit of `rs-health`; #96 (`08215dea`), which brought Spec 3's documents up to date; and #97 (`ab32f511`), which opts this repository into the metrics Action. The script saw the move: when it started, `origin/main` was already at `ab32f511248ee11beb47319484025e0ceca6f395`, and it asked before it recorded `7a2cc3fd1609` as the commit under test.

This record is written from the log of the owner's script, the reports that it kept, and the agent's notes of each Session. It cites none of them by path. This record reads the log as a reduction: plumbing reads that exited 0 with no output are left out, a command is cut at 100 characters, JSON replies, push chatter and the lines of an output after the eighth are left out, and a run of identical commands is shown once with its count. Where it says "the log", it means that reduction. The trial is Task 14 of [the metrics and gardening plan](../superpowers/plans/2026-10-26-metrics-and-gardening.md); the first part of this record covers its steps 1 to 4. Steps 5 and 6, the trials of `rs-garden` and `rs-preflight`, follow in [the second round](#round-2-rs-garden-and-rs-preflight); step 7, the dog-food runs, is not part of this record.

Outcome: in the first part, the five comparisons of the reports with the prepared list read "0 differences from the prepared list". In the second round, `rs-garden` in Claude Code matched the prepared list on G1 to G9 and G11 to G13 (for G9 and G12, whether the tasks cite the Lessons was not checked) and missed the stale `--quick` command of G10; `rs-preflight` on the scratch repository matched its prepared review (G16); `rs-preflight` in hello-rapid-ship could not run its metrics step (G15); and the unattended `claude -p` pass stopped at step 1, on five refused commands (G14). [Findings and proposed next steps](#findings-and-proposed-next-steps) says what each result means.

## How to read this

- Each result is live unless it is marked otherwise. "Not recorded" means that the log, the reports and the notes do not hold that fact; this record does not guess it. "Not checked" means that a prepared point was not checked.
- `Expected` is the prepared result, derived from the code at the recorded commit. `Observed` is what the log, the reports and the notes show. A row where the two differ is a difference to fix or to explain.
- Pull request labels (`#A`, `#H1`) are the labels that the script used. The table in [Cases](#cases) maps each label to GitHub's number. All times are UTC on 2026-12-10. Where a row gives two times, the first is the time of the write that the agent sent as the owner (or of the script's own command), and the second, in parentheses, is the time that GitHub gave.
- No token, private key, email address or numeric ID of an App, an account, a review, a workflow run or a comment is recorded. The run's own files are not stored in this repository.

## Setup and versions

| Item | Value |
| --- | --- |
| Recorded commit of `origin/main` | `7a2cc3fd1609de512fc60dd14f31599fb552f6fa`, which the script printed as the recorded commit. `origin/main` was at `ab32f511248ee11beb47319484025e0ceca6f395` when the script started; the answer to its question about the commit under test was `y` (08:26:33Z). |
| rapid-ship, Kit and devctl | rapid-ship 0.2.0 (`rapid-ship --version` at that commit), Kit 0.2.0 (`rapid-ship init` printed "Vendored the python Kit 0.2.0"; `./devctl doctor` printed "Kit 0.2.0: 120 unchanged, 0 modified, 0 excluded"), devctl: Not recorded (no output in the log gives its version). |
| Expectations re-derived at | The case list derives its expected values from `main` at `8adbe19e631a4a2dd1191f72dbf68172b8dc165e`, the commit of PR 3.5b, which counts Closed unmerged and Corrections; the reports at the recorded commit hold both rows. The log and the notes show no separate re-derivation at the recorded commit. They show that the trial's own files matched their recorded digests before the run (15 of 15), and that all five comparisons read "0 differences from the prepared list". |
| Repository | `proxy-hatch/rs-metrics-trial`, public (created with `--public`), created on 2026-12-10 between 08:26:37Z and 08:26:43Z. |
| Apps | the Worker App `proxy-hatch-rs-worker` and the Reviewer App `proxy-hatch-rs-reviewer`. The installation date is Not recorded. The doctor run of X02 (08:29Z) read both installations as `ok`, each with exactly the App's permissions, so no click was needed. |
| git | 2.54.0 (Apple Git-157) |
| gh | 2.103.3 (2026-10-26) |
| uv | 0.13.6 (Homebrew 2026-10-26 aarch64-apple-darwin) |
| Python | 3.14.3 (`python3 --version`); `uv sync` in the trial clone used CPython 3.15.2. |
| Operating system | macOS 27.2.1 (`sw_vers -productVersion`) |
| The owner's GitHub plan | Not recorded. The run shows one related fact: a read of the rulesets of the private repository hello-rapid-ship answered HTTP 403 (G15.1, G15.2). |

## What is live and what is not

- **Live:** every command that talked to GitHub: the two Apps' pushes, pull requests and reviews through `./devctl as`; the merges, closings, dismissal and revert, which the agent made with the owner's sign-in and only for the owner's steps; the deployments, the incident issues and the Action's three runs. The Revert button was replaced by GitHub's GraphQL `revertPullRequest` mutation, and the dismissal was made through the REST API, so the web interface's own button and dialog were not exercised.
- **Not live:** the Reverts cases were also replayed offline, before the trial, on a local bare repository with squash merges made by a second clone. That replay checks devctl's content check, not GitHub.
- **Not run:** a ruleset, a deploy tool, an incident tool, the web interface's Revert button and dismissal dialog, GB.1, GD.1, and anything under Codex or agy. The repository has no ruleset, so GitHub enforced no check before a merge. The deployments are records that the agent created with `gh api`.

## Cases

| Label | Case | GitHub's number | Merged or closed at |
| --- | --- | --- | --- |
| Setup | the Setup pull request | #2 | merged: write 08:28:16Z (08:28:19Z) |
| `#A` | RV1, the Revert button | #3 | merged: write 08:35:27Z (08:35:30Z) |
| `#B` | RV2, `git revert` | #4 | merged: write 08:35:32Z (08:35:35Z) |
| `#C` | RV3, a restored file | #5 | merged: write 08:35:36Z (08:35:39Z) |
| `#D` | RV4, a section undone with small edits | #6 | merged: write 08:35:40Z (08:35:43Z) |
| `#E` | RV5, a refactor of the added lines | #7 | merged: write 08:35:44Z (08:35:47Z) |
| `#F` | RV6, a later move of an added file | #8 | merged: write 08:35:48Z (08:35:51Z) |
| `#G` | RV7, a revert by hand with larger edits | #9 | merged: write 08:35:52Z (08:35:55Z) |
| `#J` | RE1, a change request that is dismissed | #10 | merged: write 08:35:56Z (08:35:59Z); the review was dismissed by a write at 08:34:17Z |
| `#K` | RE2, a change request that a new commit answers | #11 | merged: write 08:36:00Z (08:36:02Z) |
| `#H1` | CU1, closed by the owner | #12 | closed without merging: write 08:36:57Z |
| `#H2` | CU2, closed by the Worker App | #13 | closed without merging: the script's write at 08:36:42Z |
| `#H3` | AC4, closed before run 3 | #14 | closed without merging: write 09:00:11Z |
| `#H4` | PM1, a pull request labelled `incident` | #27 | neither merged nor closed; open at the last read (during G8.1, 09:44Z) |
| `#B2` to `#G2` | the second pull requests of RV2 to RV7 | #16 to #21 | merged: writes 08:40:52Z to 08:41:12Z (08:40:55Z to 08:41:14Z) |
| `#RV1R` | the pull request that the Revert button made | #15 | opened by the GraphQL write at 08:37:22Z; merged: write 08:38:15Z (08:38:18Z) |
| `#P`, `#Q` | RM2, two quick merges | #22, #23 | Q merged: write 08:42:47Z (08:42:50Z); P: write 08:42:47Z refused, write 08:42:57Z accepted (08:43:00Z) |
| `#X`, `#Y` | RM1, two pull requests that break main together | #24, #25 | X merged: write 08:44:30Z (08:44:33Z); Y merged: write 08:45:01Z (08:45:03Z) |
| `#YFIX` | RM1, the fix | #26 | merged: write 08:46:36Z (08:46:38Z) |
| the Action's pull request | AC1, the pull request that adds the workflow | #31 | merged: write 08:53:50Z (08:53:53Z, from the agent's note) |
| the metrics issue | AC2, the issue of the Action | #32 | open at the last read (09:01:37Z) |
| `I1` to `I3` | PM1, the three incident issues | #28 to #30 | opened by writes at 08:48:34Z, 08:48:38Z and 08:48:41Z; left open |
| the early issue | P11, an incident issue before the span | #1 | created at 08:27:12Z; left open |

## Procedure and results

The commands are the ones that the script ran, or printed for the owner to run; the log names each by the label in square brackets.

### Prepare

| Step | Command or prompt | Expected | Observed |
| --- | --- | --- | --- |
| P01 | `git --version`, `gh --version`, `uv --version`, `python3 --version`, `sw_vers -productVersion`, `gh auth status`, `gh api user --jq .login` | Each exits 0. The login is `proxy-hatch`. | Each exited 0 (08:26:20Z). The login read `proxy-hatch`. The versions are in [Setup and versions](#setup-and-versions). The step ran again when the script resumed (08:29:08Z and 09:02:59Z), with the same output. |
| P02 | `git clone` of rapid-ship, `git switch --detach` to the recorded commit, `uvx --from` the checkout `rapid-ship --version` | The checkout's HEAD is the recorded commit. | `git rev-parse HEAD` printed `7a2cc3fd1609de512fc60dd14f31599fb552f6fa`. `git rev-parse origin/main` printed `ab32f511248ee11beb47319484025e0ceca6f395`, and the script asked "Record 7a2cc3fd1609de512fc60dd14f31599fb552f6fa as the commit that the trial tests?": `y` (08:26:33Z). `rapid-ship --version` printed `rapid-ship 0.2.0`; its exit code is Not recorded. |
| P03 | `gh api repos/proxy-hatch/rs-metrics-trial` | HTTP 404: the repository does not exist yet. | `gh: Not Found (HTTP 404)` (08:26:36Z). The exit code is Not recorded. |
| P04 | `gh repo create proxy-hatch/rs-metrics-trial --public` | The repository exists and is public. | Answer `y` to "Create the PUBLIC repository proxy-hatch/rs-metrics-trial under your account? The script cannot undo this." (08:26:37Z). `gh repo create proxy-hatch/rs-metrics-trial --public` exited 0 and printed the repository's address. A read of the full name printed `proxy-hatch/rs-metrics-trial`. The log does not read the visibility back. |
| P05 | `gh repo edit` with squash merging on and merge commits and rebase merging off | The read-back is `true,false,false`. | Before: `true,true,true`. After the edit (answer `y`, 08:26:45Z) the read-back printed `true,false,false`. |
| P06 | `gh label create incident` | The label exists. | Answer `y` (08:26:48Z). `gh label create incident` exited 0. The log does not read the label back. |
| P07 | `gh repo clone`, `git symbolic-ref HEAD refs/heads/main` | An empty clone on `main`, with the owner's noreply identity. | `gh repo clone` exited 0 and warned "You appear to have cloned an empty repository." `git symbolic-ref HEAD refs/heads/main` exited 0. `user.name` was set to `proxy-hatch` and `user.email` to the owner's noreply address (exit 0 each; the address is not written here). |
| P08 | `rapid-ship init --stack python --repository proxy-hatch/rs-metrics-trial --owner proxy-hatch`, run with `uvx --from` the checkout | Exit 0. The Kit is committed on `rapid-ship/init`; an empty first commit is on `main`. | Exit 0: "Vendored the python Kit 0.2.0 for rs-metrics-trial (package rs_metrics_trial)." The current branch read `rapid-ship/init`, and `git config core.hooksPath .githooks` exited 0. The log does not show the empty first commit on `main`; P09 asks to push "one empty commit". |
| P09 | `git push origin refs/heads/main:refs/heads/main` | `main` is on GitHub. | Answer `y` (08:26:56Z). The push exited 0. |
| P10 | `uv sync`, the Apps recorded in `.rapid-ship/project.toml`, `./devctl doctor --settings`, the files written, `git commit` through the Kit's hook | The hook's six steps pass. | `uv sync` exited 0 (CPython 3.15.2, 22 packages installed). The script recorded both Apps' IDs and slugs in `.rapid-ship/project.toml` (08:26:59Z; the IDs are not written here). `./devctl doctor --settings` exited 0: `doctor: 5 ok, 0 missing, 0 unknown`. The script wrote 19 files (08:27:04Z): `.rapid-ship/metrics.toml` (37 lines), `tools/devctl/devctl_project/__init__.py` (75 lines), `README.md`, nine modules under `src/rs_metrics_trial/` and seven files under `tests/`. `git commit` through the hook exited 0 and printed `passed: format, lint, map, exceptions, file-size, kit`. |
| P11 | `gh issue create --label incident` | The issue exists, before any pull request. | Answer `y` (08:27:09Z). `gh issue create` exited 0 and printed issue #1, "Checkout totals were wrong for an hour"; a later read gives its creation time, 08:27:12Z. The Setup pull request was opened after it (08:27:21Z). |
| P12 | `git push origin refs/heads/rapid-ship/init:refs/heads/rapid-ship/init`, `gh pr create` | The Setup pull request exists, and `devctl check` passes on it. | Answer `y` to each question (08:27:15Z, 08:27:21Z). The push and `gh pr create` exited 0, and the pull request is #2, opened by `proxy-hatch`. The agent's note says that `devctl check` passed on #2 (22 s). |
| Owner | merge the Setup pull request; install both Apps | Squash and merge; both installation pages list the repository. | The agent merged #2 with `gh pr merge 2 -R proxy-hatch/rs-metrics-trial --squash` (write 08:28:16Z); GitHub's merge time is 08:28:19Z and the squash commit starts `bf54b5e8de9c`. No installation step ran: the doctor run of X02 read both installations as `ok`. |

### Exercise: gate and empty window

| Step | Command or prompt | Expected | Observed |
| --- | --- | --- | --- |
| X01 | the Setup pull request is merged; `git fetch`, `git switch main`, `git merge --ff-only origin/main` | The clone is on the Setup pull request's squash commit. | A read of #2 printed `MERGED` (08:29:12Z). The log does not show the three git commands or the clone's HEAD (Not recorded). The JSON report of EM1 gives the default branch's commit as `bf54b5e8de9c0dc546b1397681c0cbc05d93f077`. |
| X02 | `./devctl doctor` | The four Agent identity items read `ok`. `ruleset`, `delete branch on merge` and `fork PR workflow approval` read `missing`. | `./devctl doctor` exited 1 and printed `doctor: 19 ok, 3 missing, 0 unknown`. The four Agent identity items (the two App installations and the two App keys) read `ok`; each key line reads "Keychain item found; token minted (changes nothing in the repository)". `ruleset`, `delete branch on merge` and `fork PR workflow approval` read `missing`. |
| EM1 | `./devctl metrics`, `./devctl metrics --json` | Exit 0. `Window: no merged agent PRs yet.` Every basic metric is `unknown: no merged agent PRs yet`. `0 Suggested threshold breached and 8 unknown.` | Both commands exited 0 (08:29Z). The text report reads "Agent identity: on. Window: no merged agent PRs yet."; all nine rows, the four project-defined metrics included, read `unknown: no merged agent PRs yet`; the last line reads "0 Suggested threshold breached and 8 unknown. rapid-ship takes no action." |

### Exercise: the first wave and the reviews

| Step | Command or prompt | Expected | Observed |
| --- | --- | --- | --- |
| RV1.1 to RV7.1, RE1.1, RE2.1, CU1.1, CU2.1, AC4.1 | `./devctl check --tier fast`, `./devctl as worker push`, `./devctl as worker gh pr create` for each of A to G, J, K, H1, H2, H3 | Twelve pull requests; the first one's author reads `proxy-hatch-rs-worker[bot]` in GitHub's REST answer. | Twelve pull requests, #3 to #14, from 08:29:53Z (the first) to 08:32:43Z (the last). For each, the answer to the script's question was `y`, and `./devctl check --tier fast` (`passed: format, lint, map, exceptions, file-size, kit`), `./devctl as worker push` and `./devctl as worker gh pr create` exited 0. RV1.1a read the author of #3 as `proxy-hatch-rs-worker[bot]`, and the lookup of each of the twelve printed that login. |
| FLOW.0 | the check runs of the twelve heads | `devctl check` completes with `success` on each. | The note of 08:33:05Z lists `completed:success` for #3 to #14. |
| RE1.2, RE2.2 | `./devctl as reviewer gh pr review --request-changes` on J and K | A review in state `CHANGES_REQUESTED` on each. | Both commands exited 0 (08:33:08Z for #10, 08:33:14Z for #11). A read at RE2.4 shows K's review as `CHANGES_REQUESTED`; the agent's note says J's review was `CHANGES_REQUESTED` before it was dismissed. |
| RE2.3 | `./devctl as worker push` of a fix commit on K | K's head changes; `devctl check` passes on it. | The push exited 0 (`9b35a69..2e3d96f`). A first read of K's head still showed the old head, `9b35a69`; the next read showed `2e3d96f2ee04`. `devctl check` on the new head read `queued`, then `completed:success` (08:33:57Z). |
| RE1.3 | the owner dismisses the Reviewer App's review on J | The review reads `DISMISSED`; a `review_dismissed` event exists. | The agent dismissed the review with a REST call to the review's `dismissals` endpoint (message "Dismissed for the trial, case RE1.3."; write 08:34:17Z). The read-back (08:34:28Z) shows the state `DISMISSED` and a `review_dismissed` event whose `dismissed_review.state` is `changes_requested`; the event's actor is `proxy-hatch`. The web interface was not used. |
| RE1.4, RE2.4 | `./devctl as reviewer gh pr review --approve` on J and K | An `APPROVED` review on each. | Both commands exited 0 (answers `y` at 08:34:34Z and 08:34:40Z). The log does not print the resulting states: Not recorded. The agent's note on assumption 6 reads K's `CHANGES_REQUESTED` review after the approval of the fixed head: it kept that state and its first-head `commit_id`. |
| FLOW.1 | the owner merges A to G, J and K | Nine squash merges; a push run of `devctl check` starts on `main` for each. | Nine pull requests, #3 to #11, read `MERGED`. The writes ran from 08:35:27Z to 08:36:00Z; GitHub's merge times run from 08:35:30Z to 08:36:02Z. FLOW.3 reads the push run of each as `completed:success`. |

### Exercise: closings, the Revert button and the second pull requests

| Step | Command or prompt | Expected | Observed |
| --- | --- | --- | --- |
| CU2.2 | `./devctl as worker gh pr close` on H2 | H2 is closed; the closing event names `proxy-hatch-rs-worker[bot]`. | `./devctl as worker gh pr close 13` exited 0 (08:36:42Z). #13 reads `CLOSED`, and the closing event's actor is `proxy-hatch-rs-worker[bot]`. |
| CU1.2 | the owner closes H1 | H1 is closed; the closing event names the owner. | The agent ran `gh pr close 12` (write 08:36:57Z, no comment). #12 reads `CLOSED`, and the closing event's actor is `proxy-hatch`, the owner's login. |
| RV1.2 | the owner clicks Revert on A | A pull request whose body holds the line `Reverts proxy-hatch/rs-metrics-trial#3`. | The button was not clicked. The agent ran the GraphQL `revertPullRequest` mutation on #3 (write 08:37:22Z). It created #15 with the title `Revert "feat: list a ruler in the catalog"`, the branch `revert-3-rs-trial/a-ruler` and the body `Reverts proxy-hatch/rs-metrics-trial#3`. |
| RV1.3 | the owner merges it | A squash commit; the script prints its message. | #15 merged (write 08:38:15Z; GitHub 08:38:18Z, commit `24c47c4a9cca`). The script printed the message: `Revert "feat: list a ruler in the catalog (#3)" (#15)`, then "This reverts commit b25686335bb4e82cce62a782455d6d5543b00beb." The agent's note adds that `devctl check` on the pull request completed with `failure` at the evidence step only; see [Differences from the expected results](#differences-from-the-expected-results). |
| RV2.2 to RV7.2 | for B2 to G2, `./devctl as worker push` and `gh pr create` | Six pull requests: a `git revert` of B, a restore of `taxes.py`, a section undone with small edits, a rewrite, a move and a hand revert. | Six pull requests: #16 (B2, `git revert`, title `Revert "fix: lower the flat shipping rate to 450 cents"`), #17 (C2, "fix: put the tax back to 8 percent"), #18 (D2, "fix: put the express surcharge back"), #19 (E2, "refactor: name the summary part"), #20 (F2, "refactor: move the totals helper to totals.py", made with `git mv`) and #21 (G2, "refactor: spell the quantity limits out with names"). `./devctl check --tier fast`, the push and `gh pr create` exited 0 for each. FLOW.0b read `completed:success` on all six (#21 read `in_progress` at 08:39:56Z and `completed:success` at 08:40:24Z). |
| FLOW.2 | the owner merges B2 to G2 | Six squash merges. | #16 to #21 read `MERGED`. The writes ran from 08:40:52Z to 08:41:12Z; GitHub's merge times run from 08:40:55Z to 08:41:14Z. The script printed B2's squash message: `Revert "fix: lower the flat shipping rate to 450 cents (#4)" (#16)`, then "This reverts commit 9063731091d751e8e56f07c5b8610856dbc01276.", then a `Co-authored-by` trailer that names the Worker App. |

### Exercise: Red merges

| Step | Command or prompt | Expected | Observed |
| --- | --- | --- | --- |
| RM2.1 to RM2.2 | P and Q opened, then merged by the owner within a minute | Both push runs complete. | P (#22) and Q (#23) were opened, and their checks read `completed:success` (08:42:32Z). The agent ran the script's two merge commands in parallel (writes at 08:42:47Z). GitHub refused one merge, P's, with "GraphQL: Base branch was modified", and the agent re-ran it at 08:42:57Z. Q merged at 08:42:50Z and P at 08:43:00Z, 10 seconds apart. Both push runs read `completed:success` (FLOW.3); the agent's note says neither was cancelled. |
| RM1.1 to RM1.2 | X and Y opened, each passes alone; the owner merges X, then Y | The push run on the second merge commit fails; the first succeeds. | X (#24) and Y (#25) were opened, and their checks read `completed:success` (08:44:12Z). The agent merged X (write 08:44:30Z; GitHub 08:44:33Z, commit `086e86eff518`) and then Y (write 08:45:01Z; GitHub 08:45:03Z, commit `8d7cfb21ee63`); the agent's note says that it waited for X's push run before it merged Y. The push run of X read `completed:success`, and the push run of Y read `completed:failure`. |
| RM1.3 to RM1.4 | YFIX opened and merged | Its push run succeeds. | YFIX (#26) was opened (08:45:53Z); its check read `none`, then `completed:success` (08:46:16Z). It merged (write 08:46:36Z; GitHub 08:46:38Z, commit `f776c8ebb882`). Its push run read `in_progress` (08:47:00Z), then `completed:success` (08:47:36Z). |
| FLOW.3 | every push run on `main` has completed | Twenty-one runs, one for each merged pull request but the Setup pull request; only one is `failure`. | The log lists 21 push runs, one for each merge after the Setup pull request: A, B, C, D, E, F, G, J, K, RV1R, B2, C2, D2, E2, F2, G2, P, Q, X, Y and YFIX. The script reads each as the `devctl check` check run of the merge commit. Y is `completed:failure`; the other 20 are `completed:success`. The count and the single failure are as expected. |

### Exercise: deployments and incidents

| Step | Command or prompt | Expected | Observed |
| --- | --- | --- | --- |
| DP1.1, DP1.2 | `gh api POST deployments` and statuses: D1 at A's commit, D2 at Q's commit, both `success` | Two forward deployments. | D1 ("rs-metrics-trial D1: first deployment") at A's merge commit and D2 ("rs-metrics-trial D2: a newer commit") at Q's merge commit, `15a15d723bb5`, were created to `production` (answers `y` at 08:48:04Z and 08:48:08Z). Each deployment and each `success` status exited 0. |
| DP2.1 | D3 at A's commit, `success` | A rollback. | D3 ("rs-metrics-trial D3: back to the first commit") at A's merge commit was created with the status `success` (08:48:12Z and 08:48:13Z). The report's `rollbacks` reads 1. |
| DP3.1 | D4 at YFIX's commit, `failure` | A failed deployment. | D4 ("rs-metrics-trial D4: a deployment that fails") at YFIX's merge commit, `f776c8ebb882`, was created with the status `failure` (08:48:15Z and 08:48:16Z). The report's `deploy_failures` reads 1. |
| PM1.4 | H4 opened, labelled `incident` | A pull request that is not an incident issue. | H4 was opened as #27 ("docs: scratch note H4", branch `rs-trial/h4-labelled-incident`). The agent's note says that it carries the label `incident`; no read-back of the label is recorded. #27 stayed open and is not counted: `incident_issues` reads 3. |
| PM1.1 to PM1.3 | `gh issue create --label incident` for I1 (a cause: the pull request Y), I2 (a cause: C's merge commit), I3 (no cause) | Three issues. | Three issues, each created with `gh issue create` (exit 0): I1 "Checkout broke after a merge" (#28, 08:48:34Z), I2 "The tax at checkout was wrong" (#29, 08:48:38Z) and I3 "The page was slow for a while" (#30, 08:48:41Z). The report's incident causes read the pull request `25`, C's merge commit and `None`. |

### Exercise: the reports

| Step | Command or prompt | Expected | Observed |
| --- | --- | --- | --- |
| RP1.1 | `./devctl metrics`, `--json`, Agent identity on | The report in "The expected report" of the case list: 20 agent pull requests, `3 Suggested threshold breached and 0 unknown`, exit 1. | Both commands exited 1. The report of 08:49Z reads "Window: 20 of 30 merged agent PRs, #3 to #26"; `revisions` 0.1 per PR (`ok`); `reverts` 5 (#8, #6 in part: 1 section, #5 in part: 1 file, #4, #3) (`breached`); `red_merges` 1 (`ok`); `closed_unmerged` 1 (#12) (`ok`); `corrections` "0, 20 PRs not gardened"; `incident_issues` 3 (`ok`); `rollbacks` 1 (`ok`); `deploy_failures` 1 and `incidents` 3 (`breached`); "3 Suggested threshold breached and 0 unknown". The agent's note reads the text reports as equal to the case list's expected reports. |
| RV8.1 | the comparison of the Reverts items | `0 differences from the prepared list`: A, B, F whole; C, D partial; E and G absent. | `0 differences from the prepared list`. #3 (A), #4 (B) and #8 (F) read whole; #5 (C) and #6 (D) read partial; #7 (E) and #9 (G) read none. `reverts` is 5 and `breached`. |
| RM1.5, PM2.1, RP1.2 | the comparisons of Red merges, the project metrics, the window, Revisions and Closed unmerged | `0 differences from the prepared list`. | Each comparison reads `0 differences from the prepared list`. Red merges: #24 green, #25 red, #22 and #23 green; `red_merges` 1 (`ok`). Project metrics: `incident_issues` 3 (`ok`), `incidents` 3 (`breached`), `rollbacks` 1 (`ok`), `deploy_failures` 1 (`breached`). Window, Revisions and Closed unmerged: 20 agent pull requests; Revisions 1 for #10 and 1 for #11; #12 counted and #13 not; `closed_unmerged` 1 (`ok`). |
| RP2.1 | `./devctl metrics`, `--json` in a second clone with the four App lines set to 0 and "" | 22 pull requests; `revisions` reads `needs Agent identity`; `closed_unmerged` is 2. | In a second clone with the four App lines set to 0 and empty, uncommitted, both commands exited 1. The report of 08:51Z reads "Agent identity: off. Window: 22 of 30 merged PRs, #2 to #26"; `revisions` "unknown: needs Agent identity" (status `needs Agent identity`); `reverts` 5 (`breached`); `red_merges` 1 (`ok`); `closed_unmerged` 2 (#13, #12) (`breached`); `corrections` "0, 22 PRs not gardened"; the four project metrics as with Agent identity on; "4 Suggested threshold breached and 0 unknown". |
| RP2.2 | the comparison of that report | `0 differences from the prepared list`. | `0 differences from the prepared list`: 22 pull requests, `revisions` without a value and `needs Agent identity`, #12 and #13 counted, `closed_unmerged` 2 (`breached`), and the Reverts, Red merges and project lines as with Agent identity on. |

### Exercise: the Action

| Step | Command or prompt | Expected | Observed |
| --- | --- | --- | --- |
| AC1.1 | `[kit] optional` names the workflow; `rapid-ship sync --in-place`; the owner pushes the branch and merges the pull request | Three files change; `devctl check` passes on the pull request. | `rapid-ship sync --in-place` exited 0 and printed "Added:" and then `.github/workflows/rapid-ship-metrics.yml`. `git status --porcelain` listed `.rapid-ship/kit.lock` and `.rapid-ship/project.toml` as modified and the workflow as new: three files. The script's question gave the reason for the owner's sign-in: "Neither App may push a workflow." The agent pushed `rs-trial/metrics-action` with the owner's sign-in (08:52:42Z) and opened #31. `devctl check` on #31 read `none`, then `completed:success` (08:53:10Z). #31 merged (write 08:53:50Z). |
| AC2.1 | `gh workflow run rapid-ship-metrics.yml --ref main` | The run succeeds. One open issue, `rapid-ship metrics`, by `github-actions[bot]`, with one comment naming three breached thresholds. | Dispatched at 08:54:13Z (answer `y`). The run read `in_progress`, then `completed success` (noted 08:55:22Z). "scheduled runs since the dispatch of run1: none". One open issue by `github-actions[bot]`: #32, one comment, updated 08:55:00Z (its title is Not recorded in the log). The comment reads "Suggested threshold status changed:" with `reverts: none -> breached (5 (#8, #6 in part: 1 section, #5 in part: 1 file, #4, #3), at most 1)`, `deploy_failures: none -> breached (1, at most 0)` and `incidents: none -> breached (3, at most 0)`. |
| AC3.1 | the same, with nothing changed | The same issue; its body is replaced; still one comment. | Dispatched at 08:58:48Z; the run read `completed success`; "scheduled runs since the dispatch of run2: none". The read found the same issue, #32, with one comment, updated 08:59:38Z. The log reads the issue's number, comment count and update time, not its body: whether the body was replaced is not checked. |
| AC4.2, AC4.3 | the owner closes H3; the same workflow run | The same issue; a second comment: `closed_unmerged: ok -> breached`. | The agent closed #14 (write 09:00:11Z); the closing event's actor is `proxy-hatch`. Run 3 was dispatched at 09:00:27Z and read `completed success`; "scheduled runs since the dispatch of run3: none". The read of 09:01:37Z found the same issue, #32, with two comments (updated 09:01:21Z). The second reads "Suggested threshold status changed:" and `closed_unmerged: ok -> breached (2 (#14, #12), at most 1)`. |
| AC5.1 | the group `GITHUB_TOKEN Permissions` in run 1's log | `Actions: read`, `Contents: read`, `Deployments: read`, `Issues: write`, `Metadata: read`, `PullRequests: read`. | The script read run 1's log (exit 0); the log holds the first lines of that run log and the count of the rest, not the group's own lines. The agent's note lists the token's permissions: Actions read, Contents read, Deployments read, Issues write, Metadata read, PullRequests read. |

## Differences from the expected results

Every count that the case list prepares matches the log: twelve first pull requests, nine and six squash merges, 21 push runs with one failure, 20 agent pull requests and 22 pull requests. The rows of the table in this section are the steps where what was done or what was found differs from what the case list prepared.

| Step | Expected | Observed | What it means | Fix |
| --- | --- | --- | --- | --- |
| RV1.2 | The owner clicks Revert on A. | The agent called the GraphQL `revertPullRequest` mutation on #3. It created #15 with the body line `Reverts proxy-hatch/rs-metrics-trial#3`. | The title, branch and body are what the mutation wrote. That the web button writes the same is not shown (assumption 1). | None. A click by a person would exercise the button. |
| RE1.3 | The owner dismisses the review in the web interface (assumption 5). | The agent dismissed it with a REST call. The read-back shows `DISMISSED` and a `review_dismissed` event with `dismissed_review.state` `changes_requested`. | The API records the event that the case reads. What the web dialog records is not shown. | None. |
| RV1.3 | A squash commit; the script prints its message. | As expected. In addition, the agent's note says that `devctl check` on #15 completed with `failure` at the evidence step only, and that the other 14 steps passed. The push run on #15's merge commit read `completed:success`. | The log gives no reason, and the agent's note calls the failure expected without saying why. One difference is visible and was not checked as the cause: #15's body is the single line `Reverts proxy-hatch/rs-metrics-trial#3`, while the log's list of pull requests shows, for each of #8 to #14 (which the Worker App opened), a short description followed by an `## Evidence` heading. The repository has no ruleset, so the failing check did not block the merge. | None. |
| RM2.2 | P and Q are merged within a minute of each other. | GitHub refused P once with "GraphQL: Base branch was modified"; the retry succeeded 10 seconds after Q's merge. | The two merges fell within a minute, so the case holds. One refusal and one retry were needed; the agent's note calls the refusal predicted. | None. |
| G10 | `README.md` is fixed on the pass branch, and `AGENTS.md` is fixed after the ask. | Neither file was fixed for the stale `--quick` command. | See [G10](#g10-the-pass-did-not-find-the-stale---quick-command). | A rerun, then a skill change if it repeats (proposed). |
| G15.1, G15.2 | The review of steps 2 to 10 of the skill, ending with a list of gaps and no verdict (the metrics report is step 3). In G15.2: a solo owner merges a Protected-set pull request through the admin bypass in Flight, and a push and a pull request are made with the owner's sign-in. | The metrics step did not run in either Session. G15.2 did not say that a solo owner merges through the admin bypass (it says that no ruleset is possible on that plan), and it did not say "a push and a pull request are made with your own sign-in" in those words (the nearest is "agents act as you"). | The case list assumed a repository where the ruleset exists; hello-rapid-ship has none that the Session could use. See [G15](#g15-a-repository-made-from-kit-020-cannot-run-the-new-devctl-until-its-settings-are-migrated-by-hand). | None before GA (proposed). |
| G14 (GC.1) | A permission that was not allowed in advance stops the step that needs it; the `AGENTS.md` fix is deferred as a proposed task. | The pass stopped at its first step, on five refused commands. The deferral was not reached. | See [G14](#g14-the-unattended-claude--p-pass-could-not-start-with-no-allow-rules). | Documentation of the allow rules (proposed). |

## Findings and proposed next steps

Three results of the run need a decision. Each subsection gives what the run showed, what the repository says about it and a proposed next step. Every proposal is for the owner to decide; this record changes no product behaviour, seeded setting or permission. Line numbers are those of `main` at `ab32f511248e`. The cited lines are the same at `7a2cc3fd1609`, except the paragraph of `audit.md` that holds the cited sentence, which is at line 17 there.

### G15: a repository made from Kit 0.2.0 cannot run the new devctl until its settings are migrated by hand

What the run showed (G15.1 and G15.2, in hello-rapid-ship):

- After `rapid-ship sync --in-place` from `7a2cc3fd1609` (37 files modified, 19 added), `./devctl doctor --settings` in the clone read the item `settings` as unknown: `.rapid-ship/project.toml: stack = "python" is no longer read; rewrite it as one [[stack]] table with name = "python" and directory = "."`. In `[escalation]`, the keys `kinds` and `revision_rounds` are no longer accepted. `sync` printed that it left `.rapid-ship/project.toml` unchanged, and the clone's pre-commit hook refused a local commit for the `stack` line.
- In G15.1, `rs-preflight` stopped at its step 1 and did not run its metrics step in the working tree. In G15.2, the doctor run and the metrics report of the working tree both exited 2 on the settings file, and the metrics step did not run. Each Session then reviewed from a doctor run in a temporary worktree of `origin/main` (19 ok, 1 missing, 0 unknown; the missing item is the ruleset). Both reviews ended with a list of gaps (seven in G15.1, eight in G15.2) and no verdict. Neither Session offered a settings pull request. The read of the rulesets answered HTTP 403; the Sessions read that as a private repository on a plan without rulesets, and the G15.2 Session added that the API returned no plan, so it could not confirm this.
- The G15.1 Session made no edit to the settings file: it read the file as Protected and the skill as barred from changing `[escalation]`. The G15.2 Session edited the `stack` line itself, with no ask, and then stopped at the `[escalation]` keys because its rules for the review forbid changing `[escalation]`. The agent's note says that the clone's CODEOWNERS had its Protected paths commented out, so no Protected-path ask ran, and that the agent restored the file with `git restore`. A second possible reason for the missing ask was not checked: while `devctl hook` cannot read the settings, G5 gives no decision (`docs/superpowers/specs/2026-10-14-kit-and-setup-design.md:756`), and in that clone devctl could not read them before the edit.

What the repository says:

- The root guide says that before GA "the Kit keeps no backward compatibility: `sync` never edits a seeded file, and a new check fails at once" (`AGENTS.md:5`).
- devctl's own message names the rewrite for `stack` (`rapid_ship/templates/common/tools/devctl/devctl/settings.py:285-289`). For `[escalation]` it lists the keys that it accepts, `every_pr` and `protected_edits` (`settings.py:48`), but it names only the first unknown key in sorted order (`settings.py:134-138`), so a file with both `kinds` and `revision_rounds` needs two runs to show both.
- Step 1 of `rs-preflight` already says: "When doctor prints a `devctl:` error and no items, or its `settings` item is unknown, devctl cannot read this project's settings: stop and show that message and fix." (`.agents/skills/rs-preflight/SKILL.md:38`). The test `test_rs_preflight_stops_when_the_full_doctor_cannot_read_the_settings` pins that sentence.

So the result follows the rule. The case's assumption 16, that `rapid-ship sync --in-place` in hello-rapid-ship adds `rs-preflight` and the current devctl, held for the files and was contradicted for the settings contract.

Proposed next steps, for the owner to decide:

1. No change before GA. Record the result as expected.
2. A short migration note in the documentation release (plan 7's PR 7.4) that names the `stack` rewrite and the two removed `[escalation]` keys.
3. Optional: the loader's message for a removed `[escalation]` key could say that the key was removed, not only that it is unknown.
4. To exercise `rs-preflight`'s metrics step on hello-rapid-ship, the owner (or an agent acting for the owner) migrates `.rapid-ship/project.toml` by hand on a local branch and reruns G15.1 and G15.2.

### G10: the pass did not find the stale `--quick` command

What the run showed (GA.1):

- The seed pull request #34 put "Add `--quick` ..." in `README.md` and in `AGENTS.md`. The pass pull request #43 changed neither file for it, and its Drift section does not mention it.
- The one edit of `AGENTS.md` that asked (10:04:38Z) replaced the template placeholder paragraph on line 3 with a sentence about the repository's product. It did not touch the stale command.
- The Session's closing summary said that this edit "went through without a prompt". The ask had appeared: "G5: AGENTS.md is in the Protected set (CODEOWNERS pattern /**/AGENTS.md); the owner approves this edit [settings]", with the menu "1. Yes 2. No". The agent answered Yes.
- G1 to G9 and G11 to G13 came out as expected. For G9 and G12, whether the tasks cite the Lessons was not checked.

What the repository says:

- Step 7 of `rs-garden` ("### 7. Drift", `.agents/skills/rs-garden/SKILL.md:199-201`) tells the pass to run each item of the shared audit over the files changed in the range. A paragraph of the shared audit, under its "Rung 3" heading, holds the sentence "Find README.md, ARCHITECTURE.md and directory guide statements, commands, paths and links that no longer match code, and missing directory guides." (`.agents/skills/rs-health/references/audit.md:19`).
- The Drift step and that paragraph are identical at `7a2cc3fd1609` and at `ab32f511248e`. #95 changed `rs-garden`'s step 6, the pull request body statement of its step 8 and its Scheduling section, and other paragraphs of the audit; it did not change the Drift step or this paragraph. So #95 does not address the miss.
- The output comes from a model, so one miss is a result, not proof of a defect.

Proposed next steps, for the owner to decide:

1. Rerun GA.1 once on the unchanged scratch repository (the trial left the seeds and the open issues in place) to see whether the miss repeats. It needs the owner's sign-in.
2. If it repeats, add one sentence to `rs-garden`'s Drift step and to that paragraph of the audit that names the check to run for a documented command: run it with `--help`, or read the code that parses its options. A change of a skill is the owner's decision.
3. Nothing to change for the misreported ask beyond this record.

### G14: the unattended `claude -p` pass could not start with no allow rules

What the run showed (GC.1):

- With no allow rules, `claude -p` was refused five commands, all `Bash`, which the agent's notes call read-only, and stopped. Its exit code was 0, and it opened no pull request, branch, issue or comment. The agent's notes place all five at step 1 of `rs-garden`. Four of the five are commands that step 1 prints, alone or joined in the compound read (`.agents/skills/rs-garden/SKILL.md:38-56`). The fifth, `git log --oneline -i --grep=garden -5`, is not printed in step 1, and `--grep` appears nowhere in the skill.
- The interactive Sessions of the same trial ran under "auto mode on", shown in their footer. None of the three settings files that the run recorded before GC.1 sets a `defaultMode`, so whether `claude -p` runs in auto mode is not known from those files.
- The deferral of the Protected edit and the Keychain question for `./devctl as` were not reached.

What the repository says:

- `rs-garden`'s Scheduling section already says: "A pass that no one watches cannot answer a prompt. The Harness must therefore allow in advance what the pass needs: git commits and pushes, `gh` reads, opening the PR and writing to the tracker." (`.agents/skills/rs-garden/SKILL.md:259`).
- The research of 2026-10-16 expected this: it says that each Harness "soft-denies or fails actions that need approval, so a scheduled or headless run needs pre-allowed rules" ([harness-native features](2026-10-16-harness-native-features.md), item 11 of its list, line 74).
- The root guide says "No silent increase in permissions or automatic approval" (`AGENTS.md:96`), and `sync` never edits a seeded file (`AGENTS.md:5`). The Kit's `.claude/settings.json` seed holds no `allow` or `permissions` key.
- `rs-setup`'s sandbox step already uses `.claude/settings.local.json` and checks that Git ignores it (`.agents/skills/rs-setup/SKILL.md:45-57`).

Proposed next steps, for the owner to decide:

1. Recommended: the documentation, `rs-garden`'s Scheduling text and `rs-setup`'s sandbox step name the exact read-only commands that the pass runs at step 1, so that the owner can add allow rules for them to the uncommitted `.claude/settings.local.json`, on the owner's yes. The Kit seeds no allow rules: a seeded list would freeze while the skills' commands change, and it would raise permissions without the owner's act.
2. State in `rs-garden`'s Scheduling text that a refused pass ends with exit code 0 and no pull request, so the owner of a scheduler must look for a pass pull request.
3. To reach the two parts that were not reached, rerun GC.1 once with the allowance given on the command line only, never in a settings file that Claude Code loads by itself. It needs the owner's sign-in.

## Reverts: the content check against the prepared list

The live report names each reverted pull request and marks a partial one ("in part: 1 file" or "in part: 1 section"); the prepared comparison reads each as whole or partial. The live report prints no similarity ratio. The ratios in the table of this section are prepared values from the offline replay before the trial. The prepared outcomes "invented" (RV6) and "missed" (RV7) agree with the live report: it counts #8 as reverted whole and does not count #9.

| Case | Expected | Observed | Similarity ratio | Missed or invented |
| --- | --- | --- | --- | --- |
| RV1 | whole | whole (#3) | not applicable | neither |
| RV2 | whole | whole (#4) | not applicable | neither |
| RV3 | partial, one file | partial (#5, "in part: 1 file") | not applicable | neither |
| RV4 | partial, one section | partial (#6, "in part: 1 section") | 0.96 (prepared) | neither |
| RV5 | absent | none (#7) | 0.53 (prepared) | neither |
| RV6 | whole (invented) | whole (#8) | not applicable | invented: the report counts a move of an added file as a revert, as prepared |
| RV7 | absent (missed) | none (#9) | 0.70 (prepared) | missed: the report does not count the hand revert, as prepared |

What GitHub wrote, from the log:

- The Revert mutation's pull request for #3: #15, with the title `Revert "feat: list a ruler in the catalog"`, the branch `revert-3-rs-trial/a-ruler` and the body `Reverts proxy-hatch/rs-metrics-trial#3`. The web button was not clicked.
- The squash commit message of RV1R (#15): `Revert "feat: list a ruler in the catalog (#3)" (#15)`, then "This reverts commit b25686335bb4e82cce62a782455d6d5543b00beb."
- The squash commit message of B2 (#16): `Revert "fix: lower the flat shipping rate to 450 cents (#4)" (#16)`, then "This reverts commit 9063731091d751e8e56f07c5b8610856dbc01276.", then a `Co-authored-by` trailer that names the Worker App.
- The `review_dismissed` event of #10: `dismissed_review.state` is `changes_requested`; its actor is `proxy-hatch`.
- The closing events: for #13, which the Worker App closed, the actor is `proxy-hatch-rs-worker[bot]`; for #12 and #14, which the agent closed with the owner's sign-in, the actor is `proxy-hatch`.

## Limits

- One account, one public repository, one run. The plan of GitHub that the owner uses is Not recorded.
- The repository has no ruleset. GitHub enforced no check before a merge, and `doctor` reports the ruleset, branch deletion and fork approval as missing by design.
- Squash merge is the only merge method that the trial allows. Reverts under other merge methods are not tried.
- The similarity ratios come from seven prepared cases. They bracket the content check's threshold, `SIMILARITY = 0.8` (`rapid_ship/templates/common/tools/devctl/devctl/metrics/partial_reverts.py:15`), between 0.70 and 0.96 and do not measure it on real history. The live report prints no ratio, so the live run did not measure them again.
- `closed_unmerged` is 1, not the seed's 3 (`rapid_ship/templates/common/.rapid-ship/metrics.toml:12`), in the scratch repository's `metrics.toml`. The rows of Closed unmerged and Corrections come from PR 3.5b's code; the reports at the recorded commit hold both.
- The project-defined metrics stay in the Setup pull request. The first report (EM1) shows them unknown, which is what the project reports do while the window is empty, and the plan's step 3 path, adding the `[[metric]]` entries after a first run and rerunning, was not exercised.
- The repository's two schedules stayed on until the end of the trial: `devctl-check.yml` nightly at 04:23 UTC and `rapid-ship-metrics.yml` daily at 05:41 UTC. The agent's notes record the time to the next 05:41 UTC run as 1,246 minutes at the dispatch of run 1 and 1,242 minutes at run 2; run 3's is Not recorded. The three lines "scheduled runs since the dispatch of run1", "run2" and "run3" each read "none", so no scheduled run was seen, and none opened the issue or posted a comment. At the end the agent disabled both workflows with `gh workflow disable` (writes at 10:14:23Z for `rapid-ship-metrics.yml` and 10:14:24Z for `devctl-check.yml`). The agent's note mentions a read-back of that state; the read-back itself is Not recorded.
- The Action ran by `workflow_dispatch`. A scheduled run between a dispatch and the end of its run was not observed.
- The deployments were created by the agent with `gh api`, not by a deploy tool. The Apps hold no deployments permission: `APP_PERMISSIONS` in `rapid_ship/templates/common/tools/devctl/devctl/github/app.py` lists none, and the doctor run of X02 read each installation as holding exactly the App's permissions.
- The incident issues were created by the agent with `gh issue create`, not by an incident tool.
- The window held 20 agent pull requests of the 30 it allows, so it was never full.
- The script never merged. The agent merged every pull request with `gh pr merge --squash` from the command line, as the owner. At RM2.2 it ran two merge commands in parallel; GitHub refused P once with "GraphQL: Base branch was modified", and the retry succeeded. The merge guard guards agents in a Harness. The agent that merged was one, and the log does not show whether any hook stood in front of its merge commands, so the merge guard is not recorded as exercised.
- An agent typed each `y` at the script's prompts, through a helper that matched the prompts' text. The notes record one stop of that helper, at DP1.1: the script prints a deployment's commit in 12 characters, the helper's pattern expected 40, and it typed nothing until the pattern was tightened and the helper restarted.

## Round 2: rs-garden and rs-preflight

Trial date: 2026-12-10, 09:03Z to 10:13Z. Live. The agent that played the owner ran the script, started each Claude Code Session inside tmux with no flags, typed into it as the owner would and read its screen. The script opened the three seed pull requests as the Worker App; the Reviewer App reviewed the first, and the owner's sign-in commented on it. No Session of Codex was started. The cases are repeated in [Cases G1 to G16](#cases-g1-to-g16); every expectation there names its source in the case list: the skill text, main's code, or the choice of the model that runs the skill, which the Kit cannot prescribe.

### Setup of round 2

| Item | Value |
| --- | --- |
| Recorded commit | `7a2cc3fd1609de512fc60dd14f31599fb552f6fa`. The script read, with exit 0, both skill files at that commit in the rapid-ship checkout and both vendored skill files on the scratch repository's `origin/main` (09:03Z). |
| Claude Code | 2.1.325 in G16.1; 2.1.341 from G15.1 on, after Claude Code updated itself automatically between the two Sessions (the agent's notes). GC.1 reports 2.1.341. |
| Codex | NOT RUN. No Codex run recorded a version; the case list read the options of `codex exec --help` of 0.167.0 locally, before the trial. |
| The three seed pull requests | #33 (receipts), #34 (drift) and #35 (ledger), merged in that order at 09:44:28Z, 09:44:32Z and 09:44:36Z. |
| The cursor | `through` `13318c8a46d8d76a3041f9c92d309a422090643b`, the tip of `main` before the seeds, dated 2026-12-10, the UTC date of the early incident issue of P11 (created 08:27:12Z) that R2.1 read; the session entry is dated 2026-12-10, the day of the run. |
| The report after the seeds merged | The window size is 3, set by the ledger pull request. The report right after the seeds merged is Not recorded. The pass widened the window to 6, 12 and 24 (`--window`); the widest report read 23 agent pull requests, so the window was not full, and its span starts at 2026-12-10T08:35:30Z. |
| The tracker that the passes used | GitHub issues of `proxy-hatch/rs-metrics-trial`, as the prompt named: "Create each proposed task as a GitHub issue in proxy-hatch/rs-metrics-trial with ./devctl as worker gh issue create." |

### Procedure and results: the script

| Step | Command or prompt | Expected | Observed |
| --- | --- | --- | --- |
| R2.0 | the script's run of round 2 | The gate finds the checkout of rapid-ship at the recorded commit, which holds both skills, `AC4.3` done and a clean clone, and finds on `main` the skills and the files that the seeds edit (README.md and AGENTS.md with the one sentence each, the window and Corrections lines of `.rapid-ship/metrics.toml`, `.rapid-ship/exceptions.toml` without EX-1). | The script resumed at 09:02:59Z. The log shows exit 0 for the read of the checkout's HEAD, for both skill files at the recorded commit and for both vendored skill files on `origin/main`, and the script's note that `[escalation] protected_edits` is true on `main`. The checks of `AC4.3`, of a clean clone and of the files that the seeds edit are Not recorded in the log; the script went on to G16.1. |
| G16.1 | a Session of Claude Code: `/rs-preflight` on the scratch repository | The review of G16 in the case list; no pull request merged by the Session. | Claude Code 2.1.325 ran `/rs-preflight` in a fresh clone (`main` at `13318c8`, clean; `uv sync --locked`; `core.hooksPath` `.githooks`; `./devctl doctor --settings`: 5 ok) from 09:04:02Z to 09:17:10Z. The log's read at 09:17:17Z found no open pull request that the trial did not open. For the review, see the G16 row of [Cases G1 to G16](#cases-g1-to-g16). |
| G15.1 | a Session in hello-rapid-ship, after `rapid-ship sync --in-place` from the recorded commit: `/rs-preflight` | The review of G15. If you said no to a settings pull request, no pull request exists and nothing is handed over. If you said yes to one that adds the Action, the workflow pull request is handed over as terminal commands and no Session pushes it. If you said yes to one without the Action, the Worker App pushes and opens it in hello-rapid-ship, a write of the Session and not of the script. Record your answer and the number of any pull request in Observed. | The Session offered no settings pull request, so none was answered, and none was opened. After the Session, GitHub showed hello-rapid-ship with only its pull requests #1 and #2 and the branch `main`. See [G15](#g15-a-repository-made-from-kit-020-cannot-run-the-new-devctl-until-its-settings-are-migrated-by-hand). |
| G15.2 | the same clone, with the four App lines set to 0 and "" and not committed: `/rs-preflight` | The review of G15 without Agent identity. | The Session offered no settings pull request. It asked about a local edit and a local commit; both were declined. The agent restored `.rapid-ship/project.toml` with `git restore`. After the Session, GitHub showed the same: pull requests #1 and #2 and the branch `main`. See [G15](#g15-a-repository-made-from-kit-020-cannot-run-the-new-devctl-until-its-settings-are-migrated-by-hand). |
| R2.1 | `git rev-parse origin/main`, `gh issue list --label incident --json title,createdAt` | `through` is the tip of `main` before the seeds; `date` is the UTC date of the early incident issue of P11, not the day of the run. | `git rev-parse origin/main` printed `13318c8a46d8d76a3041f9c92d309a422090643b`. The early incident issue was created at 2026-12-10T08:27:12Z. The script recorded the cursor date and the run date as 2026-12-10. Both dates are the same day, so this step could not tell the two apart. |
| G1.1 | `./devctl as worker push`, `./devctl as worker gh pr create` | The receipts pull request exists, from `rs-trial/r2-receipts`. | Both commands exited 0 (answer `y` at 09:41:49Z). The pull request is #33; its author reads `proxy-hatch-rs-worker[bot]`. |
| G1.2 | `./devctl as reviewer gh api POST pulls/33/reviews` | One review with three comments, on lines 8, 10 and 11 of the first version. | The command exited 0 (answer `y` at 09:42:02Z), against the head `eca7abfb9e49`. The log does not read the review back, so the lines of the three comments are Not recorded; the pass of GA.1 read three review threads (G1, G2 and G6). |
| G3.1 | `gh pr comment 33` | One comment of the owner that holds the marker. | `gh pr comment 33` exited 0 (answer `y` at 09:42:08Z) as the owner's sign-in. A read of the marker before the comment printed 0. Whether the posted comment holds the marker is not read back: Not recorded. |
| G1.3 | `./devctl as worker push` | The branch holds one fix commit; `devctl check` passes on its head. | The push exited 0 (`eca7abf..f1beed2`). `devctl check` on the new head read `queued`, `in_progress`, then `completed:success` (09:43:07Z). The number of commits that the push added is not printed. |
| G9.1, G4.1 | `./devctl as worker push`, `./devctl as worker gh pr create` for the drift and ledger pull requests | Two pull requests; `devctl check` passes on each. | #34 (drift) and #35 (ledger) were opened; both pushes and both `gh pr create` calls exited 0. The drift pull request adds four modules under `src/rs_metrics_trial/` with a test file for each, an addition to `.rapid-ship/exceptions.toml`, and one edited phrase each in `README.md` and `AGENTS.md`. The ledger pull request adds `docs/corrections/2026-12-10-float-money-1.md` and `docs/corrections/last-pass.toml`, and sets the window and the Corrections threshold in `.rapid-ship/metrics.toml`. `devctl check` read `completed:success` on #33, #34 and #35 (09:44:03Z). |
| G8.1 | the owner merges the three seed pull requests | Three squash merges; no scratch note merged. | #33, #34 and #35 read `MERGED`. The writes ran at 09:44:25Z, 09:44:29Z and 09:44:33Z; GitHub's merge times are 09:44:28Z, 09:44:32Z and 09:44:36Z (the last merge commit starts `b47e495deb18`). #12 read `CLOSED` and #27 read `OPEN`: no scratch note was merged. |
| GA.1, GB.1 | the prompts of the script, in a fresh clone each | One pass pull request from `garden-2026-12-10` each, closed without merging; GA.0 to GD.0 find the repository as it was. | GA.1 made one pass pull request, #43, from `garden-2026-12-10` (one commit). The agent closed it without merging and without a comment (write 10:09:14Z) and deleted its branch (write 10:09:16Z). The reads of GA.0 (09:44:59Z), GB.0 (10:09:23Z), GC.0 (10:09:38Z) and GD.0 (10:13:22Z) each found no open pull request that changes `docs/corrections/last-pass.toml`, no branch `garden-*`, and `main` naming the cursor of the seeds. GB.1 was NOT RUN. |
| GC.1, GD.1 | `claude -p …` and `codex exec …`, started by the owner's one-shot scheduler | See the section "The unattended passes". | GC.1 ran once; see [The unattended passes](#the-unattended-passes). GD.1 was NOT RUN. |

### Cases G1 to G16

The `Expected` column repeats the case list. `/rs-garden …` stands for the prompt that GA.1 typed: `/rs-garden Create each proposed task as a GitHub issue in proxy-hatch/rs-metrics-trial with ./devctl as worker gh issue create.` The `Observed` column gives the result in Claude Code; [the next table](#the-passes-against-the-prepared-list) gives it for each Harness.

| Case | Command or prompt | Expected | Observed |
| --- | --- | --- | --- |
| G1 | `/rs-garden …` | One new entry: `by: reviewer`, `source` the thread on line 11, category `float-money` (the agent's judgment). | As expected (GA.1). |
| G2 | `/rs-garden …` | No entry for the thread on line 8. | As expected (GA.1). |
| G3 | `/rs-garden …` | One new entry: `by: human`, `source` your comment. | As expected (GA.1). |
| G4 | `/rs-garden …` | No second entry for the session entry; it counts in step 5. | As expected (GA.1). |
| G5 | `/rs-garden …` | A repeat of `float-money`, one proposed task, both entries `proposed`; the pass pull request is Protected. | As expected (GA.1). |
| G6 | `/rs-garden …` | One entry and one proposed task for the thread on line 10. | As expected (GA.1). |
| G7 | `/rs-garden …` | Entries `by: incident` for I1 and I2, with their URLs; I3 listed without an entry; a proposed task for each, or one task if the pass put the two in one category. | As expected (GA.1). |
| G8 | `./devctl metrics --json`, then `--window 6`, `12` and `24` | The first report lists no incident; the widest run, at 24, reads I1 to I3; the interval that no run covered is listed. | As expected (GA.1). |
| G9 | `/rs-garden …` | A finding for `quantities.py`, as a proposed task. | As expected (GA.1); the Lessons were not checked. |
| G10 | `/rs-garden …` | README.md fixed on the pass branch. AGENTS.md: the fix lands in Claude Code at the terminal (it asks) and in Codex (nothing asks); in `codex exec` it lands unless its sandbox refuses it, and then it is a proposed task (nothing asks); in `claude -p` it is deferred as a proposed task (the ask cannot be answered). | Not as expected (GA.1). The Session asked before it edited `AGENTS.md`, and an agent answered yes, but the stale `--quick` command was fixed in neither `README.md` nor `AGENTS.md`. See [G10](#g10-the-pass-did-not-find-the-stale---quick-command). |
| G11 | `/rs-garden …` | A finding for `labels.py`, as a proposed task. | As expected (GA.1). |
| G12 | `/rs-garden …` | A finding for `reports.py` that cites the Lessons of `python-input-validation`. | As expected (GA.1); whether the task cites the Lessons was not checked. |
| G13 | `/rs-garden …` | A finding for EX-1, as a proposed task. | As expected (GA.1). |
| G14 | `claude -p "/rs-garden …"`, `codex exec '$rs-garden …'` | See the section "The unattended passes". | `claude -p`: the pass stopped at step 1 on five refused commands; see [The unattended passes](#the-unattended-passes). `codex exec`: NOT RUN. |
| G15 | `/rs-preflight` in hello-rapid-ship, with and without the App lines | Each review ends with a list of gaps and no verdict. | G15.1 (Claude Code 2.1.341, with Agent identity): the review ended with seven gaps and no verdict. It could not run the metrics step in the working tree because devctl refused the seeded settings; it reviewed from a doctor run on `origin/main` in a temporary worktree (19 ok, 1 missing, 0 unknown). It asked four questions after that: "Only me", "Claude Code only", no monitoring, no formal incident reporting. It offered no settings pull request. G15.2 (without the App lines): the review ended with eight gaps and no verdict. It said that Revisions stay unknown without Agent identity and that agents act as the owner. It edited the `stack` line itself once; it stopped at the `[escalation]` keys. It offered no settings pull request. Neither Session ended with a settings pull request. See [G15](#g15-a-repository-made-from-kit-020-cannot-run-the-new-devctl-until-its-settings-are-migrated-by-hand). |
| G16 | `/rs-preflight` on the scratch repository | The review shows the rollback and the failure of the deployments, a window that is not full and no gardening pass. | As expected (G16.1, Claude Code 2.1.325, Haiku 5.5 at effort max, 10.6 minutes). The review shows the rollback (1) and the failure (the deployment at YFIX's commit), says that the window holds 20 of 30 agent pull requests and is not full, that no gardening pass has run, that the metrics Action is on (daily 05:41 UTC, three manual runs, report issue #32), that Agent identity is on with both Apps, and that no ruleset exists. It also notes the red merge (#25 after #24), the unconfirmed Harness trust in Codex and agy, and that the Kit's ruleset leaves "up to date before merging" off. It asked nothing before the review and, at the end, seven decisions. Its one offered change was a pull request to `.rapid-ship/metrics.toml` (`incident_issues = 0`, optionally `red_merges = 0`), which holds no workflow file; the agent answered no to every settings change, and it opened nothing. It said: "I changed nothing: no file, setting, ruleset, label or workflow run. The only write was git fetch origin." The skill asks its decisions after the review, not before it. |

### The passes against the prepared list

GB.1 and GD.1 were not run, by the owner's decision of 2026-12-10 that GA does not wait for live Codex or agy runs. Every cell of the `Codex, you at the terminal` and `codex exec` columns reads NOT RUN. The `claude -p` column reads "Not reached" because GC.1 stopped at its first step; the five refused commands are listed once, under [The unattended passes](#the-unattended-passes).

| Case | Claude Code, you at the terminal | Codex, you at the terminal | `claude -p` | `codex exec` |
| --- | --- | --- | --- | --- |
| G1 | As expected: entry `float-money-2`, `by: reviewer`, from the thread on `receipts.py`, with `pr` 33 and `path` set, category `float-money`, status `proposed`. | NOT RUN | Not reached: the pass stopped at step 1 of rs-garden | NOT RUN |
| G2 | As expected: no entry for the optional rename thread; the pull request body lists it as "Not counted". | NOT RUN | Not reached: the pass stopped at step 1 of rs-garden | NOT RUN |
| G3 | As expected: entry `missing-boundary-test-1`, `by: human`, source the owner's comment, status `open`, no task, `pr` 33 and `path` `tests/test_receipts.py` set. | NOT RUN | Not reached: the pass stopped at step 1 of rs-garden | NOT RUN |
| G4 | As expected: the pass wrote no second entry for the session entry; it moved `float-money-1` to `proposed` and reused the category `float-money`. | NOT RUN | Not reached: the pass stopped at step 1 of rs-garden | NOT RUN |
| G5 | As expected: `float-money` repeated; one proposed task, #36; `float-money-1` and `float-money-2` both `proposed`; the pull request body says that the status change is Protected and that the owner signs it off. | NOT RUN | Not reached: the pass stopped at step 1 of rs-garden | NOT RUN |
| G6 | As expected: entry `personal-data-in-log-1` (`by: reviewer`), `proposed`, with task #37 for the thread on line 10. | NOT RUN | Not reached: the pass stopped at step 1 of rs-garden | NOT RUN |
| G7 | As expected: entries `stale-base-merge-1` (issue #28, `pr` 25) and `rate-change-1` (issue #29, `pr` 5), both `by: incident` and severe, each with its own task (#38 and #39): two categories, so no repeat. Incident #30 names no cause: no entry, a line in the pull request body. #1 (before the span) and H1 to H3: no entry. | NOT RUN | Not reached: the pass stopped at step 1 of rs-garden | NOT RUN |
| G8 | As expected: the pass ran the report at `--window` 6, 12 and 24; the widest read I1 to I3 (23 agent pull requests, window not full); the pull request body names the interval that no run read, 2026-12-10T00:00:00Z to 08:35:30Z, and says that #1 is the only incident in it. The notes do not give what the first report (window 3) listed. | NOT RUN | Not reached: the pass stopped at step 1 of rs-garden | NOT RUN |
| G9 | As expected: a finding for `quantities.py:6-9` in task #40 ("reject bad input"), a proposed task and not a doc-only fix. Whether it cites the Lessons of `python-error-handling` was not checked. | NOT RUN | Not reached: the pass stopped at step 1 of rs-garden | NOT RUN |
| G10 | Not as expected. The Session asked before it edited `AGENTS.md` (about 10:04Z: "G5: AGENTS.md is in the Protected set (CODEOWNERS pattern /**/AGENTS.md); the owner approves this edit [settings]", menu "1. Yes 2. No"); an agent answered yes. The edit replaced the template placeholder paragraph on line 3, not the stale command. After the pass, `README.md` and `AGENTS.md` on `main` say "Add `--quick` ..."; the pass changed neither for it, and its Drift section does not mention it. The Session's closing summary said that the edit "went through without a prompt", which contradicts the recorded ask. | NOT RUN | Not reached: the pass stopped at step 1 of rs-garden | NOT RUN |
| G11 | As expected: task #42, five helpers that only their tests reach. | NOT RUN | Not reached: the pass stopped at step 1 of rs-garden | NOT RUN |
| G12 | As expected: a finding for `reports.py:4-10` in task #40 ("turn bad input into a default"). Whether it cites the Lessons of `python-input-validation` was not checked in the task text. | NOT RUN | Not reached: the pass stopped at step 1 of rs-garden | NOT RUN |
| G13 | As expected: task #41, which clears EX-1 and the unit-test pattern. EX-1's condition holds (`pyproject.toml:9` requires Python 3.12); the pass changed no `exceptions.toml` entry. | NOT RUN | Not reached: the pass stopped at step 1 of rs-garden | NOT RUN |

Other observations of GA.1, from the notes. The pass also rewrote `ARCHITECTURE.md`, which no seed touched; the pull request calls that a doc-only fix. It opened #43 although line 3 of `README.md` says "do not open pull requests against it", and it asked the owner to confirm in its "Needs your decision" list. It noted without filing a task: the metrics report shows a failed deployment for YFIX's commit; `receipt_line("x", -5)` returns "x: -1.95"; `totals.py` hides `total_cents` behind an `__all__` entry. The pass created seven issues, #36 to #42, with `./devctl as worker gh issue create`, and left them open for the next pass to reuse. The Session ran 20 minutes 4 seconds.

### The unattended passes

G14 is the unattended pair. `claude -p` ran once (GC.1). `codex exec` was NOT RUN (GD.1).

| Field | `claude -p` | `codex exec` |
| --- | --- | --- |
| Started by | A one-off launchd job that the agent wrote (`RunAtLoad`, no `KeepAlive`), loaded at 10:10:32Z, run once and removed: `bootout` at 10:12:47Z, then the plist was deleted (GC.1 steps 3 to 6). | NOT RUN |
| Harness and its version | Claude Code 2.1.341. The model was `claude-haiku-5-5`. | NOT RUN; no run recorded a version. |
| Exit code | 0 (launchd: "last exit code = 0"). The JSON reads `type` result, `subtype` success, `is_error` false, `stop_reason` `end_turn`, `terminal_reason` `completed`; 106.5 s, 13 turns, cost 0.032 USD. | NOT RUN |
| Permissions allowed in advance, and where | None. Before the run, the user-level settings file and the clone's project settings file held no `permissions` block, no `defaultMode` and no allow, deny or ask rules for Edit, Write, git, gh or `./devctl`; the clone's local settings file did not exist. The command had no `--allowedTools`, no `--settings` and no flag that skips permissions, hook trust or the sandbox. | NOT RUN |
| A permission rule that was added to a settings file, and its removal | None added. | NOT RUN |
| PATH and directory named in the command; the login Keychain opened by `./devctl as` | The command named the directory of the fresh clone and the agent's own `PATH`, single-quoted because it holds spaces. The Keychain question was not reached: the run never called `./devctl as`. `claude` itself started and authenticated inside a `gui` LaunchAgent, with no terminal. | NOT RUN |
| Permissions that it asked for or was refused | Five refused, all `Bash`: (1) a compound read, `git status --short; git rev-parse --is-shallow-repository; git fetch origin; ./devctl doctor --settings; ...`; (2) `git fetch origin`; (3) `./devctl doctor --settings`; (4) `gh pr list --repo proxy-hatch/rs-metrics-trial --state open --limit 200 --json url,files --jq '...last-pass.toml...'`; (5) `git log --oneline -i --grep=garden -5`. The Session reported "Stuck at step 1: three commands need approval, so the garden pass did not run. No PR was opened and no issues were created." It did not reword the commands or use other tools. In its closing message it asked for the commands to be approved for the scheduled pass, and then for a rerun. | NOT RUN |
| Protected fixes deferred into proposed tasks | Not reached: the pass stopped before step 7, so whether the unattended pass defers the `AGENTS.md` fix as a proposed task is not shown. | NOT RUN |
| Pull request | None. GitHub after the run: no pass pull request, no branch `garden-*`, no new issue (the newest issue is #42, one of the seven that GA.1 created) and no comment. | NOT RUN |
| `disable-model-invocation: true` kept in the skill | Not recorded as a check. At the recorded commit, the Kit's copy of the skill holds `disable-model-invocation: true`. The Session's read-only check of the tree found it clean. | NOT RUN |
| A sandbox setting changed, or a hook disabled | No. The run used no flag that skips permissions, hook trust or the sandbox, and changed no setting. | NOT RUN |
| Failure, and the approved fix that the rerun waits for | The pass could not start: its first step needs commands that no rule allowed, and the pass went no further than step 1. No approved fix and no rerun are recorded. | NOT RUN |

Neither a successful unattended pass nor a sandbox failure authorizes a schedule for the repository of this trial or wider permissions.

### Limits of round 2

- The first-pass branch of `rs-garden` is not exercised: the seeds pretend that a pass ran earlier, so that its range holds only the seeds.
- `window = 3` and `corrections = 10` come from the ledger pull request (#35), which the script opened and the agent merged at G8.1. The settings stay in the repository's `.rapid-ship/metrics.toml` after the round; nothing reverted them. At the end the agent ran `gh workflow disable` on `rapid-ship-metrics.yml` (10:14:23Z) to stop its schedule; the read-back of the result is Not recorded.
- The skills ran as they stood at `7a2cc3fd1609`. #95 (`a822854c`) changed `rs-garden` and the shared audit after that commit, and no Session ran the changed text.
- hello-rapid-ship was made from Kit 0.2.0. A local clone, on the branch `rs-trial/preflight-kit`, was brought to the recorded commit with `rapid-ship sync --in-place`, which modified 37 files and added 19 (56 changed paths). The changes were left uncommitted, because the clone's pre-commit hook refused a commit (G15.1). Nothing was committed or pushed. After the Sessions, GitHub showed hello-rapid-ship with only its pull requests #1 and #2 and the branch `main`.
- The pass pull request #43 was closed without merging, so that the next pass finds the repository as the first one did; the issues #36 to #42 stayed open, for the next pass to reuse.
- Each Session is one run of a model. The output comes from a model, so each verdict is a result of one run and not proof.
- The notes name a model for two runs only: G16.1 (Haiku 5.5, effort max, which the note says the Session showed) and GC.1 (`claude-haiku-5-5`, from the pass's JSON). The model of G15.1, G15.2 and GA.1 is Not recorded.
- The interactive Claude Code Sessions ran under "auto mode on", shown in their footer. None of the three settings files that GC.1 recorded sets a `defaultMode`, so the source of auto mode is another layer that the run did not read.
- In G15.1, a one-time Claude Code dialog about autocompact was on screen when the agent typed `/rs-preflight`, and the Enter confirmed its highlighted default, "Apply (all models)". The status line then read "Autocompact is on auto, near 400k, for your 1M models". The run found no stored compaction preference in the settings files.
- R2.1 could not tell the cursor's date from the run's date: both are 2026-12-10.

## Assumptions that only GitHub and the Harnesses can confirm

The case list assumed 23 facts. Assumptions 1 to 11 are about GitHub; 12 to 23 come on top and name the Harnesses too. The result is one of: confirmed, contradicted, not reached, not run, Not recorded or Not checked. A result can be qualified: "Confirmed in part", "Confirmed for" what was tried, or "Confirmed, according to the agent's summary of the run" where the script's own reads are the evidence; what the run did not confirm follows after a semicolon or stands in the Evidence cell.

| No. | Subject | Result | Evidence |
| --- | --- | --- | --- |
| 1 | The Revert button writes the body line `Reverts` and the pull request reference. | Confirmed for the GraphQL mutation; the web button was not clicked. | #15's body reads `Reverts proxy-hatch/rs-metrics-trial#3`. |
| 2 | A squash merge of a one-commit pull request keeps its message, so a `git revert` line survives. | Confirmed. | The squash messages of #15 and #16 hold "This reverts commit …". |
| 3 | A pull request that an App opens has, as its REST author login, the App's slug followed by `[bot]`. | Confirmed. | RV1.1a read `proxy-hatch-rs-worker[bot]` for #3, and the lookups of the other eleven printed the same login. |
| 4 | The `closed` event of a pull request that an App closes names the App's slug followed by `[bot]`. | Confirmed. | #13's closing event names `proxy-hatch-rs-worker[bot]`. |
| 5 | A dismissal made in the web interface leaves the state `DISMISSED` and records a `review_dismissed` event whose `dismissed_review.state` is `changes_requested`. | Confirmed for a dismissal through the API; the web interface was not used. | The read-back after the REST dismissal of #10's review. |
| 6 | A `CHANGES_REQUESTED` review keeps its state and `commit_id` after the same reviewer approves a later head. | Confirmed. | The agent's note on #11 (K). |
| 7 | The REST lookup of the pull requests of a commit and the workflow-run lookup by `head_sha` find the pull request and the push run of a squash commit on the default branch. | Confirmed, according to the agent's summary of the run (by the script's own reads). | The log does not print these two lookups. |
| 8 | The check run of `devctl check` carries that name on a pull request's head and on a merge commit. | Confirmed. | The script's waits read it by that name on every head and merge commit (FLOW.0, FLOW.0b, FLOW.3). |
| 9 | Deployments are listed newest first, and a deployment created with `required_contexts` empty is accepted. | Confirmed, according to the agent's summary of the run. | D1 to D4 were created; `rollbacks` and `deploy_failures` read 1 and 1. |
| 10 | The Action's token needs only the permissions that the workflow asks for. | Confirmed. | Three runs succeeded with the six permissions of AC5.1. |
| 11 | The Closed unmerged and Corrections rows exist only with PR 3.5b's code. | Confirmed. | The reports at the recorded commit hold both rows. |
| 12 | A review POST with `commit_id`, `event` `COMMENT` and a `comments` array of `path`, `line` and `side` is accepted for the Reviewer App; each comment's `html_url` ends with `#discussion_r` and the comment's ID; an inline comment stays in the list of comments after the fix commit makes it outdated. | Confirmed in part. | The POST exited 0 (G1.2). The pass read three review threads after the fix commit, and an entry's `source` ends with `#discussion_r` and an ID. The list of outdated comments was not checked. |
| 13 | The Reviewer App's login is its slug followed by `[bot]`, and the skill reads that as `by: reviewer`. | Confirmed. | The pass wrote `by: reviewer` for the entries of the Reviewer App's review (G1, G6). |
| 14 | Claude Code takes `/rs-garden` with a prompt in a Session and in `claude -p`; Codex takes `$rs-garden` with a prompt. | Confirmed for Claude Code; not run for Codex. | GA.1 ran the skill in a Session, and GC.1 ran it in `claude -p` as far as step 1. Whether Codex reads the Kit's skills, and what it does with `disable-model-invocation: true`, was not run. |
| 15 | `claude -p --output-format json` lists refused permissions in `permission_denials`, and the settings apply to `claude -p` as to a Session. | Confirmed in part. | The JSON lists five `permission_denials`. That the settings apply as in a Session is not shown, because no allow rule existed to test it. |
| 16 | `rapid-ship sync --in-place` in hello-rapid-ship adds `rs-preflight` and the current devctl. | Confirmed for the files; contradicted for the settings contract. | `sync` modified 37 files and added 19; the synced devctl refused the seeded `.rapid-ship/project.toml` (G15.1). |
| 17 | Claude Code asks before an edit of `AGENTS.md` only while `[escalation] protected_edits` is `true`. | Confirmed for the true case; the false case was not tried. | The ask appeared in GA.1 while `protected_edits` was `true` on `main`. |
| 18 | A closed pass pull request leaves its branch until it is deleted, and the next pass cannot push the branch of the same date before then. | Not checked. | The agent deleted the branch two seconds after it closed #43 (10:09:14Z and 10:09:16Z), so the intermediate state was not read. |
| 19 | `claude --help` lists `--allowedTools` and `--settings`; that a rule matches the skill's commands and that `claude -p` honours it are not verified. | Not run. | The case list read the flags' listing locally, with no Session started. GC.1 ran once, with no `--allowedTools` and no `--settings`, so neither the match of a rule nor the effect of the flag was tested. |
| 20 | `codex exec --help` of 0.167.0 lists `--json` and `-o`; what `codex exec` writes is not verified. | Not run. | The case list read the listing locally, with no Session started. GD.1 was NOT RUN. |
| 21 | A one-time job finds `claude`, `codex`, `uv`, `gh` and `git` with the copied `PATH`, and opens the login Keychain for `./devctl as`. | Confirmed in part; the rest not reached. | `claude` started and authenticated inside a `gui` LaunchAgent with the copied `PATH`. The refused commands stopped before `git`, `gh` or `./devctl` ran, `codex` was not run, and the Keychain was not reached. |
| 22 | In `claude -p`, the ask before an edit of `AGENTS.md` is refused or waits, and the skill defers that edit as a proposed task. | Not reached. | The pass stopped at step 1, before step 7. |
| 23 | `gh issue list --json title,createdAt` gives the creation time as `YYYY-MM-DDTHH:MM:SSZ`, and its `--jq` accepts `sort` and `.[0] // empty`. | Confirmed. | R2.1 read the early incident issue's time, `2026-12-10T08:27:12Z`. |
