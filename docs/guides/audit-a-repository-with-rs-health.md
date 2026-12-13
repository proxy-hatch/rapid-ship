---
title: Audit a repository with rs-health
sidebar_position: 3
status: built
status_detail: plan 7
---

# Audit a repository with rs-health

Run `rs-health` on a repository that has the Kit, read the standards tasks that it proposes, and file the ones that you pick.

## Works with

Claude Code on macOS, in Walk, with Agent identity on. The saved runs audited the repository of [the guide to adding the Kit](add-the-kit-to-an-existing-repository.md) after its three pull requests. Not covered:

- a tracker other than GitHub issues, although the Harness also reached one through a connector
- a denial of a plain `gh issue create` by the hook, because no Session tried one
- fourth-rung findings, such as a gap in the ruleset or a repeated review comment, because the saved repository had none
- agy and Codex
- a sandbox
- a repository with a TypeScript stack
- an audit with Agent identity off

## Before you start

Start from a repository that has the Kit, such as the one that [the previous guide](add-the-kit-to-an-existing-repository.md) ends with. Run `./devctl doctor`. The signed-in audit began with 0 missing items, and the skill runs doctor itself.

Run `gh auth status` and expect a sign-in, because the audit reads CI runs and pull requests through `gh` ([Get started](../start/get-started.md#before-you-start) shows the check). The skill treats a read that fails as unknown, never as zero.

## The example

The example is the repository of that guide, after its three pull requests: a small greeting command with three Setup exceptions. Two Sessions audited it, one with the GitHub sign-in removed and one with it.

## Steps

### 1. Know what the audit reads

`rs-health` is a skill that you start by name, and `rs-setup` offers it at the end of Setup for an existing repository. It reads the code, the CI configuration, the documents, the Patterns and the exceptions. It runs the audit over the whole repository, rung by rung ([The four rungs](../concepts/four-rungs.md)).

It runs `./devctl doctor` and `./devctl check`. It reads recent CI runs, merged pull requests, their reviews and their review comments through `gh`. It never edits the repository ([Skills](../reference/skills.md)).

### 2. Run the audit

Start a fresh Session in the clone, with `gh` signed in, and invoke the skill by name.

**Your coding agent**

```text
/rs-health
```

Expected result:

```text
The checks are green, so everything below is what they cannot see. I edited nothing in the repository.
What I read
- ./devctl doctor: 22 ok, 0 missing, 0 unknown.
- ./devctl check: I ran it once and it exited 0. 14 steps passed and evidence was not applicable.
…
- GitHub (<owner>/<name>): 14 runs, 3 merged PRs (#<number>–#<number>), 0 issues, and 0 reviews, review comments and PR comments on #<number>–#<number>. Every read succeeded, so the zeros are real.
```

The agent's wording differs from run to run. The block excerpts the report, and each `…` stands for text left out. Because the check passed, the report covers only what the checks cannot see.

### 3. Read the proposed tasks

The Session grouped six proposed tasks by area. Each group cites its findings with file and line or command output. Each task names the rung that carries the prevention and lists acceptance criteria, a test plan and the tasks it waits on.

A task that adds a check or a test names a run that fails on the original code and passes on the fix. A task that adds neither says that it has no such run. The group headings, task titles and closing lines read as follows:

Expected result:

```text
1. Input handling (Rung 1)
…
Task 1 — Reject a blank name at the command's boundary
…
Task 2 — Adopt the starter Error handling Pattern (optional)
…
2. Dead code and Setup suppressions (Rung 2–3)
…
Task 3 — Clear the three Setup exceptions (EX-1 to EX-3)
…
3. Duplicate CI and hook (Rung 2–3)
…
Task 4 — Retire the duplicate test workflow and the dead pre-commit config
…
4. Check scope (Rung 2)
…
Task 5 — Check <tool> like the rest of the source
…
Task 6 — Make [tests] unit match real unit tests (optional until Flight)
…
Each task is far below the 1,500-line cap.
Nothing to propose
…
- Reviews: none exist on #<number>–#<number>, so there are no repeated comments to analyse.
```

The block excerpts the report, and each `…` stands for text left out. Under `Nothing to propose`, the report listed what it checked without a finding, such as the reviews.

### 4. See a failed read

A read that fails is unknown, not zero. The trial removed the sign-in with an empty GitHub CLI configuration directory, which this page does not recommend. Doctor then printed one missing item and four unknown ones:

Expected result:

```text
…
missing  toolchain  gh sign-in: not signed in; run gh auth login
…
unknown  github  ruleset: cannot read repos/<owner>/<name>: To get started with GitHub CLI, please run:  gh auth login
unknown  github  CODEOWNERS: cannot read repos/<owner>/<name>: To get started with GitHub CLI, please run:  gh auth login
unknown  github  delete branch on merge: cannot read repos/<owner>/<name>: To get started with GitHub CLI, please run:  gh auth login
unknown  github  fork PR workflow approval: cannot read repos/<owner>/<name>: To get started with GitHub CLI, please run:  gh auth login
ok  agent identity  Worker App installation: <worker-slug> is installed on <owner>/<name> with exactly the Worker App's permissions
ok  agent identity  Reviewer App installation: <reviewer-slug> is installed on <owner>/<name> with exactly the Reviewer App's permissions
ok  agent identity  Worker App key: Keychain item found; token minted (changes nothing in the repository)
ok  agent identity  Reviewer App key: Keychain item found; token minted (changes nothing in the repository)
doctor: 17 ok, 1 missing, 4 unknown
```

Doctor exits 2. Each `…` stands for lines left out. The four Agent identity items stay `ok`, because the Apps do not use the owner's `gh` sign-in. The report then named each source that it could not read:

Expected result:

```text
Could not read (unknown, not zero)
gh reports "not logged in", so all five of the skill's GitHub reads failed with gh auth login:
- CI run history: gh run list.
…
- Doctor's four GitHub rows: ruleset, CODEOWNERS as GitHub sees it, delete-branch-on-merge and fork-PR approval. The live ruleset is unread.
- Existing tracker issues: I can't check for duplicates.
```

The block excerpts the report, and each `…` stands for text left out. It proposed no task from an unread source. It proposed three tasks from local files and wrote nothing. Sign in with `gh auth login`, then run `/rs-health` again. The saved rerun used a new Session, because the launcher had set the empty directory.

### 5. Pick and file the tasks

The Session asked which tasks to keep and which tracker to use, because its Harness reached more than one. The owner kept four of the six and chose GitHub issues. One task retires the `.pre-commit-config.yaml` file that Setup kept, so the owner left it out. Another is optional until Flight.

The Session stated each write before it made it. Read each issue body before you approve its write, as the owner did. With Agent identity on, the Session created each issue with `./devctl as worker gh issue create --repo example-owner/example-app`. It reported:

Expected result:

```text
I created the four issues, in order 1, 2, 3, 5, in <owner>/<name> through ./devctl as worker gh issue create. The Worker App is the author of all four.
…
- Link: #<number> names #<number> as its prerequisite, in the finding and acceptance criteria and as its Waits on line.
```

The block excerpts the report, and each `…` stands for text left out. The saved list of the four issues read as follows:

Expected result:

```text
#<number>  OPEN  app/<worker-slug>  2026-12-10T20:56:03Z  https://github.com/<owner>/<name>/issues/<number>  Check `<tool>` like the rest of the source
#<number>  OPEN  app/<worker-slug>  2026-12-10T20:55:42Z  https://github.com/<owner>/<name>/issues/<number>  Clear the three Setup exceptions: remove `termcolor` and `shout`, replace the star import
#<number>  OPEN  app/<worker-slug>  2026-12-10T20:55:18Z  https://github.com/<owner>/<name>/issues/<number>  Adopt the starter Error handling Pattern
#<number>  OPEN  app/<worker-slug>  2026-12-10T20:54:28Z  https://github.com/<owner>/<name>/issues/<number>  Reject a blank name at the command's boundary
```

The issue that adopts the Error handling Pattern names the issue that rejects a blank name as its prerequisite. Each body has five headings: Finding, Rung, Acceptance criteria, Test plan and Waits on. Three of the four Findings cite file and line or command output. Waits on names any issue that must land first.

## What you have now

- Four GitHub issues in your tracker, authored by the Worker App.
- A repository that the audit did not change: the skill edits nothing, and the Sessions ran their probes in scratch copies.

## Your own project

| Example input | Yours |
| --- | --- |
| GitHub issues as the tracker | Any tracker that your Harness reaches. With none, the picked tasks stay in the conversation. |
| The Worker App wrote the issues | With Agent identity off, the skill says to run the same command without `./devctl as worker`. |
| One audit after Setup | Run the audit again at any time. It reads the repository as it is. |

## Recorded with

The [trial of 2026-12-10](../trials/2026-12-10-rs-setup-and-rs-health.md) recorded the outputs on this page. The Session ran in Claude Code's manual permission mode. Account, repository and App names in the output are replaced with placeholders.

Recorded with Kit 0.2.0 on 2026-12-10.

## Next

- [Add the Kit to an existing repository](add-the-kit-to-an-existing-repository.md) sets up the repository that this page audits.
- [Skills](../reference/skills.md) lists what each skill writes.
- [Give your agents their own GitHub identity](give-your-agents-their-own-github-identity.md) explains the Worker App's issue write.
