---
title: rapid-ship CLI
sidebar_position: 1
status: built
status_detail: plans 2 to 6
---

# rapid-ship CLI

`rapid-ship` vendors the Kit into a repository, compares it with its lock and updates it ([Spec 1, section 3](../superpowers/specs/2026-10-14-kit-and-setup-design.md#3-the-rapid-ship-cli)).

## Synopsis

Run it with `uvx --from git+https://github.com/proxy-hatch/rapid-ship@v<version> rapid-ship <command>`. The examples write `rapid-ship`.

```text
rapid-ship [-h] [--version] <command> ...
```

`-h`, `--help` prints the help text and exits 0. `--version` prints `rapid-ship <version>`, the Kit version, and exits 0. A command is required.

| Exit code | Meaning |
| --- | --- |
| 0 | The command finished |
| 1 | A refusal: the repository's state or your account blocks the command, or `status --strict` found a difference |
| 2 | The command could not run, or an argument is invalid |

## init

`init` vendors the Kit at the top of the work tree and commits it on the branch `rapid-ship/init`.

```text
rapid-ship init [-h] [--stack NAME[=DIRECTORY]]... [--owner OWNER] [--repository REPOSITORY] [--name NAME] [--package PACKAGE]
```

| Option | Default | Effect |
| --- | --- | --- |
| `-h`, `--help` | Off | Print the help text and exit 0 |
| `--stack NAME[=DIRECTORY]` | None. `init` proposes stacks, writes nothing and exits 2 | `python`, `typescript` or `agnostic`, in `DIRECTORY` (default: the root). Repeat it per stack. `agnostic` stands alone |
| `--owner OWNER` | None | Your GitHub login, for CODEOWNERS and `[github] code_owner`: letters and digits with single hyphens between, at most 39 characters |
| `--repository REPOSITORY` | The `origin` remote's name, if it is on github.com | `[github] repository`, written `owner/name` |
| `--name NAME` | The GitHub repository name, else the main checkout's directory name | The project name: letters, digits, `.`, `_` and `-`, starting and ending with a letter or digit |
| `--package PACKAGE` | The root `pyproject.toml`'s `[project]` name, else the project name, as an import name: lowercase, each run of `-`, `_` and `.` made `_` | A valid Python identifier that is not a keyword. `init` checks it for every stack, `agnostic` and `typescript` too |

In `--repository`, the owner is letters and digits with single hyphens between, of any length. The name is letters, digits, `.`, `_` and `-`, but not `.` or `..`.

- It commits the Kit files and the lock as `chore: vendor the rapid-ship Kit <version>`. A repository with no commits first gets an empty commit.
- It never replaces a file. It skips and lists an existing seeded file. An existing managed Kit file is a conflict, and `init` writes nothing.
- It writes a stack's skeleton and starter Patterns only where its directory has no `pyproject.toml` (Python) or `package.json` (TypeScript).
- A new TypeScript stack has no `package-lock.json`: its owner runs `npm install` there and commits the lock.
- It runs no Git hook. If a step fails, it undoes its writes and returns to the starting branch.

Exit 1: the work tree has changes, the lock or the branch exists, or a managed Kit file is in the way. Git ignoring a Kit path also exits 1, because Git could not commit the file. Exit 2: `--stack` is missing or invalid, an option value is invalid, or Git failed.

On success `init` exits 0. Besides the `Vendored`, `Created:` and `Committed` lines, it prints these lines when they apply:

| Line | Appears when |
| --- | --- |
| `Skipped existing seeded files; rs-setup merges them:` | A seeded file already exists. Its path follows |
| `CODEOWNERS has no owner line and [github] code_owner is empty; rs-setup writes both.` | You gave no `--owner` |
| `The repository had no commits, so init made an empty first commit, <commit>, on <branch>.` | The repository had no commits. It prints before the `Committed` line |
| `Already in this repository (rs-setup will help combine these with devctl check):` | The repository holds tool settings, hooks or workflows. Their paths follow |
| `Next: push <branch> from your own terminal, ...` | The repository had no commits. The example shows the whole line. It replaces the next line |
| `Next: open a pull request from rapid-ship/init. The rs-setup skill in your coding agent does it.` | The repository already had a commit |

The example runs in a new, empty repository on `main`.

**Terminal**

```sh
rapid-ship init --stack python --owner example-owner --repository example-owner/my-project --name my-project
```

Expected result, shortened to 4 of the 156 created paths:

```text
Vendored the python Kit 1.0.0 for my-project (package my_project).
Created:
  .agents/devctl
  .agents/hooks.json
  ...
  .codex/hooks.json
  ...
  .rapid-ship/kit.lock
The repository had no commits, so init made an empty first commit, 40da623c18dc, on main.
Committed the Kit as a39405d96ad5 on rapid-ship/init, a new branch from main.
Next: push main from your own terminal, because the Kit's guardrails deny an agent's push to the default branch; then open a pull request from rapid-ship/init. The rs-setup skill in your coding agent does that.
```

The command exits 0. Without `--stack`, where the only stack root is `backend/`:

**Terminal**

```sh
rapid-ship init
```

Expected result:

```text
rapid-ship: init wrote nothing: confirm the stacks first. It found these stack roots:
  python in backend (backend/pyproject.toml)
Confirm them with the owner, or ask the owner for the stacks, then run init again with:
  --stack python=backend
```

The command exits 2 and writes nothing. A name that is no stack is refused:

**Terminal**

```sh
rapid-ship init --stack go --owner example-owner --repository example-owner/my-project --name my-project
```

Expected result:

```text
usage: rapid-ship init [-h] [--stack NAME[=DIRECTORY]] [--owner OWNER]
                       [--repository REPOSITORY] [--name NAME]
                       [--package PACKAGE]
rapid-ship init: error: argument --stack: --stack go: the stack is python or typescript or agnostic
```

The command exits 2. More refusals from real runs; `...` marks a cut:

```text
exit 1  rapid-ship: the work tree has changes, so init wrote nothing. ...
exit 1  rapid-ship: .rapid-ship/kit.lock exists; use rapid-ship status or rapid-ship sync
exit 1  rapid-ship init wrote nothing. These Kit files conflict with the repository: ...
exit 2  rapid-ship: init wrote nothing: it found no stack root, a directory with pyproject.toml (python) or with package.json and tsconfig.json (typescript). ...
exit 2  rapid-ship: the agnostic stack stands alone; remove the other --stack options
exit 2  rapid-ship: --stack python=backend is given twice
exit 2  rapid-ship: python and typescript both write .gitignore; give one stack its own directory
exit 2  rapid-ship: owner '@bad' is not a GitHub login; check --owner
exit 2  rapid-ship: repository 'my-project' is not owner/name; check --repository
exit 2  rapid-ship: project name '!!' is not a valid project name; check --name
exit 2  rapid-ship: package '1abc' is not a Python package name; --package takes the package directory's name, not a path.
```

A Kit path that Git ignores appears in the conflict list as `.rapid-ship/kit.lock: ignored by git, so it could not be committed`.

Recorded with Kit 1.0.0 on 2026-12-13.

## status

`status` compares the repository with `.rapid-ship/kit.lock` and the installed templates ([Spec 1, rapid-ship status](../superpowers/specs/2026-10-14-kit-and-setup-design.md#rapid-ship-status)). It changes nothing.

```text
rapid-ship status [-h] [--strict] [--json]
```

| Option | Default | Effect |
| --- | --- | --- |
| `-h`, `--help` | Off | Print the help text and exit 0 |
| `--strict` | Off | Exit 1 unless every non-excluded managed file is unchanged and current |
| `--json` | Off | Print JSON with the keys `kit_version`, `installed_version`, `stacks`, `files`, `outdated`, `not_installed` and `strict_ok` |

| State | Meaning |
| --- | --- |
| `unchanged` | A managed file matches its locked hash. Counted, not listed |
| `modified` | A managed file differs from its locked hash |
| `missing` | A managed file is gone |
| `template updated` | A seeded file's template changed. The file is not compared |
| `excluded` | The path is under `[kit] exclude` |
| `outdated` | A managed lock entry that no installed template matches |
| `not installed` | A managed template that the lock lacks |

Exit 0: `status` printed its report, even when files differ. Exit 1: `--strict` found a difference, or the directory is outside a Git work tree. Exit 2: the lock is missing or unreadable.

In a scratch copy, edit one managed file and delete another:

**Terminal**

```sh
printf '# local note\n' >> .githooks/pre-commit
rm .agents/skills/rs-pr/CREDITS.md
rapid-ship status --strict
```

Expected result:

```text
Kit 1.0.0 (installed rapid-ship 1.0.0), stack python
missing           .agents/skills/rs-pr/CREDITS.md
modified          .githooks/pre-commit
The next rapid-ship sync makes each modified or missing file the project's own and stops its updates. To keep the Kit's version, run rapid-ship sync --revert <path>.
118 managed files unchanged.
```

The command exits 1; without `--strict` it printed the same report and exited 0.

Recorded with Kit 1.0.0 on 2026-12-13.

## sync

`sync` brings the vendored Kit to the installed templates ([Spec 1, rapid-ship sync](../superpowers/specs/2026-10-14-kit-and-setup-design.md#rapid-ship-sync)).

```text
rapid-ship sync [-h] [--in-place] [--revert PATH]...
```

| Option | Default | Effect |
| --- | --- | --- |
| `-h`, `--help` | Off | Print the help text and exit 0 |
| `--in-place` | Off | Write the work tree only: no branch, commit or pull request. It accepts uncommitted work |
| `--revert PATH` | None | Write the current template over a Kit file and manage it again. Repeat it per path, as `status` prints it |

- It replaces unchanged managed files with new templates, adds new ones and deletes dropped ones.
- A managed file that you edited or deleted becomes yours: `sync` leaves it and records it as seeded. It never changes your files.
- Without `--in-place` it needs a clean work tree, commits on `rapid-ship/kit-sync-<version>`, pushes to `origin` and opens a pull request with `gh`. It runs no Git hook.

Exit 1 without `--in-place`: the work tree has changes, `HEAD` is detached or the sync branch exists. Exit 1 in both forms: a `--revert` path is refused, or a new Kit file meets a different file the lock does not list. Exit 2: the lock is missing or unreadable, or a write, push or `gh` call failed. A conflict does not stop the other changes: `sync` still writes them.

`sync` prints these lines in this order, with a list of paths after each line that ends in a colon. A `Conflict:` line makes the run exit 1. The Exit column is the code without one.

| Line | Appears when | Exit |
| --- | --- | --- |
| `Kit is current; nothing to sync.` | Nothing changed and no conflict | 0 |
| `Replaced with the new template:` | An unedited managed file differs from its new template | 0 |
| `Reverted to the Kit's template; sync updates them again:` | `--revert` named an edited or deleted Kit file | 0 |
| `Already equal to the new template; only the lock changed:` | A managed file already equals its new template | 0 |
| `Added:` | A new template has no file in the work tree | 0 |
| `Deleted, because the Kit dropped them:` | The Kit dropped an unedited managed file | 0 |
| `Now the project's own, because it edited or deleted them; sync no longer updates them:` | You edited or deleted a managed file | 0 |
| `Seeded files whose template changed; sync did not change them:` | The template of a project-owned file changed | 0 |
| `New seeded templates where the project already has a file; sync recorded them and kept the files:` | The Kit now seeds a path where a file already exists | 0 |
| `To give one back to the Kit, run rapid-ship sync --revert <path>.` | The `Now the project's own` list printed | 0 |
| `Conflict: <path>: <reason>` | A new Kit file meets a different file the lock lacks | 1 |
| `Rewrote .rapid-ship/kit.lock with [[stack]] tables.` | The lock was in the older single-stack form | 0 |
| `Wrote the changes to the work tree.` | `--in-place` changed something | 0 |
| `Opened <url> on <branch>.` | Without `--in-place`, `sync` opened a pull request | 0 |
| `Nothing was written.` | Conflicts were the only result | 1 |

The next two examples continue in the `status` example's scratch copy, after its two edits.

**Terminal**

```sh
rapid-ship sync --in-place
```

Expected result:

```text
Now the project's own, because it edited or deleted them; sync no longer updates them:
  .agents/skills/rs-pr/CREDITS.md
  .githooks/pre-commit
To give one back to the Kit, run rapid-ship sync --revert <path>.
Wrote the changes to the work tree.
```

The command exits 0. Giving one file back:

**Terminal**

```sh
rapid-ship sync --in-place --revert .githooks/pre-commit
```

Expected result:

```text
Reverted to the Kit's template; sync updates them again:
  .githooks/pre-commit
Wrote the changes to the work tree.
```

The command exits 0. More results:

```text
exit 0  Kit is current; nothing to sync.
exit 1  rapid-ship: the work tree has changes; commit them first, or use --in-place
exit 1  rapid-ship: cannot revert not-a-kit-file: not a Kit file
exit 1  rapid-ship: HEAD is detached; check out the branch the pull request should target
exit 1  rapid-ship: branch rapid-ship/kit-sync-1.0.0 exists; a previous sync may have opened a pull request (gh pr list --head rapid-ship/kit-sync-1.0.0)
exit 2  rapid-ship: .rapid-ship/kit.lock is missing; run rapid-ship init
```

Recorded with Kit 1.0.0 on 2026-12-13.

## app

`app` creates a Worker App and a Reviewer App ([Agent identity](../concepts/agent-identity.md)) once, keeps their keys in the macOS Keychain and prints how to install them.

```text
rapid-ship app [-h] [--repository OWNER/NAME] [--import-key {worker,reviewer}]
```

| Option | Default | Effect |
| --- | --- | --- |
| `-h`, `--help` | Off | Print the help text and exit 0 |
| `--repository OWNER/NAME` | The repository that `gh` finds here | The repository to install the Apps on |
| `--import-key {worker,reviewer}` | None | Store your own key for that role's App, read on stdin (up to 64 KiB), once GitHub accepts a token that it signs |

For `--import-key`, `[github]` in `.rapid-ship/project.toml` must record the role's App, and its `repository` must equal the target repository.

`app` writes no repository file ([Spec 1, rapid-ship app](../superpowers/specs/2026-10-14-kit-and-setup-design.md#rapid-ship-app)). Keys go to the Keychain item `rapid-ship/<role>-app/<App ID>`, which `app` never replaces. `app` prints each App's ID and slug for `[github]` in `.rapid-ship/project.toml`.

Exit 0: both Apps are ready, or the key is stored. Exit 1 is a refusal. Examples: a non-admin `gh` login for an organisation, differing App permissions, or a recorded App without a key here. For `--import-key`, exit 1 means no recorded App, an existing Keychain item or a bad key. Exit 2: `app` could not go on.

`app` needs GitHub and the macOS Keychain, so only its help ran for this page:

**Terminal**

```sh
rapid-ship app --help
```

Expected result:

```text
usage: rapid-ship app [-h] [--repository OWNER/NAME]
                      [--import-key {worker,reviewer}]

options:
  -h, --help            show this help message and exit
  --repository OWNER/NAME
                        the GitHub repository to install the Apps on; default:
                        the one gh finds here
  --import-key {worker,reviewer}
                        store your own private key, read on stdin, for the
                        role's App that .rapid-ship/project.toml records, once
                        GitHub accepts a token it signs
```

The command exits 0.

Recorded with Kit 0.2.0 on 2026-11-12.

The [organisation trial](../trials/2026-10-26-organisation-trial.md) recorded the rest with an admin's sign-in ([Step 4](../trials/2026-10-26-organisation-trial.md#step-4-rapid-ship-app-second-run)). Its names, IDs and ports are placeholders:

**Terminal**

```sh
rapid-ship app
```

Expected result:

```text
Create the Worker App on GitHub. If no browser opens, open http://127.0.0.1:<port>/start
Waiting up to 15 minutes.
Worker App: ID <App ID> (example-org-rs-worker)
  worker_app_id = <App ID>
  worker_app_slug = "example-org-rs-worker"
  Install on example-org/my-project: https://github.com/apps/example-org-rs-worker/installations/new/permissions?suggested_target_id=<owner ID>&repository_ids[]=<repository ID>
Create the Reviewer App on GitHub. If no browser opens, open http://127.0.0.1:<port>/start
Waiting up to 15 minutes.
Reviewer App: ID <App ID> (example-org-rs-reviewer)
  reviewer_app_id = <App ID>
  reviewer_app_slug = "example-org-rs-reviewer"
  Install on example-org/my-project: https://github.com/apps/example-org-rs-reviewer/installations/new/permissions?suggested_target_id=<owner ID>&repository_ids[]=<repository ID>
Record each App's ID and slug, as printed above, in .rapid-ship/project.toml under [github]; rs-setup does this. ./devctl doctor then confirms each installation.
```

The command exited 0. The same trial recorded these results (Steps [3](../trials/2026-10-26-organisation-trial.md#step-3-rapid-ship-app-first-run), [12](../trials/2026-10-26-organisation-trial.md#step-12---import-key-while-the-admins-item-exists) and [15](../trials/2026-10-26-organisation-trial.md#step-15-the-owner-imports-both-keys)):

```text
exit 2  rapid-ship: no App was created within 15 minutes
exit 1  rapid-ship: Keychain item rapid-ship/worker-app/<App ID> already exists, and rapid-ship never replaces one; ./devctl doctor checks the key it holds. To replace a key that no longer works, delete the item with: security delete-generic-password -s rapid-ship/worker-app/<App ID>, then run this again. Nothing was stored.
exit 0  Stored your key for the Worker App <App ID> (example-org-rs-worker) in Keychain item rapid-ship/worker-app/<App ID>. rapid-ship wrote it nowhere else: delete the key file that GitHub downloaded. ./devctl doctor then checks the App's installation.
```

Recorded with Kit 0.2.0 on 2026-10-26.

## Not covered

- `app` on a personal account (the [agent identity trial](../trials/2026-10-21-agent-identity.md) recorded no output), by a non-admin member, and with an App manager's key.
- `sync` that changed something without `--in-place`: the push and pull request. The [hello-rapid-ship trial](../trials/2026-10-26-hello-rapid-ship.md) ran it on a current Kit only.
- More than one TypeScript stack.

## Next

See [Settings files](settings-files.md) and [Keep the Kit current](../guides/keep-the-kit-current.md).
