---
title: Add the Kit to an existing repository
sidebar_position: 2
status: built
status_detail: plan 7
---

# Add the Kit to an existing repository

Vendor the Kit into a repository that has code, a git hook and a CI workflow, then merge the three pull requests that follow.

## Works with

Claude Code on macOS, in Walk, on one existing public Python repository. Agent identity is off at Setup and on after the third pull request. Not covered:

- a sandbox on an existing repository
- a TypeScript stack, or several stacks of one kind, in an existing repository
- a repository that an organisation owns
- a private repository on the Free plan, which [a new repository's guide](set-up-a-python-backend-and-a-typescript-frontend.md) records
- `rs-setup` in agy or Codex
- `rapid-ship app` before `[github]` records the Apps, which finds them by their keys or creates them in a browser

## Before you start

Meet the prerequisites in [Get started](../start/get-started.md#before-you-start).

`init` needs a clean work tree, and the default branch must already be on GitHub. You need admin rights, because step 7 merges with the ruleset's admin bypass. In Walk you merge every pull request yourself ([Modes](../concepts/modes.md)).

## The example

The example is a small public Python repository with a greeting command. A package sits at its root, and a nested tool package sits under `tools/`. A README, a git hook, a `.pre-commit-config.yaml` file and a `test` workflow already exist.

## Steps

### 1. Ask init for the stacks

Run `init` with no `--stack`. It writes nothing and lists the stack roots that it found.

**Terminal**

```sh
uvx --from git+https://github.com/proxy-hatch/rapid-ship@v1.0.0 rapid-ship init
```

Expected result:

```text
rapid-ship: init wrote nothing: confirm the stacks first. It found these stack roots:
  python in . (pyproject.toml)
  python in tools/<tool> (tools/<tool>/pyproject.toml)
Confirm them with the owner, or ask the owner for the stacks, then run init again with:
  --stack python --stack python=tools/<tool>
```

The command exits 2. The owner confirmed only `--stack python`, because the root `pyproject.toml` lists the nested package as a member of its uv workspace.

### 2. Vendor the Kit

Run `init` again with the stack that you confirmed. Replace `<you>` with your GitHub login.

**Terminal**

```sh
uvx --from git+https://github.com/proxy-hatch/rapid-ship@v1.0.0 rapid-ship init --stack python --owner <you>
```

Expected result:

```text
Vendored the python Kit 0.2.0 for <name> (package <package>).
Created:
  .agents/devctl
  .agents/hooks.json
…
  .rapid-ship/kit.lock
Skipped existing seeded files; rs-setup merges them:
  README.md
Committed the Kit as <sha> on rapid-ship/init, a new branch from main.
Already in this repository (rs-setup will help combine these with devctl check):
  .git/hooks/pre-commit
  .github/workflows/test.yml
  .pre-commit-config.yaml
  pyproject.toml
Next: open a pull request from rapid-ship/init. The rs-setup skill in your coding agent does it.
```

Each `…` stands for lines left out. The command exits 0. `init` never replaces a file: it skipped `README.md` and listed four existing files that `rs-setup` will help combine with `devctl check`.

### 3. Run rs-setup

Start Claude Code in the clone and invoke the skill by name.

**Your coding agent**

```text
/rs-setup
```

Expected result:

```text
…
doctor: 5 ok, 0 missing, 0 unknown
```

The agent's wording differs from run to run. The saved Session ran `./devctl doctor --settings` first and printed this line, after five `ok` lines. Its first full check then failed `map` for two missing guides and the two links to them. The Session wrote `src/AGENTS.md` and `tests/AGENTS.md`, linked them, and merged the Kit's sections of `AGENTS.md`, `ARCHITECTURE.md` and `README.md` into the project's own text. The README skeleton exists only in the Kit's source, so the Session merged its sections by hand.

### 4. Choose among the overlaps

The Session showed where the existing git hook, `.pre-commit-config.yaml` file and `test` workflow overlap the Kit, and it waited for the owner. The owner chose the Kit's hook and kept `.pre-commit-config.yaml`. The Session then ran `git config core.hooksPath .githooks` in that clone only.

`init` leaves `core.hooksPath` unset, and `./devctl doctor` reports the item until it is set ([doctor's items](../reference/devctl-doctor-and-as.md#items)). The `.pre-commit-config.yaml` file stays, unused. The project's `test` workflow stays beside `devctl check`.

### 5. Clear the failing checks

The first full check reported more than the missing guides. The table pairs each failure with what the Session did.

| Step | What it reported | What the Session did |
| --- | --- | --- |
| `format`, `lint`, `types`, `contracts`, `tests`, `audit` | `Nested workspaces are not supported` | Excluded the Kit's `tools/devctl` directory from the project's uv workspace. |
| `exceptions` | An existing `F403` suppression had no marker. | Added a `# rs-exception: EX-<n>` marker and an entry in `exceptions.toml`. |
| `dead-code` | `vulture` and `deptry` were missing, and `[tool.vulture] paths` was unset. | Added both tools and the setting, then marked the two findings: an unused function and an unused package. |
| `format` | The Kit's Markdown under `.agents` would be reformatted, because the project's quote style differs. | Excluded `.agents` from Ruff, with the owner's approval. |

Each entry gives the reason `Existed at Setup` and a date. [Record an exception](record-an-exception.md) explains the marker. Since the saved run, step 4 of `rs-setup` excludes `tools/devctl` from lint, type, test, dead-code and format scans, and `.agents` from format scans. The full check at the Setup commit then read as follows:

Expected result:

```text
passed         format
passed         lint
passed         map
passed         exceptions
passed         file-size
passed         kit
passed         types
blocked        contracts
    uv run --locked lint-imports exited 2
    error: Failed to spawn: lint-imports
      cause: No such file or directory (os error 2)
passed         dead-code
passed         tests
passed         audit
passed         secrets
passed         workflows
passed         diff
…
    diff cap: 245 of 1,500 counted lines
not applicable evidence
    not a pull request
```

The command exits 2. The `…` stands for the `protected:` lines, which list the Protected files in the diff. `contracts` stays blocked, because import-linter is not installed yet, and a blocked step is not a pass. The Session added none of step 8's guardrail settings, so `contracts` waits for that step.

### 6. Probe the skills

The owner said "Run it" when the Session offered the skills probe. `./devctl doctor --skills` starts one headless Claude Code Session.

**Terminal**

```sh
./devctl doctor --skills
```

Expected result:

```text
…
missing  guardrails  Python guardrail settings: ruff: select lacks PGH, ERA, T20, S, TID, PTH, DTZ, C90, TD, BLE, ANN401; ruff: relative imports are not banned; mypy: strict is not true; mypy: warn_unreachable is not true; mypy: enable_error_code lacks ignore-without-code, redundant-expr, truthy-bool; import-linter: no layers contract; import-linter: no forbidden contract; pytest: addopts lacks --strict-markers; pytest: addopts lacks --strict-config; pytest: xfail_strict is not true; pytest: filterwarnings lacks error; dev dependencies lack import-linter
…
missing  github  CODEOWNERS: .github/CODEOWNERS is not on main
…
doctor: 17 ok, 2 missing, 0 unknown
```

The command exits 1. Each `…` stands for `ok` lines, 17 in all. The tool-settings pull request adds the missing guardrail settings, and the Setup pull request adds `CODEOWNERS`.

### 7. Merge the Setup pull request

The Session asked the owner to push `rapid-ship/init` and open the pull request from a terminal, because the branch carries workflow files. The `devctl check` job failed only at `contracts`, and the project's `test` workflow passed. GitHub reported the merge state as `BLOCKED`, because the ruleset that Setup applied after the owner's yes requires `devctl check`.

The first Setup pull request of an existing project can fail its own check, as this one did. Read the failed job before you bypass it. The owner merged with the ruleset's admin bypass, whose mode is `pull_request`:

**Terminal**

```sh
gh pr merge <number> --squash --admin --match-head-commit <sha>
```

Expected result:

```text
Not covered: no recorded output
```

Run it yourself, because the guardrails deny `--admin` to an agent. The push run of `devctl check` on `main` stayed red until the tool-settings pull request merged.

### 8. Merge the tool-settings pull request

The tool-settings pull request is separate from Setup. It adds the Python guardrail settings that the project lacked and touches the Protected set, so the owner merges it. The Session offered the settings that doctor listed as lacking, and left out two stylistic ones: line length and quote style.

The Session reported one `print` call and seven `assert` statements in tests, and no finding in any other family. The owner took its recommendation: fix the `print` call, ignore the `assert` rule under the tests, and add two import-linter contracts.

GitHub's view of the pull request before the merge read as follows:

Expected result:

```text
{"headRefOid":"<sha>","mergeStateStatus":"CLEAN","mergeable":"MERGEABLE"}
```

The `devctl check` job and the `test` workflow passed, so the owner merged without the bypass. Doctor on `main` then ended with this line, after 18 `ok` lines, and exited 0:

Expected result:

```text
…
doctor: 18 ok, 0 missing, 0 unknown
```

### 9. Turn on Agent identity

A third pull request turned on Agent identity. The ruleset was already live, so a fresh Session read the GitHub settings first and wrote nothing. The owner already had both Apps, so the Session recorded their IDs and slugs under `[github]`. That edit is in the Protected set, and the hook asked the owner to approve it.

The Session then ran `rapid-ship app --repository <owner>/<name>`, which created nothing:

Expected result:

```text
Worker App: ID <id> (<worker-slug>)
  worker_app_id = <id>
  worker_app_slug = "<worker-slug>"
  Install on <owner>/<name>: <install-url>
Reviewer App: ID <id> (<reviewer-slug>)
  reviewer_app_id = <id>
  reviewer_app_slug = "<reviewer-slug>"
  Install on <owner>/<name>: <install-url>
Both Apps are recorded; ./devctl doctor confirms each installation.
```

After 18 `ok` lines, doctor printed four new Agent identity items:

Expected result:

```text
…
ok  agent identity  Worker App installation: <worker-slug> is installed on <owner>/<name> with exactly the Worker App's permissions
ok  agent identity  Reviewer App installation: <reviewer-slug> is installed on <owner>/<name> with exactly the Reviewer App's permissions
ok  agent identity  Worker App key: Keychain item found; token minted (changes nothing in the repository)
ok  agent identity  Reviewer App key: Keychain item found; token minted (changes nothing in the repository)
doctor: 22 ok, 0 missing, 0 unknown
```

The owner pushed the branch, opened the pull request and merged it without the bypass, after `devctl check` and `test` passed. A rerun of the GitHub step after Setup needs its own Protected pull request. [Give your agents their own GitHub identity](give-your-agents-their-own-github-identity.md) covers the Apps.

## What you have now

- Three merged pull requests: Setup, the tool settings and Agent identity.
- A doctor that prints `doctor: 22 ok, 0 missing, 0 unknown`.
- The Kit's `devctl check` on each pull request, beside the project's own `test` workflow.
- Three Setup exceptions in `.rapid-ship/exceptions.toml`, which [the audit guide](audit-a-repository-with-rs-health.md) proposes to clear.

## Your own project

| Example input | Yours |
| --- | --- |
| A root package and a nested package in its uv workspace | Confirm your own stack roots with `--stack NAME[=DIRECTORY]`. NAME is `python`, `typescript` or `agnostic`, and `agnostic` stands alone. |
| A git hook, a `.pre-commit-config.yaml` file and a `test` workflow | The Session shows your overlaps, and you decide which hook runs. |
| One suppression and two dead-code findings | Your own findings, each marked at Setup. |
| The guardrail settings that doctor lists as lacking | The settings that your project lacks. The Session offers them, you pick, and it leaves stylistic differences out. |

[`init`](../reference/rapid-ship-cli.md#init) lists every option, and [Stacks](../concepts/stacks.md) defines a stack.

## Recorded with

The [trial of 2026-12-10](../trials/2026-12-10-rs-setup-and-rs-health.md) recorded the outputs on this page. The Session ran in Claude Code's manual permission mode. Account, repository and App names in the output are replaced with placeholders. The saved run used a checkout, not the tag, so its `init` line names Kit 0.2.0.

Recorded with Kit 0.2.0 on 2026-12-10.

## Next

- [Audit a repository with rs-health](audit-a-repository-with-rs-health.md) turns the findings of this repository into tasks.
- [Record an exception](record-an-exception.md) shows the marker that Setup added three times.
