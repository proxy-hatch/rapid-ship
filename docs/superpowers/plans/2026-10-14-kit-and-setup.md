# Kit and Setup: plan index

**Spec:** [Spec 1: Kit and Setup](../specs/2026-10-14-kit-and-setup-design.md), part of the [rapid-ship design](../specs/2026-10-14-rapid-ship-design.md).

Spec 1 is built as seven plans, in this order. Each ends with a working, tested repository. Plans 1 to 3 are built, each in one PR. Plan 4 and its follow-ups are built and merged in three PRs, #31 to #33, and the owner tagged the first release, `v0.1.0`, at `0e1d6d0`. Plan 5 is built in five PRs: 5.1 records the hook spike, 5.2 builds `devctl hook`, the merge guard and the Claude Code wiring, 5.3 builds the standards, 5.4 comments each seeded settings key's contract, and 5.5 adds the `dead-code` check step for Python. By the owner's decision of 2026-10-25, plan 5 builds no `sync` migrations and no warning period before the documentation release (plan 7's PR 7.4), so its new map rules, the `dead-code` step and the dead-code tools' suppressions apply at once. Plan 6 is built: its [plan document](2026-10-26-typescript-and-stacks.md) merged in #52, then 6.1a in #65, 6.1b in #67 and #70, 6.2b in #68 and #69, 6.2a in #71, and 6.3 with the [live trial](../../trials/2026-12-10-typescript-and-stacks.md) of 2026-12-10. Plan 7 is built: its engineering skills, `rs-setup` and `rs-health`, their [live trial](../../trials/2026-12-10-rs-setup-and-rs-health.md) of 2026-12-10, and PR 7.4, the documentation release. The [plan 7 document](2026-10-26-rs-setup-and-rs-health.md) and code PRs 7.1a, 7.1b, 7.2, 7.3 and 7.4 are merged, and PR 7.4 rewrote the documentation site for GA. Each plan gets its own plan document, written from this index before its work starts, and lands in the PRs that its outline below names, each small enough for one review. Plans 4 to 7 follow the re-scope of 2026-10-16 ([ADR 0004](../../adr/0004-team-management-boundary.md)). By the owner's decisions of 2026-10-26, rapid-ship builds no delivery skills: the owner starts and manages their own Sessions. Spec 2's document is deleted, and [Spec 3](../specs/2026-10-16-metrics-and-gardening-design.md) becomes part of GA. Its plan, [Metrics and gardening](2026-10-26-metrics-and-gardening.md), builds it in nine PRs, which [its section below](#spec-3-metrics-and-gardening) outlines. PR 7.4, the documentation release, landed after Spec 3 and Owner Tasks 9 and 10. Spec 3's metrics step in `rs-setup` needs PR 7.2, and `rs-garden` needs the audit and the task shape that PR 7.3 builds.

