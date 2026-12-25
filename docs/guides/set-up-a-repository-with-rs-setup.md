---
title: Set up a repository with rs-setup
sidebar_position: 1
status: built
status_detail: plan 7
---

# Set up a repository with rs-setup

Finish Setup in Claude Code: decide each step of `rs-setup`, from the documents to the Setup pull request.

## Works with

Claude Code on macOS, in Walk, on a new repository. Two saved runs cover it. One set up a public Python repository with Agent identity off and no sandbox. The other set up a private Python and TypeScript repository with Agent identity on and a sandbox. Not covered: `rs-setup` in agy or Codex. These runs also skipped `./devctl doctor --skills` and the metrics Action, and they set up no existing repository ([guide](add-the-kit-to-an-existing-repository.md)).

## Before you start

The example assumes that you ran `rapid-ship init` in a new clone, as [Get started](../start/get-started.md#1-create-the-repository-and-vendor-the-kit) shows. The Kit then sits on the branch `rapid-ship/init`, and `main` is the base branch. It assumes Walk, which `init` seeds, and Agent identity off. Start Claude Code in the clone, with `gh` signed in as the owner of the repository.

`rs-setup` is a skill that you start by name, so the agent does not start it on its own. It guides you through each step and stops at the first failure, with that command's own output. It states each write outside the repository and waits for your yes. It never raises a permission to get past a refusal, and it never changes a Protected setting without your yes. It reads each stack's name and directory from `.rapid-ship/project.toml` and does not ask for them again.

## The example

The example is the first saved run, the one behind [Get started](../start/get-started.md): a new public Python repository in Walk. The table in step 2 names each place where the second saved run decided differently.

## Steps

### 1. Start the skill

Start Claude Code in the clone and invoke the skill by name.

**Your coding agent**

```text
/rs-setup
```

Expected result:

```text
Decisions still to come, if you want to answer early:
- Step 3, starter Patterns: error handling, configuration, input validation and performance. I'd keep all four and adapt their references once product code exists.
- Step 6: an optional Claude Code sandbox.
- Step 7: three GitHub writes: the ruleset, delete-branch-on-merge, and approval for fork PRs from external contributors.
- Step 8, Agent identity: the Kit's table recommends it for a solo owner on a public repo.
- Steps 10 and 11: metrics thresholds, the optional metrics Action and rs-contribute.
```

The agent's wording differs from run to run.

In the saved run, the Session printed this list after the three questions of step 2. [Get started](../start/get-started.md#2-run-rs-setup) shows those questions.

### 2. Decide each step

The first column uses the skill's step numbers, and the second follows its text. The third column shows what the saved runs answered. The table leaves out steps 1, 14 and 15. Step 1 tells new from existing repositories, step 14 serves existing projects, and step 15 offers `rs-health` for an existing repository and `rs-preflight` before Flight.

| Skill step | What it asks or does | What the saved runs answered |
| --- | --- | --- |
| 2. Documents | Asks what the project does, who uses it and how it runs, then fills the README, the root guide and `ARCHITECTURE.md`. | Both runs: a practice repository with no product and no other users. |
| 3. Patterns | Walks each starter Pattern and adapts its reference. Offers a task for any Pattern that needs product code. | First run: kept all four starters and chose not to file the proposed task. Second run: kept all eight. |
| 4. Checks | Stages the written files, runs `uv sync` per Python stack and `npm install` per TypeScript stack, then `./devctl check`. | First run: 13 steps passed, with `diff` and `evidence` pending. Second run: both installs exited 0 and 20 steps passed. |
| 5. Harness guardrails | Shows the guardrails and the merge guard. The Kit wires Claude Code, and seeds agy and Codex wiring without G5. | Doctor then printed an `ok` wiring line for each Harness. See [the guardrails guide](turn-on-the-guardrails-in-claude-code-agy-and-codex.md). |
| 6. Sandbox | Optional. After your yes for each domain, path and exclusion, writes uncommitted settings to `.claude/settings.local.json`. | First run: declined. Second run: accepted, with five domains, two write paths and `gh *` excluded. |
| 7. GitHub | Asks you to push `main` first, then applies three settings, each after a yes: the `rapid-ship` ruleset, branch deletion, workflow approval (public only). | First run: all three applied. Second run, a private repository on the Free plan: GitHub returned 403 for the ruleset; branch deletion applied. |
| 8. Agent identity | Explains the trade-offs and asks which applies: the Apps exist, you create them, or you opt out. It records each App. | First run: declined. Second run: opted in, with the two Apps that already existed. See [the identity guide](give-your-agents-their-own-github-identity.md). |
| 9. Mode | Explains that Walk is the seeded Mode, where you merge every pull request, and offers `rs-preflight` before you widen toward Flight. | Walk in both runs. See [Modes](../concepts/modes.md). |
| 10. Metrics | Shows the default Suggested thresholds in `.rapid-ship/metrics.toml`, records your values and offers the metrics Action. | Both runs kept the defaults and declined the Action. |
| 11. Optional skills | Offers `rs-contribute` once. | Both runs declined it. |
| 12. Doctor | Runs `./devctl doctor --skills`, which starts one headless Claude Code Session. | Both runs skipped it. |
| 13. Setup PR | Commits Setup, then gives you the terminal commands to push `rapid-ship/init` and open the pull request. You merge it. | Both runs ended with the owner's squash merge. |

Agent identity decides who runs the three GitHub writes of step 7. In the first run it was off, so the Session ran them with the owner's `gh` sign-in. With Agent identity on, the skill says that the guardrails deny these writes. It then gives you each exact command to run.

### 3. Read the Setup pull request

The Session ends the pull request body with an Evidence section. In the saved run it read as follows:

Expected result:

```text
## Evidence

- `./devctl check --base main --pr-body pr-body.md`: exit 0; all 15 steps passed, and `diff cap: 518 of 1,500 counted lines`
- `./devctl doctor --settings`: exit 0; `doctor: 5 ok, 0 missing, 0 unknown`
- `./devctl doctor`: exit 1; `doctor: 17 ok, 1 missing, 0 unknown`. The missing item is `.github/CODEOWNERS is not on main`, which this PR adds.
- `uv lock --check`: exit 0; `Resolved 24 packages in 3ms`
- `rapid-ship status`, run from the Kit commit that init used: exit 0; `120 managed files unchanged.`

Not covered: `./devctl doctor --skills` was not run, because it writes a temporary worktree outside the clone. The `devctl check` job has not run on GitHub yet; its first run is on this PR. No `hello` command exists, so nothing runs and no test exercises a program entry point.
```

The `doctor` line is the run before the merge. It reports 17 ok and one missing item, because `CODEOWNERS` reaches `main` only when this pull request merges. The `Not covered:` line names what the run skipped. [Write a PR's Evidence section](write-a-prs-evidence-section.md) explains the form.

### 4. Merge it and run doctor again

In Walk the owner merges every pull request. Merge the Setup pull request and update `main` as [Get started](../start/get-started.md#4-merge-the-setup-pr) shows. Then run doctor:

**Terminal**

```sh
./devctl doctor
```

Expected result:

```text
ok  guardrails  core.hooksPath: .githooks
ok  guardrails  Claude Code wiring: .claude/settings.json runs devctl hook claude pre-tool for Bash, Edit, Write, MultiEdit, NotebookEdit, Monitor
ok  guardrails  agy wiring: .agents/hooks.json runs devctl hook agy pre-tool for run_command, write_file, edit_file, and it denied a probe git push --force in deterministic direct/shell checks from root and .agents/
ok  guardrails  Codex wiring: .codex/hooks.json: runs devctl hook codex pre-tool for Bash, apply_patch, and it denied a probe git push --force; review and trust this definition and any changed hook in /hooks; user configuration and persisted trust are outside this check
ok  github  ruleset: an active ruleset on main has every setting rs-setup applies
ok  github  CODEOWNERS: .github/CODEOWNERS on main matches Walk, and GitHub reports no error on the lines doctor checks
ok  github  delete branch on merge: head branches are deleted after merge
ok  github  fork PR workflow approval: workflows from all outside contributors need approval
doctor: 18 ok, 0 missing, 0 unknown
```

The excerpt leaves out the toolchain lines, the other guardrail lines and the Kit files line. The command exits 0. The one missing item of the Evidence section now reads `ok`. `init` leaves `core.hooksPath` unset, and the first run's Session set it with `git config core.hooksPath .githooks`.

## What you have now

- `main` holds the Kit, three project documents and the settings that you chose.
- GitHub holds the settings that you approved, and `doctor` reads each one back.
- Each owner denial or restated request in the saved run became an open entry in `docs/corrections/` that travelled in the next pull request. The [ledger's README](https://github.com/proxy-hatch/rapid-ship/blob/main/docs/corrections/README.md) defines a Correction as a change that a human, a Reviewer or an incident required of an agent's work. It tells an agent to add an `open` entry when the owner corrects it in a Session.

## Your own project

| Example input | Yours |
| --- | --- |
| The three answers | What your project does, who uses it and how it runs |
| One Python stack at the root | The stacks that `init` recorded in `.rapid-ship/project.toml`, which `rs-setup` reads |
| No sandbox, Agent identity off | Your choice at steps 6 and 8, explained in the two guides linked above |
| A public repository | A private repository on the Free plan gets no ruleset, so the merge guard enforces agent merges there |
| Default metric limits | Your own values in `.rapid-ship/metrics.toml` |

For a repository that already has code, use [Add the Kit to an existing repository](add-the-kit-to-an-existing-repository.md).

## Recorded with

The [trial of 2026-12-10](../trials/2026-12-10-rs-setup-and-rs-health.md) recorded both runs and every output on this page.

Recorded with Kit 0.2.0 on 2026-12-10.

## Next

- [Get started](../start/get-started.md) walks the short path with one Python stack.
- [Set up a Python backend and a TypeScript frontend](set-up-a-python-backend-and-a-typescript-frontend.md) adds a second stack.
