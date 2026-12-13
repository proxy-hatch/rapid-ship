---
title: Settings files
sidebar_position: 5
status: built
status_detail: plans 2 to 6
---

# Settings files

`rapid-ship` writes four files in `.rapid-ship/`, and `devctl` reads them. None holds a secret. All are in the Protected set, so a change needs the owner ([Spec 1, section 4](../superpowers/specs/2026-10-14-kit-and-setup-design.md#settings-files)).

| File | Written by | Read by |
| --- | --- | --- |
| `project.toml` | `rapid-ship init` seeds it; the owner edits it | `devctl`; `rapid-ship` reads `[kit]` and `[github]` |
| `exceptions.toml` | `rapid-ship init` seeds comments only; the owner approves each entry | The `exceptions` and `file-size` steps of `devctl check`; `devctl doctor` |
| `kit.lock` | `rapid-ship init` and `sync`; never by hand | `rapid-ship`; the `kit`, `exceptions`, `file-size` and `diff` steps of `devctl check`; the Kit files item of `devctl doctor` |
| `metrics.toml` | `rapid-ship init` seeds it | [`devctl metrics`](devctl-metrics.md) |

## project.toml

| Key | Type | Default | Accepts and effect | Set by |
| --- | --- | --- | --- | --- |
| `[[stack]]` `name` | string | Required | `python`, `typescript` or `agnostic` | `init --stack` |
| `[[stack]]` `directory` | string | Required | A directory in the repository, not a symlink. `.` is the root. `agnostic` needs `.` | `init --stack` |
| `[github]` `repository` | string | `""` | `owner/name`. `init` comments the line out when it has no value | `init` |
| `[github]` `code_owner` | string | `""` | `@login` or `@organisation/team`, as CODEOWNERS writes it | `init --owner`; `rs-setup` |
| `[github]` `worker_app_id`, `reviewer_app_id` | integer | `0` | An App ID. 0 means off | `rs-setup`, from `rapid-ship app` |
| `[github]` `worker_app_slug`, `reviewer_app_slug` | string | `""` | An App slug: lowercase letters, digits and `-` | `rs-setup`, from `rapid-ship app` |
| `[escalation]` `every_pr` | boolean | `true` | The Mode. `true` is Walk. `false` is Flight | The owner |
| `[escalation]` `protected_edits` | boolean | `true` | `true` keeps the [`G5`](devctl-hook.md#rules) ask before an agent edits a Protected path. `false` gives `G5` no decision. No other rule changes | The owner |
| `[kit]` `optional` | list of strings | `[]` | Optional Kit skills and files to install. The names offered are `.github/workflows/rapid-ship-metrics.yml` and `rs-contribute` | The owner |
| `[kit]` `exclude` | list of strings | `[]` | Kit files or directories the project owns. `status` and `sync` skip them, and a skill directory also covers its `.claude/skills` link | The owner |
| `[map]` `source_roots` | list of strings | `[]` | Source directories. Each child needs a guide, and `file-size` caps the source files in them at 500 lines | `init`, as `src/<package>` under a Python stack's directory and `src` under a TypeScript stack's; the owner |
| `[map]` `unguided` | list of strings | `[]` | Directories that need no `AGENTS.md` | The owner |
| `[map]` `exclude` | list of strings | `[]` | Directories whose `AGENTS.md` files are template content | The owner |
| `[tests]` `unit` | list of strings | `["tests/unit/**"]` | Globs of unit tests. Every other test counts as behavioural | `init`: `tests/unit/**` under a Python stack's directory, none for TypeScript; the owner |

Record both Apps or neither, and set `repository` when you record them. Agent identity is on when both Apps are recorded. Every path in a list stays inside the repository.

`devctl` rejects an unknown key, a wrong type, a number out of range and a value outside the allowed set. The message names the file, the key and what it accepts. It also refuses the removed tables `[agents]`, `[dispatch]`, `[linear]`, `[release]` and `[roster]`, and the old top-level key `stack = "python"`. `./devctl doctor --settings` prints the message as an `unknown` item and exits 2.

With `every_pr = "yes"` in `.rapid-ship/project.toml`:

**Terminal**

```sh
./devctl doctor --settings
```

Expected result:

```text
ok  toolchain  git: 2.54.0
unknown  guardrails  settings: .rapid-ship/project.toml [escalation] every_pr: expected true or false
ok  guardrails  Claude Code wiring: .claude/settings.json runs devctl hook claude pre-tool for Bash, Edit, Write, MultiEdit, NotebookEdit, Monitor
ok  guardrails  agy wiring: .agents/hooks.json runs devctl hook agy pre-tool for run_command, write_file, edit_file, and it denied a probe git push --force in deterministic direct/shell checks from root and .agents/
ok  guardrails  Codex wiring: .codex/hooks.json: runs devctl hook codex pre-tool for Bash, apply_patch, and it denied a probe git push --force; review and trust this definition and any changed hook in /hooks; user configuration and persisted trust are outside this check
doctor: 4 ok, 0 missing, 1 unknown
```

The command exits 2. With valid settings it prints `5 ok` and exits 0, and the settings item reads:

```text
ok  guardrails  settings: .rapid-ship/project.toml and .rapid-ship/exceptions.toml are valid; CODEOWNERS lists 31 Protected paths; devctl hook asks the owner before an agent edits a Protected path, in each Harness whose wiring has that ask ([escalation] protected_edits = true)
```

The count depends on the project: 31 for a Python project made with `--owner`, 15 for an agnostic one, and 0 without `--owner`. With `protected_edits` false the item ends `devctl hook does not ask the owner before an agent edits a Protected path ([escalation] protected_edits = false)`. More bad values, each from its own run, with the text after `settings:`:

```text
[escalation] kinds = []
  .rapid-ship/project.toml [escalation]: unknown key 'kinds'; it accepts every_pr, protected_edits
[agents]
  .rapid-ship/project.toml: [agents] was removed: rapid-ship does not run agents across several Providers; delete the table
[roster]
  .rapid-ship/project.toml: [roster] was removed: rapid-ship does not run agents across several Providers; delete the table
[dispatch]
  .rapid-ship/project.toml: [dispatch] was removed: rapid-ship no longer starts Workers; delete the table
[linear]
  .rapid-ship/project.toml: [linear] was removed: devctl never talks to the issue tracker; delete the table
[release]
  .rapid-ship/project.toml: [release] was removed: a project defines its own deploy metrics; delete the table
[colour]
  .rapid-ship/project.toml: unknown key 'colour'; it accepts escalation, github, kit, map, stack, tests
the file is missing (exceptions.toml reads the same)
  .rapid-ship/project.toml: missing; rapid-ship init seeds it
[kit] optional = ["rs-setup"]
  .rapid-ship/project.toml [kit] optional: expected names of the Kit's optional skills and files: .github/workflows/rapid-ship-metrics.yml, rs-contribute
[kit] optional_skills = []
  .rapid-ship/project.toml [kit]: unknown key 'optional_skills'; it accepts exclude, optional
[kit] exclude = ["../x"]
  .rapid-ship/project.toml [kit] exclude: expected paths inside the repository
worker_app_id = 12345 (no slug)
  .rapid-ship/project.toml [github]: worker_app_id and worker_app_slug go together; record both, as rapid-ship app prints them, or neither
only the Worker App recorded
  .rapid-ship/project.toml [github]: Agent identity needs both the Worker App and the Reviewer App; record both or neither
both Apps recorded, repository = ""
  .rapid-ship/project.toml [github]: Apps are recorded but repository is not; set repository = "owner/name"
code_owner = "example-owner"
  .rapid-ship/project.toml [github] code_owner: expected "@login" or "@organisation/team"
repository = "my-project"
  .rapid-ship/project.toml [github] repository: expected owner/name
worker_app_id = -1
  .rapid-ship/project.toml [github] worker_app_id: expected an integer of at least 0
worker_app_slug = "My_App"
  .rapid-ship/project.toml [github] worker_app_slug: expected an App slug: lowercase letters, digits and -
no [[stack]] table
  .rapid-ship/project.toml [[stack]]: required; add one table for each stack, with its name and directory
[[stack]] name = "go"
  .rapid-ship/project.toml [[stack]] #1 name: expected python or typescript or agnostic
[[stack]] with no directory
  .rapid-ship/project.toml [[stack]] #1 directory: required
[[stack]] directory = "backend" (no such directory)
  .rapid-ship/project.toml [[stack]] #1 directory: expected a directory inside the repository that is not a symlink
two [[stack]] tables for python in "."
  .rapid-ship/project.toml: two [[stack]] tables name python in .
agnostic in "backend"
  .rapid-ship/project.toml [[stack]] #1 directory: the agnostic stack's directory is "."
agnostic beside python
  .rapid-ship/project.toml: the agnostic stack cannot sit beside another stack
stack = "python"
  .rapid-ship/project.toml: stack = "python" is no longer read; rewrite it as one [[stack]] table with name = "python" and directory = "."
[tests] unit = "tests/unit/**"
  .rapid-ship/project.toml [tests] unit: expected a list of non-empty strings
[map] source_roots = ["../outside"]
  .rapid-ship/project.toml [map] source_roots: expected paths inside the repository
every_pr = tru
  .rapid-ship/project.toml: Invalid value (at line 22, column 12)
```

`rapid-ship` reads `[kit]` too and words its refusals itself. `rapid-ship status` exits 2 on each of these:

```text
[kit] exclude = "x"
  rapid-ship: .rapid-ship/project.toml [kit] exclude: expected a list of repository paths
[kit] optional = "rs-contribute"
  rapid-ship: .rapid-ship/project.toml [kit] optional: expected a list of optional Kit skills or files
[kit] optional = ["rs-setup"]
  rapid-ship: unknown optional Kit skill or file 'rs-setup'
```

Recorded with Kit 0.2.0 on 2026-12-01.

## exceptions.toml

Each `[[exception]]` entry lists one suppression. Every key is required text. The seed holds comments only.

| Key | Accepts |
| --- | --- |
| `id` | `EX-<n>`, with n from 1. Each ID appears once. The suppression carries `rs-exception: EX-<n>` on its line |
| `path` | The file, from the repository root |
| `rule` | The suppressed rule, such as `S603`; `file-size` for a file over the cap; `<tool>.<key>:<item>` for an allowlist item |
| `reason` | Why the suppression is needed |
| `remove_when` | The condition that ends it |

```toml
[[exception]]
id = "EX-1"
path = "src/my_project/run.py"
rule = "S603"
reason = "Runs a fixed tool"
remove_when = "The tool has an API"
```

`./devctl doctor --settings` accepted this entry and exited 0. These errors, each from its own run, show the text after `settings:`:

```text
no reason
  .rapid-ship/exceptions.toml [[exception]] #1 reason: required
id = "EX-0"
  .rapid-ship/exceptions.toml [[exception]] #1 id: expected EX-<n>
EX-1 twice
  .rapid-ship/exceptions.toml [[exception]] #2: EX-1 is listed twice
path = "../x.py"
  .rapid-ship/exceptions.toml [[exception]] #1 path: expected a path inside the repository
why = "x"
  .rapid-ship/exceptions.toml [[exception]] #1: unknown key 'why'; it accepts id, path, reason, remove_when, rule
```

Recorded with Kit 0.2.0 on 2026-11-15.

## kit.lock

`rapid-ship` writes `.rapid-ship/kit.lock` ([Spec 1, Lock file](../superpowers/specs/2026-10-14-kit-and-setup-design.md#lock-file)). Never edit it by hand. It records:

- `kit_version`: the version that wrote the lock.
- `[[stack]]`: one table for each stack, with `name` and `directory`.
- `[variables]`: `owner`, `package`, `project_name` and `repository`, the values that rendered the templates. For each existing Python stack it also holds `source_root:<directory>`, that stack's source root. Unless `--package` sets it, `package` is the root `pyproject.toml`'s `[project]` name, else the project name, as an import name.
- `[[file]]`: one table for each Kit path, with `path` and `kind`. A `managed` entry adds `sha256`, or `link` for a symlink. A `seeded` entry adds `template_sha256`.

`sync` records a managed file that you edit or delete as `seeded`. `sync --revert` makes it `managed` again. The first lines of a lock that `init` wrote:

```toml
# Written by rapid-ship. To own or drop a Kit file, list it under [kit] exclude in project.toml.
kit_version = "1.0.0"

[[stack]]
name = "python"
directory = "."

[variables]
owner = "example-owner"
package = "my_project"
project_name = "my-project"
repository = "example-owner/my-project"
```

Recorded with Kit 1.0.0 on 2026-12-13.

Take a repository that commits a root `pyproject.toml` naming `Foo-Bar` and the directory `src/foo_bar`. `init --stack python --name my-project --owner example-owner --repository example-owner/my-project` then wrote this `[variables]` table:

```toml
[variables]
owner = "example-owner"
package = "foo_bar"
project_name = "my-project"
repository = "example-owner/my-project"
"source_root:." = "src/foo_bar"
```

Recorded with Kit 0.2.0 on 2026-12-10.

## metrics.toml

`.rapid-ship/metrics.toml` holds the Suggested thresholds and the `[[metric]]` tables of project-defined metrics, which `devctl metrics` reads. The [metrics.toml reference](metrics-toml.md) lists its keys, and [Spec 3](../superpowers/specs/2026-10-16-metrics-and-gardening-design.md) defines the file.

## Not covered

- More than one TypeScript stack.

## Next

See [rapid-ship CLI](rapid-ship-cli.md), [Modes: Walk to Flight](../concepts/modes.md) for `every_pr`, and [Record an exception](../guides/record-an-exception.md).
