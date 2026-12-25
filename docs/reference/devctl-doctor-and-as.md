---
title: devctl doctor and devctl as
sidebar_position: 3
status: built
status_detail: plans 2 to 6
---

# devctl doctor and devctl as

`devctl doctor` reports what a machine, a repository and its GitHub settings lack. `devctl as` runs `git push` and `gh` as one of the two Apps of [Agent identity](../concepts/agent-identity.md) ([Spec 1, section 6](../superpowers/specs/2026-10-14-kit-and-setup-design.md#6-other-devctl-commands)).

The runs on this page use a new Python project from `rapid-ship init --stack python --owner example-owner`. Agent identity is off unless a run says otherwise. No run needs `uv.lock`. CODEOWNERS lists 31 Protected paths for a Python project made with `--owner`, and 0 without it.

## devctl doctor

```text
./devctl doctor [-h] [--skills | --settings]
```

| Option | Default | Effect |
| --- | --- | --- |
| `-h`, `--help` | Off | Print the help text and exit 0 |
| `--settings` | Off | Check only git, the settings files and the Claude Code, agy and Codex wiring. It asks GitHub nothing |
| `--skills` | Off | Also start one headless Claude Code Session in a temporary worktree at `HEAD`, and compare the skills it loads; spends a little quota |

The options exclude each other. With neither, doctor checks every item except the skills. Each Session runs `--settings` first, unless it runs the full doctor.

| Exit code | Meaning |
| --- | --- |
| 0 | Every item is `ok` |
| 1 | An item is `missing`, and none is `unknown` |
| 2 | An item is `unknown`, or doctor could not start |

Each item prints as `<answer>  <area>  <item>: <detail>`. `missing` means it is absent or differs from what the Kit expects, and the detail says how. `unknown` means doctor could not check it, for example because a file is unreadable or a GitHub read failed. The last line, `doctor: <n> ok, <n> missing, <n> unknown`, counts the items by answer.

A full run prints `devctl: <reason>`, no items, and exits 2 when `.rapid-ship/project.toml` is unreadable or invalid. `--settings` reports the same fault as an `unknown` item ([Settings files](settings-files.md)).

### Items

Items in `toolchain`, `guardrails` and `kit` read local files and run local tools ([Spec 1, devctl doctor](../superpowers/specs/2026-10-14-kit-and-setup-design.md#devctl-doctor)). The `github` items read GitHub with your `gh` sign-in, as `GET` only; without `[github] repository` the area is one `missing` item, `repository`. The `agent identity` items exist only while `[github]` records both Apps.

| Area | Item | `ok` when |
| --- | --- | --- |
| toolchain | `git` | Version 2.31 or later |
| | `uv`, `gh` | On `PATH` |
| | `gh sign-in` | `gh auth status` exits 0 |
| | `gitleaks` | Version 8.30.1, the one `check` pins |
| | `node` | With a TypeScript stack, on `PATH`, in the major version that each stack's `engines.node` names, at least its minimum |
| | `npm` | With a TypeScript stack, `npm --version` prints a version |
| guardrails | `settings` | `project.toml` and `exceptions.toml` load, CODEOWNERS exists, and the detail names `protected_edits` and its value |
| | `core.hooksPath` | It is `.githooks`, which the pre-commit hook needs |
| | `CI workflow` | `devctl-check.yml` is tracked and has a job named `devctl check` |
| | `Claude Code wiring` | `.claude/settings.json` is tracked and valid, keeps hooks on, and runs `devctl hook claude pre-tool` for `Bash`, `Edit`, `Write`, `MultiEdit`, `NotebookEdit` and `Monitor` |
| | `agy wiring` | `.agents/hooks.json` runs `devctl hook agy pre-tool` for `run_command`, `write_file` and `edit_file`, and the launcher denies a probe `git push --force` |
| | `Codex wiring` | `.codex/hooks.json` is tracked and valid, runs `devctl hook codex pre-tool` for `Bash` and `apply_patch`, and denies a probe `git push --force` |
| | `Python guardrail settings` | Each Python stack's `pyproject.toml` meets the Python guardrail floor |
| | `TypeScript guardrail settings` | Each TypeScript stack's `tsconfig.json`, ESLint rules, `package.json`, `package-lock.json` and `knip.jsonc` meet the [TypeScript guardrail floor](../superpowers/specs/2026-10-14-kit-and-setup-design.md#typescript-guardrail-settings). `unknown` before `npm install` |
| | `tools/devctl exclusions` | `tools/devctl` is left out of the project's Ruff, mypy, vulture, deptry, pytest and uv workspace |
| kit | `Kit files` | `kit.lock` is readable and no managed file is missing |
| github | `ruleset` | An active default-branch ruleset has every setting `rs-setup` applies |
| | `CODEOWNERS` | `.github/CODEOWNERS` on the default branch matches the Mode and names `[github] code_owner`, and GitHub reports no error on its lines |
| | `delete branch on merge` | It is on |
| | `fork PR workflow approval` | A public repository requires approval for all outside contributors. A private one is `ok` |
| agent identity | `Worker App installation`, `Reviewer App installation` | The App is installed here with exactly its role's permissions and the slug that `[github]` records |
| | `Worker App key`, `Reviewer App key` | The Keychain item exists and mints a token |
| skills | `skills (claude)` | With `--skills`: `claude` is on `PATH`, and a headless Session lists every repository skill. User-invoked skills are not checked |

A guardrail settings item ends with its stack's directory, as in `TypeScript guardrail settings (frontend)`, except for one stack at the root.

On a GitHub Free private repository, `ruleset` is always `missing`: `rulesets need a public repository or a paid GitHub plan (GitHub returned 403)`. The merge guard is the enforcement there.

Without `claude` on `PATH`, `--skills` reports one `missing` item named `skills`.

`Claude Code wiring` is `missing` when `disableAllHooks` is `true`. It ignores a hook that runs in the background (`async` or `asyncRewake`), has an `if` condition, or sets a `timeout` below 360 seconds ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#devctl-doctor)). `agy wiring` is `missing` without a `timeout` of at least 360 seconds.

[`Codex wiring`](../superpowers/specs/2026-10-14-kit-and-setup-design.md#devctl-doctor) ignores a handler on the three conditions above, and on `enabled` false, `disabled` true or `disableAllHooks` true. An unset `timeout` counts as 600. The command must be the seeded one. A non-zero exit or a missing `G2` deny is `missing`; a probe that cannot start or times out is `unknown`. Persisted trust and user configuration are outside the check.

No wiring item shows that a live Session runs the hook. Headless Claude Code Sessions ran `doctor --settings` in the [hello-rapid-ship trial](../trials/2026-10-26-hello-rapid-ship.md), with Kit 0.2.0 on 2026-10-26. An agy Session in CLI mode ran it on 2026-10-28 ([agy hook trial](../trials/2026-10-28-agy-hook-outside-repository.md#live-cli-mode-acceptance)). Not covered: agy's ACP mode, and any Codex Session.

In a new project:

**Terminal**

```sh
./devctl doctor --settings
```

Expected result:

```text
ok  toolchain  git: 2.39.5
ok  guardrails  settings: .rapid-ship/project.toml and .rapid-ship/exceptions.toml are valid; CODEOWNERS lists 31 Protected paths; devctl hook asks the owner before an agent edits a Protected path, in each Harness whose wiring has that ask ([escalation] protected_edits = true)
ok  guardrails  Claude Code wiring: .claude/settings.json runs devctl hook claude pre-tool for Bash, Edit, Write, MultiEdit, NotebookEdit, Monitor
ok  guardrails  agy wiring: .agents/hooks.json runs devctl hook agy pre-tool for run_command, write_file, edit_file, and it denied a probe git push --force in deterministic direct/shell checks from root and .agents/
ok  guardrails  Codex wiring: .codex/hooks.json: runs devctl hook codex pre-tool for Bash, apply_patch, and it denied a probe git push --force; review and trust this definition and any changed hook in /hooks; user configuration and persisted trust are outside this check
doctor: 5 ok, 0 missing, 0 unknown
```

The command exits 0. With `.claude/settings.json` replaced by `{}`:

**Terminal**

```sh
./devctl doctor --settings
```

Expected result:

```text
ok  toolchain  git: 2.39.5
ok  guardrails  settings: .rapid-ship/project.toml and .rapid-ship/exceptions.toml are valid; CODEOWNERS lists 31 Protected paths; devctl hook asks the owner before an agent edits a Protected path, in each Harness whose wiring has that ask ([escalation] protected_edits = true)
missing  guardrails  Claude Code wiring: .claude/settings.json: no PreToolUse hook runs devctl hook claude pre-tool for Bash, Edit, Write, MultiEdit, NotebookEdit, Monitor
ok  guardrails  agy wiring: .agents/hooks.json runs devctl hook agy pre-tool for run_command, write_file, edit_file, and it denied a probe git push --force in deterministic direct/shell checks from root and .agents/
ok  guardrails  Codex wiring: .codex/hooks.json: runs devctl hook codex pre-tool for Bash, apply_patch, and it denied a probe git push --force; review and trust this definition and any changed hook in /hooks; user configuration and persisted trust are outside this check
doctor: 4 ok, 1 missing, 0 unknown
```

The command exits 1. Outside a Git work tree, doctor stops before it checks any item:

**Terminal**

```sh
(cd ~/not-a-repo && ~/work/my-project/devctl doctor --settings)
```

Expected result:

```text
devctl: git rev-parse: fatal: not a git repository (or any of the parent directories): .git
```

The command exits 2 and prints this line to stderr.

Recorded with Kit 0.2.0 on 2026-11-15.

No full run was made for this page, because it asks GitHub. The [organisation trial](../trials/2026-10-26-organisation-trial.md#step-10-doctor-with-a-team-as-the-code-owner) recorded one on the agnostic stack, in Walk, with a team as code owner and Agent identity on. Paths, names and IDs are placeholders:

**Terminal**

```sh
./devctl doctor
```

Expected result:

```text
ok  toolchain  git: 2.39.5
ok  guardrails  settings: .rapid-ship/project.toml and .rapid-ship/exceptions.toml are valid; CODEOWNERS lists 0 Protected paths
ok  toolchain  uv: <path>/uv
ok  toolchain  gh: <path>/gh
ok  toolchain  gh sign-in: gh auth status exited 0
ok  toolchain  gitleaks: 8.30.1
ok  guardrails  core.hooksPath: .githooks
ok  guardrails  CI workflow: .github/workflows/devctl-check.yml has a job named devctl check
ok  guardrails  Harness wiring: .claude/settings.json runs devctl hook claude pre-tool for Bash, Edit, Write, MultiEdit, NotebookEdit, Monitor
ok  guardrails  tools/devctl exclusions: no pyproject.toml, so no uv workspace
ok  kit  Kit files: Kit 0.2.0: 45 unchanged, 0 modified, 0 excluded; run uvx --from git+https://github.com/proxy-hatch/rapid-ship@v0.2.0 rapid-ship status to see template updates
ok  github  ruleset: an active ruleset on main has every setting rs-setup applies
ok  github  CODEOWNERS: .github/CODEOWNERS on main matches Walk
ok  github  delete branch on merge: head branches are deleted after merge
ok  github  fork PR workflow approval: workflows from all outside contributors need approval
ok  agent identity  Worker App installation: example-org-rs-worker is installed on example-org/my-project with exactly the worker App's permissions
ok  agent identity  Reviewer App installation: example-org-rs-reviewer is installed on example-org/my-project with exactly the reviewer App's permissions
ok  agent identity  Worker App key: Keychain item found; token minted (changes nothing in the repository)
ok  agent identity  Reviewer App key: Keychain item found; token minted (changes nothing in the repository)
doctor: 19 ok, 0 missing, 0 unknown
```

The command exited 0. At least four things differ from the current output of 21 items:

- The Claude Code item is named `Claude Code wiring`.
- Two new items, `agy wiring` and `Codex wiring`, follow it.
- The `Kit files` item counts 120 unchanged files, not 45.
- The `settings` item gains:

```text
devctl hook asks the owner before an agent edits a Protected path, in each Harness whose wiring has that ask ([escalation] protected_edits = true)
```

Recorded with Kit 0.2.0 on 2026-10-26.

The [agent identity trial](../trials/2026-10-21-agent-identity.md#step-13-in-the-rerun-doctor---skills-live) ran `--skills` in a Flight repository with Agent identity on, using Claude Code 2.1.304. This is its skills item and last line:

**Terminal**

```sh
./devctl doctor --skills
```

Expected result:

```text
ok  skills  skills (claude): 1 repository skills seen; outside the repository: [93 names]; not checked, user-invoked: trial-release
doctor: 16 ok, 2 missing, 0 unknown
```

The command exited 1: two other items were missing.

Recorded with Kit 0.1.0 on 2026-10-21.

In the [rs-setup trial](../trials/2026-12-10-rs-setup-and-rs-health.md), `--skills` printed `doctor: 17 ok, 2 missing, 0 unknown` (Kit 0.2.0, 2026-12-10).

## devctl as

```text
./devctl as [-h] {worker,reviewer} {push,gh} ...
./devctl as worker push
./devctl as worker gh <gh arguments>
./devctl as reviewer gh <gh arguments>
```

| Argument | Choices | Effect |
| --- | --- | --- |
| `-h`, `--help` | None | Print the help text and exit 0 |
| role | `worker`, `reviewer` | The App to act as |
| action | `push`, `gh` | The tool to run as that App |
| arguments | None | `gh`'s arguments. `push` takes none |

| Command | What it runs | Refused when |
| --- | --- | --- |
| `push` | `git push` of the current branch to the branch of the same name, as the Worker App. It never forces | The role is `reviewer`, any argument follows, `HEAD` is detached, or the branch is the default branch |
| `gh` | `gh` with your arguments, as the role's App | The first argument is not `pr`, `issue` or `api`, or `gh pr merge` carries `--admin` |

With Agent identity on, each run mints its own token and keeps it in memory ([Spec 1, Agent identity and devctl as](../superpowers/specs/2026-10-14-kit-and-setup-design.md#agent-identity-and-devctl-as)). It reads the App's private key from the macOS Keychain item `rapid-ship/<role>-app/<App ID>` and signs a short-lived JWT. It exchanges the JWT for an installation token. The token covers this one repository and the role's permissions. `gh` gets it only as `GH_TOKEN`, with `GH_REPO`. `git push` gets it only through a `GIT_ASKPASS` helper, with credential helpers and repository hooks off for that command. devctl writes no key or token to disk or a command line, and hides the token in the output it relays.

Exit 1: devctl refuses, before it mints a token wherever it can. The message starts `devctl as: refused:`. Exit 2: Agent identity is off, no token can be minted, or an argument is invalid. Exit 2 also covers a `gh` or `git` that could not start or printed over 1 MiB. A timeout also exits 2: `gh` after 600 seconds, `git push` after 300. Otherwise it returns the code of `gh` or `git`, so exit 1 can also come from `gh` or `git`.

When GitHub refuses an App's push of a workflow change, `push` also prints one line after `git`'s output. The exit code stays that of `git`. The line reads:

```text
devctl: neither App may push its own change under .github/workflows/; that change is in the Protected set, so the owner pushes it under their own sign-in
```

While Agent identity is off, `devctl as` exits 2 and does nothing else:

**Terminal**

```sh
./devctl as worker push
```

Expected result:

```text
devctl: Agent identity is off: .rapid-ship/project.toml records no Apps. Push and open pull requests under your own sign-in, or turn Agent identity on with rs-setup: run rapid-ship app, install both Apps, and record each App's ID and slug under [github]
```

The command exits 2.

The next runs record two placeholder Apps. Run them in a scratch project, because `.rapid-ship/project.toml` is Protected. Write five values under `[github]`: `repository`, and the ID and slug of each App:

```toml
[github]
repository = "example-owner/my-project"
worker_app_id = 111111
worker_app_slug = "example-owner-rs-worker"
reviewer_app_id = 222222
reviewer_app_slug = "example-owner-rs-reviewer"
```

Without `repository`, `devctl as` exits 2 with `Apps are recorded but repository is not; set repository = "owner/name"`. With the Apps recorded and no key in the Keychain, devctl refuses before it contacts GitHub:

**Terminal**

```sh
./devctl as worker gh auth status
```

Expected result:

```text
devctl as: refused: gh auth is not allowed; devctl as runs only gh pr, gh issue and gh api
```

The command exits 1. Four more commands were refused, each with exit 1. They were `./devctl as worker gh`, `./devctl as reviewer push`, `./devctl as worker push extra` and a push on a detached `HEAD`:

```text
devctl as: refused: gh with no command is not allowed; devctl as runs only gh pr, gh issue and gh api
devctl as: refused: only the Worker App pushes; run ./devctl as worker push
devctl as: refused: push takes no arguments and never forces; got extra
devctl as: refused: HEAD is detached; switch to the branch to push
```

The last run reads the macOS Keychain, so it needs macOS. It runs on a branch, with no Keychain item for the placeholder Worker App:

**Terminal**

```sh
./devctl as worker push
```

Expected result:

```text
devctl: Keychain item rapid-ship/worker-app/111111 not found; in the App's settings on GitHub, open Credentials, then Key pairs, and click New key to generate a private key; then run uvx --from git+https://github.com/proxy-hatch/rapid-ship@v0.2.0 rapid-ship app --import-key worker with the key on stdin
```

The command exits 2.

Recorded with Kit 0.2.0 on 2026-11-13.

A successful run needs a real App and key, so none ran for this page. In the [hello-rapid-ship trial](../trials/2026-10-26-hello-rapid-ship.md#the-worker), a headless Claude Code Session acted as the Worker with Agent identity on. `./devctl as worker push` printed `* [new branch]      hello-command -> hello-command`, and `./devctl as worker gh pr create` printed the pull request's URL, `https://github.com/example-owner/my-project/pull/2`. Names are placeholders.

Recorded with Kit 0.2.0 on 2026-10-26.

The [agent identity trial](../trials/2026-10-21-agent-identity.md#step-10-walk-with-agent-identity) recorded exit 0 for `push`, `gh pr create` and `reviewer gh pr review --approve`. It recorded exit 1 for `gh pr merge --admin`, with `devctl as: refused: gh pr merge --admin is not allowed; merge through the ruleset`.

Recorded with Kit 0.1.0 on 2026-10-21.

## Not covered

- More than one TypeScript stack. The [trial of 2026-12-10](../trials/2026-12-10-typescript-and-stacks.md#results) ran doctor in a new private repository before Setup ended: `doctor: 17 ok, 4 missing, 0 unknown`. Node.js 24.19.0, npm 11.17.0 and both guardrail settings were `ok`. The `missing` items were `core.hooksPath`, `ruleset`, `CODEOWNERS` and `delete branch on merge`.
- The default-branch refusal, the workflow-push refusal, the timeouts and the 1 MiB limit. They come from the code. The default-branch refusal reads `<branch> is the default branch; push a task branch and open a pull request`.

## Next

See [devctl check](devctl-check.md).
