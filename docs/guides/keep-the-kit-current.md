---
title: Keep the Kit current
sidebar_position: 7
status: built
status_detail: plan 2
---

# Keep the Kit current

Check that your Kit files are current, update them, and keep the files that your project owns.

## Works with

A Python stack made by `rapid-ship init`, in a terminal on macOS. No Harness is involved. Not covered: a TypeScript stack, an update between two Kit versions, and a `rapid-ship sync` that changes something without `--in-place`.

## Before you start

The example assumes a Python project made with `rapid-ship init --stack python --owner example-owner --name my-project`, with the Kit branch merged into `main`. `my_project` is its package, and Agent identity is off. The steps run no check, so the project needs no `uv lock` and no hook. The file counts are those of a Python project at this Kit version.

The examples write `rapid-ship`. Run it with `uvx`, as the [rapid-ship CLI](../reference/rapid-ship-cli.md#synopsis) page shows. Every `sync` below passes `--in-place`, which writes the work tree and nothing else. Without it, `sync` commits to a branch, pushes it and opens a pull request.

## The example

Your team made two local changes to Kit files. It added a note to the pre-commit hook, and it wants its own wording in the `rs-pr` skill. A *managed* Kit file is one that `sync` keeps equal to the Kit's template ([Who owns what](../superpowers/specs/2026-10-14-kit-and-setup-design.md#who-owns-what)). Each change forces a choice: keep the file as your own, or give it back to the Kit.

## Steps

### 1. Check that the Kit is current

Run `status` in a clean project. With `--strict`, the exit code reports any difference.

**Terminal**

```sh
rapid-ship status --strict
```

Expected result:

```text
Kit 1.0.0 (installed rapid-ship 1.0.0), stack python
120 managed files unchanged.
```

The first line names the Kit version in the lock and the installed `rapid-ship` version. The command exits 0. Without `--strict`, `status` prints the same lines and also exits 0.

### 2. Edit a managed file and check again

Add a note to the hook, then run `status` again.

**Terminal**

```sh
printf '# local note\n' >> .githooks/pre-commit
rapid-ship status --strict
```

Expected result:

```text
Kit 1.0.0 (installed rapid-ship 1.0.0), stack python
modified          .githooks/pre-commit
The next rapid-ship sync makes each modified or missing file the project's own and stops its updates. To keep the Kit's version, run rapid-ship sync --revert <path>.
119 managed files unchanged.
```

The command exits 1. Without `--strict` it prints the same report and exits 0. `status` changes nothing. The [status states](../reference/rapid-ship-cli.md#status) cover `missing`, `outdated` and the rest.

### 3. Keep the edit

Run `sync` to make the edited file the project's own.

**Terminal**

```sh
rapid-ship sync --in-place
```

Expected result:

```text
Now the project's own, because it edited or deleted them; sync no longer updates them:
  .githooks/pre-commit
To give one back to the Kit, run rapid-ship sync --revert <path>.
Wrote the changes to the work tree.
```

The command exits 0, and `sync` leaves the file as you edited it. It records the file as *seeded* in `.rapid-ship/kit.lock`, which `status` and `sync` read ([Lock file](../superpowers/specs/2026-10-14-kit-and-setup-design.md#lock-file)). Never edit the lock by hand.

**Terminal**

```sh
grep -F -B1 -A2 'path = ".githooks/pre-commit"' .rapid-ship/kit.lock
```

Expected result:

```text
[[file]]
path = ".githooks/pre-commit"
kind = "seeded"
template_sha256 = "5c731e9d093143a0e935e2cfef9170b1a9706b2b1403832d0b091945075d74de"
```

A managed entry holds `sha256` instead, and a symlink entry holds `link`. Settings files lists the [lock keys](../reference/settings-files.md#kitlock). `status` no longer compares the hook:

**Terminal**

```sh
rapid-ship status --strict
```

Expected result:

```text
Kit 1.0.0 (installed rapid-ship 1.0.0), stack python
119 managed files unchanged.
```

The command exits 0. When the Kit's template for a seeded file changes, `sync` only lists the file and `status` marks it `template updated`. Neither changes the file ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#rapid-ship-sync)). Not covered: a Kit version that changes the hook.

### 4. Give the file back

To drop your edit, name the file with `--revert`. Use the path as `status` prints it.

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

The command exits 0. The hook equals the Kit's template again, and the lock lists it as managed. A path that is not a Kit file is refused with exit 1, and `sync` writes nothing ([the refusals](../reference/rapid-ship-cli.md#sync)).

### 5. Own a skill outright

To keep a file or a directory for good, list it under `[kit] exclude` ([Who owns what](../superpowers/specs/2026-10-14-kit-and-setup-design.md#who-owns-what)). `.rapid-ship/project.toml` is in the [Protected set](../concepts/four-rungs.md#the-protected-set), so the owner merges the pull request that changes it. It already holds a `[kit]` table, so add no second one. Change the `exclude = []` line under `[kit]`, not the one under `[map]`, to list the skill's directory:

```toml
exclude = [".agents/skills/rs-pr"]
```

Then edit the skill and check the Kit:

**Terminal**

```sh
printf '\nOur PRs also list the ticket number.\n' >> .agents/skills/rs-pr/SKILL.md
rapid-ship status
```

Expected result:

```text
Kit 1.0.0 (installed rapid-ship 1.0.0), stack python
excluded          .agents/skills/rs-pr/CREDITS.md
excluded          .agents/skills/rs-pr/LICENSE.txt
excluded          .agents/skills/rs-pr/SKILL.md
excluded          .claude/skills/rs-pr
116 managed files unchanged.
```

The command exits 0. Excluding a skill's directory also excludes its link under `.claude/skills` ([Who owns what](../superpowers/specs/2026-10-14-kit-and-setup-design.md#who-owns-what)). `sync` never creates, replaces or deletes an excluded path.

**Terminal**

```sh
rapid-ship sync --in-place
git status --short
```

Expected result:

```text
Kit is current; nothing to sync.
 M .agents/skills/rs-pr/SKILL.md
 M .rapid-ship/project.toml
```

## What you have now

- The hook equals the Kit's template, and `sync` keeps it current.
- The `rs-pr` skill is yours. `status` lists it as `excluded`, and `sync` never touches it.
- Two edits wait in the work tree. Commit them together.

## Your own project

Replace the example's inputs with your own:

| Example input | Yours |
| --- | --- |
| The edited hook and the `rs-pr` skill | Each file that `status` lists as `modified` or `missing` |
| The `rapid-ship` you installed with | The newer `rapid-ship` that you want to update to |

Run the newer `rapid-ship` as `uvx --from git+https://github.com/proxy-hatch/rapid-ship@v<version> rapid-ship status`. It compares your files with its own templates. Choose for each changed file, as [Who owns what](../superpowers/specs/2026-10-14-kit-and-setup-design.md#who-owns-what) describes:

| Choice | Command | Afterwards |
| --- | --- | --- |
| Keep it, and see later template changes reported | `rapid-ship sync --in-place` | The lock records the file as seeded |
| Give it back to the Kit | `rapid-ship sync --in-place --revert <path>` | The lock records the file as managed |
| Own it, and see no template changes reported | List it under `[kit] exclude` | `status` shows it as `excluded` |

`sync --in-place` also replaces each unedited managed file, adds new ones and deletes dropped ones. The [sync report lines](../reference/rapid-ship-cli.md#sync) list every outcome. Commit what `sync` wrote together with `.rapid-ship/kit.lock`. The lock is in the Protected set, so the owner merges that pull request.

A deleted managed file fails the `kit` step of `devctl check` until `sync` keeps the deletion or `--revert` restores the file ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#steps)). The [hello-rapid-ship trial](../trials/2026-10-26-hello-rapid-ship.md#10-after-the-merge) ran `rapid-ship sync` without `--in-place` on a current Kit only.

## Recorded with

The outputs come from real runs in a scratch project made with the options above.

Recorded with Kit 1.0.0 on 2026-12-13.

## Next

- [rapid-ship CLI](../reference/rapid-ship-cli.md) lists every option, exit code and report line.
- [Settings files](../reference/settings-files.md) covers `[kit]` and the lock.
- [Record an exception](record-an-exception.md) covers the other file whose changes the owner merges.