| Order | Plan | Spec sections | Depends on | State |
| --- | --- | --- | --- | --- |
| 1 | [Remove the old controller](2026-10-14-remove-controller.md) | 2 | — | Built: PR #28, `codex/remove-controller` |
| 2 | [The rapid-ship CLI](2026-10-14-rapid-ship-cli.md): templates, lock, `init`, `status`, `sync`, dog-food init | 3, 4 | 1 | Built: PR #29, `codex/rapid-ship-cli` |
| 3 | [`devctl check`](2026-10-14-devctl-check.md), the CI workflow and the hook; this repository switches to `./devctl check` | 4, 5 | 2 | Built: PR #30, `codex/devctl-check` |
| 4 | [Doctor and Agent identity](2026-10-16-doctor-and-agent-identity.md): `devctl doctor`, `rapid-ship app`, the token code, `devctl as`, and the settings for the escalation list ([outline](#plan-4-doctor-and-agent-identity)) | 3, 4, 6, 10 | 3 | Built and merged, with follow-ups 1 to 4 and 7 to 9: PRs #31, #32 and #33 (`plan4-settings-tokens`, `plan4-doctor`, `doctor-agent-identity`). Its live trial (task 10) ran on 2026-10-21, and the organisation trial (follow-up 5) ran on 2026-10-26 without its developer half. #33 turns this repository's Agent identity on (follow-up 6) |
| 5 | [Kit standards and Harness guardrails](#plan-5-kit-standards-and-harness-guardrails): the hook spike first, then `devctl hook` with the merge guard and its Claude Code wiring, the standards seeds and checks, documented settings, and the `dead-code` step for Python | 3, 4, 5, 6, 10 | 4 | Built: PR 5.1, the hook spike, in #35 (`plan5-hook-spike`); PR 5.2, the guardrails, on `plan5-guardrails` (#37), with its live trial recorded; PR 5.3, the standards, on `plan5-standards` (#38); PR 5.4, documented settings, on `plan5-settings-migrations`; PR 5.5, the `dead-code` step, on `plan5-dead-code`. Follow-up: the [agy wiring](2026-10-26-agy-wiring.md) (PRO-155), on `agy-wiring` |
| 6 | [TypeScript stack and several stacks in one repository](2026-10-26-typescript-and-stacks.md) | 3, 4, 5, 6, 10 | 5 | Built: the plan document in #52; 6.1a in #65; 6.1b in #67 and #70; 6.2a in #71; 6.2b in #68 and #69; 6.3 with its [live trial](../../trials/2026-12-10-typescript-and-stacks.md) |
| 7 | [`rs-setup` and `rs-health`](2026-10-26-rs-setup-and-rs-health.md), with the engineering skills, `rs-contribute` and the documentation site ([outline](#plan-7-rs-setup-and-rs-health)) | 7, 8, 9, 10 | 4, 5, 6 | Built: the engineering skills, `rs-setup`, `rs-health` and the documentation site. The plan names five code PRs (7.1a, 7.1b, 7.2, 7.3 and 7.4) plus Owner Tasks 9 and 10. Task 9 and 7.4 needed plan 6's code, which is built; 7.2 quotes plan 6's document. 7.4 waited for Spec 3 and Owner Tasks 9 and 10; Task 12 verified GA |

PRs #28 to #33 form a stack on the design PR, #27: each is based on the one before, and a change to the design lands on #27 and is merged up. Each plan document lives in its plan's PRs: plans 1 to 3 in #28 to #30, and plan 4's, `2026-10-16-doctor-and-agent-identity.md`, in #31 to #33.

The first drafts of plans 4 and 5, GitHub commands and Kit skills, were deleted when plans 4 to 7 replaced them. Plan 4's outline below lists what it took from the old plan 4's branch, `codex/github-commands`, which is only in the owner's clone; the [old plan at `928fbe4`](https://github.com/proxy-hatch/rapid-ship/blob/928fbe493977ae41d2012e19baff3e861fd5b0e8/docs/superpowers/plans/2026-10-14-github-commands.md) describes it.

This index fixes the layout and the names, signatures and formats that more than one plan uses. A plan that needs a different one changes this file in the same PR. For what plans 1 to 4 built, the code and [ARCHITECTURE.md](../../../ARCHITECTURE.md) on their branches are canonical; their plan documents keep their task lists and verification records.

## Setup merge fallback integration

When all base CODEOWNERS locations return 404, the merge guard uses the Kit's common Protected paths, the four Python and four TypeScript starter Patterns and `protected_settings` for every supported `ProjectStack`. Common paths and starter Patterns stay root-anchored; Python and TypeScript settings match at any depth. All three CODEOWNERS locations are Protected, including a later first CODEOWNERS. The fallback consumes the shared path provider on main; head declarations cannot narrow it.

## Conventions for every plan

- Every command in both CLIs is one word followed by arguments:
  - `rapid-ship init [--stack NAME[=DIRECTORY]]... [--owner LOGIN] [--repository OWNER/NAME] [--name NAME] [--package NAME]`; until plan 6, `--stack {python,agnostic}` names one stack at the root
  - `rapid-ship status [--strict] [--json]`, `rapid-ship sync [--in-place] [--revert PATH]...`
  - `rapid-ship app [--repository OWNER/NAME] [--import-key {worker,reviewer}]` (plan 4; `--import-key` from its follow-ups)
  - `devctl check [--tier {fast,full}] [--json] [--base REV] [--pr-body PATH] [--install]`; `--install` from plan 6
  - `devctl doctor [--skills | --settings]` (`--settings` from plan 5; the two exclude each other), `devctl as {worker,reviewer} push`, `devctl as {worker,reviewer} gh ARGS...` (plan 4)
  - `devctl metrics [--window N] [--json] [--post]` (Spec 3)
  - `devctl hook claude pre-tool` (plan 5); each later wiring adds its Harness
- Exit codes in both CLIs: 0 success; 1 a check failed, something is missing, or a request was refused; 2 the command could not run. When both 1 and 2 apply, 2 wins. `KitRefusal` exits 1; `KitError`, `SettingsError`, `RepoError` and `DevctlError` exit 2. Two commands differ, as Spec 1 section 6 says: after it runs `gh` or `git`, `devctl as` returns that tool's exit code, or 2 when the tool timed out or its output was cut; `devctl hook` follows each Harness's hook protocol, a workaround documented in `hook_protocols.py`, and exits 1 on an internal error, never 2. `devctl metrics` exits 1 on a breached Suggested threshold, never on an unknown one; a used-up API allowance leaves metrics unknown rather than exiting 2; with `--post` a posted breach exits 0.
- Every refusal and error names the problem, what it blocks and the next step (guided rectifying), and still stops at the first error and shows its cause.
- A settings file the Kit ships comments a key only where its format allows a comment and the key's name and value do not show its contract: the values or units it accepts, a default that is not obvious, or a constraint (Spec 1 section 4). devctl's loaders reject unknown keys, wrong types, numbers out of range and values outside their allowed set (plan 5; plan 6 for the TypeScript files).
- Write tests first. Label offline and simulated tests as such. A blocked or skipped step never counts as passed.
- Python 3.12 or later; `uv` runs everything. Settings are TOML, read with `tomllib`.
- devctl source is edited only under `rapid_ship/templates/common/tools/devctl/`. Then run `uv run rapid-ship sync --in-place`, which accepts a dirty work tree. Commit the template, the vendored copy and `.rapid-ship/kit.lock` together. Never edit the vendored copy: `sync` would make it this repository's own, and `tests/test_kit_dogfood.py` fails.
- devctl starts processes only through `process.run_process`, called through the module (`from devctl import process`). The one other caller is `repo._git` (EX-3). `rapid_ship` never imports devctl, which an import-linter `forbidden` contract enforces.
- The Python guardrail settings cover `rapid_ship`, devctl and `tests/`: no `print`, no `Any` in a signature, complexity at most 10, every test annotated. Each suppression carries an `rs-exception` marker and an entry.
- `uv run pytest` and `./devctl check --tier full` need network access and gitleaks 8.30.1 on `PATH`.
- The Kit version is the rapid-ship package version. Each Kit release is a tag `v<version>` on `main`. The owner created `v0.1.0`, and the Worker App creates `v1.0.0` on the merge commit of the documentation release. Run `uvx --from git+https://github.com/proxy-hatch/rapid-ship@v<version> rapid-ship <command>`, or `--from <local checkout>` for a version that has no tag yet. `sync` needs no tag: it never merges, and a Kit file the project edited or deleted becomes the project's own. PyPI publishing is a later, separate change.
- A live trial is an Owner step: the plan names what to run and what to record under `docs/trials/`, and the owner runs or approves each external write.
- Each plan's last task runs `./devctl check`, builds the docs site with `npm --prefix website run build`, and records the actual results in the plan.

## Layout after plan 7

```text
rapid_ship/                      # the rapid-ship CLI package, run with uvx
  __init__.py  __main__.py
  cli.py                         # build_parser(), main(argv): init, status, sync; app (plan 4)
  files.py                       # atomic_replace, UnsafePath, relative_parts, safe_path, create_file
  github_app.py                  # plan 4: rapid-ship app, which finds or creates the Apps and prints install URLs
  app_import.py                  # plan 4: rapid-ship app --import-key
  app_flow.py                    # plan 4: the manifest flows, and GitHub calls made as an App
  app_keychain.py                # plan 4: Keychain storage and item names
  upstream.lock                  # plan 7: upstream files of forked skills
  kit/
    templates.py lock.py git.py init.py existing_checks.py status.py sync.py writes.py pull_request.py
    stacks.py                    # plan 6: stacks, their directories, rendering under a directory
  templates/
    kit.toml                     # see "Kit manifest" below
    common/                      # files for every stack, laid out as in a project
    python/                      # stack-directory guide and skeleton
      __root__/docs/patterns/     # repository-root Patterns, once per stack name
    typescript/                  # plan 6: TypeScript stack additions
    # agnostic uses common only; no layer directory
tests/
  conftest.py                    # the only conftest; plan 4 adds pytest_plugins = ["github_fixtures"]
  test_files.py test_kit_*.py    # rapid-ship CLI tests; plan 4 adds test_kit_app*.py, plan 6 test_kit_stacks*.py, plan 7 test_kit_upstream.py
  fixtures/upstream/<repository>/<commit>/<path>   # plan 7: pristine upstream files
  devctl/                        # no __init__.py, no conftest.py; files named test_devctl_*.py
    check_workspace.py           # plan 3: project_settings, Workspace, new_workspace, fake_tool
    github_fakes.py github_fixtures.py fixtures/github/   # plan 4
    fixtures/hooks/<harness>/    # plan 5: recorded hook events, claude/ and, from its agy follow-up, agy/
scripts/smoke_distribution.py
devctl, tools/devctl/            # this repository's vendored Kit
.agents/skills/rs-*, .claude/skills/rs-*   # plan 7: vendored Kit skills; rapid_ship/skills/ is gone
```

`pyproject.toml` sets `[tool.pytest.ini_options] pythonpath = ["tools/devctl", "tests/devctl"]`, so tests import the vendored devctl and its test helpers.

devctl inside any project:

```text
devctl                           # sh shim: unset UV_PROJECT_ENVIRONMENT; exec uv run --project "<root>/tools/devctl" --frozen --quiet devctl "$@"
tools/AGENTS.md                  # seeded
tools/devctl/
  pyproject.toml                 # name "devctl"; [project.scripts] devctl = "devctl.cli:main"; [tool.uv.workspace] members = []
  uv.lock
  .gitignore
  devctl/
    __init__.py                  # __version__
    cli.py                       # build_parser, main; core verbs, then devctl_project.register
    repo.py                      # Repo, RepoError
    settings.py                  # ProjectSettings and friends, SettingsError (plans 4 to 6 reshape it)
    jsonc.py                     # plan 6: JSONC reader
    node.py                      # plan 6: local Node tools, ESLint configuration and install advice
    process.py                   # ProcessResult, safe_environment, run_process
    codeowners.py                # plan 5: the Protected-set lines and their matcher, moved from check/diff.py
    check/                       # plan 3: __init__, steps, markdown, map, references, exceptions,
                                 # filesize, kit, diff, evidence, stacks/python.py, stacks/agnostic.py; plan 6 adds stacks/typescript.py
    check/map_skills.py          # plan 5: map rule 7, moved from check/map.py so map.py stays under the file-size cap
    check/stacks/python_dead_code.py   # plan 5: the dead-code step for Python, its floor settings, and pyproject.toml's allowlist items
    doctor.py doctor_items.py doctor_local.py doctor_github.py doctor_rules.py doctor_skills.py
    doctor_wiring.py             # plan 5: doctor's Harness wiring items, for .claude/settings.json and .agents/hooks.json
    harness.py                   # plan 4: the Claude Code skills probe
    identity.py                  # plan 4: devctl as
    github/api.py github/app.py github/askpass.py   # plan 4: REST client, App tokens, GIT_ASKPASS helper
    hook.py hook_protocols.py    # plan 5: devctl hook's rules; the types they share, and each wired Harness's protocol
    command_line.py              # plan 5: shell splitting, and the git and gh forms the guardrails read
    merge_guard.py merge_guard_github.py   # plan 5: the merge guard, G9, and its GitHub reads
    ledger.py                    # Spec 3: a Corrections ledger entry and last-pass.toml
    check/map_ledger.py          # Spec 3: map rule 9, the ledger's format
    metrics/                     # Spec 3: devctl metrics, its settings, window, metrics, report and post
  devctl_project/                # seeded: project verbs and extra check steps
    __init__.py
```

devctl depends only on PyYAML (`pyyaml>=6.0.3,<7`, plan 3) and `PyJWT[crypto]>=2.10,<3` (plan 4). The root dev group adds the same two, plus `types-pyyaml`, so `tests/devctl` can import devctl. pip-audit 2.10.1 and zizmor 1.30.1 run with `uv tool run --from <pin>` and are not dependencies; gitleaks 8.30.1 is a binary on `PATH`. The rapid-ship CLI depends on `tomli-w` and, since plan 4's follow-ups, on `PyJWT[crypto]>=2.10,<3`, devctl's range: `rapid-ship app` signs a token with a Keychain item's key to ask GitHub whose App it is.

A project whose root `[tool.uv.workspace] members` match `tools/devctl` must list it under `exclude`, or its own `uv lock` fails. `init` never edits that file: `rs-setup` adds the exclude (plan 7) and `devctl doctor` reports it missing (plan 4).

## Built interfaces (plans 1 to 3)

The code on `codex/devctl-check` is canonical; this list names what later plans call.

- `rapid_ship/cli.py`: `build_parser`, and `main(argv: Sequence[str] | None = None)`.
- `rapid_ship/files.py`: `atomic_replace`, `UnsafePath`, `relative_parts`, `safe_path` (refuses every symlink below the root), `create_file` (never overwrites).
- `rapid_ship/kit/`: `templates.py` (`Stack = Literal["python", "agnostic"]`, `Kind`, `Template`, `KitManifest`, `KitError`, `KitRefusal`, `load_manifest`, `render_files`, `read_optional`, `read_excluded`, `is_excluded`, `installed_version`); `lock.py` (`Lock`, `LockEntry`, `LOCK_PATH`, `read_lock`, `write_lock`, `file_sha256`, `template_hash`, `entry_for`, `seeded_entry`); `git.py` (`git`, which runs no hook and passes `--literal-pathspecs` except with `literal=False` for `check-ignore`, `hooks_setup`, `work_tree_root`, `changed_paths`, `is_clean`, `head_branch`, `head_commit`, `commit_paths`, `leave_branch`); `init.py` (`INIT_BRANCH`, `init_repository`, `resolve_variables`, `InitResult`); `existing_checks.py` (`find_existing_checks`); `status.py` (`classify`, `StatusReport`, `FileStatus`, `locate`, `fingerprint`); `sync.py` (`sync_repository`, `SyncResult`, `Conflict`, `OpenPullRequest`); `pull_request.py` (`REVERT`, `push_and_open_pull_request`, `pull_request_body`); `writes.py` (`Undo`, `write_template`, `delete_file`).
- `devctl/repo.py`: `Repo` with `root`, `git_common_dir`, `discover`, `tracked_files`, `merge_base`, `files`, `git`; `RepoError`.
- `devctl/process.py`: `ProcessResult`, `safe_environment`, `run_process(argv, cwd, timeout_seconds, env=None, input_text=None)`, `MAX_OUTPUT_BYTES`. The child gets only `safe_environment(env)`: the caller's `PATH` and `HOME`, with `LANG` and `LC_ALL` set to `C.UTF-8`, then `env`. `run_process` has no cancellation, and it reports truncation in flags, never inside the output.
- `devctl/check/steps.py`: `Tier`, `Status`, `StepResult`, `CheckContext`, `Step`, `CommandStep`, `passed`, `failed`, `blocked`, `not_applicable`, `run_tool`, `command_result`. `devctl/check/__init__.py`: `core_steps`, `all_steps`, `run_check`, `exit_code`, `resolve_change`, `ChangeError`.
- `devctl/check/kit.py`: `LOCK_PATH`, `KitLockError`, `is_excluded` (devctl's copy of the CLI's, held equal by a parity test), `managed_paths`.
- `devctl/check/exceptions.py`: `MARKER`, `SuppressedLine`, `scan`, `normal_rule`. `devctl/check/evidence.py`: `evidence_section`, `removed_test_declarations`. `devctl/codeowners.py`: `CODEOWNERS_FILES`, `glob_match`, `codeowners_match`, `patterns_in`, `protected_patterns` (moved from `devctl/check/diff.py` in plan 5).
- `devctl_project/__init__.py` (seeded): `register(commands)` adds verbs; `check_steps()` returns extra steps.

### Kit manifest

`rapid_ship/templates/kit.toml` after plan 7. Paths are relative to `common/` or a stack directory, before substitution. Every other template is managed.

```toml
seeded = [".claude/settings.json", ".github/CODEOWNERS", ".rapid-ship/exceptions.toml",
  ".rapid-ship/project.toml", "AGENTS.md", "ARCHITECTURE.md", "CLAUDE.md", "README.md",
  "docs/AGENTS.md", "docs/golden-paths/README.md", "docs/patterns/README.md", "tools/AGENTS.md",
  "tools/devctl/devctl_project/__init__.py"]
executable = ["devctl", ".githooks/pre-commit", "tools/devctl/devctl/github/askpass.py"]
optional = [".github/workflows/rapid-ship-metrics.yml", "rs-contribute"]
variables = ["owner", "package", "project_name", "repository", "code_owner",
  "directory", "guide_rows", "lint_marker", "source_roots", "stack_patterns",
  "stack_protected", "stack_rows", "stack_rules", "stack_tables", "stack_title", "unit_tests"]
[new_project]
python = [".gitignore", "pyproject.toml", "src/AGENTS.md", "src/__package__/__init__.py",
  "tests/AGENTS.md", "tests/test_import.py"]
```

Plan 4 added `askpass.py` to `executable` and dropped the `.rapid-ship/gate.toml` seed. Plan 5 adds three seeds, `.claude/settings.json`, `ARCHITECTURE.md` and `README.md`, and adds the Python starter Patterns, with their reference code and tests, to `new_project`. Plan 6 makes `new_project` a table of path lists by stack name. Paths are layer-relative; `__root__/` paths render at the repository root once per name. TypeScript joined in 6.3. Plan 7 adds `rs-contribute`. The block above leaves out the starter Patterns and shows only part of the Python stack's `new_project` list. Spec 3's plan adds a `.rapid-ship/metrics.toml` seed. Its PR 3.7a renamed the manifest key `optional_skills` to `optional`, with `read_optional_skills` and `ProjectSettings.optional_skills` to match, so that `optional` names an optional Kit file, here the metrics Action `.github/workflows/rapid-ship-metrics.yml`, as well as a skill. A template whose path or skill `optional` lists renders only when the project's `[kit] optional` names it, and `sync` deletes an unchanged copy after the project drops the name.

Template rules, as plan 2 built them:

- Managed templates are copied byte for byte, so a managed file's hash is the same in every project.
- Only seeded files substitute `{{project_name}}`, `{{package}}`, `{{owner}}` and `{{repository}}`. A template directory named `__package__` becomes the package name. An empty variable renders as `<name>` and comments out its line in a TOML file or CODEOWNERS; elsewhere it is a `KitError`.
- `.claude/skills/<name>` is always a relative symlink, generated from `.agents/skills/<name>/`. When a symlink cannot be made, `init` and `sync` exit 2 and leave nothing half-written.
- Template discovery skips `.venv`, `__pycache__`, `.DS_Store` and `.pyc` files, and, when the template root's `kit.toml` is tracked by git, every path git does not keep.
- The execute bit comes only from `executable`: `init` creates a listed path with mode `0o777` less the umask, and `sync` keeps a file's mode, adding execute bits for a listed path. A template's own git mode never reaches a project. List a new executable template before its first sync, so its vendored copy is tracked `100755`.
- `sync` creates a seeded template that a newer Kit adds only where nothing exists at its path, and records it either way. It never adds a new-project seed.

## Shared interfaces for plans 4 to 7

### Settings (plan 4; plans 5 and 6 change it)

```python
# devctl/settings.py: stack interfaces implemented in 6.1a
Role = Literal["worker", "reviewer"]
# plan 4 has Stack = Literal["python", "agnostic"]
StackName = Literal["python", "typescript", "agnostic"]


@dataclass(frozen=True)
class ProjectStack:  # plan 6: one [[stack]] table
    name: StackName
    directory: str  # "." or repository-relative POSIX directory; no symlinks, inside the repository


@dataclass(frozen=True)
class App:
    id: int  # [github] <role>_app_id; 0 in the file means unset
    slug: str  # [github] <role>_app_slug; Spec 3 matches agent PR authors against it


@dataclass(frozen=True)
class Escalation:
    every_pr: bool  # default True: Walk; False: Flight


@dataclass(frozen=True)
class ProjectSettings:
    stacks: tuple[ProjectStack, ...]  # sorted by (directory, name); agnostic alone at "."
    repository: str | None  # "owner/name"
    code_owner: str | None  # plan 4's follow-ups: "@login" or "@organisation/team"
    worker_app: App | None  # both Apps recorded, or neither; recorded Apps need repository
    reviewer_app: App | None
    escalation: Escalation
    optional: tuple[str, ...]  # [kit] optional
    excluded: tuple[str, ...]  # [kit] exclude
    source_roots: tuple[str, ...]  # [map] source_roots
    unguided: tuple[str, ...]  # [map] unguided
    map_exclude: tuple[str, ...]  # [map] exclude
    unit_tests: tuple[str, ...]  # [tests] unit

    def owners(self, path: str) -> tuple[ProjectStack, ...]: ...  # innermost directory

    @property
    def agent_identity(self) -> bool: ...  # both Apps recorded

    def owners(self, path: str) -> tuple[ProjectStack, ...]: ...


def load_project(root: Path) -> ProjectSettings: ...
def load_exceptions(root: Path) -> list[ExceptionEntry]: ...
```

Plan 4 removed `GateSettings`, `load_gate`, `Mode`, `CheckContext.gate` and `release_method`. Its follow-ups added `[github] code_owner`, and removed the `[roster]` table that plan 4 first built, with its `Agent` type (follow-up 7). devctl refuses `[agents]`, `[linear]`, `[dispatch]` and `[release]`, and from the follow-ups `[roster]`. Each message says why the table went and to delete it: for `[agents]` and `[roster]`, "rapid-ship does not run agents across several Providers; delete the table". Plan 6 replaces `stack` with `[[stack]]`; devctl then rejects the old key, and the project rewrites it, because the Kit has no `sync` migrations before the documentation release (Spec 1 section 3). By the owner's decision of 2026-10-26, `[escalation]` keeps only `every_pr`, and devctl rejects `kinds` and `revision_rounds` like any other unknown key.

### doctor (plan 4; plans 5 and 6 add items)

```python
# devctl/doctor_items.py
Status = Literal["ok", "missing", "unknown"]


@dataclass(frozen=True)
class Item:
    area: str  # toolchain, guardrails, kit, github, agent identity, skills
    name: str
    status: Status
    detail: str


@dataclass(frozen=True)
class DoctorContext:
    root: Path
    project: ProjectSettings
    owner_get: OwnerGet  # GET with the owner's gh sign-in; raises OwnerReadError
    access: GitHubAccess | None  # None while Agent identity is off


# devctl/doctor_rules.py
# agy's wiring widened .agents/skills/ to .agents/; Codex's adds .codex/
PROTECTED_PATHS: tuple[str, ...]
PYTHON_PROTECTED_PATHS: tuple[str, ...]
TYPESCRIPT_PROTECTED_PATHS: tuple[str, ...]  # plan 6


def ruleset_problems(
    rulesets: Sequence[Mapping[str, object]],
    default_branch: str,
    *,
    every_pr: bool,
    agent_identity: bool,
) -> list[str]: ...  # plan 7's test checks rs-setup's ruleset.json with it
# One call checks common paths once and settings under every stack directory.
# code_owner is [github] code_owner with its @, never the repository's owner.
def codeowners_problems(
    text: str, every_pr: bool, code_owner: str, stacks: Sequence[ProjectStack]
) -> list[str]: ...
```

### Ruleset (plan 7 applies `rs-setup/ruleset.json`; plan 4's doctor checks it)

One active ruleset on `~DEFAULT_BRANCH`. A `pull_request` rule with `required_approving_review_count` 0, `require_last_push_approval` `false`, `allowed_merge_methods` `["squash"]`, and `require_code_owner_review`, `dismiss_stale_reviews_on_push` and `required_review_thread_resolution` set to `true`. `required_status_checks` holds `{"context": "devctl check", "integration_id": 15368}`. `non_fast_forward` and `deletion` rules are present. `bypass_actors` is exactly `[{"actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "pull_request"}]`.

- Plan 4's live trial found that GitHub does not take the Reviewer App's approval: with Agent identity in Flight, GitHub refused the Worker App's merge until the count was 0 and last-push approval was off. Both are off in every Mode, and code-owner review decides who must approve (Spec 1 section 8, step 7).
- doctor accepts an approval count and last-push approval in Walk, and in Flight without Agent identity. With `every_pr = false` and Agent identity on, it reports a count above 0, or `require_last_push_approval` `true`, in any active ruleset on the default branch. Either one makes every agent PR wait for a person, because GitHub takes an approval only from someone with write access, and not from the Reviewer App (Spec 1 section 8, step 7.3).
- doctor requires code-owner review in every Mode, with or without Agent identity, because one ruleset serves every setup (Spec 1 section 8, step 8.6, and section 11).

### Agent identity (plan 4)

```python
# devctl/github/app.py
APP_PERMISSIONS: dict[Role, dict[str, str]]  # Spec 1 section 3


# "rapid-ship/<role>-app/<App ID>"; plan 4's first items, "rapid-ship/<role>-app", had no App ID
def keychain_service(role: Role, app_id: int) -> str: ...
def keychain_private_key(role: Role, app_id: int, keychain: Keychain | None = None) -> bytes: ...


class DevctlError(Exception): ...  # exit 2


def installation_token(
    role: Role,
    repository: str,
    app_id: int,
    *,
    keychain: Keychain | None = None,
    api_url: str = API_URL,
) -> str: ...


# devctl/identity.py: devctl as
GH_COMMANDS = frozenset({"pr", "issue", "api"})


def register(commands: argparse._SubParsersAction[argparse.ArgumentParser]) -> None: ...
```

- A token lives in memory only, one per command. `gh` receives it only as `GH_TOKEN` in its own environment, with `GH_REPO`; git receives it only through `devctl/github/askpass.py`, which reads `RAPID_SHIP_GIT_TOKEN`.
- `rapid_ship/app_keychain.py` keeps its own `keychain_service`, and `rapid_ship/app_flow.py` its own `APP_PERMISSIONS`, because `rapid_ship` cannot import devctl. A parity test keeps them equal to devctl's.

### `devctl hook` and the merge guard (plan 5)

```python
# devctl/hook_protocols.py: the types the rules share, and each wired Harness's protocol; the
# exit-code workaround is documented here
Decision = Literal["deny", "ask"] | None  # None: no decision; the hook never allows
WiredHarness = Literal["claude", "agy"]  # plan 5, and agy from its follow-up; Codex's adds codex
WIRED_TOOLS: Mapping[WiredHarness, tuple[str, ...]]  # the tools each seeded wiring sends
PROTECTED_ASK: frozenset[WiredHarness]  # the Harnesses that run G5: claude


@dataclass(frozen=True)
class ToolCall:  # one Harness's pre-tool event, normalised
    shell: str | None  # the command line of a shell tool
    edits: tuple[Path, ...]  # the absolute, normalised paths a file-edit tool writes
    cwd: Path


@dataclass(frozen=True)
class HookSettings:  # what G5, G7, G8 and the merge guard read from the repository
    agent_identity: bool
    protected: tuple[str, ...]  # Protected-set patterns; empty without a CODEOWNERS file
    repository: str | None  # [github] repository
    reviewer_app_slug: str | None  # with Agent identity on; else None


def read_event(harness: WiredHarness, payload: bytes) -> ToolCall: ...
def answer(
    harness: WiredHarness, decision: Decision, reason: str
) -> tuple[str, int]: ...  # stdout, exit code 0; agy's no decision is {"decision": "allow"}
def failure(
    harness: WiredHarness, message: str
) -> tuple[str, int]: ...  # devctl failed: claude exits 1, agy answers deny with exit 0


# devctl/hook.py
def decide(
    call: ToolCall,
    root: Path | None,  # the repository that holds the call
    settings: HookSettings | None,  # None: unreadable; G5, G7 and G8 give no decision
    branches: Callable[[], LocalBranches],
    *,
    protected_ask: bool = True,  # False for a Harness outside PROTECTED_ASK: no G5
) -> tuple[Decision, str]: ...  # G1 to G5, G7 and G8; run_hook then runs guard on each pr-merge


# devctl/merge_guard.py
@dataclass(frozen=True)
class Merge:  # a way to land a change on the default branch, also through devctl as
    form: Literal["pr-merge", "admin", "push", "rest", "graphql"]  # G3 denies all but pr-merge
    target: str | None = None  # pr-merge: the number, URL or branch; None: the branch's PR
    repository: str | None = None  # pr-merge: the -R or --repo value
    head: str | None = None  # pr-merge: the --match-head-commit value
    command: tuple[str, ...] = ()  # pr-merge: the words, without --match-head-commit


@dataclass(frozen=True)
class LocalBranches:  # read from local git for a git push, a ref path or a bare gh pr merge
    default: frozenset[str]  # origin/HEAD's branch; {"main", "master"} when that ref is missing
    current: str | None  # None: a detached HEAD


def find_merge(
    words: Sequence[str], branches: Callable[[], LocalBranches]
) -> Merge | None: ...  # None: not a merge; reads GitHub for nothing


def guard(
    merge: Merge,  # pr-merge only: G3 denies the other forms
    settings: HookSettings | None,  # None: none were read, so every merge is denied
    owner_get: OwnerGet,
    branches: Callable[[], LocalBranches],
    elapsed: Callable[[], float],  # seconds since the hook run started
) -> str | None: ...  # the denial message; None: no decision
```

`protected` comes from `devctl/codeowners.py`, the matcher the `diff` step also uses, so the hook, the merge guard and the step agree on the Protected set. The hook denies an `admin`, `push`, `rest` or `graphql` form under G3 and reads GitHub for none of them; it reads `LocalBranches` from local git only for a `git push`, a ref path, or a `gh pr merge` that names no pull request. The merge guard reads GitHub only for a `pr-merge`, and only through `OwnerGet`, doctor's reader: `gh api` with `GET` under the owner's sign-in; `merge_guard_github.py` holds those reads. It reads CODEOWNERS from the PR's base branch, never its head, and applies the `diff` step's ledger rule to the PR's file statuses; it never reads an added ledger entry. It requires `--match-head-commit` set to the head commit it read, and its denial gives the exact command to retry. With Agent identity on, it also reads the PR's reviews and requires the Reviewer App's approval of that head commit; without Agent identity it reads no reviews, and while the settings are unreadable it denies every merge. It denies before a read that could end past the hook run's 300-second budget, which every merge on a line shares. It catches its own errors and denies, so a merge that the running guard cannot check does not pass. A hook that fails before it decides is a separate case, which Spec 1 section 4 documents with the exit-code workaround.

### CODEOWNERS (plan 2 seeds it; plans 3 to 7 read or write it)

- Walk has one active line, `* @<owner>`. Without `--owner`, `init` writes it as `# * @<owner>`, and `rs-setup` writes the line.
- The Protected set follows, commented out, as `# /<path> @<owner>` lines, in Spec 1 section 4's order. Flight uncomments them and removes the `*` line.
- The `diff` step and `devctl hook` read `<pattern> @<owner>` lines, commented or not, and never treat `*` as Protected. doctor accepts each path with or without the leading `/`, and requires the Python settings files only for the Python stack.
- As plan 3 built it, the seed has a `##` comment after `/**/CLAUDE.md`: "Harness settings for Workers and Reviewers join with rapid-ship's Spec 2." After the re-scope, plan 5 removes the comment from both CODEOWNERS templates and from this repository's CODEOWNERS, and adds no line: `/.claude/` already covers the Claude Code wiring. agy's wiring widened `/.agents/skills/` to `/.agents/`, and Codex's adds `/.codex/` when it lands. The `/**/` lines keep the leading `/` that the tests' pattern `# /\S+ @<owner>` reads. GitHub documents `**/name` without it, so before Flight confirm that GitHub requests the code owner for a nested `AGENTS.md`, as plan 3's record asks for `ruff.toml`.
- The Python seed lists its four starter Pattern files (plan 5, Task 11), commented out as `# /docs/patterns/python-<name>.md @<owner>`, right after `/.rapid-ship/`, so the set still ends with the check tools' settings files. In an existing project those files do not exist, and GitHub ignores a line for a missing file.
- Plan 6 renders each stack's Protected lines under its directory, such as `# /frontend/package.json @<owner>`. The rule for existing Corrections ledger entries is devctl's, not a CODEOWNERS line. The ledger's format, `/docs/corrections/README.md`, is a CODEOWNERS line, which Spec 3's plan adds.

### Suppressions, PR body, feature and Pattern front matter

Plan 3 built these; Spec 1 section 5 describes them. Plan 5 adds the Pattern `task` key, the `## Lessons` section, and the Evidence line `Over the diff cap: <reason>`, read only inside `## Evidence`, like `Removed tests:`. Plan 6 adds the TypeScript suppressions, with a table of rule names like plan 3's. Plan 5's PR 5.5 adds deptry's inline `# deptry: ignore` comment, whose rule is `deptry` when bare and `deptry:<codes>` with codes, and the allowlist items in `pyproject.toml`, whose rule is `<key under [tool]>:<item>`: each item of vulture's `ignore_names` and `ignore_decorators`, of deptry's `ignore`, of its `per_rule_ignores` arrays and of its `optional_dependencies_dev_groups` and `pep621_dev_dependency_groups`, and each key of deptry's `package_module_name_map`. Plan 6 adds knip's, from `knip.jsonc`. Plan 3 also built these details, which Spec 1 leaves out:

- A suppression's rules join sorted, separated by `,` (`E501,F401`), and an entry's `rule` is normalised the same way. The marker follows the suppression on its line: `# noqa: S603  # rs-exception: EX-1`. The seeded `exceptions.toml` holds comments only.
- [Plan 3's suppression table](2026-10-14-devctl-check.md#task-7-exceptions-step) maps each suppression form to its rule name, such as `type-ignore`, `no-cover`, `mypy:ignore-errors`, `mypy:disable-error-code`, `skip`, `importorskip`, `autouse`, `gitleaks` and `zizmor:a,b`. Every `exceptions.toml` entry uses these names, including those that `rs-setup` writes for existing suppressions (plan 7).
- The rule code lives in `devctl/check/stacks/python.py` (`comments`, `comment_rules`, `marker_rules`) and `stacks/agnostic.py` (`text_rules`).
- In the Evidence section, a command is a list item that starts with a code span, a colon and text, or a fenced block whose first non-empty line starts with `$ ` and that has another non-empty line. `Not covered:` starts a line outside code, with text after the colon. Backticks around a removed test's identity are optional, and `<name>` is `test_x` or `TestA::test_x`.

### Stacks (plan 6)

- `project.toml` and the lock hold one `[[stack]]` table per stack, with `name` and `directory`.
- A stack's templates render under its directory; the common templates render at the root.
- `check` runs the common steps once and each stack's steps in its directory. A stack step's name gains its directory in parentheses, such as `lint (frontend)`, unless the repository has one stack at the root.
- `devctl/check/stacks/<name>.py` supplies each stack's steps, suppression forms, reference kinds and source extensions.

### Stack rendering and reference contracts (plan 6)

```python
# rapid_ship/kit/templates.py
@dataclass(frozen=True)
class KitManifest:
    ...
    new_project: Mapping[StackName, frozenset[str]]


# rapid_ship/kit/stacks.py
def stack_variables(stacks: Sequence[ProjectStack]) -> dict[str, str]: ...


# devctl/check/references.py
def resolve(
    reference: str, context: CheckContext, tracked: TrackedFiles, holder: str
) -> str | None: ...
```

`ProjectSettings.owners(path)` returns all stacks at the innermost directory containing the repository-relative path, sorted by `(directory, name)`, or `()` outside every stack. The rendering module's `ProjectStack` is rapid-ship's own type; rapid-ship never imports devctl. `stack_variables` takes all stacks in exactly one directory, sorted by name, and combines their guide rows and title. `KitManifest.new_project` maps each stack name to layer-relative paths, including `__root__/`; rendering sets `Template.new_project`, which init, status and sync use for filtering.

`resolve` requires tracked settings and referenced files through `TrackedFiles`. The holder is the Pattern's reference path, the guide stating a Rule or a Corrections ledger entry's path. A holder outside every stack uses a unique matching stack. Ambiguity fails with the candidate stacks and advises `test:<path>::<name>` or `check:<step>` with its exact directory-qualified result name, such as `lint (backend)`. Existing unqualified check names retain their holder-based resolution. No new selector syntax is added; one-stack repositories are unaffected. The implementing PR records this in Spec 1 section 5.

### Documentation site pages (plan 7; Spec 3's plan writes its own pages)

- Every page under `docs/start/`, `docs/concepts/`, `docs/guides/` and `docs/reference/` carries YAML front matter with `status`, one of `built`, `in-review` or `designed`, and a non-empty `status_detail` naming the plan or spec, such as `plan 5`, `Spec 1` or `Spec 3`. `GLOSSARY.md` joins Docusaurus's `include` and receives `slug: /reference/glossary`, `status: built` and `status_detail: the glossary` in `parseFrontMatter`.
- `website/page-rules.js` exports `pageProblems(relativePath: string, frontMatter: Record<string, unknown>, content: string): string[]`, which `parseFrontMatter` in `website/docusaurus.config.js` runs on every document. It fails a page under those four directories or `GLOSSARY.md` that lacks a valid `status` or a non-empty `status_detail`, or that contains `100x`, `powerful`, `seamless` or `effortless` in any case. Home (`website/src/pages/index.md`), `ARCHITECTURE.md`, `docs/credits.md`, `docs/superpowers/`, `docs/adr/` and `docs/trials/` are exempt. `website/src/theme/DocItem/Content/index.js` renders a badge such as `Built · Spec 1` above the content when `status` is set.
- This index defines the three page templates and style rules; plan 7 later records them in `docs/AGENTS.md`. Spec 3 consumes this contract directly:
  - **Concept page** (500 to 900 words): title, a one-sentence subtitle, a concrete case before naming the concept, the definition, the model, who does what, limits and next.
  - **Reference page:** synopsis, options with their defaults, exit codes and one example from a real local run or a trial record, with the Kit version and date it was recorded with.
  - **Guide page:** a title that states the outcome, a one-sentence subtitle, the status, "Works with", before you start, the concrete example, numbered steps, what you have now, your own project, "Recorded with" (version and date) and next.
  - **Style rules:** only Home sells; every other page is plain and professional, labels every command or prompt block `Terminal` or `Your coding agent` followed by the expected result from a real run, and cites no Linear ID.

### `rs-health`'s references (plan 7; Spec 3's `rs-garden` reads them)

- `.agents/skills/rs-health/references/audit.md` holds the audit that `rs-health` runs over the whole repository and `rs-garden` over the files changed in its range.
- `.agents/skills/rs-health/references/proposed-task.md` holds the shape of a proposed task: one PR within the diff cap, with acceptance criteria, a test plan and the tasks it waits on. Both skills' tasks follow it.
- `rs-garden` names both files by their repository paths as code spans, not as Markdown links, because a Kit skill's links stay inside its own directory.

## Plan 4: Doctor and Agent identity

**State:** built and merged in PRs #31 (`plan4-settings-tokens`), #32 (`plan4-doctor`) and #33 (`doctor-agent-identity`). Its plan document, [`2026-10-16-doctor-and-agent-identity.md`](2026-10-16-doctor-and-agent-identity.md), holds the tasks and the verification record. The follow-ups below are built on the same PRs. Its live trial (task 10) ran on 2026-10-21. The outline after the follow-ups is the plan as written, without what follow-ups 7 and 9 removed.

### Plan 4 follow-ups, before #31 to #33 merge

The owner's decisions of 2026-10-19 and 2026-10-20 changed plan 4's built code: organisation-owned repositories are supported from the start, which brings backlog item PRO-105 into scope, and rapid-ship does not run agents across several Providers, so devctl knows nothing about them (follow-up 7). The decision of 2026-10-20 to wire Claude Code alone in plan 5 made four of its texts wrong (follow-up 8). The owner's review of PR #27 on 2026-10-20 has `doctor --skills` probe Claude Code alone (follow-up 9). Each change landed on the PR that holds its file and was merged up the stack. Their plan is [Plan 4 follow-ups](2026-10-20-plan4-follow-ups.md). Follow-ups 1 to 4 and 7 to 9 are built. Follow-up 5 ran on 2026-10-26 without its developer half, which the owner left unverified; the re-storing of this repository's two keys is a pending Owner step.

1. **Built: doctor's code owner (#31, #32).** `settings.py` accepts `[github] code_owner`, `"@<login>"` or `"@<organisation>/<team>"`, and the project templates and this repository's `project.toml` record it. `doctor_github.py`'s CODEOWNERS item checks CODEOWNERS against it instead of the repository's owner, and reports the item missing while the key is unset (Spec 1 sections 4 and 6).
2. **Built: the organisation flow (#33).** `rapid_ship/github_app.py` no longer refuses a repository that an organisation owns. When an App must be created and `gh`'s login is an active admin of the organisation, it creates the App through the organisation manifest flow at `https://github.com/organizations/<organisation>/settings/apps/new`. `rapid-ship app --import-key {worker,reviewer}`, in `rapid_ship/app_import.py`, stores a key that a developer generated on GitHub, read on stdin (Spec 1 section 3).
3. **Built: Keychain names (#31, #33).** Each item's name carries the App's ID, `rapid-ship/<role>-app/<App ID>`, in `devctl/github/app.py` and `rapid_ship/app_keychain.py`, with their parity test. Before it creates an App, `rapid-ship app` looks for one whose key the Keychain holds. It re-stores an item with the old name under its new name, reading the App ID from the item's account, and leaves the old item in place. Owner step: the owner's two items of 2026-10-19 still have the old names until the owner runs `uv run rapid-ship app` once on #33.
4. **Built: text that the owner's review of 2026-10-19 made wrong (#31, #32):**
   - the `[dispatch]` removal message in `settings.py` no longer says that the Lead brief's Focus caps parallel Workers; rapid-ship takes no notice of how many Sessions run;
   - `probed_harnesses` in `doctor_skills.py` lost its note `(Spec 1 section 6, a Proposal)`: the owner accepted it.
5. **Run, without the developer half: the organisation trial.** On a test organisation, an admin runs `rapid-ship app`; a developer, made an App manager of both Apps, generates a key and imports it with `--import-key`; and `./devctl doctor` passes with a team as the code owner. The trial settles whether an App manager may generate a private key (Spec 1 section 11). On 2026-10-26, the [trial record](../../trials/2026-10-26-organisation-trial.md) shows the admin half passing on `vest-fyi`. The admin's `rapid-ship app` created both Apps through the organisation manifest flow and installed them on `vest-fyi/rs-org-trial`. `--import-key` then stored keys that the admin generated, and `./devctl doctor` printed `19 ok, 0 missing, 0 unknown` with `@vest-fyi/maintainers` as the code owner. No account that is a member but not an admin was available, and the owner decided the same day to leave the developer half unverified: a team member gets their key from an organisation admin (Spec 1 sections 3 and 8). The trial found two defects: doctor's CODEOWNERS item passed while GitHub reported the team as an unknown owner (PRO-147), and the missing-key messages point to an App settings page without the key section (PRO-148).
6. **Done: this repository's Agent identity.** The owner created the Worker App (ID 5376519, `proxy-hatch-rs-worker`) and the Reviewer App (ID 5376520, `proxy-hatch-rs-reviewer`) with `rapid-ship app` on 2026-10-19, and installed both on `proxy-hatch/rapid-ship`. #33 records their IDs and slugs under `[github]` in `.rapid-ship/project.toml`, which turns this repository's Agent identity on. The message of the commit that records them says that `./devctl doctor` reported all four Agent identity items ok. The doctor output and its exit code were not kept; plan 4's verification record on #33 says what is known.
7. **Built: no `[roster]` in devctl (#31 to #33).** The owner's decision of 2026-10-20 descopes running agents across several Providers (Spec 1 section 1), so devctl knows nothing about Providers. On #31, `settings.py` dropped `[roster]` with its `Agent` type, and the project templates and this repository's `project.toml` dropped the commented table. `settings.py` kept the `Harness` alias, which `harness.py` imports on #32, until follow-up 9 deleted it; follow-up 8 corrected its comment first. devctl refuses a leftover `[roster]` table and the `[agents]` table with "rapid-ship does not run agents across several Providers; delete the table", which names no skill (2fa9963). In `tests/devctl/test_devctl_settings.py`, `test_a_leftover_roster_is_refused_and_names_rs_providers` became `test_a_leftover_roster_is_refused`, and the `REPLACED_BY` entries for `agents` and `roster` no longer name `rs-providers`. The test is new on #31, so the rename removes no test from #31's base and needs no `Removed tests:` entry. #31's comments, guides and plan text no longer name `rs-providers`, and plan 4's plan document no longer describes the Roster or the Harness sign-in items as built (95438b9). On #32, doctor dropped its Harness sign-in items, with `doctor_signin.py` and the agy sign-in probe in `harness.py`, and `--skills` probes each of `claude`, `codex` and `agy` on `PATH`, which follow-up 9 narrowed to `claude` (Spec 1 sections 4 and 6). #32 and #33 changed their own text that named `rs-providers` in 6a65864 and 3c7ecb5. On #33, the merge of #32 moved the tests that each Harness gets only its own sign-in variables from the deleted sign-in items to `--skills`, and follow-up 9 kept Claude Code's case alone (2172517).
8. **Built: text that plan 5's Claude Code wiring made wrong (#31 to #33).** The owner's decision of 2026-10-20 has plan 5 wire the Harness guardrails for Claude Code alone; Codex and agy wait for the hook spike (Spec 1 section 4). On #31, the comment on `Harness` in `settings.py` stopped saying the Kit wires all three; it became `# the Harnesses doctor --skills probes (Spec 1 section 6)` (b0bedf9), before follow-up 9 deleted the alias. ARCHITECTURE.md's CODEOWNERS bullet says "`.claude/` already covers the Claude Code wiring; Codex's and agy's wiring files join the set when they land." in place of "The Harness settings join it with plan 5.", and its plan 5 bullet follows plan 5's goal below. The copies of these texts in plan 4's plan documents changed with them. On #32, the last sentence of the comment on `PROTECTED_PATHS` in `doctor_rules.py` says that Codex's wiring adds `.codex/` and agy's widens `.agents/skills/` to `.agents/`, as in the doctor sketch above (58d52a5), and the merge of #31 in 95cbd8a brought ARCHITECTURE.md's two bullets and the plan document's copies. On #33, the merge of #32 in 11a5048 brought ARCHITECTURE.md's two bullets. Task 11 of the follow-ups plan records it.
9. **Built: `doctor --skills` probes Claude Code alone (#31 to #33).** The owner's review of PR #27 on 2026-10-20 has `doctor --skills` probe Claude Code alone until another Harness's integration lands, after the PRO-139 spike (Spec 1 section 6). On #32, `--skills` adds its temporary worktree and asks one headless Claude Code Session which skills it can load, only when `claude` is on `PATH`. The codex and agy probe code goes with its tests: their models, arguments and parsers in `harness.py`, with its import of the `Harness` alias, and their entries and the note on Google's consumer terms in `doctor_skills.py`. Each test removed against its PR's base is declared under `Removed tests:` in that PR's body, with the test that covers what remains. Built on #31: `settings.py` dropped the `Harness` alias, because no setting names a Harness and #32 needs no type for three Harnesses once it probes Claude Code alone (a24ee32). Plan 4's plan document on #31 says that #32 narrows the probe, and its task 10 expects one `skills (claude)` item and no longer warns about Google's consumer terms (d7529c5). #31's guides do not describe the probe. Built on #32: `probed_harnesses` names `claude` only when it is on `PATH`; without it, the skills item is missing with "claude is not on PATH", and codex and agy are never started. `harness.py` keeps Claude Code's arguments, `PROBE_MODEL` and parser, and the tests of the codex and agy probes went (c05e443). `doctor.py`'s `--skills` help and the root AGENTS.md doctor line no longer say "one headless Session per Harness", and ARCHITECTURE.md's plan 4 bullet and plan 4's plan document describe the Claude Code probe (c05e443, 0700157). Built on #33: the merge of #32 kept the claude case alone in the `--skills` tests of each Session's sign-in variables, and made `test_a_session_gets_its_harness_sign_in_and_no_devctl_as_variable` probe claude instead of agy (2172517). `SIGN_IN_VARIABLES` in `doctor_items.py` no longer names codex or agy (3e7ad36). No test function is removed against #32; #33's body names the dropped codex and agy cases. ARCHITECTURE.md's `--skills` bullet describes the Claude Code probe, and Step 13 of plan 4's pending Owner steps expects one `skills (claude)` item when `claude` is on `PATH` (e4ae4e2). Task 12 of the follow-ups plan records it.

### Plan 4 outline

**Goal:** Give devctl `doctor`, with `--skills`, and give the owner optional Agent identity: `rapid-ship app`, the token code and `devctl as`. Move the settings to the re-scope: the escalation list and each App's ID and slug, with `[agents]`, `[linear]`, `[dispatch]` and `[release]` removed and `gate.toml` no longer read.

**Method:** a fresh branch from the head of #30 brings over only the surviving code of `codex/github-commands` (head `901bd43`): cherry-pick where a commit applies cleanly, copy otherwise, then reshape. It landed as three reviewed PRs, #31 to #33; most of its code was reviewed on the old branch.

| Source on `codex/github-commands` | In plan 4 |
| --- | --- |
| `98082fb`, `de800ae`: the two `process.py` fixes, `process.first_line` and `run_process` finishing when macOS refuses SIGTERM | Applied by hand to the template, with their tests; `sync` regenerates the vendored copy and the lock |
| `1eb138d`: the REST client | Copied: what doctor and `devctl as` use |
| `620e5ff`, `f5177ba`: token minting and the askpass helper | Copied, without the Claim-only git helpers |
| `0c2b27f`, `51c9300`: doctor's local items and sign-ins | Copied, without the Linear item; follow-up 7 removed the sign-in items |
| `ebe3bd2`: doctor's GitHub and App items | Copied; App items only with Agent identity on; ruleset and CODEOWNERS read `[escalation]` |
| `013cdac`: `doctor --skills` | Reshaped: a temporary worktree at `HEAD` with the owner's git, no App fetch |
| `f9c3872`: worktrees | Only `probe_worktree`, reshaped |
| `3eec7a1`, `901bd43`: `rapid-ship app` | Cherry-picked or copied |
| `db12380`, `d44b673`, `eb2faa1`, `788375f`, `0b20f0b`, `6563e9a`, `2c0a333`, `9c0adcc`, `e3380ea`, `cd6fde6` | Not brought over: `dispatch`, `claims`, `claim_status`, `release`, `records`, `pr`, `review`, `merge`, the gate log and the Session registry, about 2,100 lines plus their tests |

**Files:**

- Templates, then vendored with `sync`: `rapid_ship/templates/common/tools/devctl/devctl/` `process.py`, `settings.py`, `cli.py`, `doctor*.py`, `harness.py`, `identity.py`, `github/`, `check/steps.py`, `check/diff.py`, `check/kit.py`, `check/stacks/python.py`; `tools/devctl/pyproject.toml` and `uv.lock`; `rapid_ship/templates/{python,agnostic}/.rapid-ship/project.toml` and `kit.toml`; `common/.rapid-ship/gate.toml` is deleted.
- `rapid_ship/cli.py`, `rapid_ship/github_app.py`; root `pyproject.toml` and `uv.lock`.
- This repository's `.rapid-ship/project.toml`, edited in place because it is seeded, and its `.rapid-ship/gate.toml`, deleted.
- Tests: `tests/devctl/test_devctl_settings*.py`, `test_devctl_doctor*.py`, `test_devctl_harness.py`, `test_devctl_github_api*.py`, `test_devctl_github_app*.py`, `test_devctl_askpass*.py`, `test_devctl_identity*.py`, `test_devctl_probe_worktree.py`, `github_fakes.py`, `github_fixtures.py`, `fixtures/github/`; `tests/test_kit_app*.py`; `tests/conftest.py`.
- Tests that use what task 2 removes: `tests/devctl/check_workspace.py`, `test_devctl_diff_removed_tests.py`, `test_devctl_check_cli.py`, `test_devctl_cli.py` for the `gate.toml` error, and `tests/test_kit_contents.py` for the seeded `gate.toml` and the `linear` and `dispatch` tables.
- Docs: `README.md`, `ARCHITECTURE.md`, the root `AGENTS.md` (its link to `gate.toml`), `rapid_ship/AGENTS.md`, `rapid_ship/templates/AGENTS.md`, `tools/AGENTS.md`, `tests/AGENTS.md`, the status lines of Spec 1, this index and the rapid-ship design, and the trial record under `docs/trials/`.

**Tasks:**

1. Branch from #30's head. Apply `98082fb`'s `process.first_line` and `de800ae`'s `_kill_group` fix to the template's `process.py`, with their tests, then run `uv run rapid-ship sync --in-place`. Neither commit cherry-picks cleanly onto #30: both carry `kit.lock` hunks for other hashes, and `98082fb` also edits `github/app.py` and `worktrees.py`, which #30 lacks. Never cherry-pick a `kit.lock` hunk.
2. Settings: `[escalation]` and each App's ID and slug; remove `[agents]`, `[linear]`, `[dispatch]`, `[release]`, `GateSettings` and `CheckContext.gate`. The `diff` step drops its Flight note. The project templates and this repository's `project.toml` follow. The Kit stops seeding `gate.toml`, and this repository deletes its own copy and the root AGENTS.md link to it.
3. The REST client, App tokens and the askpass helper, with PyJWT. Tests against a fake HTTP server and a fake `security`, labelled simulated.
4. doctor's core and local items, without the Linear item.
5. doctor's GitHub items: the ruleset for Walk and for Flight with and without Agent identity, CODEOWNERS against `every_pr`, delete branch on merge, fork workflow approval, the plan-limit message; App items only with Agent identity on.
6. `doctor --skills`: a detached worktree at `HEAD` in a temporary directory; `claude` when it is on `PATH`.
7. `rapid-ship app`, printing each App's ID and slug, with the parity test for the Keychain services and permissions.
8. `devctl as`: `push` and `gh`, every refusal, the token only in the child's environment; tests with fake `gh` and `git` executables and a local bare repository.
9. Guides and ARCHITECTURE.md; `uv run rapid-ship sync --in-place`, then `uv run rapid-ship status --strict`.
10. Live trials, an Owner step: `rapid-ship app` on a scratch repository; Agent identity end to end, including whether GitHub counts the Reviewer App's approval; doctor reading the applied ruleset; a GitHub Free private repository's ruleset answer.
11. Verification and record.

## Plan 5: Kit standards and Harness guardrails

Its plan document, [Kit standards and Harness guardrails](2026-10-21-kit-standards-and-guardrails.md), holds the tasks of the five PRs below and lands in PR 5.1.

**State:** PR 5.1 is built in #35 (`plan5-hook-spike`): the hook spike's [trial record](../../trials/2026-10-21-hook-spike.md) and the document changes it needs. PR 5.2 is built on `plan5-guardrails`, Tasks 2 to 7: `devctl hook claude pre-tool` with G1 to G5, G7, G8 and the merge guard, the seeded `.claude/settings.json`, and doctor's Harness wiring item. Its live trial, Task 8, ran on 2026-10-23 and is recorded in [its trial record](../../trials/2026-10-23-harness-guardrails.md). PR 5.3 is built on `plan5-standards`, Tasks 9 to 14: the README.md and ARCHITECTURE.md seeds with map rule 8, `doctor --settings`, the Pattern `task` key and Lessons section, the Python starter Patterns and the performance Pattern, the `SKILL.md` rule, the diff cap and the ledger rule, and one CI concurrency group for each push run. PR 5.4 is built on `plan5-settings-migrations`, Tasks 15 and 16: comments on each seeded settings key's contract, after the owner relaxed Task 15's comment on every key on 2026-10-25, and a test that holds each seed to its loader; the loaders' errors that name what each key accepts, and their checks of `[map]` and `[tests]` paths and of `[kit] optional`. By the owner's decision of 2026-10-25, PR 5.4 builds no `sync` migrations before the documentation release (plan 7's PR 7.4), and map rule 5's `task` and Lessons, rule 7's regular `SKILL.md` and rule 8's links fail at once, without the warning period that PR 5.3 gave them. The spike changed one thing in them: Claude Code's `Monitor` tool runs shell commands, so the wiring, `read_event` and doctor's wiring item cover `Monitor` too (plan 5's Task 1 Step 9). PR 5.5 is built on `plan5-dead-code`, Task 17: the `dead-code` check step for Python, with vulture and deptry. The step blocks a project without its settings, and the exceptions step fails on the dead-code tools' unmarked suppressions, with no warning period.

**Follow-ups:** the [agy wiring](2026-10-26-agy-wiring.md), backlog item PRO-155, on `agy-wiring`. The owner decided on 2026-10-26, after agy's interactive runs (PRO-143), to wire agy before the documentation release: a seeded `.agents/hooks.json`, `devctl hook agy pre-tool` without G5, doctor's agy wiring item, and `/.agents/` in the Protected set in place of `/.agents/skills/`. The [Codex wiring](2026-10-27-codex-wiring.md) adds the seeded `.codex/hooks.json`, its protocol without G5, doctor’s wiring probe and `/.codex/` in the Protected set.

**Goal:** Run the hook spike in Claude Code, Codex and agy first. Then ship the standards and guardrails every project works under: `devctl hook` with G1 to G5, G7, G8 and the merge guard, and its seeded wiring for Claude Code; the README.md and ARCHITECTURE.md seeds with map rule 8, and `./devctl doctor --settings`; the Pattern `task` key and Lessons section, with the Python starter Patterns; the `SKILL.md` rule; the 1,500-line diff cap with its escalation kind, and the ledger rule; a CI concurrency group for each push run; documented and validated settings; and the `dead-code` check step for Python, with vulture and deptry. Plan 5 wires no other Harness: the spike's report decides whether a follow-up, with its own plan, adds the wiring for Codex or agy (Spec 1 section 4).

**PRs**, in order. Each is reviewed and merged on its own, and its last task records its verification:

| PR | Tasks | Content |
| --- | --- | --- |
| 5.1 | 1 | The hook spike, backlog PRO-139: a trial record, and the Spec 1 edits its result needs. No product code |
| 5.2 | 2 to 8 | Guardrails: `devctl hook`, the merge guard, the Claude Code wiring and the CODEOWNERS comment, with their live trial |
| 5.3 | 9 to 14 | Standards: the seeds, `doctor --settings`, map rules 5, 7 and 8, the Python starter Patterns, the diff cap, the ledger rule and the CI concurrency |
| 5.4 | 15 and 16 | Settings: documented seeds, and no `sync` migrations before the documentation release |
| 5.5 | 17 | The `dead-code` step: vulture and deptry, deptry's inline comment and their allowlist items as suppressions, doctor's checks of their settings, and this repository's dead code |

If review finds a PR too large, it splits at a task boundary.

**Files:**

- 5.1: this plan's document, `2026-10-21-kit-standards-and-guardrails.md`; the trial record `docs/trials/2026-10-21-hook-spike.md` and `docs/trials/AGENTS.md`; Spec 1's status line and sections 3, 4, 6, 10 and 11, where the result and plan 4's merge change them; this index; and the text that called plan 4 unmerged or untagged, in `AGENTS.md`, `ARCHITECTURE.md`, `README.md`, `docs/superpowers/AGENTS.md` and plan 4's two plan documents.
- 5.2: devctl templates under `rapid_ship/templates/common/tools/devctl/`, then vendored with `sync`: the Kit version in `pyproject.toml`, `uv.lock` and `devctl/__init__.py`; and in `devctl/`, `codeowners.py`, `command_line.py`, `hook.py`, `hook_protocols.py`, `merge_guard.py`, `merge_guard_github.py`, `doctor_wiring.py`, `cli.py`, `check/diff.py`, `doctor_items.py`, `doctor_github.py` and `doctor_local.py`. Kit templates: `common/.claude/settings.json`, `common/.github/CODEOWNERS`, `python/.github/CODEOWNERS`, `kit.toml`. This repository: the version in `pyproject.toml` and `uv.lock`; `.github/CODEOWNERS`, edited in place; `.claude/settings.json`, created by `sync`, and `.claude/AGENTS.md`; and `.rapid-ship/exceptions.toml`, for EX-12. Tests: `tests/devctl/test_devctl_codeowners.py`, `test_devctl_hook*.py`, `test_devctl_merge_guard*.py`, `fixtures/hooks/claude/`, `test_devctl_doctor_wiring.py`, `test_devctl_doctor_local_limits.py`, `test_devctl_diff_rules.py`, `test_devctl_diff_removed_tests.py`, and `tests/test_kit_contents.py`.
- 5.3: devctl templates: `check/map.py`, `check/map_skills.py`, `check/markdown.py`, `check/diff.py`, `check/evidence.py`, and `doctor.py` and `doctor_local.py` for `--settings`. Kit templates: `common/README.md`, `common/ARCHITECTURE.md`, `common/AGENTS.md`, `python/AGENTS.md`, `common/docs/patterns/README.md`, the Python starter Patterns with their reference code and tests under `python/`, `python/pyproject.toml` and `python/.github/CODEOWNERS` for the starter Patterns, `{python,agnostic}/.rapid-ship/project.toml` for the new escalation kind, `common/.github/workflows/devctl-check.yml`, `kit.toml`. This repository: the root `AGENTS.md` and `.rapid-ship/project.toml`, edited in place, and the workflow through `sync`. Tests: `tests/devctl/test_devctl_map_*.py`, `test_devctl_diff_*.py`, `test_devctl_evidence_step.py`, `test_devctl_doctor*.py`, `test_devctl_ci_templates.py`, `tests/test_kit_contents.py`, `tests/test_kit_templates*.py`.
- 5.4: devctl templates `settings.py`, `check/map.py` and `check/map_skills.py`. Kit templates: every seeded TOML file and the CI workflow, for their comments. Tests: `tests/devctl/test_devctl_settings*.py`, `tests/devctl/test_devctl_map_*.py` and `tests/test_kit_seed_keys.py`.
- 5.5: devctl templates `check/stacks/python_dead_code.py`, `check/__init__.py`, `check/exceptions.py`, `check/stacks/python.py`, `doctor_local.py`, `settings.py` and `command_line.py`. Kit templates: `python/pyproject.toml` and `python/tests/test_settings.py`. This repository: `pyproject.toml`, `uv.lock` and `.rapid-ship/exceptions.toml`, and the files whose findings it fixes or marks. Tests: `tests/devctl/test_devctl_dead_code.py`, `test_devctl_exceptions_allowlists.py`, the exceptions-step, step-order, guardrail, settings and integration tests, and `tests/test_kit_contents.py`.
- Docs, in each PR: `ARCHITECTURE.md`, the template and directory guides, and the trial record under `docs/trials/`.

**Tasks:**

1. The hook spike (PRO-139), an Owner step that an agent prepares. In Claude Code, Codex and agy, in a lead Session, inside a subagent and in a headless Session, record: whether `PreToolUse` fires for shell and file-edit tools; whether Codex hooks can ask; how each Harness treats a hook's exit 1, uv's exit 2, a hook timeout and the hook's deny answer; the fields each event carries, the working directory included; the review in Codex's `/hooks`; and the time a `devctl hook` run adds to each tool call. Write the trial record, and change Spec 1 where the result differs from it. The owner decides from the measured time whether G1 to G4 stay in the hook, and from the record whether a follow-up adds the wiring for Codex and for agy, Codex's without G5 if its hooks cannot ask. Each such follow-up gets its own plan. Built in 5.1: Claude Code's hooks fired in every Session kind, and its `Monitor` tool runs shell commands, so plan 5 wires `Monitor` too. The owner kept G1 to G4 in the hook, and made the Codex wiring without G5 and the agy decision after its interactive runs (PRO-143) backlog items.
2. Move the Protected-set reader and matcher from `check/diff.py` into `codeowners.py`, with no change in behaviour.
3. `devctl hook`'s rules: G1 to G5, G7 and G8 on a normalised tool call, with G3 denying `gh pr merge --admin`, each `gh api` form of Spec 1 section 4 and each form of `git push` to the default branch, tested from a table of command lines and edits, and G1 to G4 with unreadable settings.
4. Claude Code's hook protocol: its event JSON in, its decision format and exit code out, from recorded fixtures. An internal error exits 1, and `hook_protocols.py` documents the exit codes as a workaround.
5. The merge guard: `find_merge` for each form, run directly and through `devctl as <role> gh`, with G3 denying the `admin`, `push`, `rest` and `graphql` forms, and `push` with `origin/HEAD` present and missing; `guard` on `gh pr merge` against a fake `OwnerGet` for passed, pending, failed and missing check runs, Protected paths at the base, renames, ledger changes, entries added as `open` and as `implemented`, neither Protected, a merge without `--match-head-commit` or naming another commit, denied with the exact retry, and a PR it cannot read or an error inside the guard, both denied; with Agent identity on, the Reviewer App's approval of the head commit, and no review, another login's approval, an approval of an older commit or a later request for changes, each denied; unreadable settings, denied; no GitHub read for any other command.
6. The seeded `.claude/settings.json`, `kit.toml`, doctor's wiring item, and this repository's wiring through `sync`.
7. The placeholder comment about Harness settings, removed from both CODEOWNERS templates and from this repository's CODEOWNERS. `/.claude/` already covers the wiring, so doctor's `PROTECTED_PATHS` stays as it is.
8. Live trial, an Owner step: each rule in Claude Code, in the lead Session and inside a subagent; the merge guard on real PRs through `gh pr merge` and `devctl as worker gh pr merge`, with Agent identity on also before and after the Reviewer App approves, and G3 denying a merge through `gh api` and a `git push` to the default branch.
9. The README.md and ARCHITECTURE.md seeds, the root guide's new rows, and map rule 8. `./devctl doctor --settings`, which reads and validates only the settings, and makes no GitHub request. The root guide asks each Session to run it first unless the Session runs the full doctor, as `rs-preflight` does (Spec 1 section 6).
10. The Pattern `task` key and `## Lessons` section: the seeded README and map rule 5.
11. The Python starter Patterns, for error handling, configuration and input validation, with reference code and tests in the new-project skeleton, passing map rule 5 and `./devctl check` on a new project; and the Python performance Pattern, which documents py-spy, with its profiling entry point and enforcing check in the skeleton (Spec 1 section 4).
12. The `SKILL.md` rule in map rule 7.
13. The diff cap: 1,500 lines, its exclusions and the `Over the diff cap:` declaration; the seeded escalation kind; and the ledger rule in the `diff` step: a change to an existing entry is Protected, and an added entry is not checked.
14. A concurrency group for each push run in the CI workflow, which zizmor still passes.
15. Documented seeds: a short comment on each key's contract in every settings file the Kit ships whose format allows comments, such as the TOML files, CODEOWNERS and the CI workflow, where the key's name and value do not show it (relaxed on 2026-10-25 from a comment on every key); the loaders' range and value checks, errors that name what each key accepts, and the test that holds each seed to its loader.
16. No `sync` migrations before the documentation release (plan 7's PR 7.4), by the owner's decision of 2026-10-25: map rules 5, 7 and 8's new parts fail at once, without PR 5.3's warning period.
17. The `dead-code` step for Python: vulture and deptry as dev dependencies, run through `uv run --locked`, with vulture's kinds fixed on the command line and every deptry rule on; deptry's inline comment and the allowlist items in `pyproject.toml` as suppressions; the step blocked for a project without the tools or vulture's `paths`; doctor's Python floor and devctl exclusions for the new settings; the seed passing the step; and this repository's dead code fixed or listed, with `cryptography` declared directly. An Owner step approved the two new dev dependencies on 2026-10-25.

## Plan 6: TypeScript stack and several stacks in one repository

**Plan:** [TypeScript Stack and Several Stacks](2026-10-26-typescript-and-stacks.md), merged in its own documentation PR, #52.

**State:** built. devctl accepts several stacks and runs each stack's steps in its directory, and `init` renders each stack in its directory. The TypeScript stack has its check steps, installation, CI Node setup, doctor floors, suppression and reference readers, Vitest rules, templates and starter Patterns. Its [live trial](../../trials/2026-12-10-typescript-and-stacks.md) passed on 2026-12-10. The [detailed plan](2026-10-26-typescript-and-stacks.md) defines the split and verification limits.

**Goal:** Let several stacks share a repository and add TypeScript, so a Python backend and React TypeScript frontend pass `./devctl check` from day one.

Each PR below is one Task. The numbered Units retain the original outline's numbering and each has a test-first cycle.

| PR | Units | Content |
| --- | --- | --- |
| 6.1a | 1, 1b, 4, 3a, 5 | devctl settings and temporary lock reader, JSONC/Node helpers, stack ownership, tracked references and doctor |
| 6.1b | 2, 14, 3b | init, detection, lock rewrite, directory rendering and repository seeds; PRO-159/161 stay here |
| 6.2a | 6, 12a, 9 | TypeScript steps, install, CI Node.js and doctor |
| 6.2b | 7, 8 | Suppressions, tracked references, Vitest diff policy, spaced declarations and Rule references |
| 6.3 | 10, 11, 12b, 13 | Templates, Patterns, integration tests, live trial and removal of devctl's temporary older-lock reader |

6.1a follows merged PRO-166 #48, PRO-147 #51 and PRO-152 #50; it preserves PRO-155 #49. The next three PRs may build in parallel from 6.1a. 6.3 follows merged 6.1b and 6.2a; its Patterns also wait for 6.2b. Each stays under 1,500 counted lines. Unit 14 stays in 6.1b; if margin is insufficient, split other independent work at a Unit boundary or obtain owner acceptance before declaring an overage.

**Files and Units:** the linked plan gives exact paths, interfaces, commands and expected failures/passes. Their ownership is:

1. `[[stack]]` settings, devctl's temporary older-lock reader, seed comments and all old-key fixtures; rewrite this repository's settings in place.
2. Stack CLI options, detection proposals that write nothing, rapid-ship's lock writer and required older-lock rewrite. Sync never migrates existing seeded files.
3. Unit 3a: per-stack doctor and CODEOWNERS errors, plus Python settings at depth in PRO-158's Kit fallback if it merged first. Unit 3b: common repository seeds, one combined guide and navigation row per directory, typed manifest and create-only rendering. Preserve Claude Code, agy and Codex wiring; PRO-142 wires Codex before the documentation release, outside this plan.
4. Common checks once, stack steps in their directories, innermost ownership and tracked reference resolution. A no-owner holder uses its unique matching stack; ambiguity names candidates and asks for a stack-scoped reference.
5. This repository's root Python checks retain their names/order; document and verify 6.1a.
6. Prettier, ESLint, tsc, knip, Vitest and npm audit; missing installed tools block, audit can run from a lock alone, no-lock audit/install gives install advice. `check --install` installs each TypeScript stack first.
7. TypeScript suppressions and knip allowlists, tracked ESLint/type references, with type checker selected by target suffix in shared directories.
8. Vitest identities, dynamic titles reported unchecked, apostrophes preserving closing brackets, removals and tautologies; backticked spaced identities work in evidence and Rule references.
9. Node.js/npm and TypeScript doctor items, knip floor integration test, TypeScript settings at depth in the merged PRO-158 fallback, and contributor prerequisites from 6.2a.
10. TypeScript templates and React skeleton, tested at root and nested `app/` with Python sharing the directory. One guide combines both stacks; colliding new skeletons refuse before writes or commits.
11. TypeScript starter Patterns and performance Pattern, with reference code and tests. Existing map behavior is source evidence until the golden-paths library (PRO-167) replaces the feature map; this plan adds no command or check for it.
12. Unit 12a: pinned `setup-node` when a package lock exists and full checks with install. Unit 12b: remove devctl's temporary older-lock reader and run network integration tests for TypeScript and Python/TypeScript directories.
13. Owner live trial, documents and verification. Depends on PRO-156/157's merged sandbox setting, including restart; adds only observed TypeScript/npm needs.
14. PRO-159 and PRO-161 in 6.1b: origin-derived repository and option A's empty first commit, rollback and all commitless fixtures. With implementation, update Spec 1 section 8: init first, owner-terminal default-branch push before the ruleset blocks direct pushes, then Setup-branch push and PR. Plan 7 depends on that ordering.

Unit 1b separates JSONC and Node helpers from settings for independent review. This document updates the five shared contracts above for other plans; Conventions, Layout, Built interfaces and the Kit manifest example remain unchanged. Spec 3's PR 3.7 owns the optional-key rename; plan 7 uses current reader APIs/names until then.

## Plan 7: `rs-setup` and `rs-health`

Its plan document, [`2026-10-26-rs-setup-and-rs-health.md`](2026-10-26-rs-setup-and-rs-health.md), merged on 2026-11-07. Its code PR 7.1a merged on 2026-11-07, 7.1b on 2026-11-08, and 7.2 and 7.3 on 2026-11-10. PR 7.4, the documentation release, is GA.

**State:** built. The engineering skills, `rs-setup`, `rs-health` and the documentation site are done, and the [live trial](../../trials/2026-12-10-rs-setup-and-rs-health.md) of the two setup skills ran on 2026-12-10 in Claude Code. PR 7.4 is GA, at `v1.0.0`. Not covered: Sessions of the setup skills in Codex or agy.

**Goal:** Ship the Kit's first skills (`rs-codebase-design`, `rs-writing-for-agents`, `rs-tdd`, `rs-diagnosing-bugs`, `rs-pr`, `rs-writing`, `rs-ponytail`, `rs-setup`, `rs-health` and the optional `rs-contribute`), retire `rapid-ship-engineering`, trial `rs-setup` and `rs-health`, apply `rs-setup`'s GitHub settings to this repository, and rewrite the documentation site for GA once Spec 3 is built.

**Code PRs:** 7.1a first; 7.1b, 7.2 and 7.3 may proceed in parallel once its head exists. 7.4’s structure may start independently, but it lands last. Each PR records its verification.

| PR | Tasks | Content |
| --- | --- | --- |
| 7.1a | 1 | `rapid_ship/upstream.lock`, the verbatim forks `rs-codebase-design` and `rs-writing-for-agents`, and the skill test harness |
| 7.1b | 2 to 4 | The patched forks (`rs-tdd`, `rs-diagnosing-bugs`, `rs-pr`), `rs-writing`, `rs-ponytail`, and `rapid-ship-engineering` retired |
| 7.2 | 5 and 6 | `rs-setup`, its `ruleset.json` and its references |
| 7.3 | 7 and 8 | `rs-health` with `references/audit.md` and `references/proposed-task.md`, and the optional `rs-contribute` |
| 7.4 | 11 and 12 | The documentation site, the trial records of Tasks 9 and 10, and GA (`v1.0.0`) |

Prepare 7.2 and 7.3 in parallel, but land 7.3 before 7.2: Setup consumes Health's proposed-task reference. Merge `origin/main` containing 7.3 before 7.2's green tests and final validation.

Tasks 9 and 10 are Owner steps. Early Task 10 application was approved on 2026-10-28; a read of 2026-12-10 verified the settings live, and Task 10 is [recorded](../../trials/2026-12-10-rapid-ship-github-settings.md). GA includes Spec 3, so 7.4 lands as one PR once Spec 3 is built and Tasks 9 and 10 are recorded.

**Files:**

- 7.1a and 7.1b: Kit skills under `rapid_ship/templates/common/.agents/skills/`, each with its generated `.claude/skills` link: `rs-codebase-design/` and `rs-writing-for-agents/` in 7.1a; `rs-tdd/`, `rs-diagnosing-bugs/`, `rs-pr/`, `rs-writing/` and `rs-ponytail/` in 7.1b. `rapid_ship/upstream.lock`. Removed in 7.1b: `rapid_ship/skills/rapid-ship-engineering/` and its `.agents/skills` and `.claude/skills` links. Updated in 7.1b: the root-guide seeds, the root `AGENTS.md`, `rapid_ship/AGENTS.md`, `.agents/AGENTS.md`, `.claude/AGENTS.md`, `docs/getting-started.md`, `docs/credits.md`. Tests: `tests/test_kit_upstream.py` with `tests/fixtures/upstream/`, `tests/test_kit_skills.py`, `tests/test_skill_discovery.py`, `tests/devctl/test_devctl_evidence_step.py`, `tests/test_kit_contents.py`.
- 7.2: `rs-setup/` with `ruleset.json` and its references (`references/agent-identity.md`, `references/stylistic-options.md`, `references/known-failures.md`, Claude Code's sandbox setting from Spec 1 section 8, step 6); `rapid_ship/kit/init.py`'s dirty-tree refusal line. Tests: `tests/devctl/test_devctl_ruleset_json.py`, `tests/test_kit_skills.py`, `tests/test_kit_init.py`.
- 7.3: `rs-health/` with `references/audit.md` and `references/proposed-task.md`; `rs-contribute/`; `rapid_ship/templates/kit.toml`; devctl's `settings.py` and the `.rapid-ship/project.toml` seeds. Tests: `tests/test_kit_health_and_contribute.py`, `tests/devctl/test_devctl_settings.py`.
- 7.4: `website/` (config, sidebar, page rules, status badge, Home), the site's pages under `docs/start/`, `docs/concepts/`, `docs/reference/` and `docs/guides/`, `README.md`, and the GA version and texts; `docs/getting-started.md` and `asset/public/banner.jpeg` are deleted.
- Docs, in each PR: `ARCHITECTURE.md` and the trial records under `docs/trials/` (on `plan7-site`).

**Tasks:**

1. The upstream lock and the verbatim forks, `rs-codebase-design` and `rs-writing-for-agents`, with `tests/test_kit_upstream.py`, `tests/test_kit_skills.py` and the rewritten `tests/test_skill_discovery.py`.
2. The patched forks, `rs-tdd`, `rs-diagnosing-bugs` and `rs-pr`, whose Evidence follows Spec 1 section 5.
3. `rs-writing` and `rs-ponytail`, from this repository's engineering references, and the root-guide seeds' pointer to `GLOSSARY.md`, `docs/adr/`, `rs-writing` and `rs-ponytail`.
4. Retire `rapid-ship-engineering`, and point this repository's root `AGENTS.md` and `docs/getting-started.md` to the Kit skills and the Harness's own review.
5. `rs-setup`: all of Spec 1 section 8’s skill text, with the stacks, Claude Code, agy and pre-GA Codex wiring, the starter Patterns, the advice on Agent identity, the tool-settings PR, guided rectifying, and `ruleset.json` checked by `ruleset_problems`. The metrics step comes with Spec 3's plan.
6. `rs-setup`'s references: `references/agent-identity.md`, `references/stylistic-options.md`, and `references/known-failures.md` pinned against devctl's messages, and Claude Code's sandbox offer from Spec 1 section 8 step 6, with every owner-approved domain, write path and exclusion, complete-call matching and `--body-file`, the required Session restart before checks, validation commands and explicit untested limits.
7. `rs-health` and its shared references: Spec 1 section 9, with the base rule on hidden or obscured errors. `references/audit.md` holds the audit, `references/proposed-task.md` holds the shape of a proposed task, and `rs-garden` reuses both. `rs-health` returns proposed tasks and writes the ones the owner picks to whatever tracker the owner's Harness reaches; otherwise it leaves them in the conversation.
8. `rs-contribute`, the optional skill for sending a Kit fix back to rapid-ship. Use main’s current optional-entry name/API; Spec 3 PR 3.7 alone renames `optional_skills` to `optional` and the reader/property. Whichever PR lands second updates callers and fixtures.
9. Live trial, an Owner step: `rs-setup` on Get started's single-stack repository, on a new scratch repository with a Python `backend/` and a React TypeScript `frontend/`, and on an existing repository that the owner names, including `doctor --skills` in Claude Code and the tool-settings PR; `rs-health` on that existing repository, ending with the tasks the owner picks in a tracker that the Harness reaches.
10. Owner step: apply `rs-setup`'s GitHub settings (`ruleset.json`, `delete_branch_on_merge`, fork PR workflow approval) to `proxy-hatch/rapid-ship`.
11. The documentation site's structure, status badge and page rules (`website/page-rules.js`), Home (`website/src/pages/index.md`), Why rapid-ship, The journey, the Concept pages, the Reference pages and the lean `README.md`.
12. GA’s version (`1.0.0`), Get started, the 11 Guides, the post-Spec 3 recheck of every page and recorded output, the GA text updates, and PR 7.4's verification.

## Spec 3: Metrics and gardening

`devctl metrics` is built on `main` with the five basic metrics, project-defined metrics, `--post` and the Action template, and so are the Corrections ledger, `rs-garden`, `rs-preflight` and `rs-setup`'s metrics step.

Its plan document, [Metrics and gardening](2026-10-26-metrics-and-gardening.md), lands as its own document-only PR before the nine implementation PRs below. PR 3.1 branches from merged `main`. Its "Order and parallel work" section recommends Spec 3-only waves, states the plan 6/7 prerequisites per wave, and lists shared files. The owner confirms the waves on the planning PR; plans 6 and 7 keep their own order.

**State:** built. The metrics, the ledger, the Action template, the skills, the integration tests and the site's Spec 3 pages are done. The live trials of Task 14 (steps 1 to 6) ran on 2026-12-10 with the Codex passes not run, and their [trial record](../../trials/2026-12-10-metrics-and-gardening.md) holds the results. Step 7, the dog-food runs on this repository and on hello-rapid-ship, remains an owner step that no record shows as run.

**Goal:** `./devctl metrics` with `.rapid-ship/metrics.toml`, the basic metrics and their Suggested thresholds, project-defined metrics and the scheduled metrics Action; the Corrections ledger with map rule 9, its seeded README and the Rule for Corrections given in a Session; `rs-garden`, `rs-preflight` and `rs-setup`'s metrics step; then the live trials, the integration tests, the site's Spec 3 pages and, as an owner step, this repository's dog-food.

| PR | Content | Counted lines, estimated |
| --- | --- | --- |
| 3.1 | `metrics.toml`, its loader and the status rule | about 700 |
| 3.2 | The ledger's parser, map rule 9, its seeds and the `session` Rule | about 800 |
| 3.3 | The GitHub reader with the API allowance, and the window | about 900 |
| 3.4 | Revisions, Red merges, and `devctl metrics` with its text, JSON and exit codes | about 1,150 |
| 3.5 | Reverts, whole and partial; Closed unmerged; Corrections | about 1,200 |
| 3.6 | Project-defined metrics | about 800 |
| 3.7 | `[kit] optional` for Kit files, `--post` and the Action | about 750 |
| 3.8 | `rs-garden`, `rs-preflight` and `rs-setup`'s metrics step | about 200 |
| 3.9 | The integration tests, the trial records and the site's Spec 3 pages | about 150 |

3.7 alone renames `optional_skills` to `optional` and the reader/settings names, including all entries then present. Plan 7 uses current names until then; whichever lands second updates shared callers and fixtures.

3.8 waits for 3.5, 3.6, 3.7, plan 7's PRs 7.1a, 7.2 and 7.3, and the Harness wiring (PRO-155 and PRO-142). 3.9 waited for the live trials, PR 6.3 and plan 7's merged document, and its pages follow the contract in [Documentation site pages](#documentation-site-pages-plan-7-spec-3s-plan-writes-its-own-pages). PR 7.4, GA, lands after 3.9.

## Plan style

Plans follow the writing-plans structure: header, global constraints, review focus, then tasks with files, interfaces, failing tests first, implementation, verification and commit. Following this repository's guidance, plans stay concise. They show code for interfaces, test cases and non-obvious steps, and point to the spec instead of repeating it. They never leave a step as "TBD", "handle edge cases" or "similar to task N".
