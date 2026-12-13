# Metrics and Gardening Implementation Plan

> Implement each task test-first. The owner and their Harness choose and manage Sessions and agents; this plan mandates no orchestration workflow.

**Goal:** Build Spec 3: `./devctl metrics` with its settings in `.rapid-ship/metrics.toml`, the five basic metrics and their Suggested thresholds, project-defined metrics and the optional scheduled metrics Action; the Corrections ledger with its map rule, its seeded README and the Rule for a Correction given in a Session; `rs-garden`, which reruns the audit it shares with `rs-health`; `rs-preflight`; and `rs-setup`'s metrics step. Then trial them, dog-food them on this repository, and write their pages for the documentation site, whose release, plan 7's PR 7.4, is GA.

**Architecture:** Nine PRs, 3.1 to 3.9, with 3.5 built as two, 3.5a and 3.5b. devctl's new code is one package, `devctl/metrics/`, plus `devctl/ledger.py`, which the ledger's map rule (`check/map_ledger.py`) and the Corrections metric share. `devctl metrics` reads GitHub only through doctor's `gh_get` (`gh api --method GET` under the run's sign-in), wrapped in a reader that pages and stops at once when the API allowance runs out. It reads git only from the local `origin/<default branch>`. Each metric is a function from the window to a `Measured` value, and one status rule judges every threshold. The ledger's Protected rule and the CI concurrency group that Red merges needs are already built (plan 5). The skills are Markdown templates under `rapid_ship/templates/common/.agents/skills/`.

**Tech Stack:** Python 3.12+ standard library (`difflib`, `tomllib`, `json`, `datetime`, `threading`, `abc`), PyYAML, git 2.34+, gh, uv, pytest; GitHub Actions with `actions/checkout` and `astral-sh/setup-uv` at the CI workflow's pins; Markdown skills; Docusaurus for the pages.

**Spec:** [Spec 3: Metrics and gardening](../specs/2026-10-16-metrics-and-gardening-design.md), every section, as PR #47 revised it. [Spec 1](../specs/2026-10-14-kit-and-setup-design.md) supplies what Spec 3's section 13 lists: the Protected set and the ledger rule (section 4), map rules (section 5), the root guide's Rules and Pull requests section (section 4), `rs-setup` step 10 (section 8) and `rs-health`'s audit (section 9). The [plan index](2026-10-14-kit-and-setup.md)'s Conventions, Layout and Shared interfaces bind this plan.

**Status:** planned on 2026-10-27; revised on 2026-10-28 after merging `main` at `3a4fc85`. This document lands in its own document-only PR before implementation. PR 3.1 starts from merged `main`.

**Owner steps:** the decisions below; Task 14, the live trials and this repository's dog-food runs; and pushing PR 3.7b, which adds this repository's `.github/workflows/rapid-ship-metrics.yml` and which the Worker App cannot push. The agent writes each procedure, the scripts the owner runs and the empty record. No implementer runs an Owner step.

## Order and parallel work

| PR | Branch | Base | Tasks | Builds | Counted lines, estimated |
| --- | --- | --- | --- | --- | --- |
| 3.1 | `spec3-settings` | `main` | 1 | `metrics.toml` and its loader, the status rule | about 700 |
| 3.2 | `spec3-ledger` | `main` after 6.1a | 2, 3 | the ledger's parser and map rule 9, its seeds, the `session` Rule | about 800 |
| 3.3 | `spec3-window` | `main` after 3.1 | 4 | the GitHub reader with the API allowance, the window | about 900 |
| 3.4 | `spec3-command` | `main` | 5, 6 | Revisions, Red merges, and `devctl metrics` with its text, JSON and exit codes | about 1,150 |
| 3.5a | `spec3-reverts` | `main` | 7 | Reverts, whole and partial | about 900 |
| 3.5b | `spec3-closed-corrections` | `main` after 3.5a | 8 | Closed unmerged; Corrections | about 450 |
| 3.6 | `spec3-project-metrics` | `main` | 9 | project-defined metrics: settings sources and code metrics | about 800 |
| 3.7a | `spec3-action` | `main` | 10, 11 (to the `feat:` commit) | `[kit] optional` for Kit files, `--post` and the Action template, with no opt-in here | about 750 |
| 3.7b | `spec3-optin` | `main` after 3.7a | 11 (the opt-in commit) | this repository's opt-in: `.rapid-ship/project.toml`, the vendored workflow and the lock; the owner pushes it | about 5 |
| 3.8 | `spec3-skills` | `main` | 12, 13 | `rs-garden`, `rs-preflight`, `rs-setup`'s metrics step | about 200 |
| 3.9 | `spec3-pages` | `main` | 15, 16, and Task 14's records | the integration tests, the trial records and the site's Spec 3 pages | about 150 |

The diff cap leaves out `.md` files and Kit-managed files, so the skills, the pages and the vendored copy under `tools/devctl/` do not count. The devctl template under `rapid_ship/templates/` counts once.

PR 3.5 is built as two PRs, split at the task boundary: 3.5a is Task 7 and 3.5b is Task 8. Task 8 changes the command and the report fixture that Task 7 changed, so 3.5b branches from merged `main` after 3.5a lands. Elsewhere in this plan, "3.5" names both.

**Recommended Spec 3 waves** (decision 1). Each wave waits for its prerequisites to merge. These waves order only Spec 3; plans 6 and 7 retain their own PR order. The owner confirms this recommendation on the planning PR. The design's advice remains at most 3 agents at work at once in Walk; it is no product cap.

| Wave | Spec 3 work | Prerequisites, including plans 6 and 7 |
| --- | --- | --- |
| 1 | 3.1; 3.2 when its dependency lands | The document-only planning PR and the Mode/Pull requests implementation (PRO-166). 3.1 has no plan 6/7 prerequisite; 3.2 waits for plan 6's 6.1a reference resolver. Adapt seed locations if 6.1b has landed |
| 2 | 3.3 | 3.1; no plan 6/7 prerequisite |
| 3 | 3.4 | 3.1, 3.3; no plan 6/7 prerequisite |
| 4 | 3.5, 3.6, 3.7a; 3.7b after 3.7a | 3.2, 3.4; no plan 6/7 prerequisite. Reconcile shared files after each merge |
| 5 | 3.8 | 3.5, 3.6, 3.7a; plan 7's 7.1a, 7.2, 7.3; merged Harness wiring: PRO-155 and PRO-142 |
| Owner | Task 14 | 3.5 to 3.8; plan 6's 6.3 for the finished stacks; plan 7's merged document and setup references; approved sandbox fixes PRO-156/PRO-157 |
| 6 | 3.9 | Task 14; plan 6's 6.3; plan 7's merged document and the index's shared documentation interfaces |

3.2 consumes plan 6's `resolve(reference, context, tracked, holder)` and waits for its 6.1a implementation. Use the plan index's Shared interfaces as plan 6 defines them, including `ProjectSettings.owners`, `codeowners_problems(..., stacks)`, the typed `KitManifest.new_project` and per-directory `stack_variables`; this plan redefines none of them.

3.8 consumes 3.5's Corrections JSON, 3.6's incident API and 3.7a's optional Action. It also consumes plan 7's skill tests, `rs-setup`, and `rs-health`'s `references/audit.md` and `references/proposed-task.md`. None of those dependencies may be replaced with placeholders.

**GA.** Plan 7's PR 7.4, the documentation release, is GA. It lands after 3.9, plan 7's Owner steps and plan 6. It checks and links Spec 3's pages, then the Worker App tags `v1.0.0` on its merge commit.

**Landing on `main`.** Branch every implementation PR from merged `main` after its prerequisites land. Do not base one on a sibling's planning commit or compare its work tree against a sibling's tip. Each PR gets a review of its exact head and its own squash merge; the owner merges Protected PRs. Update a branch with a normal `git merge origin/main`; do not use `-s ours`. For a lock conflict, take `origin/main`'s lock and run `uv run rapid-ship sync --in-place`; never edit it by hand. Commit the regenerated lock with its files. Record verification against `origin/main` and the exact checked head before pushing through `./devctl as worker push` (except the workflow owner step).

**File overlap** with plans 6 and 7 and the open PRs. Resolve as the last column says, never by dropping a side.

| Files | This plan | Also changed by | Resolution |
| --- | --- | --- | --- |
| `.rapid-ship/kit.lock` | every PR that syncs | every PR of plans 6 and 7, the agy wiring | Take `origin/main`'s, run `sync --in-place`, commit the result |
| `rapid_ship/templates/kit.toml` | 3.1, 3.2 (`seeded`), 3.7 (`optional`) | agy wiring (`seeded`), 6.1b and 6.3 (`new_project` by stack), 7.3 (`rs-contribute`) | 3.7 alone renames every optional entry then present. Plan 7 uses current names until then; whichever lands second updates shared callers and fixtures |
| The root guide seeds, `common/AGENTS.md` and `python/AGENTS.md` | 3.2 (the `session` Rule, last) | the `escalation-and-pr-guide` PR, 6.1b (moves the Python root guide to `common/`) | 3.2 starts after the escalation PR. If 6.1b lands first, add the Rule last in each root guide's Rules where 6.1b put them |
| The CODEOWNERS seeds | 3.2 (ledger README) | agy wiring (`/.agents/`), 6.1b (one seed rendered from every stack), 6.3 (TypeScript lines) | Common: ledger line after `/.rapid-ship/`. Python: after the four starter Patterns. Preserve `PROTECTED`/`STARTER_PATTERNS` test ordering; after 6.1b use its combined seed |
| `devctl/doctor_rules.py` `PROTECTED_PATHS` | 3.2 | PRO-147 (`_protected_paths(stack)`), agy wiring, 6.1a and 6.2a | Add the ledger path where the Protected list then lives; keep both |
| `devctl/settings.py`, `tests/devctl/test_devctl_settings.py` | 3.7 (`OPTIONAL`, `ProjectSettings.optional`) | escalation PR, 6.1a (`[[stack]]`), 7.3 (`OPTIONAL_SKILLS`) | Keep both; 3.7's names win |
| `rapid_ship/kit/templates.py`, `sync.py`, `status.py`, `tests/test_kit_templates.py`, `tests/test_kit_sync.py` | 3.7 (the rename) | 6.1b (stacks) | Keep both |
| Every `.rapid-ship/project.toml` seed, and this repository's | 3.7 (the `[kit] optional` comment; this repository opts in) | escalation PR, 6.1a, 6.1b (moves the seed to `common/`), 7.3 (the same comment) | One comment: `opt-in Kit skills and files: .github/workflows/rapid-ship-metrics.yml, rs-contribute` |
| `tests/conftest.py`, `tests/test_skill_discovery.py` | 3.7 (manifest fixture and reader callers) | plan 7's 7.1a | Whichever lands second updates callers/fixtures to the names then on `main` |
| `devctl/check/map.py`, `check/references.py`, `tests/devctl/check_workspace.py` | 3.2; 3.7 fixture | PRO-152, PRO-162, plan 6's 6.1a; PRO-166 fixture | Keep both; map gains only an import and a call, below 500 lines |
| `hook_protocols.HookSettings` | 3.8 test consumes it | PRO-166 put the Mode and the unit-test patterns into the merge guard's own settings, which it reads from the pull request's base branch, so `HookSettings` holds `agent_identity`, `protected`, `repository` and `protected_edits` | Use `main`'s contract below; do not change hook behaviour |
| `devctl/metrics/command.py`, `report.py`, `tests/devctl/fixtures/metrics/report.json`, `metrics_fakes.py`, `test_devctl_metrics_command.py` | 3.5, 3.6, 3.7 | each other | After a merge, update from `main`, keep every metric/fixture case, rerun command/report tests and sync |
| `devctl/cli.py` | 3.4 (one registration) | 6.2a (`--install`) | Keep both |
| `devctl/check/references.py` | 3.2 calls `resolve` | 6.1a and 6.2b resolve by stack | 3.2 calls the signature on `main` |
| `tests/test_kit_contents.py`, `tests/test_kit_seed_keys.py` | 3.1, 3.2 | agy wiring, 6.1b, 6.3, 7.3 | Keep every test |
| `tests/test_kit_skills.py` (7.1a) | 3.8 (`USER_INVOKED`) | 7.1a, 7.1b | Add `rs-garden` and `rs-preflight` |
| `skills/rs-setup/SKILL.md` | 3.8 (steps 9, 10 and 15) | 7.2 creates it | 3.8 starts after 7.2 |
| This repository's `docs/AGENTS.md`, `website/docusaurus.config.js`, `docs/trials/AGENTS.md` | 3.2, 3.9 | 7.4, plan 6's Task 13 | Keep both sides' lines |
| `ARCHITECTURE.md`, the root `AGENTS.md`, `README.md`, `tools/AGENTS.md`, `tests/AGENTS.md`, `rapid_ship/templates/AGENTS.md`, Spec 3's status line, the index | every PR | every PR of plans 6 and 7 | Keep both sides' clauses |

## Owner decisions needed

1. **The Spec 3 waves above.** Recommended: approve one Spec 3 sequence with explicit external prerequisites. It does not reorder plan 6 or plan 7.
2. **Spec 3's open questions (section 17).** Recommended: no `--strict` option or lower limits before GA; keep similarity `0.8`. Task 14 measures misses and invented reverts. A change returns to the owner; the trial never changes the threshold silently.
3. **The trials' scope.** Recommended: one public scratch repository, `proxy-hatch/rs-metrics-trial`, for metrics, the Action, gardening and deployments. Run gardening in Claude Code. The live Codex passes were not run, by the owner's decision of 2026-12-10: the Codex wiring is built and its tests run offline, and agy wiring (PRO-155) has landed. GA waits for the recorded trials, not for live Codex or agy runs.
4. **Both skills remain user-invoked:** `disable-model-invocation: true` on `rs-garden` and `rs-preflight`. An unattended trial invokes the skill explicitly. If a Harness cannot do that, record the limitation and return to the owner; never remove the key automatically.
5. **Dog-fooding in this repository.** Recommended: opt into the metrics Action in 3.7b, after 3.7a merges; the owner pushes its workflow commit. Run `rs-garden` **manually weekly**, with proposals to Linear. A successful unattended trial does not authorize scheduling dog-food.
6. **Walk-to-root cost.** Spec 3 requires an uncapped first-parent walk. Newly enabled Agent identity or a long history without population PRs can consume the Action's 1,000 requests/hour and take minutes locally. Keep that behaviour and test honest unknown results on exhaustion. The lead carries the cap trade-off into the PR body for the owner; a cap needs a separate spec decision, outside this document revision.

## Deviations from Spec 3's slices

- Spec 3 section 12 names six slices. They become nine PRs under the diff cap: the window, the command and the reverts each need a PR of their own, and the site's pages need the trials' output.
- The ledger's map rule is map rule 9, after Spec 1's eight. The `session` Rule is the last seeded Rule in both root guides.
- An entry whose front matter is invalid counts as an unknown part of Corrections, not as an error of the report. CI keeps the ledger valid on the default branch.
- `--post` prints the issue's URL and the status changes, not the report, which the job summary and the issue hold.
- The `issues` source reads the repository's issue list, which shares the core API allowance, not the search API, which has its own allowance and result cap.
- This repository's site leaves out `docs/corrections/` from 3.2 onward: its entries are records, not pages.

**Spec text outside this revision.** Spec 3's feature-file drift wording and its `docs/features/` doc-only scope await PRO-167's golden-path decision in the owning spec task. This plan follows the owner's later golden-path instruction without choosing a format/location or adding a command/check. Codex's transitional “until its wiring lands” text must be reconciled by PRO-142 before GA. Plan 7 owns its page interfaces; the pages here wait for that shared entry to merge.

## Global Constraints

- Command: `./devctl metrics [--window <n>] [--json] [--post]`. `--window` is an integer of at least 1 with no upper limit. Exit 0: the report was built and no Suggested threshold is breached. Exit 1: at least one is breached. Exit 2: the report could not be built, or with `--post` the post failed. An unknown status never changes the exit code. With `--post`, a breach exits 0 once posted. An API allowance that runs out is not exit 2 (Spec 3 section 5).
- Every exit 2 names what failed and the fix, such as `origin/main is missing: run git fetch origin`.
- devctl reads GitHub only with `gh api --method GET`, through `doctor_items.gh_get`, and git only from the local `origin/<default branch>`; it never fetches. Its only write is `--post`, which refuses with exit 2 unless `GITHUB_ACTIONS` is `true` and `GH_TOKEN` is set.
- Populations: `agent` (PRs that the Worker App authored, `<worker_app_slug>[bot]`), `all`, `ledger`, `repository`. A metric that needs Agent identity and lacks it is unknown with the reason `needs Agent identity`, shown in place of a status.
- Status rule, for value `v`, unknown parts `u` and threshold `m`: breached when `v > m`; ok when `v + u <= m` and the value is complete; unknown otherwise. A window with no PRs makes every metric unknown, never zero.
- Default thresholds: `revisions = 1.0`, `reverts = 1`, `red_merges = 1`, `closed_unmerged = 3`; `corrections` and `alarms` commented out; `window = 30`. The seed is Spec 3 section 6's block, verbatim.
- Partial reverts: similarity ratio at least `0.8` by `difflib.SequenceMatcher` with `autojunk=False` over the joined lines, stripped of leading and trailing whitespace; only a hunk that removed at least 1 line and changed at least 3 non-blank lines counts.
- Red merges read `.github/workflows/devctl-check.yml`'s runs with event `push` for the merge commit, the earliest run's first attempt: `failure` and `timed_out` are red, `success` green, anything else unknown.
- Allowance message: `unknown: GitHub API allowance used up; it resets at 06:12 UTC`, with the reset time in UTC as `HH:MM`.
- A code metric that raises or runs longer than 60 seconds is unknown, with the error as its reason.
- The Action: `.github/workflows/rapid-ship-metrics.yml`, job name `rapid-ship metrics`, issue title `rapid-ship metrics`, body marker `<!-- rapid-ship-metrics -->`, issue author `github-actions[bot]`, concurrency group `rapid-ship-metrics`.
- The ledger: `docs/corrections/`, one `<date>-<category>-<n>.md` per entry, `README.md` and `last-pass.toml`. Fields, statuses, `by` values and rungs 1 to 4 as in Spec 3 section 9. The Rule, exactly: ``When the owner corrects you in a Session, add an open entry to the Corrections ledger with `source: session`. advisory``.
- devctl source is edited only under `rapid_ship/templates/common/tools/devctl/`. Run `uv run ruff format <files>` and `uv run ruff check <files>` on the changed templates, then `uv run rapid-ship sync --in-place`, before each test run that expects a pass. Commit the template, the vendored copy and `.rapid-ship/kit.lock` together. Never edit the vendored copy or the lock by hand.
- devctl starts processes only through `process.run_process`, called through the module, and depends only on PyYAML and PyJWT; this plan adds no dependency. Each `.py` file under `[map] source_roots` stays under 500 lines; `check/map.py` gains only an import and a call; check its current size after overlapping PRs land.
- The comment rule: no comment, docstring, message or test name cites a plan, spec, section, ADR, PR, trial or rule ID. Kit skill text and seeds never name this repository's own choices, such as Linear, subscription-only sign-ins or agy never reviewing, and cite no rapid-ship document.
- No backward compatibility before GA: devctl only notes a leftover `gate.toml`; nothing migrates it.
- No `print`, no `Any` in a signature, complexity at most 10, every test annotated. Each suppression has an `rs-exception` marker and an entry. Write tests first. A test module's docstring starts `Offline:` and names what it simulates; a test that uses a fake `gh` says `simulated`. A blocked, skipped or simulated check never counts as passed.
- Keep each existing test's name. A test renamed or removed against the PR's base goes under `Removed tests:` in the PR body.
- Agent identity is on here. Agents push with `./devctl as worker push` and write to GitHub with `./devctl as <role> gh`. In a Claude Code Session, G5 asks the owner before each edit of a Protected path, such as `.rapid-ship/`, `.github/`, `pyproject.toml` or any `AGENTS.md`. agy and Codex run without G5. The Worker App cannot push a commit that edits `.github/workflows/`; a commit that edits only the template under `rapid_ship/templates/` goes through, and if GitHub refuses it, the owner pushes it.
- Diff cap: 1,500 counted lines per PR. Split at a task boundary, or declare `Over the diff cap: <reason>` only after the owner accepted the overage.
- Each PR's last task runs and records, in its own subsection of the Verification record, each command with its exit code and summary line: `uv run pytest -q`; `./devctl check --tier fast`; `uv run rapid-ship status --strict`; `./devctl check --tier full --base <PR base> --pr-body <body file>`; and, when docs change, `npm --prefix website run build`. Every implementation PR uses merged `main`, with `--base origin/main`. Passing output: pytest reports `N passed`, with no failures or errors; check exits 0 with every step `passed` or `not applicable`; status exits 0 with no drift; the site build reports `[SUCCESS] Generated static files in "build".` Run `npm --prefix website ci --no-audit --no-fund` first when dependencies are absent. Each focused test command below uses those same pass criteria.
- Ruff formats the `python` blocks of this file: keep them valid Python in Ruff's layout.
- Commit trailer: `Co-Authored-By: <the model that writes the commit>`, such as `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

1. **The API allowance runs out part way.** Inputs: a large `--window`, or the Action and a person sharing an hour's allowance, so a read in the walk or inside a metric gets 403 or 429 with a rate-limit message. Expected: after the single reset-time lookup, no later read starts; each metric that did not finish is unknown with the reason and the reset time; no count is reported as complete; the exit code follows the finished thresholds, never 2. Task 4's `test_the_allowance_stops_every_later_read` and Task 6's `test_the_allowance_used_up_mid_run_leaves_the_rest_unknown` pin it.
2. **History that is not one squash merge per PR.** Inputs: a direct push to the default branch, a merge commit with two parents, a PR merged on GitHub after the last `git fetch`, and a commit whose `pulls` list names a PR merged by another commit. Expected: the push is skipped, the walk follows first parents, the unfetched PR counts under `not_fetched`, and the other PR is skipped. Task 4's window tests pin it.
3. **A later change that looks like a revert.** Inputs: a refactor that rewrites a hunk the PR added, a renamed file restored under its old name, a binary file restored, and a short hunk. Expected: only the content rules match; a rename undone is a whole revert; a binary file counts as restored but never as a section. Task 7's `test_a_rename_undone_is_a_whole_revert` and `test_a_binary_file_counts_only_when_restored` pin it.
4. **A project's code metric misbehaves.** Inputs: `measure` raises, sleeps past 60 seconds, returns `None`, returns a negative or NaN value, or returns plain items from an `IncidentMetric`; `metrics()` raises or returns a duplicate ID. Expected: each misbehaving metric is unknown with a reason and the rest of the report is unaffected; a broken `metrics()` exits 2 naming `devctl_project`. Task 9's tests pin it.
5. **Front matter that YAML reads unexpectedly.** Inputs: `rungs: [1, 1]`, `rungs: 2`, `rungs: [true]`, `date: 2026-10-16T05:00:00`, `pr: "42"`, `status: Open`, `source: http://...`, and a field outside the table. Expected: each fails the map rule with the file, the field and the allowed values, and Corrections counts the entry as unknown. Task 2's `test_each_invalid_field_names_what_it_accepts` pins it.
6. **The issue the Action keeps.** Inputs: a person edited the body and removed its JSON; two open issues carry the marker; an issue with the marker opened by another account. Expected: devctl takes the lowest-numbered open issue that `github-actions[bot]` opened; a body without readable JSON counts as no previous statuses. Task 11's `test_the_issue_is_github_actions_lowest_open_one` and `test_a_body_without_json_has_no_previous_statuses` pin it.
7. **First guardrail/workflow implementation and review require the challenging software-engineering tier.** This document revision is medium; it does not lower that later floor. The first implementation and review of measurement-scope admission, closure and in-flight request handling also use the challenging tier for concurrency invariants. Preserve the existing shared ledger matcher. Review workflow permissions, triggers, issue ownership, JSON comment escaping, the same-issue update, the coherent lock state of each head and the owner-only workflow push. No permission widening or automatic approval is authorized.
8. **A long history with no population PRs.** Walk to the root, one commit-pulls read per first-parent commit, with no invented cap. Task 4 pins the full walk; Task 6 exhausts the allowance inside it and before branch discovery. Both return honest unknowns, retain only known branch/tip fields and start no later API read, including from code metrics. Decision 6 carries the latency/allowance cost to the owner.

## File Structure

`devctl/` means `rapid_ship/templates/common/tools/devctl/devctl/`, and `skills/` means `rapid_ship/templates/common/.agents/skills/`; `sync` writes their vendored copies.

| File | PR | Responsibility |
| --- | --- | --- |
| `common/.rapid-ship/metrics.toml` | 3.1 | The seeded settings, Spec 3 section 6's block |
| `devctl/metrics/settings.py` | 3.1 | `load_metrics`, which lists every problem; the `gate.toml` note |
| `devctl/metrics/model.py` | 3.1 | `Measured`, `MetricReport`, the status rule |
| `devctl/ledger.py` | 3.2 | A ledger entry and `last-pass.toml`, read and validated |
| `devctl/check/map_ledger.py` | 3.2 | Map rule 9 |
| `common/docs/corrections/README.md` | 3.2 | The seeded ledger format |
| `devctl/metrics/github.py` | 3.3 | The read-only reader: pages, request count, the allowance |
| `devctl/metrics/window.py` | 3.3 | The default branch, the window, `not_fetched` |
| `devctl/metrics/revisions.py`, `red_merges.py` | 3.4 | Two basic metrics |
| `devctl/metrics/report.py`, `command.py` | 3.4 | The report, its text and JSON, `devctl metrics` |
| `devctl/metrics/reverts.py`, `partial_reverts.py` | 3.5a | Reverts from git and PR bodies, and the content check |
| `devctl/metrics/closed_unmerged.py`, `corrections.py` | 3.5b | Two basic metrics |
| `devctl/metrics/api.py` | 3.6 | What `devctl_project` imports: `Metric`, `IncidentMetric`, `MetricContext`, `MetricResult`, `Item`, `Incident` |
| `devctl/metrics/project.py`, `sources.py` | 3.6 | Running code metrics; the `issues` and `deployments` sources |
| `devctl/metrics/post.py`, `common/.github/workflows/rapid-ship-metrics.yml` | 3.7a | The post and the Action template |
| `skills/rs-garden/SKILL.md` | 3.8 | Gardening passes |
| `skills/rs-preflight/SKILL.md`, `skills/rs-preflight/references/project-metrics.md` | 3.8 | The Pre-flight review, and how to add a project-defined metric |
| `tests/devctl/metrics_fakes.py` | 3.3 | A merged history in a local repository with its recorded GitHub responses, and a fake `gh` on `PATH` |

---

## PR 3.1: settings (`spec3-settings`, on merged `main`)

### Task 1: `metrics.toml`, its loader and the status rule

**Files:**
- Create: `rapid_ship/templates/common/.rapid-ship/metrics.toml`; `devctl/metrics/__init__.py`, whose only content is the docstring `"""devctl metrics: the report on merged pull requests, the Corrections ledger and the project's own metrics."""`; `devctl/metrics/settings.py`, `devctl/metrics/model.py`; `tests/devctl/test_devctl_metrics_settings.py`, `tests/devctl/test_devctl_metrics_model.py`
- Modify: `rapid_ship/templates/kit.toml` (`seeded` gains `.rapid-ship/metrics.toml`), `tests/test_kit_seed_keys.py`, `tests/test_kit_contents.py`, `tests/test_kit_sync.py`; through `sync`: the vendored package, this repository's `.rapid-ship/metrics.toml`, which `sync` creates, and `.rapid-ship/kit.lock`

**Interfaces:**
- Consumes: `devctl.settings.SettingsError`.
- Produces:

```python
# devctl/metrics/settings.py
METRICS = ".rapid-ship/metrics.toml"
GATE = ".rapid-ship/gate.toml"
BASIC_METRICS = ("revisions", "reverts", "red_merges", "closed_unmerged", "corrections")


@dataclass(frozen=True)
class IssuesSource:
    label: str


@dataclass(frozen=True)
class DeploymentsSource:
    environment: str
    count: Literal["rollbacks", "failures"]  # "rollbacks" when absent


@dataclass(frozen=True)
class SettingsMetric:
    metric_id: str
    title: str
    source: IssuesSource | DeploymentsSource


@dataclass(frozen=True)
class MetricsSettings:
    window: int
    thresholds: Mapping[str, float]  # metric ID -> upper limit
    metrics: tuple[SettingsMetric, ...]  # in file order


class MetricsSettingsError(SettingsError):  # str() joins problems with newlines
    problems: tuple[str, ...]


def load_metrics(root: Path, code_metric_ids: Collection[str] = ()) -> MetricsSettings: ...
def gate_note(root: Path) -> str | None: ...


# devctl/metrics/model.py
Population = Literal["agent", "all", "ledger", "repository"]
Kind = Literal["count", "incident"]
ThresholdStatus = Literal["ok", "breached", "unknown"]
NEEDS_IDENTITY = "needs Agent identity"


@dataclass(frozen=True)
class Measured:
    value: float | None  # None: the whole metric is unknown
    reason: str | None = None  # why value is None
    unknown: int = 0  # unknown parts
    complete: bool = True  # False: value is a lower bound, as with PRs not gardened yet
    items: tuple[Mapping[str, object], ...] = ()  # JSON-ready; each has "state"
    extra: Mapping[str, object] = field(default_factory=dict)  # by_rung, repeats, not_gardened


@dataclass(frozen=True)
class MetricReport:
    metric_id: str
    title: str
    kind: Kind
    population: Population
    measured: Measured
    threshold: float | None
    status: ThresholdStatus | Literal["needs Agent identity"] | None  # None: no threshold


def threshold_status(measured: Measured, threshold: float) -> ThresholdStatus: ...
def judge(
    metric_id: str,
    title: str,
    kind: Kind,
    population: Population,
    measured: Measured,
    threshold: float | None,
) -> MetricReport: ...
```

- `load_metrics` collects every problem before it raises, in file order. Each names the key, what is wrong and the allowed values. Rulings on the forms the tests pin: `metrics.toml: window = 0: use an integer of at least 1`; `metrics.toml: unknown key 'mode'; it accepts window, thresholds, metric`; `metrics.toml [thresholds] alarm = 0: alarm names no metric; use one of <the known IDs, comma-separated>`; `metrics.toml [thresholds] reverts = -1: use a number of at least 0`; `metrics.toml [[metric]] #1: id = "Bad-ID": use lowercase letters, digits and _, starting with a letter`; `metrics.toml [[metric]] #1: source = "pagerduty": use "issues" or "deployments"`; `metrics.toml [[metric]] #2: label is not read by source "deployments"; it reads environment and count`. A TOML boolean is neither an integer nor a number. A missing file raises `.rapid-ship/metrics.toml: missing; run rapid-ship sync to add it with the defaults`.
- A threshold's key is valid when it names a basic metric, a `[[metric]]` ID or one of `code_metric_ids`. A settings ID is invalid when it repeats another settings ID, is a basic metric's, or fails `[a-z][a-z0-9_]*`. `load_metrics` alone validates settings/code collisions: `metrics.toml [[metric]] #<n>: id = "x": devctl_project.metrics() already defines x; choose another id`. The known-ID list is basic IDs in `BASIC_METRICS` order, then valid settings IDs in file order, then code IDs in sorted order.
- `gate_note` returns `.rapid-ship/gate.toml: devctl no longer reads it; delete it, and carry any threshold worth keeping into .rapid-ship/metrics.toml` while the file exists.
- `threshold_status`: unknown when `value` is `None`; breached when `value > threshold`; ok when `value + unknown <= threshold` and `complete`; unknown otherwise. `judge` gives `status=None` without a threshold, `"needs Agent identity"` when `measured.reason == NEEDS_IDENTITY`, and `threshold_status` otherwise.

- [ ] **Step 1: write the failing tests.** `test_devctl_metrics_settings.py`, docstring `Offline: metrics.toml in temporary directories.`:
  - `test_the_seed_loads_with_the_defaults`: the rendered seed gives `window == 30`, `thresholds == {"revisions": 1.0, "reverts": 1, "red_merges": 1, "closed_unmerged": 3}` and `metrics == ()`.
  - `test_every_problem_is_listed`: one file with `window = 0`, `mode = "walk"`, `[thresholds] alarm = 0` and `reverts = -1`, and a `[[metric]]` with `id = "Bad-ID"`, `title = "Bad"` and `source = "pagerduty"`; `problems` equals the first six messages above, in that order.
  - `test_window_has_no_upper_limit`: `window = 100000` loads.
  - `test_a_threshold_names_a_basic_settings_or_code_metric`: `alarms = 0` with an `issues` metric `alarms`, and `probe_failures = 0` with `code_metric_ids={"probe_failures"}`, both load.
  - `test_each_source_needs_its_fields_and_reads_no_other`, parametrized: `issues` without `label`; `deployments` without `environment`; `count = "both"`; `label` on `deployments`; an empty `title`.
  - `test_ids_are_new_and_well_formed`: a repeated ID, `id = "reverts"`, `id = "9x"`, and a settings ID also supplied in `code_metric_ids` each give one problem; pin the collision message and known-ID order.
  - `test_count_defaults_to_rollbacks` and `test_a_boolean_is_not_a_number` (`window = true`, `reverts = true`).
  - `test_a_missing_file_names_the_fix` and `test_the_gate_note_appears_only_while_gate_toml_exists`.

  `test_devctl_metrics_model.py`, docstring `Offline: the status rule.`: `test_threshold_status`, parametrized over `(value, unknown, complete, threshold, expected)`: `(2, 0, True, 1, "breached")`, `(1, 0, True, 1, "ok")`, `(0, 2, True, 1, "unknown")`, `(0, 1, True, 1, "ok")`, `(2, 5, True, 1, "breached")`, `(1, 0, False, 1, "unknown")`, `(None, 0, True, 1, "unknown")`, `(0.7, 0, True, 1.0, "ok")`; and `test_judge_shows_needs_agent_identity_in_place_of_a_status`.

  In `tests/test_kit_seed_keys.py`, `test_the_metrics_seed_names_every_key_its_loader_accepts`: the seed holds `window`, `[thresholds]` with each default key, and in its commented example `id`, `title`, `source`, `label`, `environment` and `count`. In `tests/test_kit_contents.py`, `test_every_stack_seeds_the_shared_files` expects `.rapid-ship/metrics.toml`. In `tests/test_kit_sync.py`, `test_sync_adds_metrics_toml_and_leaves_gate_toml`: a vendored project with a `gate.toml` and no `metrics.toml` gets the seed from `sync --in-place`, and its `gate.toml` is unchanged.
- [ ] **Step 2: run** `uv run pytest tests/devctl/test_devctl_metrics_settings.py tests/devctl/test_devctl_metrics_model.py tests/test_kit_seed_keys.py -q`; expected FAIL with `ModuleNotFoundError: No module named 'devctl.metrics'`.
- [ ] **Step 3: implement** the seed, `kit.toml`, `settings.py` and `model.py`. Read the file with `tomllib`. Sync.
- [ ] **Step 4: run** `uv run pytest tests/devctl/test_devctl_metrics_settings.py tests/devctl/test_devctl_metrics_model.py tests/test_kit_seed_keys.py tests/test_kit_contents.py tests/test_kit_sync.py -q`; expected PASS. Then `uv run rapid-ship status --strict` and `./devctl check --tier fast`; both exit 0.
- [ ] **Step 5: commit** `feat: seed metrics.toml and validate it`.
- [ ] **Step 6: documents and verification.** `tools/AGENTS.md` and `ARCHITECTURE.md` name `devctl/metrics/` as built in part; `rapid_ship/templates/AGENTS.md` names the seed. Run the five checks with `--base origin/main` and record them. Evidence: `Not covered: devctl metrics itself, which 3.4 adds`. Commit `docs: record PR 3.1's verification`.

## PR 3.2: the Corrections ledger (`spec3-ledger`, on `main`)

### Task 2: The ledger's parser and map rule 9

**Files:**
- Create: `devctl/ledger.py`, `devctl/check/map_ledger.py`, `tests/devctl/test_devctl_ledger.py`, `tests/devctl/test_devctl_map_ledger.py`
- Modify: `devctl/check/map.py` (`MapStep.run` adds `*ledger_errors(context, files)`); through `sync`: the vendored copies and the lock

**Interfaces:**
- Consumes: `codeowners.ledger_entry(path) -> bool`; `check.markdown.front_matter(text)`; plan 6's `check.references.resolve(reference, context, tracked, holder) -> str | None` and `path_exists(root, path) -> bool`. PR 3.2 waits for plan 6's 6.1a resolver; pass the repository's tracked files as `tracked` and the ledger entry's own path (`entry.file`), not its optional corrected-code `path` field, as `holder`.
- Produces:

```python
# devctl/ledger.py
LAST_PASS = "docs/corrections/last-pass.toml"
STATUSES = ("open", "proposed", "implemented", "rejected", "closed")
WRITERS = ("reviewer", "human", "incident")  # the values of `by`
REQUIRED_FIELDS = ("date", "by", "source", "category", "rungs", "prevention", "status")
OPTIONAL_FIELDS = ("pr", "path", "task", "prevented_by", "reason")


@dataclass(frozen=True)
class Entry:
    file: str  # the entry's own repository path
    date: datetime.date
    by: str
    source: str  # "session" or an https URL
    category: str
    rungs: tuple[int, ...]
    prevention: str
    status: str
    pr: int | None = None
    path: str | None = None
    task: str | None = None
    prevented_by: tuple[str, ...] = ()
    reason: str | None = None


@dataclass(frozen=True)
class LastPass:
    through: str  # a full commit SHA
    date: datetime.date


def read_entry(file: str, text: str) -> Entry | list[str]: ...  # the entry, or every problem
def read_last_pass(text: str) -> LastPass | list[str]: ...


# devctl/check/map_ledger.py
def ledger_errors(context: CheckContext, files: Sequence[str]) -> list[str]: ...
```

- Each problem starts `<file>: <field>:` and says what is wrong and what the field accepts, such as `docs/corrections/a.md: rungs: [1, 1] repeats a rung; use distinct integers from 1 to 4`. Rulings: `date` is a YAML date or a string that `datetime.date.fromisoformat` reads, never a date with a time; `category` matches `[a-z0-9]+(?:-[a-z0-9]+)*`; a boolean is not an integer; `pr` is an integer of at least 1; `task` is non-empty text; `source` is `session` or starts with `https://`.
- `ledger_errors` checks each file in `files` for which `ledger_entry` holds and that exists, at any depth below `docs/corrections/`, as the ledger's Protected rule does. For an `implemented` entry, each `prevented_by` item passes when `resolve(item, context, files, entry.file)` is `None` or `path_exists(root, item)`; otherwise it fails with resolve's message and `or a repository path that exists`. A stack-scoped reference such as `ruff:`, `banned:` or `contract:` resolves against the one stack that can own it. When several stacks can own it, preserve the guided failure naming the candidate stacks and the existing unambiguous forms `test:<path>::<name>` and `check:<step>` with its directory-qualified step name, such as `check:lint (backend)`. Add no reference syntax. A one-stack repository keeps its existing behavior. For `last-pass.toml`, `through` must name a commit: `context.repo.git("cat-file", "-e", f"{through}^{{commit}}")` must not raise `RepoError`. It reads the work tree; the Corrections metric reads `origin/<default branch>`.

- [ ] **Step 1: write the failing tests.** `test_devctl_ledger.py`, docstring `Offline: ledger entries and last-pass.toml from literal texts.`:
  - `test_a_valid_entry_reads_every_field`: Spec 3 section 9's example entry gives `Entry(file=..., date=date(2026, 10, 16), by="reviewer", ..., rungs=(1, 2), pr=42, path="src/app/links.py", status="open")`.
  - `test_each_invalid_field_names_what_it_accepts`, parametrized over `(front matter change, expected fragment)`: a missing `prevention`; `owner: x` (a field outside the table); `date: 2026-10-16T05:00:00`; `by: bot`; `source: http://x`; `category: Env_Read`; `rungs: []`, `[1, 1]`, `2`, `[true]` and `[5]`; `pr: "42"`; `status: Open`; `proposed` without `task`; `rejected` and `closed` without `reason`; `implemented` with `prevented_by: []`; and no front matter.
  - `test_last_pass_has_exactly_through_and_date`: a third key, a short SHA and a missing `date` each fail.

  `test_devctl_map_ledger.py`, docstring `Offline: the Corrections ledger's format in fixture repositories.`, built with `check_workspace.Workspace`:
  - `test_a_valid_ledger_passes`: two entries, the README and a `last-pass.toml` whose `through` is the workspace's first commit; the map step passes.
  - `test_an_invalid_entry_fails_the_map_step`: the step fails with the entry's problem in its details.
  - `test_prevented_by_resolves_a_reference_or_a_path`: `check:map` and `CODEOWNERS` pass; `check:nonesuch` and `docs/missing.md` fail.
  - `test_ledger_references_use_the_entry_as_holder`: pass `entry.file` and the tracked-file set to the shared resolver, even when the optional `path` field points inside a stack. A ledger outside all stack directories resolves a Python-only kind when exactly one stack can own it.
  - `test_an_ambiguous_ledger_reference_names_stacks_and_unambiguous_forms`: two Python stacks make `ruff:` ownership ambiguous; the guided error names both candidates, `test:<path>::<name>` and directory-qualified `check:<step>`. Verify explicit test/check references resolve and the one-stack case is unchanged.
  - `test_through_must_name_a_commit`: 40 zeros fail with `through names no commit in this repository`.
  - `test_the_readme_and_other_files_are_not_entries` and `test_an_entry_in_a_subdirectory_is_checked`.
- [ ] **Step 2: run** `uv run pytest tests/devctl/test_devctl_ledger.py tests/devctl/test_devctl_map_ledger.py -q`; expected FAIL with `ModuleNotFoundError: No module named 'devctl.ledger'`.
- [ ] **Step 3: implement** `ledger.py`, `map_ledger.py` and the two lines in `map.py`; format, check and sync.
- [ ] **Step 4: run** `uv run pytest tests/devctl/test_devctl_ledger.py tests/devctl/test_devctl_map_*.py -q`; expected PASS. Run `uv run rapid-ship status --strict` and `./devctl check --tier fast`; both exit 0.
- [ ] **Step 5: commit** `feat: check the Corrections ledger's format in the map step`.

### Task 3: The ledger's seeds, the `session` Rule, and PR 3.2's verification

**Files:**
- Create: `rapid_ship/templates/common/docs/corrections/README.md`
- Modify: `rapid_ship/templates/kit.toml` (`seeded` gains `docs/corrections/README.md`); `common/docs/AGENTS.md`; `common/AGENTS.md` and `python/AGENTS.md` (the Rule, last); `common/.github/CODEOWNERS` and `python/.github/CODEOWNERS`; `devctl/doctor_rules.py` (`PROTECTED_PATHS` gains `docs/corrections/README.md` after `.rapid-ship/`); `tests/test_kit_contents.py`, `tests/devctl/test_devctl_codeowners.py`, `tests/devctl/test_devctl_doctor_github.py`. This repository, by hand: `.github/CODEOWNERS`, `docs/AGENTS.md`, the root `AGENTS.md`'s Development list, and `website/docusaurus.config.js` (`exclude` gains `docs/corrections/**` before the ledger arrives). Through `sync`: `docs/corrections/README.md` and the lock. Documents: `ARCHITECTURE.md`, `tools/AGENTS.md`, `tests/AGENTS.md`, `rapid_ship/templates/AGENTS.md`, this plan's Verification record.

**Interfaces:**
- The README states, for the agent that writes an entry: the file name `<date>-<category>-<n>.md` with the lowest free `n`, and renaming on a merge conflict; the fields and statuses, word for word with `devctl.ledger`'s names; what counts as a Correction; which changes need the owner; and that a `session` entry goes on the open PR that the Correction concerns, or on the next PR when none is open. It cites no rapid-ship document.
- `common/docs/AGENTS.md` gains `- [corrections](corrections/README.md) holds the Corrections ledger, one file per Correction. Its README defines the format and which changes need the owner.`
- The common CODEOWNERS seed gains `# /docs/corrections/README.md @{{owner}}` after `# /.rapid-ship/ @{{owner}}`. In the Python seed it follows the four starter Pattern lines. Add `/docs/corrections/README.md` to `tests/test_kit_contents.py`'s `PROTECTED` after `/.rapid-ship/`; keep `PYTHON_SET`, `STARTER_PATTERNS` and `test_the_python_codeowners_only_adds_the_python_settings` unchanged. If 6.1b has landed, apply its combined-seed structure with the same ordering invariant.
- The existing ledger Protected rule needs no implementation: `codeowners.protected_changes` is shared by `check/diff.py` and `merge_guard.py`. Preserve additions of any status and `last-pass.toml` as unprotected, and existing-entry edits, removals and renames as Protected. Retain `test_protected_changes_apply_the_ledger_rule`, `test_the_ledger_rule_lists_changed_and_removed_entries_only` and `test_an_added_ledger_entry_is_not_protected_whatever_its_status`; add coverage only for a demonstrated gap.
- This repository's root `AGENTS.md` gains, under Development: ``- When the owner corrects you in a Session, add an open entry to the Corrections ledger with `source: session`.``

- [ ] **Step 1: write the failing tests.**
  - `tests/test_kit_contents.py`: `test_root_guide_skeleton_has_its_headings_rules_links_and_pointers` and `test_the_python_root_guide_adds_its_rows_and_rules` expect the Rule last, with `advisory`. `test_the_ledger_readme_names_every_field_and_status`: every name in `REQUIRED_FIELDS`, `OPTIONAL_FIELDS`, `STATUSES` and `WRITERS` appears in the seeded README, as does `source: session`. `test_codeowners_has_the_walk_line_and_the_stack_protected_set` expects the common/Python order above, and `test_the_python_codeowners_only_adds_the_python_settings` still passes.
  - `tests/devctl/test_devctl_codeowners.py`, `test_the_ledger_readme_is_protected_through_its_codeowners_line`: `protected_changes(patterns_in(<the rendered seed>), [FileChange("docs/corrections/README.md", "modified")]) == ["docs/corrections/README.md"]`, while an added `docs/corrections/2026-10-16-x-1.md` and a modified `docs/corrections/last-pass.toml` are not listed.
  - In `tests/devctl/test_devctl_doctor_github.py`, `test_flight_codeowners_needs_the_ledger_readme`: a Flight CODEOWNERS without the line reports `/docs/corrections/README.md` missing; Walk reports nothing.
- [ ] **Step 2: run** `uv run pytest tests/test_kit_contents.py tests/devctl/test_devctl_codeowners.py tests/devctl/test_devctl_doctor_github.py -q`; expected FAIL on the missing README and the missing lines.
- [ ] **Step 3: implement** the seeds, `kit.toml` and `PROTECTED_PATHS`; edit this repository's CODEOWNERS, both guides and website exclusion; sync.
- [ ] **Step 4: run** `uv run pytest tests/test_kit_contents.py tests/test_kit_dogfood.py tests/devctl/test_devctl_codeowners.py tests/devctl/test_devctl_diff_rules.py tests/devctl/test_devctl_merge_guard.py tests/devctl/test_devctl_doctor*.py -q`; expected PASS. Run `uv run rapid-ship status --strict` and `./devctl check --tier fast`; both exit 0. Commit `feat: seed the Corrections ledger and the Rule for Corrections given in a Session`.
- [ ] **Step 5: documents and verification.** Describe the ledger in the files above. Run `npm --prefix website run build` with the exclusion already applied; expected `[SUCCESS] Generated static files in "build".` Run the five checks with `--base origin/main` and record them. Evidence: `Not covered: Corrections as a metric, which 3.5 adds; whether agents follow the advisory Rule`. Commit `docs: record PR 3.2's verification`.

## PR 3.3: the window (`spec3-window`, on `main` after 3.1)

### Task 4: The GitHub reader, the API allowance and the window

**Files:**
- Create: `devctl/metrics/github.py`, `devctl/metrics/window.py`; `tests/devctl/metrics_fakes.py`, `tests/devctl/test_devctl_metrics_github.py`, `tests/devctl/test_devctl_metrics_window.py`
- Modify: through `sync`: the vendored copies and the lock; `tests/AGENTS.md`; this plan's Verification record

**Interfaces:**
- Consumes: `doctor_items.OwnerGet`, `gh_get`, `OwnerReadError(status, message)`; `repo.Repo` with `git(*args) -> str` and `RepoError`; `github_fakes.RecordedOwner` and `github_fakes.git` in tests.
- Produces:

```python
# devctl/metrics/github.py
class GitHubError(Exception):  # exit 2: names the path and the fix
    status: int | None  # retained from OwnerReadError


class AllowanceUsedUp(Exception):
    reset: datetime | None  # UTC

    def reason(self) -> str: ...  # "GitHub API allowance used up; it resets at 06:12 UTC"


class GitHubReader:
    requests: int

    def measurement_get(self, deadline: float) -> MeasurementGet: ...
    def __init__(self, repository: str, get: OwnerGet = gh_get) -> None: ...
    def get(self, path: str, jq: str | None = None) -> object: ...  # "/x": absolute API path x
    def pages(
        self,
        path: str,
        *,
        jq: str,
        until: Callable[[Mapping[str, object]], bool] | None = None,
    ) -> Iterator[Mapping[str, object]]: ...


class MeasurementClosed(Exception): ...


class MeasurementGet(Protocol):
    def __call__(self, path: str, jq: str | None = None) -> object: ...
    def close(self) -> None: ...


# devctl/metrics/window.py
class MetricsError(Exception):  # exit 2, with the fix
    ...


@dataclass(frozen=True)
class PullRequest:
    number: int
    author: str  # user.login
    merged_at: datetime | None
    closed_at: datetime | None
    merge_commit: str | None
    body: str
    url: str


@dataclass(frozen=True)
class Window:
    branch: str
    tip: str  # origin/<branch>'s commit
    size: int
    agent_login: str | None  # "<worker_app_slug>[bot]" with Agent identity, else None
    prs: tuple[PullRequest, ...]  # the population's PRs, newest first, at most size
    merged: tuple[PullRequest, ...]  # every PR the walk found, of any author, newest first
    not_fetched: int

    @property
    def since(self) -> datetime | None: ...  # merged_at of the oldest PR in prs


def default_branch(reader: GitHubReader) -> str: ...
def resolve_tip(repo: Repo, branch: str) -> str: ...
def build_window(
    repo: Repo, reader: GitHubReader, branch: str, tip: str, size: int, agent_login: str | None
) -> Window: ...
def commit_exists(repo: Repo, sha: str) -> bool: ...  # git cat-file -e <sha>^{commit}
def is_ancestor(repo: Repo, commit: str, of: str) -> bool: ...  # check existence separately
```

- `get` prefixes relative paths with `repos/<repository>/`; a leading `/` names a full API path. It forwards `jq` to `OwnerGet(path, jq=jq)`, so filtering happens inside `gh` before the 1 MiB output limit. `pages` requires a filter and starts with `per_page=64&page=1`. Track the number of items already yielded. If a projected page exceeds the output limit, yield none of that page, halve the page size and retry at `page = yielded // per_page + 1`. Sizes are powers of two down to 1, so completed offsets remain aligned; retain the smaller size for later pages. Retry only this explicit read-output overflow, never another error or allowance exhaustion. At size 1, raise the path-specific output-size error and suggest narrowing that item's projection. Stop on a page shorter than the current size or before the first item selected by `until`. Each filter retains one object per input item, with no `select`, so cardinality and stop predicates stay correct. Apply population/time/bot filters afterward in Python; never raise the output cap.

| Reads | jq passed to `gh_get` |
| --- | --- |
| `commits/<sha>/pulls` (Revert-body consumer) | `[.[] | {number, user: {login: .user.login}, merged_at, closed_at, updated_at, merge_commit_sha, body, html_url}]` |
| `pulls?...` (unfetched/closed counts) | `[.[] | {number, user: {login: .user.login}, merged_at, closed_at, updated_at, merge_commit_sha, html_url}]` |
| `pulls/<n>/reviews` | `[.[] | {id, state, commit_id, submitted_at}]` |
| `issues/<n>/events` | `[.[] | {id, event, created_at, actor: {login: .actor.login}, dismissed_review}]` |
| workflow runs | `[.workflow_runs[] | {id, run_number, run_attempt, created_at, conclusion}]` |
| `issues?...` (settings source) | `[.[] | {number, user: {login: .user.login}, state, created_at, updated_at, html_url, pull_request}]` |
| `issues?...` (post lookup) | `[.[] | {number, user: {login: .user.login}, html_url, pull_request, has_marker: ((.body // "") | startswith("<!-- rapid-ship-metrics -->"))}]` |
| `deployments?...` | `[.[] | {id, sha, created_at, environment, statuses_url}]` |
| `deployments/<id>/statuses` | `[.[] | {id, state, created_at, target_url}]` |

Both issues projections include `pull_request`, null for an issue; consumers test its value, not key presence. They omit full bodies. After selecting the lowest matching report issue, fetch only that issue with `GET issues/<n>` and jq `{body}` to recover previous statuses. Single-object reads project only needed fields too: repository `{default_branch}` and run attempt `{conclusion}`. Full PR bodies remain only where Revert detection needs them; adaptive pages handle their combined size. Test both raw-output overflow removed by projection and projected-output overflow recovered by smaller pages.
- The allowance: an `OwnerReadError` with status 403 or 429 whose message contains `rate limit`, in any case. The reader then reads `/rate_limit` once through the underlying `OwnerGet`, for `resources.core.reset`, in epoch seconds, and raises `AllowanceUsedUp`; when that read fails, `reset` is `None` and the reason ends `; its reset time could not be read`. Publish the latch after that single reset-time lookup ends, whether or not it read the time; never recurse through `get` to read the reset time. Serialize reader requests and latch/reset handling. From then on, `get` raises the same `AllowanceUsedUp` without a call. Timeout closure is a separate condition: each measurement getter also checks its own open state and monotonic deadline at request admission, after waiting for the reader's serialization lock. Admission and closure are atomic with respect to one another; waiting before expiry grants no right to start a request afterward.
- Any other `OwnerReadError` becomes `GitHubError` with the same `.status`. Only `gh could not start` suggests installing gh and `gh auth login`. A timeout names the path and asks to check connectivity and rerun; an output-size error names the path and asks to narrow its projection; malformed JSON asks to inspect the response. Never label those as missing gh. 401 gives `GitHub refused <path> (HTTP 401): <message>; check gh auth status`; any other gives `GitHub refused <path> (HTTP <status>): <message>`.
- `resolve_tip`: resolve the tip with `git rev-parse --verify --quiet refs/remotes/origin/<branch>^{commit}`; when it is missing, raise `MetricsError("origin/<branch> is missing: run git fetch origin")`. The command stores the resolved tip before passing it to `build_window`.
- `build_window`: walk `git rev-list --first-parent <tip>` to the root, without a cap. For each commit, page `commits/<sha>/pulls` with the pulls projection and keep the PR whose `merge_commit_sha` is that commit; add it to `merged`, and to `prs` when `agent_login` is `None` or equals its author. Stop when `prs` holds `size` PRs or the history ends. `not_fetched` counts the population's PRs from paged `pulls?state=closed&base=<branch>&sort=updated&direction=desc` (body-free pulls projection; stop at list end) that GitHub shows as merged and whose merge commit is absent (`commit_exists` is false) or is not an ancestor of the tip. Do not invent a time boundary when the window is empty. `AllowanceUsedUp` propagates.
- `default_branch` reads `default_branch` from the repository.
- `metrics_fakes.MergedHistory(path)` builds a local repository with `merge(number, files, author="o-worker[bot]", body="", *, parents=1)`, which commits on `main` and serves `commits/<sha>/pulls` through a `RecordedOwner`; `push(files)`, which commits with no PR; and `publish()`, which sets `refs/remotes/origin/main`. `fake_gh(directory, served)` writes a `gh` executable with `check_workspace.fake_tool` that answers `gh api --method GET <path> [--jq <filter>]` from `served` using the filter before output, answers an error entry with gh's stderr and exit 1, and logs each argv.

- [ ] **Step 1: write the failing tests.** `test_devctl_metrics_github.py`, docstring `Offline: the metrics reader against a recorded owner_get.`:
  - `test_pages_reads_until_a_short_page`: 64 items, then 3, give 67 items from `...?per_page=64&page=1` and `&page=2`; `test_pages_stops_before_the_item_until_selects`.
  - `test_projected_page_overflow_reduces_size_without_losing_or_repeating_items`: bodies make the prescribed projection itself exceed 1 MiB, including on a later page after items were yielded. Expect smaller aligned page reads, each item once and the stop predicate preserved. `test_a_single_projected_item_overflow_names_the_path_and_fix` reaches size 1 without raising the cap. `test_page_overflow_does_not_retry_an_allowance_or_other_error` preserves the exhaustion latch and error semantics.
  - `test_the_allowance_stops_every_later_read`: a read fails with `OwnerReadError(403, "API rate limit exceeded for installation ID 1.")`, and `rate_limit` serves `resources.core.reset` for 2026-10-16 06:12 UTC; `AllowanceUsedUp.reason()` is `GitHub API allowance used up; it resets at 06:12 UTC`, and a later `get` raises it with `RecordedOwner.paths` unchanged.
  - `test_a_429_is_the_allowance_too` and `test_without_a_reset_time_the_reason_says_so`.
  - `test_other_errors_name_the_path_and_the_fix`: missing gh, timeout, malformed JSON, output-size error, 401 and 500; assert HTTP `.status` survives and only missing gh suggests installation.
  - `test_list_projection_happens_before_the_output_limit`: fake `gh` serves 64 large PRs, raw output over 1 MiB from fields the body-free projection omits; projected output succeeds. `test_list_filters_keep_cardinality_and_stop_fields` covers every list filter, full/short pages and workflow envelope unwrapping.

  `test_devctl_metrics_window.py`, docstring `Offline: the window over a local repository and recorded GitHub responses.`:
  - `test_the_walk_follows_first_parents_and_skips_direct_pushes`: three squash merges, a direct push, and a PR merged with a two-parent merge commit; `prs` holds the four PRs, newest first, and no commit of the merged branch is read.
  - `test_agent_identity_selects_the_worker_apps_prs` and `test_without_agent_identity_every_pr_counts`.
  - `test_a_window_that_is_not_full`: 2 PRs with `size` 30; `since` is the older PR's merge time.
  - `test_a_merged_pr_missing_locally_counts_as_not_fetched`.
  - `test_a_pr_merged_by_another_commit_is_skipped`.
  - `test_a_missing_origin_branch_names_the_fetch`.
  - `test_the_window_stops_at_size_without_reading_further`: `RecordedOwner.paths` names `size` commits and the required `pulls` pages.
  - `test_a_history_without_population_prs_walks_to_the_root`: a long first-parent history with no Worker PR, one commit-pulls read per commit; no cap, `prs == ()`, `since is None`.
  - `test_not_fetched_pages_to_the_end`: an unfetched merge on page 2 still counts; full pages do not truncate the result.
- [ ] **Step 2: run** `uv run pytest tests/devctl/test_devctl_metrics_github.py tests/devctl/test_devctl_metrics_window.py -q`; expected FAIL with `ModuleNotFoundError`.
- [ ] **Step 3: implement** both modules and the fakes; format, check and sync.
- [ ] **Step 4: run** `uv run pytest tests/devctl/test_devctl_metrics_github.py tests/devctl/test_devctl_metrics_window.py -q`; expected PASS. Run `uv run rapid-ship status --strict` and `./devctl check --tier fast`; both exit 0. Commit `feat: read the metrics window from git and GitHub`.
- [ ] **Step 5: documents and verification.** `tests/AGENTS.md` names `metrics_fakes.py`. Run the five checks with the PR's base and record them. Evidence: `Not covered: the GitHub responses themselves, which Task 14 checks against real repositories`. Commit `docs: record PR 3.3's verification`.

## PR 3.4: `devctl metrics` (`spec3-command`, on `main` after 3.1 and 3.3)

### Task 5: Revisions and Red merges

**Files:**
- Create: `devctl/metrics/revisions.py`, `devctl/metrics/red_merges.py`, `tests/devctl/test_devctl_metrics_revisions.py`, `tests/devctl/test_devctl_metrics_red_merges.py`
- Modify: through `sync`: the vendored copies and the lock

**Interfaces:**
- Consumes: `GitHubReader`, `Window`, `Measured`.
- Produces:

```python
# devctl/metrics/revisions.py
def revisions(reader: GitHubReader, window: Window) -> Measured: ...


# devctl/metrics/red_merges.py
CI_WORKFLOW = "devctl-check.yml"


def red_merges(reader: GitHubReader, window: Window) -> Measured: ...
```

- `revisions` reads `pulls/<n>/reviews` page by page. It keeps reviews with state `CHANGES_REQUESTED` submitted no later than `merged_at`. Only when a review has state `DISMISSED` does it read `issues/<n>/events` and add each `review_dismissed` event whose `dismissed_review.state`, compared without case, is `changes_requested`, with that review's `commit_id`. A PR's Revisions are its distinct `commit_id`s. The value is their total divided by the window's PR count. Its items list each PR with at least one Revision, most first, as `{"pr": n, "state": "counted", "revisions": k}`. The caller gives `Measured(None, NEEDS_IDENTITY)` without Agent identity.
- `red_merges` reads `actions/workflows/devctl-check.yml/runs?head_sha=<sha>&event=push` for each merge commit, takes the run with the lowest `run_number`, and, when its `run_attempt` is above 1, reads `actions/runs/<id>/attempts/1`. On the workflow-runs read only, `GitHubError.status == 404` gives every PR an unknown item with `detail: no devctl-check.yml workflow`. A present workflow with an empty runs list gives `no push run`; another error propagates. Page the run list with its projection, then read the earliest run's first attempt; a non-workflow 404 is not silently treated as a missing workflow. Items: `{"pr": n, "state": "counted"}` for each red PR, and `{"pr": n, "state": "unknown", "detail": <why>}`, such as `push run cancelled` or `no push run`.

- [ ] **Step 1: write the failing tests**, docstrings `Offline: <metric> against recorded GitHub responses.`:
  - Revisions: `test_distinct_heads_count_once` (two reviewers request changes on head A, a second review on A, one on B: 2); `test_a_dismissed_change_request_counts` (a dismissed approval does not); `test_a_review_after_the_merge_is_ignored`; `test_approvals_and_comments_are_ignored`; `test_events_are_read_only_after_a_dismissed_review` (by `RecordedOwner.paths`); `test_the_value_is_the_mean_and_items_list_the_most_revised_first`.
  - Red merges: `test_failure_and_timed_out_are_red_and_success_green`; `test_a_cancelled_or_missing_run_is_unknown`; `test_a_passing_rerun_does_not_clear_a_failed_first_attempt`; `test_the_earliest_push_run_decides`; `test_a_missing_workflow_leaves_every_pr_unknown`.
- [ ] **Step 2: run** `uv run pytest tests/devctl/test_devctl_metrics_revisions.py tests/devctl/test_devctl_metrics_red_merges.py -q`; expected FAIL with `ModuleNotFoundError`.
- [ ] **Step 3: implement** both; format, check, sync.
- [ ] **Step 4: run** `uv run pytest tests/devctl/test_devctl_metrics_revisions.py tests/devctl/test_devctl_metrics_red_merges.py -q`; expected PASS. Commit `feat: count Revisions and Red merges`.

### Task 6: The command, its report and its exit codes, and PR 3.4's verification

**Files:**
- Create: `devctl/metrics/report.py`, `devctl/metrics/command.py`, `tests/devctl/test_devctl_metrics_command.py`, `tests/devctl/test_devctl_metrics_report.py`, `tests/devctl/fixtures/metrics/report.json`
- Modify: `devctl/cli.py` (`build_parser` calls `command.register(commands)` after `hook.register`); through `sync`: the vendored copies and the lock. Documents: `tools/AGENTS.md`, `ARCHITECTURE.md`, the root `AGENTS.md`'s commands, Spec 3's status line, the index's Spec 3 section, this plan's Verification record

**Interfaces:**
- Consumes: Tasks 1, 4 and 5; `settings.load_project`; `repo.Repo.discover`.
- Produces:

```python
# devctl/metrics/report.py
@dataclass(frozen=True)
class Report:
    repository: str
    generated_at: datetime
    branch: str | None
    tip: str | None
    window: Window | None  # None: the window could not be read
    agent_identity: bool
    metrics: tuple[MetricReport, ...]
    notes: tuple[str, ...]


def render_text(report: Report) -> str: ...
def render_json(report: Report) -> str: ...
def exit_code(report: Report) -> int: ...  # 1 when any status is "breached", else 0


# devctl/metrics/command.py
def build_report(
    root: Path,
    project: ProjectSettings,
    window_size: int | None,
    reader: GitHubReader,
    now: Callable[[], datetime],
) -> Report: ...
def register(commands: argparse._SubParsersAction[argparse.ArgumentParser]) -> None: ...
```

- The command handler loads `project = load_project(root)` once, validates its repository, and constructs `GitHubReader(project.repository, get=gh_get)`. It passes that same `project` and reader to `build_report`; Task 11's `prepare_post` reuses the reader before measurement, and `post` uses its cached target. `[github] repository` unset raises `MetricsError('[github] repository is not set in .rapid-ship/project.toml; set it to "owner/name"')`. Metrics run in Spec 3 section 3's order, `revisions`, `reverts`, `red_merges`, `closed_unmerged` and `corrections`, then the project-defined metrics, each through one helper that turns `AllowanceUsedUp` into `Measured(None, error.reason())`. After `default_branch`, call `resolve_tip` and retain the tip before `build_window`. Catch exhaustion from `default_branch` as well as `build_window`: every metric is unknown with the reason, `window` is `None`, and branch/tip retain only values already read. Before the branch read, both are `None`; during the walk, keep the resolved branch/tip. Make no later API read. An empty window also makes every metric unknown: `no merged agent PRs yet`, or `no merged PRs yet` without Agent identity; never measure an empty span as zero. Later tasks add Reverts, Closed unmerged, Corrections and the project-defined metrics to the same list.
- `render_json` writes Spec 3 section 5's object, with explicit unknown-shape handling: `window: null` when unavailable; `default_branch: {"name": null, "commit": null}` before resolution, retaining a known name/commit when available. An empty known window has `prs: 0` and `since: null`. Consumers such as `rs-garden` handle null before reading `window.since`. Other fields: `version` 1, `generated_at` and `since` as `YYYY-MM-DDTHH:MM:SSZ`, `window.population` `agent` or `all`, each metric's `id`, `title`, `kind`, `population`, `value`, `unknown`, `reason`, `items`, `threshold` and `status`, plus `by_rung`, `repeats` and `not_gardened` from `extra`.
- `render_text` follows Spec 3 section 5's sample: the title line, the identity and window line, the table with the columns `metric`, `population`, `value`, `suggested` and `status`, the line `Corrections are agent-reported: agents write the ledger entries they count.`, and a last line that counts breached and unknown thresholds and ends `rapid-ship takes no action.` A window that is not full reads `Window: 12 of 30 merged agent PRs, ...`; an empty one `Window: no merged agent PRs yet.`; an unknown value `unknown: <reason>`. Each note follows on its own line. When `not_fetched` is above 0, a note reads `<n> merged PRs are not in origin/<branch> yet: run git fetch origin and rerun`.
- The handler prints `devctl metrics: <message>` to stderr and returns 2 for `SettingsError`, `MetricsError`, `GitHubError` and `RepoError`. `--window` uses an argparse type that rejects values below 1, so argparse exits 2.

- [ ] **Step 1: write the failing tests.** `test_devctl_metrics_report.py`, docstring `Offline: the report's text and JSON from built reports.`: `test_the_json_matches_the_recorded_report` against `fixtures/metrics/report.json`; `test_the_text_follows_its_layout`, comparing every line of a report with one breach and one unknown; `test_a_window_that_is_not_full_or_empty_says_so`.

  `test_devctl_metrics_command.py`, docstring `Offline: ./devctl metrics through main() with a fake gh on PATH; simulated.`, with `metrics_fakes.fake_gh` and a `MergedHistory` checkout:
  - `test_no_breach_exits_0_and_a_breach_exits_1`.
  - `test_an_unknown_status_never_changes_the_exit_code`.
  - `test_each_failure_exits_2_and_names_its_fix`, parametrized: an invalid `metrics.toml` lists every problem; gh not on `PATH`; gh answering 401; no `origin/main`; no `[github] repository`.
  - `test_the_allowance_used_up_mid_run_leaves_the_rest_unknown`: the allowance runs out in Red merges; Revisions keeps its value; Red merges and every later GitHub metric are unknown with the reset time; the exit code is 0 or 1 by the finished thresholds.
  - `test_the_allowance_used_up_before_the_window_leaves_every_metric_unknown`: exhaust before `default_branch`; exit 0, null window/name/tip, reset reason on every metric, no later API call.
  - `test_the_allowance_used_up_in_the_first_parent_walk_leaves_every_metric_unknown`: exhaust a long no-population history; exit 0, null window, known branch/tip, no later API read.
  - `test_an_empty_window_makes_every_metric_unknown` (pin both reasons and null `since`); `test_without_agent_identity_revisions_needs_it`.
  - `test_window_overrides_the_setting` and `test_window_below_1_is_a_usage_error`.
  - `test_the_gate_note_and_the_not_fetched_note_are_printed`; `test_every_gh_call_is_a_get`, from the fake's log.
- [ ] **Step 2: run** `uv run pytest tests/devctl/test_devctl_metrics_command.py tests/devctl/test_devctl_metrics_report.py -q`; expected FAIL with `ModuleNotFoundError`.
- [ ] **Step 3: implement** `report.py`, `command.py` and the registration; format, check, sync.
- [ ] **Step 4: run** `uv run pytest tests/devctl/test_devctl_metrics_*.py tests/devctl/test_devctl_cli.py -q`; expected PASS. Run `./devctl metrics` in this repository and keep its output for the PR body. Run `uv run rapid-ship status --strict` and `./devctl check --tier fast`; both exit 0. Commit `feat: add devctl metrics`.
- [ ] **Step 5: documents and verification.** Run the five checks with `--base origin/main` and record them. Evidence: the local `./devctl metrics` run, and `Not covered: Reverts, Closed unmerged and Corrections, which 3.5 adds`. Commit `docs: record PR 3.4's verification`.

## PR 3.5a: Reverts (`spec3-reverts`, on `main` after 3.2 and 3.4)

### Task 7: Reverts, whole and partial, and PR 3.5a's verification

**Files:**
- Create: `devctl/metrics/reverts.py`, `devctl/metrics/partial_reverts.py`, `tests/devctl/test_devctl_metrics_reverts.py`, `tests/devctl/test_devctl_metrics_partial_reverts.py`
- Modify: `devctl/metrics/command.py` (the metrics become a table of rows, each a title and a zero-argument callable, and `reverts` is the second row), `devctl/metrics/report.py` (the Reverts text value), `tests/devctl/metrics_fakes.py` (commit messages, deleted and binary files, `git revert`, a regenerated lock file), `tests/devctl/test_devctl_metrics_command.py`, `tests/devctl/test_devctl_metrics_report.py`, `tests/devctl/fixtures/metrics/report.json`; through `sync`: the vendored copies and the lock. Documents: `tools/AGENTS.md`, `tests/AGENTS.md`, `ARCHITECTURE.md`, this plan's Verification record

**Interfaces:**
- Consumes: `Window.prs`, `Window.merged`, `Window.tip`; `window.MetricsError`; `Repo.git`.
- Produces:

```python
# devctl/metrics/partial_reverts.py
SIMILARITY = 0.8
MIN_CHANGED_LINES = 3
CHECK_COST = 1_000
COMPARISON_BUDGET = 125_000_000


class Unfinished(Exception): ...


@dataclass(frozen=True)
class Undoing:
    commit: str  # the earliest later commit that undid part of the PR
    whole: bool  # every file the PR changed was restored
    files: tuple[str, ...]  # restored files
    sections: tuple[str, ...]  # "<path>:<first>-<last>", the PR's hunk in its merge commit


def undoing(repo: Repo, merge_commit: str, tip: str) -> Undoing | None: ...


# devctl/metrics/reverts.py
def reverts(repo: Repo, window: Window, repository: str) -> Measured: ...
```

- `reverts` counts a PR once. A whole revert outranks a partial one. Signal 1: a commit in `<merge>..<tip>` has a message line matching `^This reverts commit ([0-9a-f]{40})\b` with the merge commit's full SHA. Signal 2: a PR in `merged` that merged after it has a body line `Reverts <owner>/<repo>#<n>`, compared without case. Signal 3: `undoing`, checked only for PRs that neither signal marked. Items: `{"pr": n, "state": "counted", "revert": "whole" | "partial", "commit": <sha>}`, and for a partial one `files` and `sections`. The text value reads `1 (#244 in part: 1 file)`, or `1 (#244 in part: 1 file and 2 sections)`. A signal's commit is the earliest commit with the revert line, or else the merge commit of the earliest PR whose body names the PR.
- `undoing` reads `git log --first-parent --raw --no-renames <merge>^1..<tip>` once, so a rename is a deletion plus an addition. Its first commit is the PR, with the file mode and object id of each file it changed before the merge, and the rest are the later commits, with the mode and id each file has after them; an id of all zeros is a missing file. Restored file: a later commit that changed the file leaves it with the mode and id it had before the merge, both missing counting as equal. A restored file lists no sections. Undone section: for each file that a later commit changed and that was not restored, `git log -p -U0` of that file over the same range gives the hunks. A `-U0` hunk of the PR with at least 1 removed line and at least `MIN_CHANGED_LINES` non-blank changed lines is undone when a later commit's `-U0` hunk in the same file removes lines similar to the hunk's added lines and adds lines similar to its removed lines. Lines are stripped, joined with `\n`, and compared with `difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() >= SIMILARITY`. The junk heuristic is off so that 0.8 means the same at every hunk size: from 200 characters on, difflib's default skips each character that is more than 1% of the text, and the ratio of the same edit then falls as the hunk grows. A binary file has no hunks, so it counts only as restored. `whole` holds when every changed file was restored. The git options and the config keys `log.follow`, `core.attributesFile` and `core.bigFileThreshold` are fixed, so no setting of these that the user has configured changes the result. Four things still can: the `GIT_DIFF_OPTS` environment variable, which overrides `-U0`, and three inputs that the repository or the machine owns, `.git/info/attributes`, any `.gitattributes` in the work tree, committed or not, and git's system attributes file. Each of the three can make git read a file as binary and print no hunks, so that a section in it goes unfound, and no option of git 2.39 disables them. A record of `git log --raw` that devctl cannot read raises `MetricsError`, so the command exits 2. A merge commit with no parent in the clone, as at the end of a shallow clone, cannot be compared: its PR is the item `{"pr": n, "state": "unknown", "detail": <why>}`, unless a revert line or a Revert button names it. A partial clone, whose `git log -p` would fetch file contents, makes its PR the same kind of unknown item before any log runs. Each PR also has a comparison budget, `COMPARISON_BUDGET`, in units: a similarity check spends `CHECK_COST` and 10 for each character of its two texts, so that even a check of two empty texts has a cost, and a full ratio spends four units for each character that each of its searches takes from the first text and one for each position of it that they scan in the second, charged before the search runs, because the time of a ratio follows the characters passed and the positions scanned, at 0.040 to 0.115 microseconds a unit on a fast core and 0.084 to 0.309 on an efficiency core, on the texts that 3.5c measured, and not the product of the two lengths. When a charge would pass the budget, the comparing stops, inside a ratio if need be. A PR with a restored file or an undone section already found counts as usual, so a counted PR whose check was cut short may list only some of its sections, or name a later commit than the earliest undo; any other PR is the unknown item, with the file where the check stopped, and is neither counted nor cleared.

- [ ] **Step 1: write the failing tests.** `test_devctl_metrics_reverts.py`, docstring `Offline: Reverts over local repositories and the recorded GitHub responses of their window.`: `test_a_git_revert_line_counts`; `test_a_reverted_merge_commit_counts`; `test_the_revert_buttons_body_line_counts`; `test_both_signals_count_once`; `test_an_abbreviated_sha_does_not_count`; `test_a_revert_by_hand_that_restores_every_file_is_whole`.

  `test_devctl_metrics_partial_reverts.py`, docstring `Offline: the content check over local repositories.`, each expecting a partial revert, or none where the name says so: `test_a_restored_file`; `test_an_added_file_deleted`; `test_a_deleted_file_brought_back`; `test_an_undone_section`; `test_a_section_undone_after_other_commits_moved_it`; `test_a_section_undone_with_small_edits_above_the_threshold`; `test_a_section_below_the_threshold_does_not_count`; `test_a_hunk_under_3_non_blank_lines_is_ignored`; `test_a_pure_addition_removed_later_does_not_count`; `test_a_rename_undone_is_a_whole_revert`; `test_a_binary_file_counts_only_when_restored`; `test_a_refactor_that_rewrites_the_prs_lines_is_not_a_revert`; `test_a_later_move_of_an_added_file_counts_as_restored` (the spec counts deletion of the old path, even when that invents a revert).
- [ ] **Step 2: run** `uv run pytest tests/devctl/test_devctl_metrics_reverts.py tests/devctl/test_devctl_metrics_partial_reverts.py -q`; expected FAIL with `ModuleNotFoundError`.
- [ ] **Step 3: implement** both modules, add `reverts` to the command and its text value to the report; format, check, sync.
- [ ] **Step 4: run** `uv run pytest tests/devctl/test_devctl_metrics_reverts.py tests/devctl/test_devctl_metrics_partial_reverts.py tests/devctl/test_devctl_metrics_command.py tests/devctl/test_devctl_metrics_report.py -q`; expected PASS. Commit `feat: count whole and partial Reverts`.
- [ ] **Step 5: documents and verification.** Run the five checks with `--base origin/main` and record them. Evidence: `Not covered: the similarity threshold's fit, which Task 14 measures`. Commit `docs: record PR 3.5a's verification`.

## PR 3.5b: Closed unmerged and Corrections (`spec3-closed-corrections`, on `main` after 3.5a)

### Task 8: Closed unmerged and Corrections, and PR 3.5b's verification

**Files:**
- Create: `devctl/metrics/closed_unmerged.py`, `devctl/metrics/corrections.py`, `tests/devctl/test_devctl_metrics_closed_unmerged.py`, `tests/devctl/test_devctl_metrics_corrections.py`
- Modify: `devctl/metrics/command.py`, `devctl/metrics/report.py`, `tests/devctl/metrics_fakes.py` (`MergedHistory.close`, the closed-PR list and `entry_text`), `tests/devctl/test_devctl_metrics_command.py`, `tests/devctl/test_devctl_metrics_report.py`, `tests/devctl/fixtures/metrics/report.json`; through `sync`: the vendored copies and the lock. Documents: `ARCHITECTURE.md`, `tools/AGENTS.md`, `tests/AGENTS.md`, this plan's Verification record

**Interfaces:**
- Consumes: `GitHubReader`, `Window`; `devctl.ledger.read_entry`, `read_last_pass`, `LAST_PASS`; `codeowners.ledger_entry`; `window.is_ancestor`; `partial_reverts._partial`.
- Produces:

```python
# devctl/metrics/closed_unmerged.py
def closed_unmerged(
    reader: GitHubReader, window: Window, since: datetime, app_logins: frozenset[str]
) -> Measured: ...


# devctl/metrics/corrections.py
def corrections(repo: Repo, window: Window, since: datetime) -> Measured: ...
```

- `closed_unmerged` pages `pulls?state=closed&sort=updated&direction=desc` until an item's `updated_at` is before `since`. It keeps the population's PRs with no `merged_at` and a `closed_at` in the span. With Agent identity, it reads `issues/<n>/events` page by page and counts the PR only when the actor of the last `closed` event is not in `app_logins`, the two Apps' `<slug>[bot]`; without it, it reads no events. A PR whose last `closed` event names no actor, or that has no `closed` event, is the unknown item `{"pr": n, "state": "unknown", "detail": "its last closed event names no actor, or it has no closed event"}`. Items list the PRs newest first.
- `corrections` reads entries at the window's tip, never the work tree: `git ls-tree -r --name-only <tip> -- docs/corrections/`, then `git show <tip>:<file>` for each path where `ledger_entry` holds. It counts entries dated on or after `since`'s UTC day. An entry that fails `read_entry`, or that `git show` cannot read, counts as unknown, with its path. `extra` holds `by_rung`, from `"1"` to `"4"`; `repeats`, the entries whose `category` has an earlier entry anywhere in the ledger, ordered by date and then file name; and `not_gardened`, the PRs in the window whose merge commit is not an ancestor of `through`, or every PR when `last-pass.toml` is absent at the tip. `complete` is false while `not_gardened` is not empty. `repeats` lists the paths of the entries that the span counts and `not_gardened` the PR numbers, newest first. A `last-pass.toml` that `read_last_pass` rejects is an unknown item too, and then no PR is gardened. Corrections reads no GitHub endpoint, so it keeps its value when the API allowance runs out. In a partial clone, where `git show` would fetch the ledger blobs the clone lacks, the whole metric is unknown before any ledger file is read, with the reason `this clone is partial, and reading the ledger would fetch it: clone again without --filter and rerun`; `partial_reverts._partial` makes the check.

- [ ] **Step 1: write the failing tests.** Closed unmerged, docstring `Offline: Closed unmerged against recorded GitHub responses.`: `test_a_pr_a_person_closed_counts`; `test_a_pr_an_app_closed_does_not_count_with_agent_identity`; `test_a_pr_closed_reopened_and_merged_does_not_count`; `test_a_pr_closed_before_the_span_does_not_count`; `test_without_agent_identity_every_closed_pr_counts_and_no_events_are_read`.

  Corrections, docstring `Offline: Corrections over local repositories.`: `test_entries_in_the_span_are_counted_by_rung` (an entry with two rungs counts once in the total and once under each rung); `test_repeats_need_an_earlier_entry_of_the_category`; `test_prs_after_through_are_not_gardened`; `test_without_last_pass_no_pr_is_gardened`; `test_an_invalid_entry_is_unknown`; `test_entries_are_read_at_origin_not_in_the_work_tree`.
- [ ] **Step 2: run** `uv run pytest tests/devctl/test_devctl_metrics_closed_unmerged.py tests/devctl/test_devctl_metrics_corrections.py -q`; expected FAIL with `ModuleNotFoundError`.
- [ ] **Step 3: implement** both and add them to the command; refresh `report.json`; format, check, sync.
- [ ] **Step 4: run** `uv run pytest tests/devctl -q -k "metrics or ledger"`; expected PASS. Run `uv run rapid-ship status --strict` and `./devctl check --tier fast`; both exit 0. Commit `feat: count Closed unmerged and Corrections`.
- [ ] **Step 5: documents and verification.** Run `./devctl metrics --json` here and keep its output for the PR body. Run the five checks with `--base origin/main` and record them. Evidence: `Not covered: the GitHub responses themselves, which Task 14 checks against real repositories`. Commit `docs: record PR 3.5b's verification`.

## PR 3.6: project-defined metrics (`spec3-project-metrics`, on `main` after 3.4)

### Task 9: Settings sources and code metrics

**Files:**
- Create: `devctl/metrics/api.py`, `devctl/metrics/project.py`, `devctl/metrics/sources.py`, `tests/devctl/test_devctl_metrics_project.py`, `tests/devctl/test_devctl_metrics_sources.py`
- Modify: `devctl/metrics/command.py`, `tests/devctl/test_devctl_metrics_command.py`; `rapid_ship/templates/common/tools/devctl/devctl_project/__init__.py` (the `metrics()` stub); `tests/test_kit_contents.py`; through `sync`: the vendored copies and the lock. This repository's own `tools/devctl/devctl_project/` gains no stub. Documents: `tools/AGENTS.md`, `ARCHITECTURE.md`, this plan's Verification record

**Interfaces:**
- Consumes: `MetricsSettings`, `SettingsMetric`, `load_metrics(root, code_metric_ids)`; `GitHubReader`; `Window`; `window.is_ancestor`.
- Produces:

```python
# devctl/metrics/api.py, which devctl_project imports
@dataclass(frozen=True)
class Item:
    label: str
    url: str | None = None
    time: datetime | None = None


@dataclass(frozen=True)
class Incident:
    url: str
    time: datetime
    cause: int | str | None = None  # a PR number, or a commit's full SHA


@dataclass(frozen=True)
class MetricResult:
    value: float | None
    reason: str | None = None
    items: tuple[Item | Incident, ...] = ()


@dataclass(frozen=True)
class MetricContext:
    repository: str
    since: datetime
    until: datetime
    prs: tuple[int, ...]
    get: OwnerGet  # measurement-scoped; full API path, optional jq, shared allowance latch


class Metric(ABC):
    id: str
    title: str

    @abstractmethod
    def measure(self, context: MetricContext) -> MetricResult: ...


class IncidentMetric(Metric):  # its items are Incident records
    ...


# devctl/metrics/project.py
MEASURE_SECONDS = 60.0


def project_metrics() -> tuple[Metric, ...]: ...
def measure(
    metric: Metric,
    context: MetricContext,
    reader: GitHubReader,
    timeout: float = MEASURE_SECONDS,
) -> Measured: ...


# devctl/metrics/sources.py
def count_issues(
    reader: GitHubReader, label: str, since: datetime, until: datetime
) -> Measured: ...
def count_deployments(
    repo: Repo,
    reader: GitHubReader,
    environment: str,
    count: Literal["rollbacks", "failures"],
    since: datetime,
    until: datetime,
) -> Measured: ...
```

- `project_metrics` returns `devctl_project.metrics()` when the function exists, else `()`. It raises `MetricsSettingsError`, prefixed `devctl_project.metrics():`, when `metrics()` raises or returns something other than `Metric` instances, or when a code ID is invalid, repeats another code ID, or matches a basic metric. It cannot validate settings collisions; `load_metrics(root, code_metric_ids)` alone owns that check. The command calls it before `load_metrics`, with its IDs as `code_metric_ids`.
- `measure` creates a fresh `reader.measurement_get(time.monotonic() + timeout)`. It replaces `context.get` with that getter before giving the context to the metric; a code metric never receives the shared unscoped getter. It runs `metric.measure` in a daemon thread and waits `timeout` seconds. Close the getter in every exit path: successful completion, error, invalid result or timeout. A metric still running is unknown with `measure ran longer than 60 seconds`; ignore any later result. An exception gives unknown with `<type>: <message>`, and `AllowanceUsedUp` its own reason. A result is unknown when it is not a `MetricResult`, has no reason with a `None` value, has a value that is not a finite number of at least 0, or, for an `IncidentMetric`, holds an item that is not an `Incident`. Items become `{"label", "url", "time", "state": "counted"}`, or for an incident `{"url", "time", "cause", "state": "counted"}`. Its kind is `incident` when the metric is an `IncidentMetric`, whatever it returned.
- The scoped getter adapts full paths as `reader.get("/" + path.lstrip("/"), jq=jq)` does and shares the basic reader's exhaustion latch. Once its scope closes or its monotonic deadline passes, an attempted or queued read raises `MeasurementClosed` locally before request admission, even when allowance remains healthy. Closing is immediate and does not wait for the metric thread or acquire a lock held across network I/O. A request admitted before closure is already in flight: it finishes under `gh_get`'s existing 60-second bound, cannot be retried by the closed scope, and its result cannot change the metric's timeout result. Reader serialization lets later reads wait for that bounded in-flight request; any exhaustion it observes still latches globally. Once exhausted, later metrics are unknown without invoking their measurement. Python cannot stop arbitrary daemon code; the scope prevents its later use of the supplied reader, not arbitrary side effects by project code.
- Settings-source loops run synchronously through the same reader. The command converts a `GitHubError` inside a settings source or code metric to that metric's unknown result, with the error as its reason, never exit 2. Update all `measure` callers to pass the shared reader.
- `count_issues` pages `issues?labels=<label, URL-encoded>&state=all&sort=created&direction=desc` until an item's `created_at` is before `since`. It counts items created in the span whose projected `pull_request` is null, excluding PRs client-side.
- `count_deployments` pages `deployments?environment=<environment>`, newest first, using the deployments projection. It pages until it has passed `since` and found one earlier deployment with a `success` status, or the list ends. It pages `deployments/<id>/statuses` with the statuses projection for those it needs. Check both commits with `commit_exists` before `is_ancestor`; missing commits are unknown, never merely non-ancestors. Rollbacks: a deployment created in the span that has a `success` status, whose commit `is_ancestor` of the commit of the latest earlier deployment that has one, and is not the same commit. Failures: a deployment created in the span whose newest status is `failure` or `error`. A deployment whose commit is not in local history is an unknown item.
- The seeded stub returns `[]`. Its docstring says each metric must be deterministic and must not run a model, which devctl cannot check, and that a metric needing another credential reads it from the environment.

- [ ] **Step 1: write the failing tests.** `test_devctl_metrics_project.py`, docstring `Offline: code metrics with monkeypatched devctl_project.metrics.`: `test_a_code_metric_returns_a_value`; `test_a_code_metric_returns_unknown_with_a_reason`; `test_a_raising_metric_is_unknown_and_the_rest_stands`; `test_a_metric_past_its_timeout_is_unknown` (with `timeout=0.1`); `test_a_bad_result_is_unknown`, parametrized over `None`, `MetricResult(-1)`, `MetricResult(float("nan"))`, `MetricResult(None)` and an `IncidentMetric` that returns an `Item`; `test_an_incident_metric_returns_records_with_and_without_a_cause`; `test_an_incident_metric_is_marked_incident_when_empty_and_when_unknown`; `test_metrics_that_raises_or_repeats_an_id_exits_2`; `test_a_project_without_metrics_has_none`; `test_a_threshold_may_name_a_code_metric`.

  - `test_exhaustion_latches_code_metric_reads_too`: the context uses the same reader; later code metrics are not invoked and a timed-out thread cannot start another API read.
  - `test_a_timed_out_metric_cannot_resume_reads_with_healthy_allowance`: coordinate with `threading.Event`, let the metric time out, run a subsequent successful metric, then release the old thread. Its attempted read raises `MeasurementClosed`, starts no recorded request and changes neither result. Join the test thread before returning.
  - `test_a_completed_metric_cannot_reuse_its_getter` covers success, error and invalid-result closure. `test_a_queued_measurement_read_rechecks_its_deadline` expires while waiting behind another request; no API read starts afterward.
  - `test_an_in_flight_read_finishes_without_reopening_a_timed_out_scope`: an admitted request spans the deadline, closes without blocking the timeout result, then completes; discard its late result, start no second request from that scope and preserve the shared allowance latch. A later metric can read after the bounded in-flight operation settles. Use Events and an injected short request timeout, not a 60-second sleep.

  `test_devctl_metrics_sources.py`, docstring `Offline: the issues and deployments sources against recorded GitHub responses and a local repository.`: `test_issues_count_only_labelled_issues_opened_in_the_span`; `test_pull_requests_are_not_issues`; `test_a_deployment_of_an_older_commit_is_a_rollback`; `test_redeploying_the_same_commit_is_not_a_rollback`; `test_failures_count_the_last_status`; `test_a_deployment_outside_local_history_is_unknown` (missing current or previous-success commit); `test_the_previous_success_can_be_before_the_span_on_a_later_page`; `test_a_source_github_refuses_is_unknown_not_exit_2`.

  In `tests/test_kit_contents.py`, `test_devctl_project_is_seeded_and_the_environment_is_ignored` also expects `metrics()` returning `[]`.
- [ ] **Step 2: run** `uv run pytest tests/devctl/test_devctl_metrics_project.py tests/devctl/test_devctl_metrics_sources.py tests/test_kit_contents.py -q`; expected FAIL with `ModuleNotFoundError`.
- [ ] **Step 3: implement** the three modules, the stub and the command's project-defined metrics, settings metrics before code metrics, each with population `repository`; format, check, sync.
- [ ] **Step 4: run** `uv run pytest tests/devctl/test_devctl_metrics_project.py tests/devctl/test_devctl_metrics_sources.py tests/devctl/test_devctl_metrics_command.py tests/test_kit_contents.py -q`; expected PASS. Run `uv run rapid-ship status --strict` and `./devctl check --tier fast`; both exit 0. Commit `feat: add project-defined metrics`.
- [ ] **Step 5: documents and verification.** Run the five checks with `--base origin/main` and record them. Evidence: `Not covered: a real incident tool, which a project's own metric reads`. Commit `docs: record PR 3.6's verification`.

## PR 3.7a and PR 3.7b: the scheduled Action (`spec3-action`, then `spec3-optin`, on `main` after 3.4)

PR 3.7a is Tasks 10 and 11 to the `feat:` commit: `[kit] optional` for Kit files, `--post` and the Action template. It installs the workflow nowhere in this repository. PR 3.7b opts this repository in with one small commit that the owner pushes, because the Worker App cannot push a commit that edits `.github/workflows/`. Every head then has a coherent lock: 3.7a's has no workflow lock entry and no vendored workflow, and 3.7b's has both.

### Task 10: `[kit] optional` names Kit files too

**Files:**
- Modify: `rapid_ship/templates/kit.toml` (`optional_skills` becomes `optional`), `rapid_ship/kit/templates.py`, `sync.py`, `status.py`; `devctl/settings.py` (`OPTIONAL_SKILLS` becomes `OPTIONAL`, `ProjectSettings.optional_skills` becomes `optional`); the `[kit] optional` comment in each `project.toml` seed and in this repository's; `tests/test_kit_templates.py`, `tests/test_kit_sync.py`, `tests/test_kit_dogfood.py`, `tests/devctl/test_devctl_settings.py`, `tests/devctl/check_workspace.py`, `tests/conftest.py` (fixture `optional = ["rs-extra"]`), `tests/test_skill_discovery.py`, `tests/test_kit_skills.py` and `tests/test_kit_health_and_contribute.py` (manifest, reader and settings callers); the index's Kit manifest paragraph at implementation time

**Interfaces:**
- 3.7 alone performs this rename, including every optional entry present when it lands, such as `rs-contribute`. Plan 7 uses current names until then; whichever lands second updates shared callers and fixtures. No compatibility alias is kept before GA.
- `KitManifest.optional: frozenset[str]` holds skill names and template paths; `read_optional(root: Path) -> tuple[str, ...]` replaces `read_optional_skills`. `render_files` skips a template whose path, or whose skill, is in `manifest.optional` and not opted in. An unknown name raises `KitError("unknown optional Kit skill or file '<name>'")`, and a malformed list `expected a list of optional Kit skills or files`.
- devctl's `OPTIONAL: frozenset[str]` equals `kit.toml`'s `optional`, held by the parity test; its error reads `names of the Kit's optional skills and files: <names>`.
- Keep every test's name: `test_skill_links_follow_installed_skills_and_optional_skills_need_opt_in` and the others change their bodies only.

- [ ] **Step 1: write the failing test.** In `tests/test_kit_templates.py`, `test_an_optional_kit_file_needs_opt_in`: a template tree whose `kit.toml` lists `optional = [".github/workflows/extra.yml"]` renders no such file until `[kit] optional` names it. In `tests/test_kit_sync.py`, `test_opting_out_of_an_optional_file_deletes_an_unchanged_copy`.
- [ ] **Step 2: run** `uv run pytest tests/test_kit_templates.py tests/test_kit_sync.py -q`; expected FAIL with `KitError: kit.toml: unknown key 'optional'`.
- [ ] **Step 3: implement** the rename; sync.
- [ ] **Step 4: run** `uv run pytest tests/test_kit_*.py tests/test_skill_discovery.py tests/devctl/test_devctl_settings.py -q`; expected PASS. Run `uv run rapid-ship status --strict` and `./devctl check --tier fast`; both exit 0. Commit `refactor: let [kit] optional name Kit files as well as skills`.

### Task 11: `--post`, the Action, this repository's opt-in (PR 3.7b), and PR 3.7a's verification

**Files:**
- Create: `devctl/metrics/post.py`, `rapid_ship/templates/common/.github/workflows/rapid-ship-metrics.yml`, `tests/devctl/test_devctl_metrics_post.py`, `tests/devctl/test_devctl_metrics_workflow.py`
- Modify: `devctl/metrics/command.py` and `report.py` (`render_markdown`); `tests/devctl/metrics_fakes.py` (`fake_gh` also answers `--method POST` and `PATCH` with `--input -`, and logs each body it read on stdin); `kit.toml` and devctl's `OPTIONAL` (add `.github/workflows/rapid-ship-metrics.yml`); the lock, through `sync`. Only PR 3.7b changes the `optional` value in this repository's `.rapid-ship/project.toml` (it names the workflow; decision 5), after which `sync` writes `.github/workflows/rapid-ship-metrics.yml` and the lock. Documents in 3.7a: `.github/AGENTS.md`, `tools/AGENTS.md`, `tests/AGENTS.md`, `ARCHITECTURE.md`, `rapid_ship/templates/AGENTS.md`, this plan's Verification record. Documents in 3.7b: `.github/AGENTS.md`, `ARCHITECTURE.md`, the root `AGENTS.md`, this plan's Verification record

**Interfaces:**
- Produces:

```python
# devctl/metrics/post.py
ISSUE_TITLE = "rapid-ship metrics"
MARKER = "<!-- rapid-ship-metrics -->"
ACTIONS_LOGIN = "github-actions[bot]"
GitHubWrite = Callable[[str, str, Mapping[str, object]], object]  # method, path, body -> JSON


def gh_write(method: str, path: str, body: Mapping[str, object]) -> object: ...
def status_changes(previous: Mapping[str, str], report: Report) -> list[str]: ...


@dataclass(frozen=True)
class PostTarget:
    repository: str
    number: int | None  # None: create a new issue
    previous: Mapping[str, str]


def prepare_post(reader: GitHubReader) -> PostTarget: ...
def post(report: Report, target: PostTarget, write: GitHubWrite, summary: Path | None) -> str: ...


# devctl/metrics/report.py
def render_markdown(report: Report) -> str: ...
```

- `--post` refuses with exit 2 and `--post runs only in GitHub Actions with GH_TOKEN set; run ./devctl metrics without it to read the report` unless `GITHUB_ACTIONS == "true"` and `GH_TOKEN` is set.
- `gh_write` runs `gh api --method <method> <path> --input -` with the JSON body on stdin, through `run_process` and `owner_environment("gh")`; `post` passes paths below `repos/<repository>/`. A failure raises `GitHubError`, which exits 2.
- After the environment/repository checks, `prepare_post` uses that same reader before `build_report` to cache the issue and previous statuses. It pages to list end using the body-free post-lookup projection and finds the lowest-numbered issue in `issues?state=open&creator=github-actions%5Bbot%5D` with `has_marker == true`. Also verify `user.login == ACTIONS_LOGIN` client-side and reject PR entries, regardless of the server's `creator` filter. Fetch only the selected issue's body through that reader, with `GET issues/<n>` and jq `{body}`, and parse its previous statuses before measurement starts. `post` appends `render_markdown` to `GITHUB_STEP_SUMMARY` and performs no GET: with a cached number, it sets the body with `PATCH issues/<n>`; without one, it opens one with `POST issues`. Measurement exhaustion therefore still posts the unknown report with no later API read. A failed target lookup is a failed post (exit 2, never permission to create a duplicate); do not retry after an uncertain write. The body is `MARKER`, the Markdown report, a line that counts the report's items when it has any, then `<!-- rapid-ship-metrics-json` and a JSON object with `version` and each metric's `id` and `status`, with every `>` written as the literal JSON escape `\u003e`, which `json.loads` reads back as `>`, then `-->`. The body lists no item, so it does not grow with them; `./devctl metrics --json` prints them, and the job summary has no counting line. It comments with `POST issues/<n>/comments` when `status_changes` is not empty, comparing with the statuses in the previous body's JSON; a body without readable JSON has none. On a new issue it comments only when a status is `breached` or `unknown`, listing each. It returns the issue's URL, which the command prints with each change.
- `status_changes` lists `<id>: <old> -> <new> (<value>, at most <threshold>)`, such as `closed_unmerged: ok -> breached (4, at most 3)`, with `none` for a status the previous report lacked.
- The workflow, whose action pins equal `devctl-check.yml`'s:

```yaml
# Managed by rapid-ship. Change the template in rapid-ship, then run `rapid-ship sync`.
name: rapid-ship metrics

on:
  schedule:
    - cron: "41 5 * * *"   # daily at 05:41 UTC; GitHub runs it on the default branch
  workflow_dispatch:

permissions: {}

concurrency:
  group: rapid-ship-metrics
  cancel-in-progress: false

jobs:
  metrics:
    name: rapid-ship metrics
    runs-on: ubuntu-24.04
    timeout-minutes: 30
    permissions:
      contents: read
      pull-requests: read
      actions: read
      deployments: read
      issues: write
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
          fetch-depth: 0
      - uses: astral-sh/setup-uv@1c37ad07a6a961277cf70c0d37d6f313000f5884 # v10.3.0
      - name: Post the metrics report
        env:
          GH_TOKEN: ${{ github.token }}
        run: ./devctl metrics --post
```

- [ ] **Step 1: write the failing tests.** `test_devctl_metrics_post.py`, docstring `Offline: --post with a recorded reader and a recording writer; simulated.`. Every test clears `GITHUB_ACTIONS` and `GH_TOKEN` with `monkeypatch` first, because CI sets `GITHUB_ACTIONS`:
  - `test_post_is_refused_outside_github_actions`: without either variable, exit 2 and the message above.
  - `test_the_first_run_opens_the_issue_and_comments_only_on_a_breach_or_unknown`.
  - `test_a_later_run_replaces_the_body_and_comments_only_on_a_change`.
  - `test_the_issue_is_github_actions_lowest_open_one`: the marker on an issue opened by `octo`, and two issues opened by `github-actions[bot]`.
  - `test_a_body_without_json_has_no_previous_statuses`.
  - `test_lookup_omits_bodies_and_fetches_only_the_selected_issue`: long issue bodies never reach the list output; select the lowest valid bot issue and read its body exactly once before measurement. A failed detail read exits 2 without creating a duplicate.
  - `test_the_job_summary_gets_the_markdown_report`.
  - `test_exhaustion_after_target_lookup_posts_unknown_without_another_get`: cached issue, allowance exhausted before branch discovery or mid-window, the same unknown report posted, exit 0. `test_a_failed_target_lookup_never_opens_a_duplicate`: exit 2 with the lookup error and no write.
  - `test_a_breach_exits_0_once_posted_and_a_failed_post_exits_2`, through `main()` with `fake_gh` and both variables set.
  - `test_the_json_comment_cannot_end_early`: a metric id holding `-->` round-trips; the raw comment contains `\u003e` and no `-->`, and an item's detail never reaches the body.

  `test_devctl_metrics_workflow.py`, docstring `Offline: the metrics workflow template.`: `test_triggers_permissions_and_concurrency`; `test_checkout_has_full_history_without_credentials`; `test_actions_are_pinned_like_the_ci_workflow`; `test_it_runs_post_with_the_github_token_only`; `test_the_vendored_copy_matches_its_template`.
- [ ] **Step 2: run** `uv run pytest tests/devctl/test_devctl_metrics_post.py tests/devctl/test_devctl_metrics_workflow.py -q`; expected FAIL with `ModuleNotFoundError`.
- [ ] **Step 3 (3.7a): implement without opt-in.** Add `post.py`, `render_markdown`, the option, workflow template, manifest/`OPTIONAL` entry and tests. Sync devctl and the lock without this repository's opt-in. The `feat:` commit holds all of those together; it contains no vendored metrics workflow, no workflow lock entry and no opt-in. Test template parity by rendering an opted-in scratch project, not by requiring a dog-food copy that is not installed yet.
- [ ] **Step 4: verify and commit.** For 3.7a, run `uv run pytest tests/devctl tests/test_kit_*.py -q -k "metrics or settings or kit"`, `uv run rapid-ship status --strict` and `./devctl check --tier fast`; expected PASS. Commit `feat: post the metrics report from a scheduled Action`. The Worker App may push 3.7a, because its commits edit only the template under `rapid_ship/templates/`. For 3.7b, branch `spec3-optin` from `main` after 3.7a merges. Name the workflow in this repository's `[kit] optional`, run `uv run rapid-ship sync --in-place`, and commit `.rapid-ship/project.toml`, `.github/workflows/rapid-ship-metrics.yml` and the regenerated lock together as `chore: run the metrics Action in this repository`, with the statements in `.github/AGENTS.md`, `ARCHITECTURE.md` and the root `AGENTS.md` that this repository has not opted in. No head may contain a workflow lock entry without the file. Run `uv run pytest tests/devctl/test_devctl_metrics_workflow.py tests/test_kit_dogfood.py -q`, `uv run rapid-ship status --strict` and `./devctl check --tier fast`; expected PASS. The full verification below must include `workflows` passed. The owner pushes 3.7b and every later commit on its branch, including its verification document; never retry it through the Worker App.
- [ ] **Step 5: documents and verification (each PR).** Run the five checks with `--base origin/main` and record them in the PR's own subsection of the Verification record, 3.7a or 3.7b. Evidence: `Not covered: a real run of the Action, which Task 14 makes; its first scheduled run here after 3.7b merges`. Commit `docs: record PR 3.7a's verification` and `docs: record PR 3.7b's verification`.

## PR 3.8: the skills (`spec3-skills`, on `main` after 3.5, 3.6, 3.7a, 7.1a, 7.2, 7.3 and the Harness wiring)

### Task 12: `rs-garden`

**Files:**
- Create: `skills/rs-garden/SKILL.md`, `tests/test_kit_garden_and_preflight.py`
- Modify: `tests/test_kit_skills.py` (`USER_INVOKED` gains `rs-garden`; Task 13 adds `rs-preflight`); through `sync`: `.agents/skills/rs-garden/`, its `.claude/skills/rs-garden` link and the lock

**Interfaces:**
- Consumes: `.agents/skills/rs-health/references/audit.md` and `references/proposed-task.md` (plan 7's PR 7.3); `docs/corrections/README.md`; `./devctl metrics --json`'s `window.since`, `kind` and `items`; `devctl.hook.decide`, `hook_protocols.ToolCall`, `HookSettings` and `merge_guard.LocalBranches` in the test.
- `SKILL.md`: `name: rs-garden`; `description: Run a gardening pass: record new Corrections, find drift, propose prevention tasks and fix doc-only drift in one PR.`; `disable-model-invocation: true` (decision 4). It follows Spec 3 section 10: what gardening is, the three outputs, what it never does, the doc-only rule, steps 1 to 9, and scheduling with the warning about a Harness's own GitHub Action. It names the audit and the task shape as code spans with their repository paths, never as Markdown links, so plan 7's link test passes. Agent commands sit in fenced `sh` blocks with `$REPO`, `$N` and `$THROUGH` as placeholders. Owner-terminal commands sit in `text` fences labelled **Terminal**, which the agent-command test skips. The `sh` blocks hold the Agent identity forms (`./devctl as worker push`, `./devctl as worker gh pr create`, `./devctl as worker gh issue create`), and the prose gives the forms without it. It adds entries only as `open` or `proposed`, and lists the entries that look ready for the owner's sign-off in the PR body. It names no tracker product. Propose a golden path when merged work adds a kind of feature absent from the golden-paths library (PRO-167); fix no format or location and add no command or check for it. When an unattended Harness cannot answer a Protected doc edit prompt, defer that fix as a proposed task and list it in the pass PR. Never widen permissions. Handle unavailable/null metrics windows before reading `window.since`, and record incident coverage gaps as Spec 3 requires. Step 1 stops every pass in a shallow clone, and step 2 stops the first pass when its listing of first-parent commits that have a parent is empty; `test_rs_garden_stops_the_first_pass_in_a_shallow_clone` and `test_rs_garden_stops_the_first_pass_when_the_listing_is_empty` pin both.

- [ ] **Step 1: write the failing tests.** `tests/test_kit_garden_and_preflight.py`, docstring `Offline: rs-garden's and rs-preflight's text and the commands they run.`:
  - Task 13 adds `test_the_skills_run_no_command_the_guardrails_deny` once both skills exist; its contract: inspect only agent `sh` blocks from `rs-garden/SKILL.md`, `rs-preflight/**/*.md` and the step 10 section of `rs-setup/SKILL.md`. Join continuations and drop comments; substitute safe concrete values for placeholders. Require at least ten commands and `decide(call, tmp_path, settings, branches) == (None, "")`. Construct `main`'s interfaces below. Test Terminal commands separately: owner `git push` is denied by G7, and owner `gh api` writes by G8. Do not require those commands to pass as agent commands.

```python
# hook_protocols.ToolCall and HookSettings; merge_guard.LocalBranches
call = ToolCall(shell=command, edits=(), cwd=tmp_path)
settings = HookSettings(agent_identity=True, protected=(), repository="o/r")
branches = lambda: LocalBranches(default=frozenset({"main"}), current="garden")
```

`ToolCall` has `shell: str | None`, `edits: tuple[Path, ...]`, `cwd: Path`. `HookSettings` has `agent_identity: bool`, `protected: tuple[str, ...]`, `repository: str | None` and `protected_edits: bool = True`. `decide` runs the shell rules and the edit rules only, and returns `(decision, reason)`. The merge guard, which `run_hook` runs after `decide`, reads the Mode and the unit-test patterns from the pull request's base branch, so no test field carries them, and neither skill runs `gh pr merge`.

  - `test_rs_garden_reads_the_shared_audit_and_task_shape`: the skill names both paths, and both templates exist.
  - `test_rs_garden_names_its_inputs_and_outputs`: the skill contains `docs/corrections/last-pass.toml`, `./devctl metrics --json`, `"kind": "incident"`, `./devctl check --tier fast`, `status: open`, `status: proposed` and `Evidence`; verify the golden-path proposal, Protected-doc deferral and null-window handling too.
- [ ] **Step 2: run** `uv run pytest tests/test_kit_garden_and_preflight.py -q -k rs_garden`; expected FAIL on the missing skill.
- [ ] **Step 3: write** the skill; sync.
- [ ] **Step 4: run** `uv run pytest tests/test_kit_garden_and_preflight.py -q -k rs_garden`, then `uv run pytest tests/test_kit_skills.py tests/test_skill_discovery.py -q`; expected PASS for `rs-garden`'s tests. Commit `feat: add rs-garden`.

### Task 13: `rs-preflight`, `rs-setup`'s metrics step, and PR 3.8's verification

**Files:**
- Create: `skills/rs-preflight/SKILL.md`, `skills/rs-preflight/references/project-metrics.md`
- Modify: `skills/rs-setup/SKILL.md` (steps 9, 10 and 15), `tests/test_kit_garden_and_preflight.py`, `tests/test_kit_skills.py` (`USER_INVOKED` gains `rs-preflight`); through `sync`: the vendored copies, links and lock. Documents: `ARCHITECTURE.md`, `rapid_ship/templates/AGENTS.md`, this plan's Verification record. The root `AGENTS.md`, Spec 3's status line and the index wait for PR 3.9's documents pass.

**Interfaces:**
- `rs-preflight/SKILL.md`: `name: rs-preflight`; `description: Run a Pre-flight with the owner: review metrics, Alarms, gardening and what holds each Mode before widening it toward Flight. Advisory; no verdict, and it never changes the Mode.`; `disable-model-invocation: true`. It follows Spec 3 section 11: purpose, when to run it, inputs, steps 1 to 10 with the table of what each metric tells the owner, outputs, and the Never list. It runs `./devctl doctor` first and `./devctl metrics --json` next. Step 7 reports the GA wiring accurately: Claude Code, agy (PRO-155) and Codex; G5 is Claude Code only, agy/Codex run without G5. Other Harnesses without wiring run no merge guard. Its settings PR goes through `./devctl as worker` when Agent identity is on. When that PR adds the Action, the owner pushes the branch and opens the PR in a terminal.
- `references/project-metrics.md`: the two settings sources with a `[[metric]]` example each; a code metric; and an `IncidentMetric` that reads issues labelled `incident` and takes its cause from a body line `Cause: #<n>` or `Cause: <full SHA>`, as one fenced `python` block.
- Replace `rs-setup`'s existing step 10 (Metrics) placeholder, without renumbering the 15 steps: show the default thresholds and record the owner's values in `.rapid-ship/metrics.toml`; offer the Action, which `[kit] optional` and `sync --in-place` install, in the Setup PR that the owner pushes; with Agent identity off, say that Revisions report `needs Agent identity`; say that the owner sets up Alarms and incidents, which plug in as project-defined metrics, and that `rs-preflight` guides that before Flight. Add the `rs-preflight` pointer to step 9 before widening the Mode, and to step 15 before Flight.

- [ ] **Step 1: write the failing tests**, in the same file:
  - `test_rs_preflight_names_each_metric_and_its_inputs`: the skill contains each basic metric's ID, `./devctl doctor`, `./devctl metrics --json`, `every_pr`, `CODEOWNERS` and `last-pass.toml`.
  - `test_the_incident_metric_example_runs`: the reference's `python` block, executed with `devctl.metrics.api` importable, defines an `IncidentMetric` whose `measure`, against a `RecordedOwner` that serves two labelled issues, returns two `Incident` records, one with `cause == 12`.
  - `test_rs_setup_records_thresholds_and_offers_the_action`: `rs-setup/SKILL.md` contains `.rapid-ship/metrics.toml`, `.github/workflows/rapid-ship-metrics.yml`, `needs Agent identity` and `rs-preflight`; assert `records no metrics settings` is absent, and steps 9 and 15 each name `rs-preflight`.
- [ ] **Step 2: run** `uv run pytest tests/test_kit_garden_and_preflight.py tests/test_kit_skills.py tests/test_skill_discovery.py -q`; expected FAIL on the missing skill.
- [ ] **Step 3: write** both skills' files and the step; sync.
- [ ] **Step 4: run** `uv run pytest tests/test_kit_garden_and_preflight.py tests/test_kit_skills.py tests/test_skill_discovery.py -q`; expected PASS. Run `uv run rapid-ship status --strict` and `./devctl check --tier fast`; both exit 0. Commit `feat: add rs-preflight and rs-setup's metrics step`.
- [ ] **Step 5: documents and verification.** Run the five checks with `--base origin/main` and record them. Evidence: `Not covered: the skills in a Session, which Task 14 runs`. Commit `docs: record PR 3.8's verification`.

## Owner steps

### Task 14: Live trials and this repository's dog-food runs (Owner step)

**Files:**
- Create, on `spec3-pages`: `docs/trials/<run date>-metrics-and-gardening.md`
- Modify, on `spec3-pages`: `docs/trials/AGENTS.md`

Preconditions: 3.5 to 3.8 have merged. Record `origin/main`'s commit, and run `rapid-ship` as `uvx --from <a checkout of that commit> rapid-ship`. A Session in a rapid-ship worktree runs rapid-ship's own hook, which denies pushes and `gh` writes on another repository, so every scratch-repository write goes into one logged script that the owner runs in a terminal.

- [ ] **Step 1 (agent): prepare.** Write `trial-setup.sh`, which logs each command, its output and its exit code, and the record's procedure with an empty results table: each command or prompt, the expected result and the observed one. Split `trial-setup.sh` into prepare and exercise phases with an explicit stop between them. Prepare creates the public repository `proxy-hatch/rs-metrics-trial`, runs `init --stack python --repository proxy-hatch/rs-metrics-trial --owner <code-owner>`, records the two Apps' non-secret settings, and adds a project incident metric: an `IncidentMetric` in `devctl_project` that reads issues labelled `incident`, as `rs-preflight`'s reference shows. After the owner installs both Apps and doctor confirms them, exercise opens agent PRs through the Worker App and posts reviews through the Reviewer App. The owner merges trial PRs in Walk; no script bypasses the merge guard. Prepare these cases:
  - for Reverts: a PR reverted with GitHub's Revert button (an owner click), one with `git revert`, one partly reverted by restoring one file, and one by undoing one section with small edits, a refactor that rewrites added lines, and a later move of a file added by a PR (record invented reverts too);
  - for Red merges: two PRs that pass alone and break the default branch together, and two quick merges whose push runs both complete;
  - for Closed unmerged: a PR the owner closes, and one the Worker App closes;
  - for Revisions: a change request from the Reviewer App that the owner dismisses;
  - for `rs-garden`: a review comment that the agent fixed, an optional suggestion that it did not take, a request from the owner, a `session` entry, two Corrections in one category, a severe first Correction, two `incident` issues naming a cause PR, one dated before the window's span, a swallowed exception, a stale README command, a function only a test calls, a departure from a starter Pattern, and an exception whose removal condition holds;
  - for deployments: GitHub deployments to `production`, including a rollback to an older commit and a failure.
- [ ] **Step 2 (Owner): run prepare, install both Apps on `proxy-hatch/rs-metrics-trial`, and run `./devctl doctor` there.** Both App installations must be ok before exercise makes an App write. Then run exercise and the owner merges, Revert-button and dismissal clicks it lists. Record each operation before sending it; resolve an uncertain result before retrying.
- [ ] **Step 3 (Owner): `devctl metrics`.** Run `./devctl metrics` and `--json` in a clone, with Agent identity on and then with the App lines removed locally and not committed. Add `[[metric]]` entries for `incident` issues and `production` rollbacks and failures, and rerun. Record what the `review_dismissed` event and the Revert button's body line held, and each partial revert that the content check missed or invented, against the prepared list.
- [ ] **Step 4 (Owner): the Action.** Opt the scratch repository in, push the workflow, and run it with `workflow_dispatch` three times: the first opens the issue; the second, with nothing changed, patches the same issue number/URL the first run opened and posts no comment; the third, after the owner closes another PR unmerged, comments the change. Record the permissions it needed.
- [ ] **Step 5 (Owner): `rs-garden`** on the scratch repository in Claude Code, in a fresh clone; the 2026-12-10 trial recorded Codex as not run (decision 3). Record the entries, proposals and doc-only fixes against the prepared list, and the widened window that reached the earlier incident. Then explicitly invoke one unattended pass, `claude -p "/rs-garden"`, from an owner-run one-shot scheduler, and record permissions and Protected doc fixes deferred into proposed tasks. Keep `disable-model-invocation: true`. Do not change sandbox settings or disable hooks to work around a failure: record it and wait for the approved PRO-156/PRO-157 fix, then rerun. Neither a successful trial nor a sandbox failure authorizes scheduling dog-food or widening permissions.
- [ ] **Step 6 (Owner): `rs-preflight`** on hello-rapid-ship with Agent identity and with it removed locally, and on the scratch repository with its deployments. Record the review, the settings PR, the proposed tasks and the outside steps it guided.
- [ ] **Step 7 (Owner): dog-food here and on hello-rapid-ship.** On this repository, run `./devctl metrics`; the first `rs-garden` pass, whose PR the owner merges and whose proposals go to Linear; and `rs-preflight`. On hello-rapid-ship, run `./devctl metrics` and one `rs-garden` pass. Keep this repository's weekly pass manual (decision 5), even if the unattended trial succeeds; scheduling needs a new owner decision.
- [ ] **Step 8 (implementer): write the record** from the owner's output, scrubbed of home and temporary paths, and add its line to `docs/trials/AGENTS.md`. `grep -n -e /Users/ -e /home/ -e /private/tmp -e /tmp/` on the record finds nothing. Each difference from the expected result becomes a fix PR from `main` and is rerun before 3.9 merges. If the trial suggests changing similarity, return the evidence to the owner. Only an owner-approved follow-up may change `SIMILARITY`, its tests and the owning spec text; this plan document changes no spec. Commit `docs: record the metrics and gardening trials` on `spec3-pages`.

## PR 3.9: integration tests and pages (`spec3-pages`, on `main` after Task 14 and plan 6's PR 6.3)

### Task 15: Integration tests

**Files:**
- Modify: `tests/devctl/test_devctl_check_integration.py` (extend `test_new_project_passes_devctl_check` and `test_a_python_backend_and_a_typescript_frontend_pass_devctl_check`; add the sync test below); `tests/AGENTS.md`

- [ ] **Step 1: write the tests**, docstring `Offline except for uv, npm and gitleaks: init and sync on scratch repositories.`, labelled as needing network access:
  - `test_init_seeds_the_metrics_and_ledger_files_for_each_stack`, over `--stack python`, `--stack agnostic`, `--stack typescript` and `--stack python=backend --stack typescript=frontend`: `.rapid-ship/metrics.toml`, `docs/corrections/README.md` and the root guide's `session` Rule exist, and `./devctl check` exits 0.
  - `test_sync_adds_the_new_seeds_keeps_gate_toml_and_lists_the_changed_guides`: build a precise generated historical fixture from the current renderer. Before rendering, copy the template tree into the test's temporary directory and remove the two new seeds from that copy and its manifest. Remove only the added `session` Rule, docs pointer and ledger CODEOWNERS line from that template copy. Use the normal renderer/lock writer to initialize the scratch project, then add a sentinel `gate.toml`. This models an older Kit with the current stack/lock format, without hand-editing any lock or needing a future tag. Before the sync, `status` lists `AGENTS.md`, `docs/AGENTS.md` and `.github/CODEOWNERS` as `template updated`. Sync from the current Kit adds the new seeds and leaves `gate.toml` byte-identical. It lists the three files as seeded files whose template changed, and leaves their bytes unchanged. After the sync, `status` lists none of them, because sync records each new template in the lock. The fixture must assert its pre-sync absence of the two seeds and older guide/CODEOWNERS content.
- [ ] **Step 2: run** `uv run pytest tests/devctl/test_devctl_check_integration.py -q`; expected PASS, since the code is built. If one fails, fix the cause in a separate PR from `main` first.
- [ ] **Step 3: commit** `test: init and sync seed the metrics and ledger files`.

### Task 16: Spec 3's pages, documents, and PR 3.9's verification

**Files:**
- Create: the eight pages in the table below
- Modify: `docs/AGENTS.md`; `ARCHITECTURE.md`, the root `AGENTS.md`, `README.md`, Spec 3's status line, the index; this plan's Verification record

**Interfaces:**
- Wait for plan 7's document to merge, including its entry in the index's **Shared interfaces** for documentation pages. That entry owns `status`/`status_detail` and the concept, reference and guide templates; this plan references it and does not redefine it. Use plan 7's Task 11/12 templates until 7.4 installs them in `docs/AGENTS.md`. Mark these pages built only after their implementation and trials are recorded. Link the ledger README on GitHub because 3.2 already excluded ledger records from the site. Include project-defined issues, incidents and deployments in the metrics guide and references.

| Page | After it, the reader can | Spec 3 source | Task 14 evidence |
| --- | --- | --- | --- |
| `docs/concepts/metrics.md` | Interpret populations, windows, Suggested thresholds and unknown values without treating metrics as a gate | §§2–5, 7 | Step 3, with/without identity |
| `docs/concepts/corrections-and-gardening.md` | Explain agent-reported Corrections, sign-off and prevention rungs | §§9–10 | Steps 5, 7: entries, repeats and deferrals |
| `docs/guides/read-your-metrics.md` | Read a report, set thresholds and connect project signals; opt into regular reports | §§5–8 | Steps 3–4: CLI, incidents/deployments and same-issue post |
| `docs/guides/run-a-gardening-pass.md` | Run a pass, review its PR and proposals, and account for skipped incident intervals | §10 | Step 5 in Claude Code; Codex not run |
| `docs/guides/prepare-for-flight.md` | Review gaps with the owner and agree settings without a readiness verdict or Mode change | §11 | Step 6: review, settings PR and outside steps |
| `docs/reference/devctl-metrics.md` | Look up syntax, JSON fields, errors, exit codes and API/history limits | §§2–5, 8 | Steps 3–4 |
| `docs/reference/metrics-toml.md` | Look up each key, default, source and validation rule | §§6–7 | Steps 3, 6 |
| `docs/reference/corrections-ledger.md` | Look up entry fields, statuses, `last-pass.toml` and Protected changes | §9 | Steps 5, 7 |

Each guide step shows recorded output with its version/date, using the trial record rather than invented transcripts. Concepts use the observed cases, and references use actual CLI/ledger examples from the indicated steps.

- [ ] **Step 1: write the pages** from Spec 3 and Task 14's record.
- [ ] **Step 2: build** with `npm --prefix website run build`; expected `[SUCCESS] Generated static files in "build".` with no broken link. Commit `docs: write Spec 3's pages`.
- [ ] **Step 3: documents and verification.** Mark Spec 3 built in `ARCHITECTURE.md`, the root `AGENTS.md`, `README.md`, Spec 3's status line and the index. Run the five checks with `--base origin/main` and record them. Evidence: `Not covered: whether each page's prose matches the code beyond its recorded examples`. Commit `docs: record PR 3.9's verification`. Plan 7's PR 7.4 then lands, and it is GA.

## Verification record

Each PR's last task fills its own subsection with each command, its exit code and the summary line it printed. A blocked, skipped or simulated result is written as such, never as passed.

### 3.1

Observed at commit `f7963b0` (merge of `origin/main` at `1596780282fb543c7e033dfeafe59b17c98b216a` into PR #62 `spec3-settings` start `acffca7e866967eece27889d4da476d0934ab536`):

- `uv run pytest -q`: exit 0: `2147 passed in 339.81s (0:05:39)`
- Focused metrics and kit suite (`uv run pytest tests/devctl/test_devctl_metrics_settings*.py tests/devctl/test_devctl_metrics_model.py tests/devctl/test_devctl_doctor_github_limits.py tests/test_kit_seed_keys.py tests/test_kit_contents.py tests/test_kit_sync.py -q`): exit 0: `163 passed in 53.92s`
- `./devctl check --tier fast`: exit 0: `passed format`, `passed lint`, `passed map`, `passed exceptions`, `passed file-size`, `passed kit`, `passed vendored`
- `uv run rapid-ship status --strict`: exit 0: `Kit 0.2.0 (installed rapid-ship 0.2.0), stack python; 59 managed files unchanged.`
- `uv run --locked mypy`: exit 0: `Success: no issues found in 154 source files`
- `uv run --locked vulture --min-confidence 0`: exit 0 (clean, no findings)
- `uv run --locked deptry . --no-ansi --json-output <report>`: exit 0: `Scanning 19 files... Success! No dependency issues found. []`
- Counted lines vs incoming `origin/main` (`1596780`): 1,459 counted lines, under the 1,500-line diff cap.
- `./devctl check --tier full --base origin/main --pr-body <body-file>`: pending hosted check on PR #62 at updated head per EM standing hosted-checks rule (supersedes local heavy scheduling).
- `npm --prefix website run build`: pending hosted Docs build check on PR #62 at updated head per EM standing hosted-checks rule.
- Not covered: devctl metrics itself, which 3.4 adds.

### 3.2

Local integration verification, 2026-11-09: a fresh branch started at main `92a04ffcd05f12d1d72f6578a34102c32d641e17`. Merge `40d28aaa760e0b88dc1fd11011ca6c349964067b` has that exact first parent and source-approved ledger carry `2a1594a9c12f6a69674b10d5584e3003585150d2` as its second parent. Main's workflow bytes, shared resolver, stack interfaces, settings, skills and Spec 1 remain unchanged. CODEOWNERS retains every main line in order, adding only the ledger README protection. Consolidated seeds retain main's default Mode and include ledger protection after starter Patterns.

EM interpretation of Task 2: a repository path that exists means tracked by git. The fallback uses `path_problem(path, tracked)`, never an on-disk existence fallback. Regressions preserve passing tracked paths and reject untracked files on disk. References retain `entry.file` as holder and main's guided ambiguity diagnostics. The deferred front-matter import and independent public-import regression remain intact.

Observed local commands and results:

- `./devctl doctor --settings`: exit 0; four items ok before integration.
- `uv run pytest -q`: exit 0; 2985 passed in 930.73 seconds.
- `uv run pytest tests/devctl/test_devctl_ledger.py tests/devctl/test_devctl_map_ledger.py tests/test_kit_contents.py tests/devctl/test_devctl_codeowners.py tests/devctl/test_devctl_doctor_github.py -q`: exit 0; 151 passed.
- `uv run --locked mypy`: exit 0; 188 source files, no issues.
- `uv run --locked vulture --min-confidence 0`: exit 0; no findings.
- `uv run --locked deptry . --no-ansi --json-output <unique-temporary-report>`: exit 0; 20 files scanned, inspected JSON `[]`.
- `uv run rapid-ship sync --in-place`: exit 0; generated managed copies and lock from canonical templates; final sync reports current. Seeded files remain project-owned.
- `uv run rapid-ship status --strict`: exit 0; 91 managed files unchanged.
- `./devctl check --tier fast`: exit 0; format, lint, map, exceptions, file-size, kit and vendored passed before the merge commit; normal hooks also passed.
- `git diff --check` and main-to-head diff check: exit 0.
- Repository `counted_lines`: 597 against main, within 1,500. Configured diff and file-size steps passed. Canonical/generated ledger modules and README seed bytes match.

The carried protection test initially used the old string argument to `render_files`. Focused tests reproduced its failure, and mypy reported the interface mismatch. Passing a tuple containing the current `ProjectStack` fixes integration without changing assertions. Main's consolidated root guide supplies the Session Correction Rule; its retired per-Python CODEOWNERS seed stays deleted.

These suites use offline fixtures and simulated services where designed; they do not verify live services. Independent exact-final-head review, canonical final privacy, hosted exact-head full and Docs checks, Reviewer App approval and owner merge remain pending. The worker privacy screen reports one inherited match at `ARCHITECTURE.md:213`, verified equal to main; canonical privacy must disposition it. No local full/site/heavy check, publication or live API operation ran. The owner merges this Protected change. The final reviewed head returns to the EM before a new 3.3 or 3.4 epoch starts.

Not covered: Corrections as a metric, which 3.5 adds; whether agents follow the advisory Rule.

### 3.3

The reader/window carry is integrated above the reviewed ledger layer with an ordinary two-parent merge. The first parent is `2cf528a4640fb0d35fb03f6c025e11608286e30d`; the second is `c9b04057b733a70d312d9ab1b1d078e9499480bd`.

Observed locally at clean merge head `1a2df6d9e4193a6bd929eb0c6d5ab4b8f64f622c`:

- `./devctl doctor --settings`: exit 0; four items passed.
- `uv run pytest -q`: exit 0; `3025 passed in 426.36s (0:07:06)`.
- `uv run pytest tests/devctl/test_devctl_metrics_github.py tests/devctl/test_devctl_metrics_window.py -q`: exit 0; `40 passed in 12.28s`.
- `uv run --locked mypy`: exit 0; 193 source files checked.
- `uv run --locked vulture --min-confidence 0`: exit 0; no findings.
- `uv run --locked deptry . --no-ansi --json-output <report>`: exit 0; 20 files scanned; inspected JSON `[]`.
- `uv run rapid-ship sync --in-place` and `uv run rapid-ship status --strict`: exit 0; 93 managed files unchanged after sync.
- `./devctl check --tier fast`: exit 0; all seven steps passed, including configured file-size checks.
- `git diff --check` against the assigned base and the configured diff step: exit 0; 886 of 1,500 counted lines.
- Preservation checks passed: exact merge parents, both histories retained, all seven carried source/test blobs unchanged, template/generated parity and no changes outside owned paths. Workflow and complete Spec 1 match main92. Lower-layer CODEOWNERS and every plan section outside Verification 3.3 remain unchanged.

The only merge conflict was the Kit lock; sync regenerated it from the lower-layer lock and carried templates. No compatibility repair was needed. The remerge diff contains only that resolution and this verification record. The changed-tree and own-message privacy screen found no private identifiers.

Independent exact-final-head review, canonical final privacy, hosted exact-head full and Docs checks, Reviewer App approval and owner merge remain pending. Publication is open under lead control after these gates; the former PR #71 hold is superseded. No local full/site/heavy check or live API operation is assigned. Recorded responses and scratch repositories provide simulated evidence only.

Not covered: the GitHub responses themselves, which Task 14 checks against real repositories.

### 3.4

Tasks 5 and 6 are integrated locally above the corrected reader/window layer; final acceptance remains pending. Merge `e417485a8412e0d1c67095614798d1a675624c2c` has exact first parent `78cabc73c0ba38fa3a7565f279d097ec8aa48ffe` and second parent `6919dab2f710bdb323e54256b1f1bd766a732e19`. Both histories remain ancestors. The ordinary merge had no conflicts; Git automatically reconciled the Kit lock. Its remerge diff is empty. The first-parent comparison adds the approved Tasks 5/6 carry; the second-parent comparison retains the lower reader correction, shared fake endpoint and exact-path regression.

The integrated focused baseline reproduced stale owned command fixtures: 15 failed and 130 passed. Only three root-endpoint literals changed from `repos/o/r/` to `repos/o/r`: response selection, authentication failure and allowance exhaustion before branch discovery. Every assertion remains unchanged. Production source, reader paths and guided errors are unchanged. No other compatibility repair was needed.

Revisions retains direct `dismissed_review.review_id` correlation, original submission-time cutoff including equality, deduplication and pagination. Red merges retains earliest-push-run selection, first-attempt semantics and workflow-list-only 404 handling. The command registers only Revisions and Red merges; allowance exhaustion preserves finished metrics and known branch/tip without later API requests. Reports retain version-1 JSON nulls, UTC timestamps, extras, text layout and exits 0/1/2. Two real-jq offline probes confirm review_id authority and null identity for id-only input; they establish no live payload result.

Observed local checks on this integration (recorded GitHub responses and simulated services where designed):

- `./devctl doctor --settings`: exit 0; four items passed.
- `uv run pytest tests/devctl/test_devctl_metrics_*.py tests/devctl/test_devctl_cli.py -q`: exit 0; 145 passed in 29.09 seconds.
- `uv run pytest -q`: exit 0; 3,072 passed in 408.89 seconds, terminal completion without partitions.
- `uv run --locked mypy`: exit 0; 201 source files, no issues.
- `uv run --locked vulture --min-confidence 0`: exit 0; no findings.
- `uv run --locked deptry . --no-ansi --json-output <unique-report>`: exit 0; 20 files scanned, JSON inspected as `[]`.
- `uv run --locked lint-imports`: exit 0; three contracts kept, none broken.
- `uv run rapid-ship sync --in-place`: exit 0; nothing to sync. `uv run rapid-ship status --strict`: exit 0; 97 managed files unchanged.
- `./devctl check --tier fast`: exit 0; all seven steps passed.
- `git diff --check` and the corrected-Start-to-tree diff check: exit 0.

Preservation and configured-cap probes pass. Five canonical/generated module and CLI pairs and their lock hashes match. Unrelated lock entries remain unchanged. Lower sources, settings, protections, ledger, reader/window tests and the exact corrected reader/shared-fake/regression blobs match Start. Both workflow trees and complete Spec 1, including frozen line 3, match the retained integration baseline. Verification 3.1, 3.2, 3.3 and the later tail remain unchanged. Current stack and ledger guidance survives in the carried Task 6 documents.

The full layer from corrected Start has 1,157 of 1,500 counted lines. Its largest changed Python file is the command test, 326 lines; its largest changed file subject to the configured production cap is the report template, 139 of 500 lines. The fixture-only correction from the merge has 6 counted lines and no changed capped production file. Tests are outside this configured production cap. DiffStep and FileSizeStep pass both scopes. The earlier 3,071 whole-suite and 144 focused passes describe the old head, not this integration.

The bounded changed-tree and own-message privacy screen found only unchanged inherited lines; canonical privacy remains pending. Independent exact-final-head review of corrected Start through the result, a new lead live GET-only `./devctl metrics` run and PR-body evidence, hosted exact-head full and Docs checks, EM or Reviewer App approval and owner merge remain pending. The earlier live command exited 2 on a root-endpoint 404 and was not a pass. Offline regression results do not replace the lead's new live acceptance on the final reviewed integration.

The lead owns publication above the reviewed 3.3 layer. The owner merges this Protected change. No live API, publication, local full/site/heavy build or main integration ran here.

Not covered: Reverts, Closed unmerged and Corrections, which 3.5 adds; project-defined metrics, posting, the scheduled Action and gardening remain deferred.


### 3.5a

Reverts, whole and partial, are built on `main` at `066023b77f5b20986554d244aaa58a768206f00c`, the review base. The first round's checks ran on commit `386d0fd`. The independent review then sent the change back, and Corrections round 1 changed the code in commits `6ea253a5a07dc49ebf42dc353078828e6d82a116` and `5f8d2a47ebf60cc73318ce2216040ae5a9b83ec2`. The checks below ran locally on `5f8d2a47ebf60cc73318ce2216040ae5a9b83ec2`, the parent of the commit that updates this record, which changes only this plan. They use recorded GitHub responses, scratch git repositories, one local blobless clone and this repository's own git history: no live API call, and no local full, site or heavy build.

Red first: before any implementation, the two new test modules failed to import (`ModuleNotFoundError`) and the changed command and report tests failed (9 failed, 22 passed).

- `./devctl doctor --settings`: exit 0; four items ok.
- `uv run pytest tests/devctl/test_devctl_metrics_reverts.py tests/devctl/test_devctl_metrics_partial_reverts.py tests/devctl/test_devctl_metrics_command.py tests/devctl/test_devctl_metrics_report.py tests/test_kit_contents.py -q`: exit 0; 158 passed. The partial-reverts module alone passed three runs in a row, 49 tests each.
- `uv run pytest -q`: exit 0; 3,414 passed in 751.85 seconds, to terminal completion without partitions.
- `uv run --locked mypy`: exit 0; 207 source files, no issues.
- `uv run --locked vulture --min-confidence 0`: exit 0; no findings.
- `uv run --locked deptry . --no-ansi --json-output <unique report>`: exit 0; 20 files scanned, the report is `[]`.
- `uv run --locked lint-imports`: exit 0; three contracts kept, none broken.
- `uv run rapid-ship sync --in-place`: exit 0; `uv run rapid-ship status --strict`: exit 0; 109 managed files unchanged.
- `./devctl check --tier fast`: exit 0; format, lint, map, exceptions, file-size, kit and vendored passed.
- `git diff --check`: exit 0.
- The `diff` step, run alone against the base: passed; 1,367 of 1,500 counted lines. The largest changed Python file is the partial-reverts test module, 547 lines, which the production cap leaves out; the largest changed file subject to the cap is `partial_reverts.py`, 253 of 500 lines.
- `./devctl check --tier full --base origin/main --pr-body <body-file>` and `npm --prefix website run build`: pending hosted checks on the PR head.

The first round ran the tests against 46 one-change mutations of the implementation, in rounds as the tests grew. They killed every mutation except one that changes no behaviour: calling Reverts outside the allowance wrapper, which it cannot trip. Skipping the cheaper similarity bounds, which only avoid work, changed no result either. Corrections round 1 added 20 mutations of the final code, all killed: removing each of `--no-textconv`, `--diff-algorithm=myers`, `--indent-heuristic`, `--ignore-submodules=none`, `--no-color`, `--inter-hunk-context=0` and `log.follow=false`, and `--no-show-signature` from each of the two readers; setting the threshold to 0.75 and to 0.85; counting a body's own PR; turning the junk heuristic on; dropping the product from the budget; ending a PR with a finding when the budget runs out; dropping the partial-clone check and each of its two config keys; letting a `ValueError` escape the change list; and comparing object ids without modes.

Where the plan left room, the implementation chose:

- A restored file lists no sections, and a file the PR added has no removed lines to undo.
- Object ids come from `git log --raw`, so a file that a later commit replaces by a directory counts as deleted, where the plan's `git rev-parse` would find the directory's tree. A file counts as restored only when its mode and object id both match, so a later commit that edits a file whose mode the PR changed and then puts the content back has not restored it.
- A binary file has no hunks, so it counts only as restored, as `--numstat` would show.
- A merge commit with no parent in the clone, as at the end of a shallow clone, makes its PR an unknown item with the fix named, unless a revert line or a Revert button names it. A partial clone does the same before any log runs, because `git log -p` would fetch the contents of the files it lacks. A clone records its promisor remote as `remote.<name>.promisor` and, in older git, as `extensions.partialclone`; the check reads both, because a blobless clone made by git 2.39.5 sets only the first. Since PR 3.5c a `remote.<name>.partialclonefilter` key makes a remote a promisor too, whatever its promisor key says, and the promisor key counts when any of its values reads true, as the F3 bullet of the 3.5c record says.
- The similarity ratio is computed with `autojunk=False`, so that 0.8 means the same at every hunk size. With difflib's default, a text of 200 characters or more loses every character that is over 1% of it as a place to start a match, and one word renamed on every line scored 0.89 at every size with the heuristic off and 0.17, 0.05 and 0.69 at 10, 30 and 100 lines with it on.
- Each PR's content check has a comparison budget, `COMPARISON_BUDGET`, of 800,000,000 units: a similarity check spends `CHECK_COST`, 1,000, and 10 for each character of its two texts, before the cheap rejections, and the full ratio spends the product of the two lengths too. When it runs out, a PR with a finding counts as usual and any other PR is an unknown item, never zero. The base cost bounds the number of checks. Without it a check of two empty texts was free: one PR that deleted 3,000 three-line blocks against 4,800 later one-line additions made 28.8 million checks, spent 776 million units and returned nothing after 103 seconds, and with it the same PR stops after 643,728 checks in 3.4 seconds, as an unknown item. Two lock files that later commits regenerate, 100 packages 5 times and 300 packages 10 times, still end cut short, after 17 seconds each (14 and 15 seconds of CPU) where the old charges took 23 and 19; the independent review measured 26.1 and 544.9 seconds for them at the review head, and a budget is what keeps them that short now that the junk heuristic is off. The budget bounded units, not the clock: these runs were at a load of 11 on 8 cores, and what a unit costs in time depends on the text, which 3.5c measures. This repository's 73 first-parent commits give 24 flagged PRs and one unknown item, `5dd3050`, a 124-file PR. One of its `uv.lock` comparisons costs 764 million units and no longer fits the 763 million that are left, so the PR is cut short after 1.5 seconds, where the old charges ran that comparison for 25 seconds and stopped at the next; its comparisons spend 1.57 billion units, about 40 seconds at a load of 19, before the one section they find. The other 72 end within the budget. Without a budget the count is 25. A budget of about 1.6 billion would give that PR its finding and no unknown item, and would double the time of the two lock-file cases. Since PR 3.5c the budget is 125,000,000 units, and a full ratio spends four units for each character that each of its searches takes from the first text and one for each position of it that they scan in the second, charged before each search runs, not the product of the two lengths, as the F2 bullet of the 3.5c record says.
- The git options are fixed, and so are `log.follow`, `core.attributesFile` and `core.bigFileThreshold`. Tests set color, hunk merging, `log.follow`, a textconv driver, the diff algorithm, `diff.indentHeuristic`, `diff.ignoreSubmodules`, a user attributes file, `core.bigFileThreshold` and `log.showSignature` with SSH-signed commits, and the check reads a real blobless clone and fetches nothing from it; removing the option for each of these makes its test fail. `--no-ext-diff` is not among the options, because `git log` never runs an external diff without `--ext-diff`. The `GIT_DIFF_OPTS` environment variable is not cleared, and still overrides `-U0`. What the repository or the machine sets still applies: `.git/info/attributes`, any `.gitattributes` in the work tree, committed or not, and git's system attributes file can each make git read a file as binary, and no option of git 2.39 disables them.
- A record of `git log --raw` that devctl cannot read raises `MetricsError`, so the command exits 2. The other two parsers cannot fail on any text: a fuzz of 300,000 random texts raised nothing, so they keep no handler.

The check reports many PRs on this repository: 3 of its latest 30 first-parent commits, all in part, and 24 of all 73, with one more unknown. The independent review read the three recent ones and found that none undoes its PR: each is a change that a later commit edited again, where the second edit lands near the original, which the rule reads as an undo. The fit of 0.8 and the count of invented items are what Task 14 measures on a real history.

Corrections round 1 answers the independent review of this change. It fixes: a similarity ratio that fell as the hunk grew; comparison work with no limit; git options that no test pinned and two claims that overstated what they fix; a partial clone, where `git log -p` fetches file contents from the network; a malformed `git log --raw` record, which exited 1, the breach code, where 2 is the guided error; a threshold that no test held between 0.79 and 0.81, and a PR body that names its own PR; a mode-only change that read as restored; four plan sentences (3.5b's base, Task 7's consumed names, a stale duration and Task 8's file list); and the reverts test module's docstring. The rule that two small edits in a row can read as an undo is the specification's, and stays as written. The two commits add 22 test cases and move the partial-clone check to the promisor remote. Against the review head's code, 14 of the new cases fail and 8 pass: the passing ones pin behaviour that was already right and untested. The suite grows from 3,392 to 3,414 tests; the tool counts are in the list above.

The change is now one commit on `main` at `c8f2b9361fd1937145582e85e5ce762f5e613079`, which gained project-defined metrics and the Codex wiring after the review base. Seven files conflicted. The lock and the vendored `command.py` took `main`'s copy, and `sync` rewrote them. The template `command.py` keeps `main`'s `_source`, `_project_reports`, `code_metrics` and help text with the carried `_known` and `repository`. `ARCHITECTURE.md`, `tools/AGENTS.md` and `metrics_fakes.py` keep both sides. `main`'s project-metric tests in `test_devctl_metrics_command.py` now read from index 3, after the Reverts row. One clash is no conflict: `main` imports `measure` and the carried row loop named its row `measure` too, so ruff reported F402 on the merged module; the loop variable is now `measure_row`. Corrections round 2 answers the scoped re-review. First, a check costs `CHECK_COST` before the cheap rejections: the new test, with four deleted blocks and 30 later one-line additions, stops after 43 of its 240 checks, and without the base cost it runs all 240 and finds nothing. Second, the promisor key is read as git reads a boolean: in real blobless clones with `1`, `yes`, `on` or a key with no value, `undoing` fetched file contents (7 to 9 objects in the pack) and now fetches nothing. Third, `core.attributesFile` and `core.bigFileThreshold` are fixed: a user attributes file with `-diff`, `binary` or `diff=bin`, and `core.bigFileThreshold=100`, hid a found section and no longer do; `.git/info/attributes` and a committed `.gitattributes` still do, and the comment, `tools/AGENTS.md` and this plan say so. Fourth, `tools/AGENTS.md` names what the signature test needs, `ssh-keygen` and git 2.34. Fifth, a test holds that a section found before the budget runs out still counts, and the mutation that returns `[], path` from the budget handler fails it. The 8 new cases are 1 for the first fix, 4 for the second, 2 for the third and 1 for the fifth. The first three groups fail without their fix, the fifth fails under the mutation above, and the suite grows from 4,173 to 4,181 tests. On the final commit mypy checks 215 source files, vulture finds nothing, deptry scans 20 files and reports `[]`, import-linter keeps 3 contracts, and `status --strict` reports 112 managed files unchanged. The `diff` step counts 1,448 of 1,500 lines against `main`, 1,370 before the fixes, and the largest changed file under the production cap is `partial_reverts.py`, 268 of 500 lines.

The final independent review of this change named four findings that the merged code still had: F2, the CPU time of one PR's content check; F3, a promisor key set more than once; F1, what git still reads as binary; and N1, a stale test comment and a loose bound. 3.5c closes all four.

Landed as `17dab13` (#86): one commit on `66fbf1a`, which holds #85 and #83 after `c8f2b93`, the base of the carry that this record describes. Measured on that commit with its own devctl, on git 2.54.0: the lock lists 112 managed files, and the `diff` step counts 1,448 of 1,500 lines against `66fbf1a`, the two figures that this record gives for the carry on `c8f2b93`. The checks that this record lists for `5f8d2a4` on `066023b`, and the counts of the tools that it gives for the carry on `c8f2b93`, were not run again on `17dab13`.

Not covered: the similarity threshold's fit, which Task 14 measures

### 3.5c

3.5a's final independent review approved its head and named four findings that the merged code still had. This follow-up closes them: F2, the CPU time of one PR's content check; F3, a promisor key set more than once; F1, what git still reads as binary; and N1, a stale test comment with a loose bound. It also documents the nit, that a counted PR whose check was cut short may list only some of its sections or name a later commit than the earliest undo. Its own final independent review approved the design and named five findings, which this change closes as well: R5C-1, the weight of a character that a search passes, which the charge priced at one unit and the clock at about four; R5C-2, a remote that has only a partial clone filter, which git treats as a promisor and the guard did not; R5C-3, a regenerated-file test that passed with an empty record; and two nits, the claim that no git option disables the attributes, which only git 2.39 supports, and the history range that a commit message named. The change was written on `17dab1364c56857c55cf13cf726ecba40a15b9e4` and is carried here onto `main` at `8adbe19e631a4a2dd1191f72dbf68172b8dc165e`, which gained Closed unmerged and Corrections. `corrections.py` imports `_partial`, so the promisor test below also guards its ledger read, and its tests ran with the rest. Two guides conflicted. In `tests/AGENTS.md`, `main` had added the Closed unmerged and Corrections row right after the Reverts row that this change rewrote, and both rows stay. In `tools/AGENTS.md`, both sides had changed the one-line metrics paragraph. `main` rewrote its task range, its `command.py` and `report.py` sentences and its sentence on the metrics that still finish, added the Closed unmerged and Corrections sentences, dropped the sentence that left them deferred, and added the `--post` paragraph after it. This change rewrote its budget, cut-short and attributes sentences. The resolution is `main`'s paragraph with this change's sentences in place of the ones they rewrote, and `main`'s `--post` paragraph unchanged. The checks below ran locally on this change. They use scratch git repositories, real local blobless and treeless clones and a throwaway local clone of this repository's own history: no live API call, no network.

Red first: on `main`, F3's new case and F2's new test failed with `DID NOT RAISE Unfinished`. N1's rewritten test passed there, because `main`'s charges were right; it fails under the two charge mutations below. After the carry, the worked example of a charge failed with `assert 989 == 968` before a passed character cost four units, and the two filter-key cases of the partial-clone test failed with `DID NOT RAISE Unfinished`. The regenerated-file test passes with its tightened assertion on a real record, so its red is the mutation below.

- **F2.** The budget charged a full ratio `len(a) * len(b)`, but the time of a ratio follows the positions that its searches scan: the same product took 14 ns a unit on a regenerated lock file and 203 ns on repetitive code at the same load. Measured end to end on `main`, one PR that pairs 120-line repetitive blocks spent 788 of the 800 million units in 160 s of CPU at a load of 9 to 10 and in 260 s at a load of 18 to 25. Two options that keep the product were replayed over every similarity check that this repository's history makes (73 PRs, 40,874 checks, 1,351 full ratios), counting the rows they change besides `5dd3050`, which `main` already leaves unknown. A budget of 325 million changes none, 300 million changes `1e3aa15`, 200 million three rows and 100 million six. A cap on the characters of a full ratio, with the budget at 800 million, changes none from 5,300 characters a side up, and three at 5,000, six at 4,000 and ten at 3,000. A cap that changes no row leaves a PR at minutes, and a budget low enough to bound it changes rows. So `_Metered`, a `SequenceMatcher` whose `find_longest_match` spends four units for each character of its part of the first text and one for each position of that character in the second text below its upper end, before the search runs, makes the budget count the work. The first charge was one unit for each character. A character that a search passes costs about four scanned positions of CPU, and on a text of many distinct characters most of the units are characters: 4,000 distinct characters against the same text with adjacent pairs swapped took 221 ns a unit at one unit a character, against 111 to 113 for letter runs and a repeated letter on a fast core, and takes 88 ns at four, with every row of this repository's history unchanged. What a unit costs in time, text by text, is in the third bullet below. `COMPARISON_BUDGET` is 125 million: the heaviest cleared PR of this history, `1e3aa15`, needs 115.1 million, which leaves 9.9 million units, 7.9% of the budget, `35b223f` needs 112.2 million, and `f70f618` finds its section after 106.2 million and ends at 106.8 million, so a lower budget would change rows, while `5dd3050` needs 424.1 million and finds its one section after 422.1 million. No cap is needed, and `CUT_SHORT` stays true.
- **Measured at one unit for each character.** CPU seconds, million units and checks of one PR's content check on `main` and with the first charge, at loads of 5 to 10 unless noted:

  | Shape | `main` | first charge |
  | --- | --- | --- |
  | PR of repetitive pairs of 120 lines | 160.4 s, 788 M, 25 checks (260.4 s at load 18 to 25) | 18.4 s, 124.8 M, 3 checks, unknown |
  | PR of repetitive pairs of 40 lines | 72.3 s, 749 M, 210 checks, none found | 15.1 s, 124.9 M, 54 checks, unknown |
  | PR of 2,000-character lines, a run of one letter and a run of another against the reverse | 19.0 s, 259 M, 64 checks, none found | 20.8 s, 124.7 M, 62 checks, unknown |
  | regenerated lock file, 100 packages and 5 later commits | 11.4 s, 800 M, 2,302 checks, unknown | 12.6 s, 125.0 M, 2,216 checks, unknown |
  | regenerated lock file, 300 packages and 10 later commits | 12.3 s, 800 M, 2,291 checks, unknown | 12.1 s, 125.0 M, 2,197 checks, unknown |
  | 3,000 deleted blocks against 4,800 later lines | 3.9 s, 800 M, 677,883 checks, unknown | 0.7 s, 125.0 M, 106,984 checks, unknown |
  | one pair of 200 lines of repetitive code | 15.0 s, 91 M, found | 10.2 s, 125 M, unknown |
  | one pair of 120 lines of repetitive code | 5.8 s, 33 M, found | 5.8 s, 52 M, found |
  | one pair of random binary text, 6,000 characters | 8.5 s, 37 M, none found | 9.1 s, 123 M, none found |

  One pair of random binary text of 3,000 characters, of numeric CSV with 200 rows, of random hex of 6,000 characters and of one repeated letter of 3,000 characters took 1.2 to 2.1 s on `main` and with the first charge, with the same results.

  Repeating the five slowest shapes with the first charge at a load of 5 to 7 gave 17.6 s, 22.5 s, 16.0 s, 15.4 s and 14.5 s; the slowest is the PR of letter runs. CPU time grows with the load on this machine: the same PR of repetitive pairs took 160 s at a load of 9 to 10 and 260 s at 18 to 25, so the budget bounds units, and what it bounds in seconds depends on the text and on the load, as the next bullet shows. A pair of 10,400 characters of repetitive code, which `main` compares in 15 s, needs more than the whole budget and leaves its PR unknown. This repository's first-parent history up to `066023b`, 73 commits read from a throwaway local clone, gives the result that the 3.5a review recorded, row by row, with no row different, at one unit and at four units for each character: 24 flagged, one unknown (`5dd3050`, cut short in `uv.lock`) and three flagged in the latest 30.
- **The time of a unit, at one unit and at four for each character.** `_Metered.ratio()` alone on seven texts, in nanoseconds of CPU for each unit: the median of three runs on a fast core at a load of 3.9 to 4.6, and of two runs pinned to the efficiency cores with `taskpolicy -c background` at a load of 4.6 to 9.7.

  | Text | one unit: fast, efficiency | four units: fast, efficiency |
  | --- | --- | --- |
  | numeric CSV, 150 rows (4,021 and 4,012 characters) | 63, 143 | 62, 142 |
  | random hex, 80 rows (4,799 and 4,799) | 40, 86 | 40, 84 |
  | random binary text, 67 rows (4,019 and 4,019) | 53, 121 | 53, 127 |
  | repetitive code, 100 lines, 400 letters damaged (5,179 and 5,279) | 99, 249 | 97, 239 |
  | letter runs, two of 2,000 against the reverse (4,000 and 4,000) | 111, 293 | 113, 296 |
  | one repeated letter (4,000 and 4,000) | 112, 295 | 113, 307 |
  | 4,000 distinct characters against the same with adjacent pairs swapped | 221, 586 | 88, 232 |

  Over all runs a unit took 0.040 to 0.222 microseconds at one unit a character and 0.040 to 0.115 at four on a fast core, and 0.086 to 0.589 and 0.084 to 0.309 on an efficiency core. Only the letter runs, the repeated letter and the swapped pairs are the review's texts, and their charges are the review's exactly. One PR end to end, built here, with the budget used up, at a load of 6 to 9 on a fast core and 5 to 6 on the efficiency cores:

  | PR | one unit a character | four units a character |
  | --- | --- | --- |
  | 4 hunks of a 6,000-character line of distinct characters against 4 later hunks with adjacent pairs swapped | 27.6 s, 125.0 M, 7 checks; 72.6 s on efficiency cores | 11.2 s, 125.0 M, 3 checks; 29.2 s on efficiency cores |
  | 8 hunks of a letter run of 2,000 characters and another against 8 later hunks with the runs reversed | 14.0 s, 121.4 M, 16 checks | 13.6 s, 121.5 M, 16 checks; 34.0 s on efficiency cores |
  | 5 hunks of 120 lines of repetitive code against 5 later hunks with 480 letters damaged | 12.0 s, 124.8 M, 6 checks | 11.7 s, 124.7 M, 6 checks; 27.3 s on efficiency cores |

  So the whole budget takes up to about 14 seconds of CPU on a fast core and 39 on an efficiency core, which is 125 million units at the slowest unit measured, and more under a higher load. The worked example of a charge, 32 units, and the charge of a 959-character pair, 1,943,575 units, are the same on CPython 3.12.10, 3.13.12, 3.14.3, 3.14.6 and 3.15.2, and the four difflib functions that the meter relies on have the same source on all five. The replay of this repository's first-parent history up to `066023b` at four units for each character gives no row that differs from the 3.5a record in outcome, undoing commit, files or sections. Its heaviest rows are `1e3aa15` with 115,101,859 units, `35b223f` with 112,182,294 and `f70f618` with 106,774,565; `5dd3050` ends unknown after 110,863,978 units, and a run without a budget needs 424,117,499 for its one section. The run took 38.8 s of Python CPU and 17.4 s of git, at a load of 5.
- **F3.** A remote is a promisor when any line of `git config --type=bool --get-all remote.<name>.promisor` reads `true`, as git treats it, or when it has a `remote.<name>.partialclonefilter` key, whatever its promisor key says. On `main`, a real blobless clone that gets a `false` after its `true` with `git config --add` made `undoing` fetch file contents. So did one with only the filter key left, because its promisor key was removed or set false: git fetched the missing blobs (10 objects, then 12) where `_partial` said no. A clone with neither key is no promisor to git, which fetches nothing and cannot read the missing blob, so `undoing` raises `RepoError`, as before. The partial-clone test compares the object counts as the others do, and has a case for each. In the case with a `false` added after the `true`, the filter key is removed too, so that only the promisor values decide: git still treats that remote as a promisor, since `git cat-file` of a missing blob fetched it (10 objects, then 11), and `undoing` raises `Unfinished` and fetches nothing. A read of one value, `--get` or the last line of the `--get-all` output, fetches two blobs there (10 objects, then 12) and fails the case. The two filter-key cases, the promisor key removed and set to false, fail without the branch for the filter key. The first commit's added-`false` case kept the filter key, which alone made its clone partial, so it passed with `--get` too; the second commit removes the key from it.
- **F1.** On git 2.39.5, `.git/info/attributes`, an untracked and a committed `.gitattributes`, and git's system attributes file (`*.swift diff=swift` here, with `diff.swift.binary=true`) each make git print no hunks for a text file under the pinned options. `GIT_ATTR_NOSYSTEM=1` finds the section again in the last case, `GIT_DIFF_OPTS` still widens `-U0`, and this git has no `--attr-source`. The comment above `LOG`, `tools/AGENTS.md`, `tests/AGENTS.md`, Task 7 and the 3.5a record now say so, and the comment, `tools/AGENTS.md`, Task 7 and the 3.5a record say that no option of git 2.39 disables them: the documentation of later git releases lists `--attr-source` and `attr.tree`, and no git later than 2.39.5 was run here. `Repo.git` takes no environment, so devctl cannot set `GIT_ATTR_NOSYSTEM` without a change to `repo.py`; the limit is documented, not removed.
- **N1 and the nit.** The budget test spies on `Budget.spend`: the run stops at the first charge that no longer fits, and the charge before each matcher is exactly `CHECK_COST` and 10 for each character of its two texts. The comment that described the old charge is gone. The test also asserts `0 < len(checks)`: with the matcher built through an alias that the test's patch does not replace, so that the record stays empty, the old assertion still passed and the new one fails. The cut-short limit is in `undoing`'s docstring, `tools/AGENTS.md` and Task 7.
- **Mutations**, each in a scratch copy without `.git`, each failing the test named for it. Against the first head: no charge for a search and the old product charge (the new budget test and the worked example), no charge for the characters a search passes (the worked example), `--get` (F3's case), no base cost and one unit for each character (the budget test). Against this change: a weight of 1, 0, 3 or 5 for a character that a search passes (the worked example, which pins 4), `--get` and a read of only the last line of the `--get-all` output (the partial-clone test's case with a false value added and the filter key removed, while the other three pass), no branch for the filter key (the two filter-key cases of the partial-clone test, while the other two pass) and the matcher built through an alias that the patch does not replace (the regenerated-file test and the base-cost test; with the old assertion the regenerated-file test passes).
- **C6** stays open. Comparing the cheaper files first needs every candidate file's patch read before the first comparison, which is one `git log -p` for each candidate, up to the 124 files that `5dd3050` changes, and every patch in memory. It would change which PRs end unknown, never what a counted PR says, and the budget now bounds what a regenerated lock file can take.

Checks, on this change:

- `./devctl doctor --settings`: exit 0; `doctor: 5 ok, 0 missing, 0 unknown`.
- `uv run pytest -q`, through the shared slot script, on the tree of the first commit before this line was filled in: exit 0; 4,386 passed in 551.93 seconds, to terminal completion without partitions, at a load of 3.9 to 4.6. The second commit then changed one test's parametrization and the documents, so no second whole suite ran; the checks below ran on the final tree.
- `uv run pytest <the ten files of the focused list> -q`: exit 0; 373 passed in 118.05 seconds. The list is the partial-reverts, reverts, Corrections, Closed unmerged, command, report, post and project test files of `tests/devctl/`, with `tests/test_kit_contents.py` and `tests/test_kit_sync.py`; 371 passed on the carried tree before the fixes. The partial-reverts module alone passed three runs in a row, 58 tests each.
- `uv run --locked mypy`: exit 0; 224 source files. `uv run --locked vulture --min-confidence 0`: exit 0. `uv run --locked deptry . --no-ansi --json-output <unique report>`: exit 0; the report is `[]`. `uv run --locked lint-imports`: exit 0; 3 contracts kept.
- `uv run rapid-ship sync --in-place`: exit 0; `uv run rapid-ship status --strict`: exit 0; 115 managed files unchanged.
- `./devctl check --tier fast`: exit 0; format, lint, map, exceptions, file-size, kit and vendored passed. `git diff --check`: exit 0.
- The `diff` step, run alone against `main`: passed; 196 of 1,500 counted lines. The largest changed Python file is the partial-reverts test module, 674 lines, which the production cap leaves out; the largest changed file subject to the cap is `partial_reverts.py`, 319 of 500 lines.
- Every test name of `main` and of the carried head still exists, except the worked example of a charge, which is renamed for its weight of four.
- `./devctl check --tier full --base origin/main --pr-body <body-file>` and `npm --prefix website run build`: pending hosted checks on the PR head.

Not covered: the similarity threshold's fit, which Task 14 measures; CPU time at a load above 10, which the first measurement of the PR of repetitive pairs and the probe cover and the other shapes do not, and which the efficiency-core runs stand in for without being the same thing.

### 3.5b

Closed unmerged and Corrections are built on `main` at `177e6cc2d8bc19bdf728918c7c9eaf0148164ebc`, the review base, in one Worker App commit: the tests, the two metrics, Task 8's text in this plan, the private constants of `closed_unmerged.py`, the partial-clone guard of `corrections.py`, the fixes and the Markdown test that the paragraph on the refresh onto `177e6cc` lists, and this record. It carries the six commits of the first build on `17dab1364c56857c55cf13cf726ecba40a15b9e4` (`843db59`, `c547acc`, `e0cc8bd`, `f04cfd0`, `18db2e0` and `330ecba`). The checks below ran locally on this commit's tree, apart from this record, which no count below depends on. They use recorded GitHub responses, scratch git repositories and local blobless and treeless clones: no live API call, no GitHub read, no local full, site or heavy build, and no `./devctl metrics` run against this repository, which Task 8's last step asks for. The GitHub responses themselves are covered by recorded fakes and by Task 14's trial only.

Red first, at the carried head: before any implementation, the two new test modules failed to import (`ModuleNotFoundError: No module named 'devctl.metrics.closed_unmerged'` and `'devctl.metrics.corrections'`), and 20 of the changed and new command and report cases failed against the code of `17dab13`. Five changed or new report cases passed before the code, because `render_json` already passes any extra field through: the comparison with the refreshed fixture, the keys of the two new rows in the JSON, and the text values `0`, `0, 1 unknown` and an empty ledger's `0`. The partial-clone guard came later, after a real blobless clone showed that `git show` fetches a ledger blob that the clone lacks; its test was written after the guard and fails when the guard is removed.

- `./devctl doctor --settings`: exit 0; `doctor: 5 ok, 0 missing, 0 unknown`.
- `uv run pytest <the sixteen files of the focused list> -q`: exit 0; `536 passed in 114.42s (0:01:54)`.
- `uv run pytest tests/devctl -q -k "metrics or ledger"`: exit 0; `468 passed, 3271 deselected in 109.49s (0:01:49)`, against 417 tests selected on `main`.
- `uv run pytest -q`, through the shared slot script: exit 0; `4381 passed`, to terminal completion without partitions, against 4,330 tests collected on `main`.
- `uv run --locked mypy`: exit 0; `Success: no issues found in 224 source files`, against 220 on `main`.
- `uv run --locked vulture --min-confidence 0`: exit 0; no findings.
- `uv run --locked deptry . --no-ansi --json-output <unique report>`: exit 0; 21 files scanned; the report is `[]`.
- `uv run --locked lint-imports`: exit 0; `Contracts: 3 kept, 0 broken.`
- `uv run rapid-ship sync --in-place`: exit 0; on `main` with the carried change it replaced `report.py` and adopted `closed_unmerged.py`, `command.py` and `corrections.py` under `tools/devctl/devctl/metrics/` into the lock, and after the fixes it replaced `closed_unmerged.py`; a further run found nothing to sync. `uv run rapid-ship status --strict`: exit 0; `115 managed files unchanged.`, against 113 on `main`.
- `./devctl check --tier fast`: exit 0; `format`, `lint`, `map`, `exceptions`, `file-size`, `kit` and `vendored` passed.
- `git diff --check` against the review base: exit 0.
- The `diff` step, run alone against the review base: passed; 1,046 of 1,500 counted lines. The largest changed Python file is the command test module, 631 lines, which the production cap leaves out; the largest changed file subject to the cap is the template `command.py`, 253 of 500 lines.
- `./devctl check --tier full --base origin/main --pr-body <body-file>` and `npm --prefix website run build`: not run locally. The hosted check and Docs build on the pull request head are pending.

At the carried head, the tests ran against 45 one-change mutations of the vendored modules in a scratch export, each applied alone and restored from its template: 14 of `closed_unmerged.py`, 20 of `corrections.py`, 7 of `report.py` and 4 of `command.py`. Each failed the test named for it, and none survived. For Closed unmerged they drop the merged filter, let a PR closed at the span's start miss, never stop the paging, stop it at a PR updated at the span's start, take the first closed event, count an App's close, read no events, read events without Agent identity, drop the population filter, count a PR with no named closer, read one page of events, drop the ordering and drop the unknown count. For Corrections they use `>` for `>=`, the local day for the UTC day, only entries in the span as earlier entries, file-name order alone, every PR or no PR gardened, a count that is always complete, the work tree and `HEAD` for the tip, an invalid entry that is no unknown item, a `git show` failure that is not caught, an absent or an unreadable `last-pass.toml`, every ledger file as an entry, the listing without `-z`, no partial-clone guard, and the guard after the ledger is read. The mutations of `closed_unmerged.py` and `corrections.py` were run again on their final text at that head.

Two real blobless clones, each with a local remote, show what `git show` does for a ledger blob that the clone lacks. Before the guard, `corrections` read the 2 missing blobs while the remote was reachable and git fetched them, so the clone listed none as missing afterwards; with the remote deleted, the 1 missing blob became an unknown item with its path, and the other 3 entries counted. With the guard, `test_a_partial_clone_is_unknown_and_fetches_nothing` runs twice: it clones with `--no-local --filter=blob:none`, as the Reverts test does, and with `--no-local --filter=tree:0`; it fetches a newer ledger entry without its blob or, in the treeless clone, without its trees; and it finds the metric unknown with the reason `this clone is partial, and reading the ledger would fetch it: clone again without --filter and rerun` and the `count-objects -v` output unchanged. In a blobless clone `ls-tree` fetches nothing, so only the treeless case fails when the guard comes after `ls-tree`: there `ls-tree` fetches the trees that the clone lacks.

Where the plan left room, the implementation chose:

- A PR whose last `closed` event names no actor, or that has no `closed` event, is an unknown item. A GitHub error on a read still reaches the command and exits 2, as for the other metrics.
- `repeats` and `not_gardened` are lists: entry paths and PR numbers. A repeat is an entry that the span counts and whose category has an earlier entry anywhere in the ledger, before the span too; the order is date, then file name.
- A ledger path that `git show` cannot read, and a `last-pass.toml` that `read_last_pass` rejects, are unknown items with their path. In the second case no PR is gardened. `git ls-tree -z` lists the paths, so that a name which git would quote still counts. An entry in a subdirectory counts, as `ledger_entry` says.
- In a partial clone the whole metric is unknown before any ledger file is read, by the promisor check of `partial_reverts._partial`, which `corrections.py` imports. The check makes every partial clone unknown, also one that holds every ledger blob.
- The span starts on its UTC day, and `corrections` has the population `ledger`. It reads no GitHub endpoint, so it keeps its value after the allowance runs out.
- The text value of Closed unmerged lists the counted PRs, as `4, 1 unknown (#9, #7, #5, #3)`. That of Corrections names the rungs that hold an entry, then the repeats and the PRs not gardened: `3 (rung 1: 2, rung 2: 1), 1 repeat, 1 PR not gardened`. The sample in Spec 3 shows only the rungs. The text also names the repeats, which Spec 3 asks the report to count, and the PRs not gardened; only the PRs not gardened make the count a lower bound, and the text names them so that it shows that, also where no threshold is set.
- The report fixture keeps its three rows unchanged and gains the two new ones. `test_the_json_matches_the_recorded_report` compares the five-row report with it, and `test_the_text_follows_its_layout` keeps its three-row report and its text.

Existing tests whose expected value changed, with no test renamed or removed: `test_no_breach_exits_0_and_a_breach_exits_1` expects five values; `test_reverts_run_between_revisions_and_red_merges_and_count_a_reverted_pr` lists five metric IDs; the two project-metric tests that read from index 3 read from index 5; `test_allowance_exhaustion[metric]`, where the allowance runs out in Red merges, expected every metric from index 2 on to be unknown with the reset time and now expects that of Red merges and Closed unmerged (indexes 2 and 3), while Corrections (index 4) keeps its value 0, because it reads no GitHub endpoint; and `test_the_json_matches_the_recorded_report` compares the five-row report. The fake history serves the unfiltered closed-PR list, which `responses` in the command tests lists too, and records a PR closed without merging.

Decision to review: `corrections.py` imports the private name `_partial` from `partial_reverts.py`, as directed, so that both metrics agree on what a partial clone is. A change to that name or to its check reaches `corrections.py`.

Independent exact-final-head review, canonical final privacy, hosted exact-head full and Docs checks, Reviewer App approval and owner merge remain pending. The worker privacy screen of the lines that this commit adds and of its message found no private identifier. The owner merges this Protected change.

Not covered: the GitHub responses themselves, which Task 14 checks against real repositories

Refresh onto `main` at `177e6cc`, observed locally: the carried head `330ecba` (six commits on `17dab13`), its conflict resolutions, the fixes F1 to F4 below, the Markdown test and what `sync` wrote are one commit on `177e6cc`. The red-first evidence and the 45 mutations above were observed at the carried head. Since `17dab13`, `main` merged PR 87 (a bad metric result no longer ends the report) and PR 88 (`devctl metrics --post`, its Markdown report and the metrics workflow), and six files conflicted. The lock and the vendored `report.py` took `main`'s copy, and `sync` rewrote both. The template `report.py` keeps `main`'s public `value_text`, which `post.py` imports, and the carried `_closed` and `_ledger`. The report tests keep `main`'s `render_markdown` import and the carried imports. `ARCHITECTURE.md` (its metrics row and Spec 3 bullet) and `tools/AGENTS.md` keep `main`'s `--post` text and the carried text on the two new metrics, so they no longer say `read-only` or list posting, Closed unmerged or Corrections as deferred. `report()` in the report tests keeps its three rows in every tree, so `main`'s `test_the_markdown_follows_its_layout` passes unchanged.

- F1: the detail of an unknown Closed unmerged item and the sentences about it in `tools/AGENTS.md`, `ARCHITECTURE.md` and this plan said that no closed event names who closed the PR. The code makes a PR unknown when its last `closed` event names no actor, or when it has none, and they now say so. Five cases of `test_a_pr_whose_closer_no_event_names_is_an_unknown_item` failed on the old text first. The expected detail also changed in `test_the_json_keeps_the_corrections_lists_and_the_closed_unmerged_unknown_item`, in the `closed_unmerged_report` helper and in `report.json`.
- F2: `ARCHITECTURE.md` said that Corrections lists the repeated categories, which make the count a lower bound. It lists the repeat entries, and only the PRs that the last gardening pass did not cover make the count a lower bound.
- F3: `closed_unmerged` pages by offset over a list sorted by update time, so a PR updated between two page reads moved to the top and pushed the PR that ended one page to the start of the next, which then counted twice. It now skips a PR number that it has seen. `test_a_pr_that_two_pages_both_list_counts_once` first failed with `66 == 65` and #37 listed twice; in a scratch export it fails when the skip is removed and when the number is never recorded. A PR that moves to an earlier page is missed, and an offline change cannot find it.
- F4: the partial-clone test also runs on a treeless clone, as the paragraph on clones above says. In a scratch export, with the guard moved after `ls-tree`, the blobless case still passes and the treeless case fails, because `ls-tree` fetched objects: `in-pack` in `count-objects -v` went from 8 to 11.

`test_the_markdown_lists_closed_unmerged_and_corrections_after_red_merges` pins the Markdown rows of the five-row report. It passes on this head's code. In a scratch export it fails under two Markdown-only mutations, one that strips the ledger detail from the Corrections cell and one that strips the PR list from the Closed unmerged cell, and every other report, post and command test passes under both. A `devctl metrics --post` run through `main()` with a stand-in `gh`, over a history with a reverted PR, PRs that people closed unmerged (one with a null closer), a ledger and an issue-label metric, posted a table, an embedded JSON and a job summary that list the six metrics in order; the Corrections row shows `-` for threshold and status, and the status comment never names it. No test name of either side is lost. `pytest` collects 4,381 tests, from 4,330 on `main`; `mypy` checks 224 source files, from 220; `vulture` reports nothing; `deptry` scans 21 files and reports `[]`; `lint-imports` keeps 3 contracts; `rapid-ship status --strict` reports 115 managed files unchanged, from 113.

### 3.6

Observed locally on a branch that starts at `main` `066023b77f5b20986554d244aaa58a768206f00c`, at implementation commit `b33f484d1c0c311b202708a5bd4b593e4c38606a`. Recorded GitHub responses, scratch repositories and local git provide simulated evidence only. No live API operation ran.

Test first: before any implementation, four of the five focused test files stopped at collection with `ModuleNotFoundError: No module named 'devctl.metrics.api'` or `'devctl.metrics.sources'`, and the seeded-stub test failed with `AttributeError: module 'seeded_devctl_project' has no attribute 'metrics'`.

- `./devctl doctor --settings`: exit 0; `doctor: 4 ok, 0 missing, 0 unknown`.
- `uv run pytest -q`: exit 0; `3390 passed in 1019.44s (0:16:59)`, to terminal completion without partitions.
- `uv run pytest tests/devctl/test_devctl_metrics_project.py tests/devctl/test_devctl_metrics_sources.py tests/devctl/test_devctl_metrics_github.py tests/devctl/test_devctl_metrics_command.py tests/test_kit_contents.py -q`: exit 0; `161 passed`.
- `uv run --locked mypy`: exit 0; `Success: no issues found in 208 source files`.
- `uv run --locked vulture --min-confidence 0`: exit 0; no findings.
- `uv run --locked deptry . --no-ansi --json-output <report>`: exit 0; `Success! No dependency issues found.`; inspected report `[]`.
- `uv run --locked lint-imports`: exit 0; `Contracts: 3 kept, 0 broken.`
- `uv run rapid-ship sync --in-place`: exit 0; added `api.py`, `project.py` and `sources.py` and replaced `command.py` under `tools/devctl/devctl/metrics/`, and left the seeded `devctl_project` unchanged. `uv run rapid-ship status --strict`: exit 0; `110 managed files unchanged.`
- `./devctl check --tier fast`: exit 0; `format`, `lint`, `map`, `exceptions`, `file-size`, `kit` and `vendored` passed.
- `git diff --check`: exit 0.
- Counted lines against `066023b`: 1,323 by the repository's `counted_lines`, of 1,500. The largest changed file under the 500-line source cap is the template `project.py`, with 212 lines.
- `./devctl check --tier full --base origin/main --pr-body <body-file>` and `npm --prefix website run build`: not run locally. The hosted check and Docs build on the pull request head are pending.

Five one-line mutations of the vendored runner each failed a test of this change; the first failure was in the test named here. Passing the unscoped getter: `test_exhaustion_latches_code_metric_reads_too`. Leaving the scope open: `test_a_completed_metric_cannot_reuse_its_getter`. Skipping the allowance check: `test_exhaustion_latches_code_metric_reads_too`. Dropping the timeout check: `test_a_metric_past_its_timeout_is_unknown`. Waiting for the metric thread without a limit: `test_a_metric_past_its_timeout_is_unknown`. Each timing test coordinates with `threading.Event`, injects a measurement limit of 0.1 to 0.5 seconds and joins every thread it starts. No test sleeps.

Decisions to review:

- `measure` reads `GitHubReader._exhausted`, because `github.py` has no public accessor for the allowance latch and the metric must not run once the allowance is used up. A public accessor is a change to that shared interface.
- `project.py` repeats `settings.py`'s ID pattern, which is private there, and imports `BASIC_METRICS`.
- A deployment whose commit is missing from local history is an unknown item for rollbacks only. Failures read no git.
- Items from the settings sources carry `label`, `url`, `time` and `state`, as the items of a code metric do; deployment items add `detail`. Spec 3 does not fix these keys.
- Beyond the plan's list, a result is also unknown when an item has a label or URL that is not text, a time without a time zone, or a cause that is neither text nor a whole number, because a value of the wrong type could otherwise stop the report.

The worker privacy screen of the added lines and both commit messages found no private identifier. Independent exact-final-head review, canonical final privacy, hosted exact-head full and Docs checks, Reviewer App approval and owner merge remain pending. The owner merges this Protected change. No live API, publication, local full/site/heavy build or main integration ran here.

Not covered: a real incident tool, which a project's own metric reads; the GitHub payloads of issues, deployments and statuses, which Task 14 checks against a real repository.

**Corrections round 1.** An independent review of `da0129e5509d01cefdc0e6a9731082749461e052` found one important and eight minor issues. The fixes are two commits on that head: `b33d14b99cf24ca34779dc5413a188603fdfd902`, and `9da522a472732e0e4b6ac417a47b1bba8b0e31d7`, which adds one assertion to the accessor test. Recorded responses, scratch repositories and local git give simulated evidence only. No live API operation ran.

Test first: against the unmodified code, six tests failed for the intended reasons. Two `test_a_bad_result_is_unknown` cases raised `TypeError` and `OverflowError`; the allowance and deadline tests reported `its reset time could not be read` and `MeasurementClosed`; the projection test saw the narrow filters; the accessor test found no `exhausted`. The rollback, CLI and timing changes pass on the unmodified code, so mutations and repeated runs show them instead.

- Blind catch (important): `_call` replaces the `_Outcome` context manager and holds the one blind catch for project code. It carries `rs-exception: EX-31`, and `.rapid-ship/exceptions.toml` lists it. The exceptions step fails without that entry and passes with it.
- Result validation: `items=None` raised `TypeError` and `10**400` raised `OverflowError` in the main thread, so `devctl metrics` printed a traceback and exited 1. Both are unknown results now.
- Allowance latch: a metric measured during the reset lookup reported `its reset time could not be read`, and later metrics named the time. The reader now publishes the latch after that lookup ends, whether or not it read the time, which replaces Task 4's earlier wording `Latch exhaustion before that single reset-time lookup`. `GitHubReader.exhausted` is public and returns the latch only after its reset-time lookup ends, whether or not it read the time. `measure` reads no private attribute, which closes the first decision above, and the scoped getter's reader is private.
- Projections: the issues, deployments and statuses reads send the Task 4 table's filters. The filter test reads them from `sources.py`, and a second test pins their text.
- Rollbacks: counting a deployment as successful only when its newest status is `success` survived the sources tests, for a deployment in the span and for the earlier one. The two rollback tests now also run with statuses `inactive` then `success`. Each mutation fails one of them, and the old tests pass under both.
- Timing tests: the two in-flight tests failed when the metric's request arrived after the 0.5 second deadline. They retry with a fresh owner at 0.5, 2 and 5 seconds until the request was in flight, and `Probe.join` waits for the metric's thread to begin. Each of the two, and the allowance test that shares their helper, passed 20 of 20 runs in a row.
- CLI tests: the two tests that stop before any GitHub read now put a failing `gh` first on `PATH`. With their duplicate-ID validation mutated away they fail, and the old versions reach a `gh` that a tripwire on `PATH` recorded.
- Deadline: `measure` creates the scope and joins the thread against one deadline, and a read that the closed scope refuses reports the timeout. A stall between creating the scope and the join tells that join apart from the old `thread.join(timeout)`: a metric that makes no read and ends after the deadline but within `timeout` of its start reports its value under the old join and the timeout under the new one. The refused-read test pins only the reason, and `test_a_stall_before_the_join_shortens_the_wait`, added with the carry below, pins the join.
- Help text: the command reads `Report metrics for the last merged pull requests`, which stays true as metrics are added.

Observed locally at `9da522a472732e0e4b6ac417a47b1bba8b0e31d7`; the commit that holds this record changes only this document:

- `./devctl doctor --settings`: exit 0; `doctor: 4 ok, 0 missing, 0 unknown`.
- `uv run pytest tests/devctl/test_devctl_metrics_project.py tests/devctl/test_devctl_metrics_sources.py tests/devctl/test_devctl_metrics_github.py tests/devctl/test_devctl_metrics_command.py tests/devctl/test_devctl_cli.py tests/test_kit_contents.py -q`: exit 0; `178 passed in 97.72s (0:01:37)`, against 167 at the reviewed head.
- `uv run pytest -q`: exit 0; `3401 passed in 605.72s (0:10:05)`, to terminal completion without partitions, against 3,390 at the reviewed head.
- `uv run --locked mypy`: exit 0; `Success: no issues found in 208 source files`.
- `uv run --locked vulture --min-confidence 0`: exit 0; no findings.
- `uv run --locked deptry . --no-ansi --json-output <report>`: exit 0; `Success! No dependency issues found.`; inspected report `[]`.
- `uv run --locked lint-imports`: exit 0; `Contracts: 3 kept, 0 broken.`
- `uv run rapid-ship sync --in-place`: exit 0; replaced `command.py`, `github.py`, `project.py` and `sources.py` under `tools/devctl/devctl/metrics/`, and at this commit reports `Kit is current; nothing to sync.` `uv run rapid-ship status --strict`: exit 0; `110 managed files unchanged.`
- `./devctl check --tier fast`: exit 0; `format`, `lint`, `map`, `exceptions`, `file-size`, `kit` and `vendored` passed.
- `git diff --check`: exit 0.
- Counted lines against `066023b`: 1,449 by the repository's `counted_lines`, of 1,500. The largest changed file under the 500-line source cap is the template `project.py`, with 208 lines.
- `./devctl check --tier full --base origin/main --pr-body <body-file>` and `npm --prefix website run build`: not run locally. The hosted check and Docs build on the pull request head remain pending.

**Carry onto `main`.** The reviewed head `440607c17807f35b0425745c06bf745de9559650` is carried onto `main` `ab5e1a9f32b32078b10ee9625999bff8dd37af11` as one commit. Its only merge conflict was in `ARCHITECTURE.md`: two adjacent rows of the parts table, where the commit keeps `main`'s `devctl` row, which names Codex, and this change's `devctl metrics` row. A scoped re-review of that head found four minor issues, which the same commit fixes. Recorded responses, scratch repositories and local git give simulated evidence only. No live API operation ran.

- Rejected values: the reason names the value's type, as in `value of type int: use a finite number of at least 0`, and no longer prints the value. `MetricResult(10**5000)` raised `ValueError` in the main thread, which neither `_command` nor `cli.main` catches, so `devctl metrics` ended with a traceback and exit 1; it is unknown now, like `10**400`. `test_a_bad_result_is_unknown` holds both, and its five value cases expect the type.
- Parked timing tests: `park` asserts the timeout only for a run whose request was in flight, and retries a fresh run at 0.5, 1 and 2 seconds. The old last limit, 5 seconds, equalled the gate's own 5-second wait. Under a simulated stall that held the interpreter past the first deadline, all three parked tests failed with `value: 9 != None` before the change and pass after it. Each of the three passed 20 of 20 runs in a row, and 20 of 20 with only the 0.5-second limit and with only the 2-second limit.
- The join: `test_a_stall_before_the_join_shortens_the_wait` fails with `thread.join(timeout)`, with `value: 1 != None`, and passes with the one deadline.
- Latch wording: Task 4 and the accessor now say that the reader publishes the latch, and `exhausted` returns it, only after the reset-time lookup ends, whether or not it read the time.

Counts at this commit: the focused command reports `190 passed`, against 188 on `main` with the reviewed head merged, and the suite holds 3,610 tests, two more than the merged head. `uv run --locked mypy` checks 211 source files with no issues; vulture finds nothing; deptry's report is `[]`; `lint-imports` keeps 3 contracts; `rapid-ship status --strict` reports `110 managed files unchanged.` Counted lines against `ab5e1a9`: 1,467 by the repository's `counted_lines`, of 1,500. The largest changed source file under the 500-line cap is the template `project.py`, with 208 lines.

The limit that remained after this carry is closed by 3.6b: a time that UTC cannot hold, an incident cause of more than 4,300 digits and an error whose message is such an integer each still ended `devctl metrics` with a traceback.

### 3.6b

3.6b closes that limit and the cases beside it. Inputs passed validation and then raised where `project.py` turns a metric's result into report data, describes its error or checks a registered metric. That code ran in the main thread, outside the one guarded helper, so `devctl metrics` ended with a traceback and exit 1 and printed no report. Recorded responses, scratch repositories and local git give simulated evidence only. No live API operation ran.

- A time that UTC cannot hold, such as `datetime.min` with a +08:00 offset, in an `Item` or an `Incident` raised `OverflowError` in text and in `--json`. The metric is now unknown, with `an item with a time that UTC cannot hold` or the same for an incident.
- An `Incident` cause that is an integer of more than 4,300 digits raised `ValueError` in `--json` only. A cause that is a number must now be a PR number, above 0 and below 10**15. A cause of `0`, a negative number or a number of 16 digits or more, valid before, is unknown with the existing reason `an incident with a cause that is not a PR number or a commit`.
- An error whose message is such an integer, or whose `__str__` raises, made `_described` raise. It now names such an error by its type alone. `metrics()` shares it, so an error that `metrics()` raises exits 2 naming `devctl_project`.
- A reason, label, url or cause that UTF-8 cannot write, such as a string with a lone surrogate, ended the text report with `UnicodeEncodeError` where `command.py` writes it, and would fail the write of a file. The metric is now unknown, with the field named, for example `a reason that is not text that can be written`. A title of that kind is a guided exit 2. An error's message keeps its text with each such character escaped.
- A metric whose `id` or `title` raises ended the report in `project_metrics()` before any metric ran. Each metric is now checked under `_call`, and one that cannot be checked is a problem line in the guided exit 2 that names `devctl_project`.
- Any other failure while `measure` converts a result, such as an `astimezone` that raises, is unknown with `measure returned a result that cannot be reported: <type>: <message>`. The conversion runs under `_call`, which holds the one blind catch, so the exceptions ledger is unchanged.

Test first: against the code of `c8f2b93`, 23 of the new cases failed and the 45 old cases passed. The time, description and `astimezone` cases raised in the main thread. The three cause cases and the cases of an unwritable label, url, reason, cause and title were accepted or passed through, and the end-to-end cause case raised `ValueError` at `json.dumps`. The end-to-end cases of an unwritable reason and error message raised `UnicodeEncodeError` where the text is written. The two cases of an `id` or a `title` that raises raised in `project_metrics()`. The join test and the cause `10**15 - 1`, the largest valid one, pass on the old code.

Observed locally on a branch that starts at `main` `c8f2b9361fd1937145582e85e5ce762f5e613079`, at implementation commit `eab1d93a1aef6072fda50e1f957738c0b7a110b1`; the commit that holds this record changes only this document:

- `./devctl doctor --settings`: exit 0; `doctor: 5 ok, 0 missing, 0 unknown`.
- `uv run pytest tests/devctl/test_devctl_metrics_project.py tests/devctl/test_devctl_metrics_sources.py tests/devctl/test_devctl_metrics_github.py tests/devctl/test_devctl_metrics_command.py tests/devctl/test_devctl_metrics_report.py tests/devctl/test_devctl_cli.py tests/test_kit_contents.py -q`: exit 0; `217 passed in 53.61s`.
- `uv run pytest -q`: exit 0; `4117 passed in 527.31s (0:08:47)`, to terminal completion without partitions, 23 more than at `c8f2b93`.
- `uv run --locked mypy`: exit 0; `Success: no issues found in 211 source files`.
- `uv run --locked vulture --min-confidence 0`: exit 0; no findings.
- `uv run --locked deptry . --no-ansi --json-output <report>`: exit 0; `Success! No dependency issues found.`; inspected report `[]`.
- `uv run --locked lint-imports`: exit 0; `Contracts: 3 kept, 0 broken.`
- `uv run rapid-ship sync --in-place`: exit 0; replaced `tools/devctl/devctl/metrics/project.py`, and the lock changed one hash. `uv run rapid-ship status --strict`: exit 0; `110 managed files unchanged.`
- `./devctl check --tier fast`: exit 0; `format`, `lint`, `map`, `exceptions`, `file-size`, `kit` and `vendored` passed. `git diff --check`: exit 0.
- Counted lines against `c8f2b93`: 292 by the repository's `counted_lines`, of 1,500, from the `diff` step run alone. The largest changed source file under the 500-line cap is the template `project.py`, with 255 lines; the test file has 617 lines, outside that cap.
- `./devctl check --tier full --base origin/main --pr-body <body-file>` and `npm --prefix website run build`: not run locally. The hosted check and Docs build on the pull request head remain pending.

Mutations of the template each failed the cases of their own part and no others. Without the UTC range check, three cases failed. Without the PR number bounds, four failed. With `_described` unguarded, four failed. With the conversion unguarded, the `astimezone` case failed. Without the writable check in `_text`, seven failed. Without it in one field alone, only that field's cases failed: the label, the item url, the incident url, the cause string, the reason with its end-to-end case, or the title. With the message unescaped, two failed, and with the check of each metric unguarded, the two cases of a raising `id` and `title` failed. With `thread.join(timeout)`, `test_a_stall_before_the_join_shortens_the_wait` failed with `value: 1 != None`. That test now uses a timeout of 2.0, clock readings 100.0 then 101.9 and a 1.0 second metric wait. It leaves a 0.9 second pass margin, not 0.3, and 1.0 second to catch the old join, and it passed 10 of 10 runs in a row.

A scratch probe sent 40 hostile results through `devctl metrics` in both formats, 80 runs. On the code of `c8f2b93`, 31 runs ended in a traceback. Now 8 do, for four inputs: a `BaseException` that is not an `Exception`, raised by project code in the main thread, from `metrics()`, from a metric's `id` read at registration, from a conversion and from an error's `__str__`. The same exception raised in a metric's own thread leaves that metric unknown with `measure returned NoneType, not a MetricResult`, and the report prints.

The worker privacy screen of the changed files and both commit messages found no private identifier. Independent exact-final-head review, canonical final privacy, the hosted exact-head full and Docs checks, Reviewer App approval and owner merge remain pending. The owner merges this Protected change. No live API, publication or main integration ran here.

Not covered: a `BaseException` that is not an `Exception`, raised in the main thread, still ends the report, because catching it would also catch `KeyboardInterrupt` and `SystemExit`; a conversion that takes long, because it runs after the join and the 60-second limit does not bound it; and a real incident tool, which a project's own metric reads.

### 3.7a

Observed locally at commit `97a76af` (branch start `066023b`). This head has no vendored metrics workflow, no workflow lock entry and no `optional` value that names the workflow; PR 3.7b adds all three. Tasks 10 and 11 are one commit, because each Protected file was written once with its final content.

Test-first evidence, in a scratch copy of `066023b` (no `.git`; its `uv run rapid-ship sync --in-place` stopped at "not inside a git work tree", so the scratch ran the CLI's own `_sync`):

- `uv run pytest tests/test_kit_templates.py tests/test_kit_sync.py -q` before the rename: `tests/test_kit_templates.py` failed to import `read_optional`, and `tests/test_kit_sync.py`, run alone, ended with 22 errors, each `KitError: kit.toml: unknown key 'optional'`, including `test_opting_out_of_an_optional_file_deletes_an_unchanged_copy`.
- `uv run pytest tests/devctl/test_devctl_metrics_post.py tests/devctl/test_devctl_metrics_workflow.py tests/devctl/test_devctl_metrics_report.py tests/devctl/test_devctl_metrics_command.py -q` before the implementation: collection stopped on `ModuleNotFoundError: No module named 'devctl.metrics.post'` and an `ImportError` for `render_markdown`; run on their own, the workflow tests failed on the missing template and `test_post_and_json_exclude_each_other` on `unrecognized arguments: --post`.
- Mutation check of `post.py` and `command.py` (13 offline mutants): no login check, no pull request rejection, no marker check, no `>` escape, the first issue instead of the lowest, previous statuses ignored, a swallowed lookup failure, a swallowed allowance error, a comment on every new issue, the first page only, a body in the list projection, the `--post` refusal after the repository lookup, and a breach exiting 1. The post tests killed all 13.

Observed in the worktree at `97a76af`:

- `./devctl doctor --settings`: exit 0; `doctor: 4 ok, 0 missing, 0 unknown`.
- `uv run pytest tests/devctl/test_devctl_metrics_post.py tests/devctl/test_devctl_metrics_workflow.py tests/devctl/test_devctl_metrics_command.py tests/devctl/test_devctl_metrics_report.py tests/devctl/test_devctl_settings.py tests/test_kit_templates.py tests/test_kit_sync.py tests/test_kit_dogfood.py tests/test_kit_contents.py tests/test_skill_discovery.py -q`: exit 0; `289 passed in 119.38s`.
- `uv run pytest -q`: exit 0; `3377 passed in 1000.28s (0:16:40)`, run to completion without partitions on CPython 3.13.12, the version `.python-version` pins.
- `uv run --locked mypy`: exit 0; `Success: no issues found in 206 source files`.
- `uv run --locked vulture --min-confidence 0`: exit 0; no findings.
- `uv run --locked deptry . --no-ansi --json-output <unique report>`: exit 0; JSON inspected as `[]`.
- `uv run --locked lint-imports`: exit 0; `Contracts: 3 kept, 0 broken.`
- `uv run rapid-ship sync --in-place`: exit 0; replaced `command.py`, `report.py` and `settings.py` under `tools/devctl/devctl/`, added `metrics/post.py`, and recorded the seed's new template hash. `uv run rapid-ship status --strict`: exit 0; `108 managed files unchanged.`
- `./devctl check --tier fast`: exit 0; format, lint, map, exceptions, file-size, kit and vendored passed, and the pre-commit hook passed the same seven steps on the commit.
- `git diff --check`: exit 0.
- Counted lines against `066023b` by the `diff` step's `counted_lines`: 1,230 of 1,500. The largest changed file under the 500-line source cap is `rapid_ship/kit/sync.py`, at 393 lines with two lines changed; the new `post.py` has 207. `tests/test_kit_sync.py` has 603 lines, outside the cap because `[map] source_roots` is `rapid_ship`.
- `zizmor 1.30.1 --offline` on the template, run with the `workflows` step's options: no findings in the regular persona and none in the pedantic one.
- Privacy screen of the added lines and the commit message: no matches.
- `./devctl check --tier full --base origin/main --pr-body <body-file>` and `npm --prefix website run build`: not run locally. Hosted checks on the exact PR head pending.

Not covered: a real run of the Action, which Task 14 makes; its first scheduled run here after 3.7b merges. Also unverified against GitHub itself: the lookup's jq filter, which only jq 1.7.1 and the recorded fake ran, and GitHub's answers to the three write calls. No test calls GitHub or runs a real `gh`.

Corrections round 1, observed locally at commit `4e3ac95` (on `4ee1956`). The review of record found one important and four minor problems. This commit fixes them and changes no other behaviour.

- FR-1: `test_a_timed_out_write_is_reported_as_uncertain_and_not_retried` gave the stand-in `gh` 0.3 s to log its call, less than a newly written executable can need to start. It then allowed 2 s and kept its count of one call; the integration paragraph below replaces that count with one at the `process.run_process` seam.
- FR-2: a job summary that cannot be opened ended the run with a traceback and exit 1. `post` now raises `MetricsError`, so the command exits 2 before any GitHub write.
- FR-3: `gh_write` gave the permissions advice for every refusal. A rate limit now says the allowance is used up. An HTTP 5xx answer that gh prints as `<message> (HTTP 5xx)` is reported as a write that may have been applied; the carry onto `main` below extends this to the bare `HTTP 5xx` form.
- FR-4: `_statuses` accepted any string as a previous status and caught only `ValueError`. It now keeps `ok`, `breached`, `unknown` and `needs Agent identity`, and reads JSON nested too deeply as unreadable.
- FR-5: `ARCHITECTURE.md` and `rapid_ship/templates/AGENTS.md` now say the concurrency group never cancels a run in progress.

With only the new tests added at `4ee1956`, 6 of the 16 selected tests failed for the findings' reasons and 10 passed. Eight mutants of the corrected `post.py`, in a scratch copy, each failed a post test, including a write retried once.

Observed at `4e3ac95`; every command that ran exited 0:

- `./devctl doctor --settings`: `doctor: 4 ok, 0 missing, 0 unknown`.
- The ten files of the focused set above: `296 passed in 48.74s`, from 289. `tests/devctl/test_devctl_metrics_post.py` alone: `38 passed`, from 31. The timed-out write test alone 8 times and that module 3 times: all passed.
- `uv run pytest -q`: `3384 passed in 590.66s (0:09:50)`, from 3377, run to completion without partitions on CPython 3.13.12.
- `uv run --locked mypy`: `Success: no issues found in 206 source files`. `uv run --locked vulture --min-confidence 0`: no findings. `uv run --locked deptry . --no-ansi --json-output <unique report>`: 20 files scanned, JSON inspected as `[]`. `uv run --locked lint-imports`: `Contracts: 3 kept, 0 broken.`
- `uv run rapid-ship sync --in-place`: replaced `tools/devctl/devctl/metrics/post.py`. `uv run rapid-ship status --strict`: `108 managed files unchanged.` `./devctl check --tier fast`: all seven steps passed, as in the pre-commit hook on the commit. `git diff --check`: no output.
- Counted lines against `066023b` by the `diff` step's `counted_lines`: 1,340 of 1,500, from 1,230. The largest changed file under the 500-line source cap is `rapid_ship/kit/sync.py`, at 393 lines and unchanged in this round; `post.py` has 233. The post test module has 590 lines, outside the cap.
- Privacy screen of the lines this round adds and its commit messages: no matches.
- `./devctl check --tier full --base origin/main --pr-body <body-file>` and `npm --prefix website run build`: not run locally. Hosted checks on the exact PR head and an independent review of this round are pending.

FR-1 reproduced in part. At `4ee1956` the test passed 8 of 8 alone here, but its module failed 2 of 3 runs with a `FileNotFoundError` for the stand-in's log, the failure the review describes. A probe in a fresh process showed the stand-in unlogged after 0.3 s and 0.5 s and logged after 1.0 s. Start time is the cause, and it varies by machine and moment.

Not covered: GitHub's real answers to a rate-limited or failed write, which the tests simulate with hand-written `gh` answers. That a write after the lookup meets the same allowance as the reads is an inference from GitHub's documented limit for `GITHUB_TOKEN`. How GitHub treats a pending run in a concurrency group was not checked offline. Spec 3 section 8 is outside this round's paths; on `7a2cc3f` it said that a run never cancels another, and the documents pass of PR 3.9 changed that sentence.

Carry onto `main` at `ab5e1a9`, observed locally: the reviewed head `5a0cf6f`, the fixes of its scoped re-review and what `sync` wrote are one commit on `ab5e1a9`. The re-review found two minor problems; this commit changes no other behaviour.

- R2-1: `gh_write` took only `(HTTP 5` as an uncertain write, so a bare `gh: HTTP 502` got the permissions advice without the warning that the write may have been applied, and a bare `gh: HTTP 429` got it too. The branch now matches `\bHTTP 5\d\d\b`, and a bare `HTTP 429` is a rate limit.
- R2-2: the rate-limit text said that the issue keeps the previous report. That is false for a refused comment, because the issue already holds this run's report, and for a refused create, because no issue exists yet. The text for the issue writes now says that the job summary holds this run's report and that the workflow needs a rerun after the allowance resets. A refused comment has its own text: the issue holds this run's report, its status-change comment was not posted, a rerun does not post it again, and the job summary holds the report.

With only the new tests added in a scratch copy of the carry, 4 of the 41 post tests failed for those reasons and 37 passed. The post module has 41 tests, from 38, and `pytest` collects 3,594, from 3,591 before these fixes. `mypy` finds no issues in 209 source files, `vulture` reports nothing, `deptry` scans 20 files and reports `[]`, and `lint-imports` keeps 3 contracts. A transport error and an empty stderr line are unchanged: they still read as a refusal that names `issues: write`, although GitHub may have applied the write. That gh prints a bare `HTTP <status>` line is the review's inference from gh's source; the tests simulate it. `./devctl check --tier full` and the site build were not run locally; hosted checks on the exact PR head and an independent review of this commit are pending.

Integration onto `main` at `c8f2b93`, observed locally: the carried head `bc724f6`, the fix F1 below and what `sync` wrote are one commit on `c8f2b93`. Since `ab5e1a9`, `main` added project-defined metrics and the `protected_edits` setting, and nine files conflicted. The lock and the vendored `metrics/command.py` took `main`'s copy, and `sync` rewrote both. The other seven keep both sides' lines. The template `command.py` keeps `main`'s `model` and `project` imports and adds the `post` import. `check_workspace.py` and `test_devctl_settings.py` keep `Escalation(every_pr=True, protected_edits=True)` with `optional=()`. `metrics_fakes.py` keeps `main`'s helpers, then `gh_argv` and `gh_bodies`. `tests/AGENTS.md` keeps both table rows. `ARCHITECTURE.md` (its `devctl metrics` row and Spec 3 bullet) and `tools/AGENTS.md` keep `main`'s project-metrics text and take the `--post` text, so they no longer say `read-only` or list posting as deferred. F1, the minor finding of the review of record: the timed-out write test counted calls from the stand-in's own log after a 2 s budget, so a stand-in that took longer to start failed it with `FileNotFoundError`, and a write retried after a slow first start could pass it. The test keeps its name and its sleeping stand-in, and now counts calls at the `process.run_process` seam with the typed `recorded_argv` fixture and a 0.3 s budget. In a scratch copy, a `post.py` that retries once after a timeout fails it with `2 == 1`, and it passed 8 of 8 alone and 3 of 3 with its module. With the stand-in's start delayed by 2.5 s, the old test failed and the new one passed; with only the first start delayed, the old test passed the retrying `post.py` and the new one failed it. No test name of either side is lost: the carried head's `test_escalation_accepts_only_every_pr` is `main`'s `test_escalation_accepts_only_every_pr_and_protected_edits` after `main`'s rename. `pytest` collects 4,146 tests, from 4,094 on `main`, and the post module has 41. `mypy` checks 214 source files, from 211; `vulture` reports nothing; `deptry` scans 20 files and reports `[]`; `lint-imports` keeps 3 contracts; `rapid-ship status --strict` reports 111 managed files unchanged.

Landed as `177e6cc` (#88): one commit on `2b668ba`, which holds #85, #83, #86 and #87 after `c8f2b93`, the base of the integration that this record describes. Measured on that commit with its own devctl, on git 2.54.0: the lock lists 113 managed files, and the `diff` step counts 1,402 of 1,500 lines against `2b668ba`. The integration paragraph of this record gives 111 managed files for its head on `c8f2b93`, where `partial_reverts.py` and `reverts.py` of #86 are absent, and no count of lines; the 1,230 of `97a76af` and the 1,340 of `4e3ac95` are against `066023b`. The checks and the counts of the tools that this record gives for `97a76af`, `4e3ac95`, the carry on `ab5e1a9` and the integration on `c8f2b93` were not run again on `177e6cc`.

IR-1, the one defect that the final independent review of the integrated 3.7a head named (the issue body embeds every item, so a report of a few hundred counted issues passes GitHub's size limit), is closed by 3.7c below.

### 3.7c

Observed locally at commit `61897b2` (branch start `177e6cc`, `main`). This follow-up closes IR-1: the issue body embedded the whole JSON report, so a few hundred counted issues, or about 1,150 to about 1,530 restored files of one partial revert, by the length of their paths, passed the 65,536 characters that GitHub is believed to accept in an issue body. The write would have been refused, the run would have exited 2 with advice to grant `issues: write`, and every later run would have failed the same way while the count stayed high. `command.py`, `settings.py`, `github.py`, `window.py`, the workflow and every metric module are unchanged, and so are `render_json` and `--json`. The job summary is `render_markdown`: it has no counting line, and its table row for an unknown value shows the cut below. In a run of this change on `main` at `8adbe19`, the row for a reason of 2,000 characters ended at 500 characters and three dots, in the issue body and in the job summary.

- The body's HTML comment holds `version` and each metric's `id` and `status`, which is all `_statuses` reads, so the body no longer grows with the items. One line of the Markdown part counts the items that the body leaves out and names `./devctl metrics --json`. The job summary has no such line, because it lists no item.
- `value_text` shows at most 500 characters of an unknown value's reason wherever the report shows one: the terminal text, the Markdown (the issue body and the job summary), the status-change comment and the job log's change lines. `--json` keeps the whole reason. Project code can return a reason of any length. Four other parts of the Markdown part and the comment have no cap; Not covered names them.
- A refusal with HTTP 422 says that GitHub may have found the body too large and that the job summary holds this run's report. A refused comment says that the issue already holds the report and that a rerun does not post the comment again. Neither advises `issues: write`, which a refusal with HTTP 403 keeps.

Test-first evidence, in a scratch export of `177e6cc` (no `.git`) after `uv sync --locked`:

- With only the new and changed tests added, 15 of the 64 tests of `test_devctl_metrics_post.py` and `test_devctl_metrics_report.py` failed and 49 passed. The 15 are 12 cases of 6 new tests and 3 cases of 2 changed ones. The body of the 1,000-item test report had 174,477 characters, the partial revert's 126,260 and the long reason's 401,686, and a 422 got `check that the workflow grants issues: write, then rerun it`. With the change all 64 pass, and the post module has 53 tests, from 41.
- Fifteen mutants of the vendored `post.py` and `report.py`, in a second plain scratch export, each failed at least one new or changed test: the whole report back in the comment (8 failures), no `version` key, no `>` escape, no counting line, a counting line on a report without items, a line that counts metrics or says `1 items`, a 422 with the permission advice, a refused 422 comment with the issue's text, a 403 with the size message, a comment that drops a metric without a status or names `name` for `id` (10 failures), and three wrong cuts of a reason (never, at exactly 500 characters, keeping 501).

Measured in the same exports, with a project-defined count of issues with URLs and the three basic metrics:

- The body of 0, 300, 1,000 and 5,000 items was 1,946, 53,652, 174,756 and 874,756 characters on `177e6cc`, and is 911, 1,033, 1,035 and 1,035. An issue added 172.8 characters in this shape, where the review measured about 182 in its own, so the body passed 65,536 at about 370 items. One partial revert of 1,500 files and 1,500 sections made 126,527 characters and now makes 964. The second restored file added 43 characters to the old body with a path of 26 characters and 57 with a path of 40. Each later file added 42 and 56, and one more where the count of files gains a digit. So the old body of one counted partial revert with no section passed 65,536 characters at about 1,530 restored files with paths of 26 characters, and at about 1,150 with paths of 40 (measured on git 2.54.0 with the body builder of `177e6cc`).
- The Markdown part. The settings set no upper bound on the window, and each further PR in it costs 3 GitHub reads (9, 21 and 39 reads for windows of 2, 6 and 12 PRs, in recorded fakes). One run of 1,000 reads therefore reaches about 330 PRs; 1,000 reads an hour is the allowance that GitHub is believed to give `GITHUB_TOKEN`, and it was not checked offline. A counted revert adds 9 or 10 characters to the table when whole and 42 to 50 when partial, so the Markdown part passes 65,536 at 6,499 to 7,221 whole reverts or 1,300 to 1,548 partial ones; 330 PRs, all reverted in part, make 14,409 characters. No code caps that list: it needs at least 1,300 reverted PRs in the window.
- An exception's reason is cut to 300 characters by `first_line` before it is reported, so it has 312 characters with its type name, or 1,812 for a message of lone surrogates, which UTF-8 writes as six-character escapes. A reason that project code returns had no cap: one of 200,000 characters made a Markdown part of 200,599 characters, and now makes 1,102.
- The body passed 65,536 at 170 project metrics that are unknown with a 34-character reason, and now passes it at 402.

Three existing tests changed, and no test name was lost. `test_exhaustion_after_target_lookup_posts_unknown_without_another_get` read each metric's `value` and `reason` from the embedded JSON; it now reads the reset time from the table rows and each id and status from the comment. `test_the_json_comment_cannot_end_early` compared the embedded JSON with `render_json` and read an item's detail from it; it now checks that the comment holds only ids and statuses, that a `>` in an id is escaped and that the detail never reaches the body. `test_a_refused_write_raises_with_the_status_and_the_fix` used HTTP 422 as its permission refusal; it now uses HTTP 403 for each of the three writes and pins the whole message.

Landed as `cb208f2` (#91): one commit on `8adbe19`, which holds #89 and #90 after `177e6cc`, the branch start. #90 is PR 3.5b, which adds Closed unmerged and Corrections, so the report on that base has five basic metrics, where the exports of `177e6cc` had three. Measured on `cb208f2` in a scratch checkout, with the locked environment and the devctl of that tree, on git 2.54.0: `pytest --collect-only` finds 4,397 tests, mypy checks 224 source files, the lock lists 115 managed files, the `diff` step counts 341 of 1,500 lines against `8adbe19`, and the post module has 54 tests. These figures supersede the ones that this record gives for `61897b2` on `177e6cc`: 4,345 tests passed, 220 source files, 113 managed files, 306 counted lines and 53 tests of the post module. The other results that this record gives for `61897b2` were not run again on `cb208f2`.

Observed in the worktree at `61897b2`; every command that ran exited 0:

- `./devctl doctor --settings`: `doctor: 5 ok, 0 missing, 0 unknown`.
- The seven files of the focused set: `255 passed in 70.87s`. `tests/devctl/test_devctl_metrics_post.py` alone, 3 runs in a row: `53 passed` each time.
- `uv run pytest -q`, through the shared slot, to completion without partitions on CPython 3.13.12: `4345 passed in 484.84s (0:08:04)`, with 15 more collected cases than on `177e6cc`.
- `uv run --locked mypy`: `Success: no issues found in 220 source files`. `uv run --locked vulture --min-confidence 0`: no findings. `uv run --locked deptry . --no-ansi --json-output <unique report>`: 21 files, JSON inspected as `[]`. `uv run --locked lint-imports`: `Contracts: 3 kept, 0 broken.`
- `uv run rapid-ship sync --in-place`: replaced `tools/devctl/devctl/metrics/post.py` and `report.py` and changed two lock hashes. `uv run rapid-ship status --strict`: `113 managed files unchanged.` `./devctl check --tier fast`: all seven steps passed, as in the pre-commit hook on the commit. `git diff --check`: no output.
- Counted lines against `177e6cc` by the `diff` step: 306 of 1,500, of which 258 are tests. The largest changed source file is `post.py` at 259 lines; the post test module has 848 lines, outside the source cap.
- Privacy screen of the lines that the change adds and of both commit messages: no matches.
- `./devctl check --tier full --base origin/main --pr-body <body-file>` and `npm --prefix website run build`: not run locally. Hosted checks on the exact PR head and an independent review are pending.

Not covered: GitHub's real limit for an issue body and a comment, and its real answer to an oversized write; the 422 message says only that GitHub may have found the body too large, because gh's first stderr line names no field. Four parts of the Markdown part and the status-change comment have no cap: the Reverts list, the Closed unmerged list, the number of project metrics and the length of a metric id; the next paragraphs measure them. Two observations of the review stay open: a first run's job log lists every thresholded status as `none -> status` while its comment lists only the breached and unknown ones (`command.py`), and a project metric's reason reaches the status-change comment unescaped while the issue body escapes it. Closing the second needs the escaping of `_cell` inside `status_changes`, whose lines `command.py` also prints, so it is not a one-line change in `post.py`. The spec is outside this round's paths; on `7a2cc3f` its section 8 said that each run replaces the body with the marker, the Markdown report and the report's JSON in an HTML comment, and the documents pass of PR 3.9 changed that sentence.

The four parts without a cap, measured on this change on `main` at `8adbe19` with recorded values, PR numbers of 7 digits, project metrics that are unknown with a threshold and have ids of two to four characters. Each limit is the first size at which the body, or the first-run comment, passes 65,536 characters. A write that GitHub refuses for its size ends the run with exit 2 and the 422 message, if GitHub answers as the tests assume, and the job summary keeps the report, because `post` writes it before any GitHub write.

- The Reverts list: the body passes the limit at 6,428 wholly reverted PRs in one window, or at 1,340 to 1,607 partly reverted ones (1,607 with one file and one section each, 1,340 with 1,500 of each). A run reaches about 330 PRs, as above, so the limit is out of reach unless GitHub's allowance is larger than believed.
- The Closed unmerged list: at 6,430 counted PRs in the window's span, or 8,038 with 5-digit numbers. With Agent identity each counted PR costs a read of its events, so one run's allowance, if it is the believed 1,000 reads, bounds the list at 1,000 PRs at most. Without Agent identity one read lists 64 closed PRs, and nothing else bounds the list.
- The number of project metrics: the body passes the limit at 25 to 439, by the size of their reasons: at 25 when each reason has 500 `&` characters, which the Markdown escapes to five characters each, at 106 with 500 other characters, at 157 with 300, at 391 with the 52 characters of an allowance reason and at 439 with 34. The first-run comment passes it at 120 metrics with 500-character reasons and at 808 with 34-character ones.
- The length of a metric id: 32,075 characters in the body, which holds the id twice, and 65,246 in the first-run comment, which holds it once.

Closed unmerged and Corrections add two table rows and two entries of the embedded comment, 296 characters of the measured body, so the limits fall by at most 2 metrics, 148 characters of a metric id, 29 whole reverts and 8 partial ones. Without them the same measurement gives 6,457 wholly or 1,346 to 1,615 partly reverted PRs, 25 to 441 metrics and an id of 32,223 characters in the body, and the first-run comment, which gains a line when Closed unmerged is breached or unknown, and one when Corrections has a threshold and is breached or unknown, passes the limit at 120 to 809 metrics. Closed unmerged also adds the second part above, the list of its counted PRs.

### 3.7b

Every command below ran on git 2.54.0 (Apple Git-157). The first commit, `6466120e01b063a4c675b4ba5b8344eeaa195fb3`, is on `main` at `7a2cc3fd1609de512fc60dd14f31599fb552f6fa`, the review base. It opts this repository in to the metrics Action. `[kit] optional` in `.rapid-ship/project.toml` names `.github/workflows/rapid-ship-metrics.yml`, `uv run rapid-ship sync --in-place` wrote the managed copy and its lock entry, and the statements that said this repository has not opted in now say that it has. The workflow template is unchanged, and the opt-in adds no command, check or permission beyond what the template requests. The second commit changes only this plan, in the document list of Task 11 and in this subsection. The Worker App cannot push a commit that edits `.github/workflows/`, so the owner pushes the commits and merges the Protected pull request.

No test was added: the workflow tests and the dog-food tests already cover the template and its copy. Before any edit, on `7a2cc3f`, `./devctl doctor --settings` exited 0 (`doctor: 5 ok, 0 missing, 0 unknown`), `uv run rapid-ship status --strict` exited 0 (`120 managed files unchanged.`) and `uv run pytest tests/devctl/test_devctl_metrics_workflow.py tests/test_kit_dogfood.py -q` exited 0 (`8 passed in 8.45s`).

Observed on the work tree that became the tree of the first commit, `b65c41d1cd91de447277506de4334f408ffbe268`; every command that ran exited 0:

- `uv run rapid-ship sync --in-place`: added `.github/workflows/rapid-ship-metrics.yml` and one managed entry in `.rapid-ship/kit.lock`, with SHA-256 `041c4f1a419d8d03b10eb016b4f88a5e1170f3df7c9c6a0e3a3c0509c96ee812`, and changed no other file. A second run printed `Kit is current; nothing to sync.`
- `cmp` of the vendored workflow and `rapid_ship/templates/common/.github/workflows/rapid-ship-metrics.yml`: no difference. `shasum -a 256` gave the same hash for both, and both have 1,191 bytes and the mode `-rw-r--r--`.
- `uv run rapid-ship status --strict`: `121 managed files unchanged.`
- `uv run pytest tests/devctl/test_devctl_metrics_workflow.py tests/test_kit_dogfood.py -q`: `8 passed in 14.06s`.
- `./devctl check --tier fast`: `format`, `lint`, `map`, `exceptions`, `file-size`, `kit` and `vendored` passed, and the pre-commit hook passed the same seven steps on the commit. `git diff --check`: no output, on the work tree and on `7a2cc3f..6466120`.
- Counted lines against `7a2cc3f` by the `diff` step: 2 of 1,500, the one `optional` line of `.rapid-ship/project.toml`. The step lists five Protected paths: `.github/AGENTS.md`, `.github/workflows/rapid-ship-metrics.yml`, `.rapid-ship/kit.lock`, `.rapid-ship/project.toml` and `AGENTS.md`.
- The permissions, read from the vendored workflow: `permissions: {}` at the top and, for its one job, `rapid-ship metrics`, `contents: read`, `pull-requests: read`, `actions: read`, `deployments: read` and `issues: write`. It runs on `schedule`, with the cron `41 5 * * *`, and on `workflow_dispatch`. Its group `rapid-ship-metrics` never cancels a run in progress, and its last step runs `./devctl metrics --post` with `github.token` as `GH_TOKEN`.
- The statements: the Vendored Kit row and the optional workflow bullet of `ARCHITECTURE.md`, and the metrics bullets of `.github/AGENTS.md` and of the root `AGENTS.md`, said that this repository has not opted in. Each now says that it has, and three add that the copy runs daily at 05:41 UTC. At the first commit, `git grep -n -P 'not opted'` finds two lines, both in this plan and in no guide: a generic sentence of Task 10 and the text of Task 11's Step 4 that names the statements. `git grep -n -P 'opted in'` finds nine lines: the four changed statements, those two plan lines, one line of an earlier plan and two lines of `rapid_ship/kit/templates.py`. None of the five others says what this repository has opted in to.
- `./devctl check`, through the shared slot script, on the tree `fa0ffc98434b0fda975fa2435040f59e3bb5bc1c`: exit 0 in about 35 minutes, at a one-minute load average of 40.24 when it started. That tree is the first commit's tree plus the second commit's edits to Task 11 and a draft of the `### 3.7b` subsection, which held placeholders where the full-check and site-build bullets now stand. The second commit's tree differs from it only in that subsection. These steps printed `passed`: `format`, `lint`, `map`, `exceptions`, `file-size`, `kit`, `types`, `contracts`, `dead-code`, `tests`, `audit`, `secrets`, `workflows`, `diff`, `vendored`, `distribution` and `python-3.12`. The step `evidence` printed `not applicable` and `not a pull request`. The `diff` step printed `diff cap: 2 of 1,500 counted lines` and the same five Protected paths. The `tests` and `python-3.12` steps ran the whole suite, so no separate `uv run pytest -q` ran.
- `npm --prefix website ci --no-audit --no-fund` and then `npm --prefix website run build`, each through the shared slot script, on the same tree: both exit 0. The install printed `added 1259 packages in 5s` and a warning that two packages have install scripts that `allowScripts` does not cover. The build printed `[SUCCESS] Generated static files in "build".`
- The worker privacy screen of the added lines and both commit messages found no private identifier.

The hosted check and the Docs build on the pull request head are pending, and so are an independent exact-head review and the Reviewer App approval. No `gh` command, GitHub call, push or live API operation ran, so the repository's GitHub Actions settings were not read.

Not covered: a real run of the Action, which Task 14 makes; its first scheduled run here after 3.7b merges.

### 3.8

Observed locally on six Worker App commits on `main` `8adbe19e631a4a2dd1191f72dbf68172b8dc165e`, the review base, which holds PR 3.5b. The first, `e9faad8`, carries the four Worker App commits of PR 3.8 on `177e6cc2d8bc19bdf728918c7c9eaf0148164ebc`: `3b994fd` (feat: add rs-garden), `8d5d5fb` (feat: add rs-preflight and rs-setup's metrics step), `024a1d8` (docs: record PR 3.8's verification) and `661b205` (fix: make rs-garden see its own entries and rs-preflight stop on bad settings). It also holds the resolution of one conflict, the four changes listed below and what `sync` wrote. The second, `7a01347`, fixes the three findings that a scoped review of `e9faad8` left, and brings this record up to date. The third fixes the four findings that a re-review of the second left, and brings this record up to date again. The fourth fixes the two findings and the one comment wording that a re-review of the third left, changes only the guardrail test and this record, and brings this record up to date a third time. The fifth corrects the two findings of a re-review of the fourth, RS38-16 and RS38-17, takes out of this record two load figures that no log shows, names five more options that the guardrail test's table lacks, and changes only this record. The sixth corrects three statements of this record that a scoped re-review of the fifth commit found not exact (the tree that the whole-suite run used, the sentence on the site build and the count of options), adds a clause to the decision on the date-based start, names the first commit where one sentence said "this round", and changes only this record. The checks below ran locally on the fourth commit's tree, apart from the one line of this record that quotes the whole suite's result, which was filled in after that run. Recorded responses, scratch exports and local git give simulated evidence only. No `gh` ran and no live API operation ran. The Protected files that the first commit wrote, the `rs-preflight` template and `rapid_ship/templates/AGENTS.md`, and the ones that the second and the third wrote, the `rs-garden` template and `rapid_ship/templates/AGENTS.md`, were drafted in a scratch export without `.git`, where the template was also tested, written once to the worktree and compared byte for byte; G5 is off here, so no ask appeared. The other Protected files came with the carried commits, which a squash merge brought in, or from `sync`.

The final review of record, of `024a1d8`, approved it after fixes: two important findings and five minor ones. The corrections round, `661b205`, fixed RS38-1 (step 5 of `rs-garden` read tracked files only, so it missed the entries that steps 3 and 4 had just written; it now reads untracked files too), RS38-2 (`rs-preflight` went on when the full doctor printed a `devctl:` error and no items; step 1 now stops), RS38-3 (the guardrail test could not see a merge, a destructive command or a fence that its extraction does not read; it now fails on a merge, on a command outside the forms the skills use and on such a fence, within the limit that RS38-8 records below), RS38-4 (step 8 staged only the ledger; it now stages each doc-only fix too), RS38-6 (step 9 named the workflow exception after the commands and left its body file; it now names it first and deletes the file) and RS38-7 (step 4 widened the window from a `--window` that the pass never ran with; it now widens from `window.size`, and lists each incident record that gets no entry). It left RS38-5, a first pass that can skip the window's oldest PR, unfixed: `window.since` is GitHub's `merged_at`, and `git log --since` compares committer dates, and no offline run of that round showed that the two differ.

A scoped review of `e9faad8` confirmed RS38-5 and found two minor gaps in the guardrail test, RS38-8 and RS38-9. The second commit fixes all three. RS38-5: the review recorded GitHub's `merged_at` of nine PRs on `main`; for four of them (#62 `4a6387c`, #65 `b16724a`, #60 `606f4f6` and #77 `2ca5062`) the merge commit is dated one second earlier, and for the other five in the same second. Run here on the history of `main`, the old step 2 left out `4a6387c` when `$SINCE` was the `merged_at` of #62, and `b16724a` when it was that of #65. Each of them then became `$THROUGH`, so `$THROUGH..$TIP` did not hold its PR. With the `merged_at` of #67, whose merge commit `9a9a180` is dated in the same second, the command listed the commit. The commit dates and the listings are observed here; the `merged_at` values are the review's record. RS38-8: the test matched a command by its leading words, so `git log > README.md`, `git switch -c x --discard-changes b`, `git show --output=README.md HEAD`, `git grep -O'sh -c x' pattern` and `git fetch origin +main:main` passed it. RS38-9: no self-test pinned the check of a fence's indented opening on its own.

A re-review of the second commit approved it after fixes. It found one regression, RS38-10, and three smaller gaps, RS38-11 to RS38-13, and the third commit fixes all four. RS38-10: `--min-parents=1` leaves out every commit that has no parent in the clone, so in a shallow clone it left out the clone's oldest commit too. Run here on the second commit's skill, in a depth-3 clone whose oldest commit is the merge of the window's oldest PR, dated a second before `window.since`, the listing gave `tip, later`, `$THROUGH` became that oldest commit and step 3 would not read its PR. Without the option the listing reached that commit and `git rev-parse "$SHA^"` exited 128, so the pass stopped. In a depth-1 clone the listing was empty, which the skill did not mention. `git rev-parse --is-shallow-repository` printed `true` in both clones and `false` in the full repository. Step 1 of `rs-garden` now runs that command and stops on `true`, and names `git fetch --unshallow` for the owner in prose. Step 2 says that the listing leaves out a commit that has no parent in this clone, and that an empty listing stops the pass. RS38-11: five statements of this record, one comment of the test and one sentence of two guides said more than the test and the documents did. Each is corrected in place, and both guides now say that the test stops a redirection outside quotes. RS38-12: the option check passed variants that git 2.39.5 accepts and that write a file, discard work or run a program. Run here, `git rev-list --output=README.md HEAD` emptied an existing file, `git switch -c x --discard main` threw away a local change, git accepted `--open=true` and `--open-files=true` as `--open-files-in-pager`, and `git fetch origin --upload-pack=<script>` ran the script when the remote was a local path, as `--upload` and `--upl` did. A forced `git fetch`, with `--force` or `-f`, moved a diverged local branch. The test's table now names `--output` of `git rev-list` and `--upload-pack`, `--force` and `-f` of `git fetch`, and a long option counts as named when a named one starts with it, so `--discard`, `--open`, `--open-files` and `--upload` are stopped. RS38-13: no case pinned the closing check of the fence reader, and the third commit adds the fence whose closing line is indented.

A re-review of the third commit approved it after fixes. It found two minor problems, RS38-14 and RS38-15, and recommended one comment wording, and the fourth commit fixes all three. RS38-14: the option table did not name two options of `git fetch` that force-update a local branch. Run here, `git fetch origin side --refmap=+refs/heads/*:refs/heads/*` and `git fetch origin --stdin` with a `+side:side` line, read from a here-string or from a file, each moved a diverged local `side` and dropped its local commit, and the third commit's check passed all three. With no `+`, both left `side` in place, and `--refmap '+refs/heads/*:refs/heads/*'`, with its value as a separate word, was stopped only because a word that starts with `+` reads as a forced refspec. The table now names `--refmap` and `--stdin`, with a case for the attached `--refmap`, for `--stdin` and for `--stdin` read from a file. RS38-15: three statements of this record said more than the evidence, and each is corrected in place: the reason that the four tests of RS38-10 fail against the skills of `024a1d8`, how far before `window.since` a commit can be dated and still be listed, and what the guides say about a redirection. Two comments of the test are corrected. The docstring of `_named` said that git reads an unambiguous prefix of a long option. That holds for `git switch`, `grep` and `fetch`, and `git diff`, `log`, `rev-list` and `show` reject every prefix of `--output`, so it now says so. The comment on the table no longer says that one pass found its options.

A re-review of the fourth commit approved it after fixes. It found two minor problems in this record, RS38-16 and RS38-17, two load figures that no log of the whole-suite run shows, and five more options that the table lacks. The fifth commit corrects the problems, takes out the figures and lists the options. RS38-16: the decision on the date-based start said that a first-parent commit dated "that long before its PR's `merged_at`" still ends the listing early. Run here on git 2.54.0, with the commands of steps 2 and 3 as the skill gives them, for the worked example's `window.since`, `2026-11-08T04:15:17Z`: the commit of a PR merged 5 days into the window was read when dated 25 hours, 30 hours, 4 days or 6 days before its `merged_at`, and when dated at `$SINCE`, 6 days 4 hours 15 minutes 17 seconds before it. Dated a second before `$SINCE`, or 7 days before its `merged_at`, it ended the listing, which then held `tip` alone, and step 3 read none of that PR and the two older ones. So the date of the commit, not its gap to `merged_at`, decides where the listing ends. The decision now says that a first-parent commit dated before `$SINCE` ends the listing early, and that step 3 reads no PR from that commit back. RS38-17: this record gave `4 failed, 77 passed` for the final test file against the skill of `7a01347`, and that is what the third commit's test file, with 81 tests, gives. The final file has 84 tests and gives `4 failed, 80 passed` on git 2.54.0, with the same four tests of RS38-10 failing and no others. The statement that each of the eight tests reads the worked example "before it asserts anything else" now says "before any assertion of its own", because `_step` asserts first that the step exists, and that passes. The two load figures and the core count are out of the whole-suite line. A scoped re-review of the fifth commit approved it after fixes. It found three minor problems in this record, the tree that the whole-suite line names (RS38-18), the sentence on the site build (RS38-19) and the count of options (RS38-20), and offered one clause for the decision on the date-based start, and the sixth commit corrects the problems and adds the clause.

The first commit changes four things in the carried text, because PR 3.5b is on its base and the corrections round made the guardrail test stricter. First, in `ARCHITECTURE.md` the Spec 3 bullet, the one conflict, keeps `main`'s text on the five metrics and the carried sentence that `rs-garden` and `rs-preflight` are built, so no sentence calls Closed unmerged or Corrections deferred. The paragraph on the ledger said that gardening is not implemented; it now says that `rs-garden` adds entries. Second, the `closed_unmerged` row of `rs-preflight` said "Work the owner threw away". With Agent identity the code counts a Worker App PR that no App closed, and without Agent identity every closed PR, so the row now says that. Third, `ARCHITECTURE.md` and `rapid_ship/templates/AGENTS.md` now say that the guardrail test also requires that no command merges and that every command is one of the forms the skills use, with `rm` only on their own body files, and that it fails on a fence it would not read. Fourth, this record, which the carried commits wrote for the first build.

The second commit changes the skill, the test and three documents. Step 2 of `rs-garden` now sets `$SINCE` on the first pass to `window.since` moved back to 00:00:00Z of the previous UTC day, with a worked example and the reason, and says that `$SHA` is the commit that merged the oldest PR of the window or an earlier commit, whose PRs step 3 reads like the others. Its listing also leaves out each commit that has no parent in the clone, with `--min-parents=1`, which the margin makes necessary: in a repository whose first commit is less than that margin older than the oldest PR of the window, the listing reaches that commit, `git rev-parse "$SHA^"` exits 128 on it, and the pass cannot find `$THROUGH`. The same history without the option reproduced the exit 128 here. That skill named the first commit of the repository alone; the third commit adds the oldest commit of a shallow clone, which its step 1 stops. Steps 3 and 4 need no change. Step 3 still starts the closed unmerged PRs at the day of `window.since`, which covers the span of the Closed unmerged metric, and step 4 still reads the incident records of the report's span, which starts at `window.since`. At the second commit the guardrail test failed on a redirection (`>` or `>>` outside quotes) and on these options: `--output` of `git diff`, `git log` and `git show`; `--discard-changes`, `--force` and `-f` of `git switch`; `-O` and `--open-files-in-pager` of `git grep`; and a `+` refspec of `git fetch`. It still matched a form by its leading words, so an option that it did not name went unchecked, such as `git fetch --force`, which the third commit names, or `git commit --amend`, and so did a `>` that quotation hides, as in `"$(git log > file)"`. The `FORMS` comment said so. `ARCHITECTURE.md` and `rapid_ship/templates/AGENTS.md` said that an option the test does not name goes unchecked, and nothing about a quoted `>`; since the third commit they say that the test stops a redirection outside quotes. This record no longer says that RS38-5 awaits a live first pass, or that the test fails on every destructive command.

Test first, at the first build, in a scratch export of `177e6cc` with the new tests and `USER_INVOKED` written and no skill: `uv run pytest tests/test_kit_garden_and_preflight.py tests/test_kit_skills.py -q` gave `14 failed, 5 passed`. Thirteen failures were a `FileNotFoundError` for `rs-garden/SKILL.md`, `rs-preflight/SKILL.md` or `references/project-metrics.md`, and `test_rs_setup_records_thresholds_and_offers_the_action` failed on the missing `.rapid-ship/metrics.toml`. The five passes are `tests/test_kit_skills.py`: with no skill file, `USER_INVOKED` gaining two names cannot fail, and removing `disable-model-invocation: true` from `rs-garden` in the scratch export failed `test_only_the_user_invoked_kit_skills_disable_model_invocation`.

At the first build, mutations of the finished skills, each in the scratch export and each restored byte for byte, failed the test of their own part. The guardrail test failed, naming the command, for a plain `git push -u origin "garden-$DATE"` in `rs-garden` (G7), for a `gh pr create` without `./devctl as worker` in `rs-preflight` (G8) and for `git push --force origin main` in `rs-setup`'s step 10 (G2). The Terminal test failed when the `gh api` label write became `gh pr view 7`, which the hook allows. In the reference's incident metric, dropping the PR filter, dropping the span's start check and dropping the `\r` allowance each failed an incident test, and a wrong label failed with the recorded owner's 404. A TOML example with `source = "issue"` failed `test_the_settings_examples_load` with the loader's own `use "issues" or "deployments"`.

At the first build, the whole suite found a defect that the focused tests could not. The first full run gave `3 failed, 4343 passed in 496.52s`. In a new project, the `format` step runs `ruff format --check` over the Markdown that the Kit vendors, at ruff's default of 88 columns, and the reference's Python fence was stable at this repository's 100 and not at 88. That failed `test_new_project_passes_devctl_check[python]`, `test_a_new_project_fails_the_dead_code_step_on_unused_code_and_a_dependency` and `test_the_python_skeleton_passes_its_own_checks`. The fence now needs no wrapping at 88 and is stable at both widths, and `test_the_incident_metric_example_is_formatted_at_each_line_length` holds it to 88 and 100, failing at 88 on the old fence. The three tests then passed alone, and the repair went into the commit of the file it repairs.

Run against the skills of `024a1d8`, the final test file fails 14 of its 84 tests: the tests of RS38-1, RS38-2, RS38-4, RS38-6 and RS38-7, the test of the `closed_unmerged` row, which first failed on the old row with `assert 'Without Agent identity' in 'Work the owner threw away, ...'`, and the four tests of RS38-5 and the four of RS38-10, which all fail on one message, `rs-garden step 2 gives no example of $SINCE for a window.since`, because those skills give no worked example of `$SINCE` and each of the eight tests reads it before any assertion of its own, so the four of RS38-10 never reach their shallow check or their empty listing sentence. The tests of RS38-3, RS38-8, RS38-9, RS38-12, RS38-13 and RS38-14 pass against the earlier skills too: their cases are strings, and no command or fence of those skills is one that the stricter checks stop. Fifty-three self-test cases pin the checks of the command and of the fence, 41 to what they stop and 12 to what they pass.

Test first, at the second commit, in a scratch export of `e9faad8` with the new tests and no change to the skill or to the checks: `uv run pytest tests/test_kit_garden_and_preflight.py -q` gave `15 failed, 50 passed`. Eleven failures were new cases of `test_the_command_check_stops_an_unsafe_command`, each `assert False`, because the old checks found no problem in the command. The other four were `test_rs_garden_starts_the_first_pass_a_day_before_window_since` and the three cases of `test_rs_garden_reads_the_oldest_pr_whichever_second_github_dates_its_merge`. They read the `$SINCE` start from the skill's worked example, so each failed on `rs-garden step 2 gives no example of $SINCE for a window.since`. The new case of the fence test passes on `e9faad8`, whose check is right: RS38-9 is a missing pin, which the last mutation below shows. With the checks written and the skill unchanged, 4 failed and 61 passed.

Test first, at the third commit, in a scratch export of `7a01347` with the new tests and no change to the skill or to the checks: `uv run pytest tests/test_kit_garden_and_preflight.py -q` gave `12 failed, 68 passed`. Eight failures were new self-test cases, each `assert False` because the old checks found no problem in the command: four names (`git rev-list --output`, `git fetch --upload-pack`, `--force` and `-f`) and four prefixes (`--discard`, `--open`, `--open-files` and `--upload`). Two were the shallow clone cases, each `the step holds 0 commands that start with 'git rev-parse '`, and two were the empty listing cases, which passed their listing assertion and failed on the missing sentence. The new fence case passed on `7a01347`, whose closing check is right: RS38-13 is a missing pin, which the mutations below show. With the skill and the checks written, all 80 passed. A first draft of the prefix rule counted an option as named when a named one started with it, and the mutation that dropped `-O` from the table still passed all 80. `read_arguments` gives a dash inside a cluster of short options as the option `--`, a prefix of every long name, so `git grep -O'sh -c x' pattern` was stopped by it, and `git grep -e'a-b' docs`, a harmless command, was stopped wrongly. The rule now leaves out a bare `--`, one more case pins that, and dropping `-O` fails its own case. Run against the skill of `7a01347`, the final test file fails the four tests of RS38-10 and nothing else: `4 failed, 80 passed`, measured on git 2.54.0.

Test first, at the fourth commit, in a scratch export of `40e6f10` with the three new cases and no change to the table: `uv run pytest tests/test_kit_garden_and_preflight.py -q` gave `3 failed, 81 passed`. Each failure was a new case of `test_the_command_check_stops_an_unsafe_command`, with `assert False` because the old check found no problem in the command. With the table written, all 84 passed.

At the second commit, 17 mutations, 4 of the skill and 13 of the test, each in the scratch export and restored byte for byte, failed the tests of their own part and no others. In the skill, the old rule, `$SINCE` as `window.since`, failed the example test and the history test for a merge commit dated a second early with `assert ['tip', 'later'] == ['tip', 'later', 'oldest', 'extra']`, the oldest PR missing, and for the young repository; it passed the same second. The same day in place of the previous day failed the example test, and so did dropping the rule's words. Dropping `--min-parents=1` failed the young repository alone, where `git rev-parse` exited 128. In the test, a redirection check that saw nothing failed its two cases, and one that read quoted text failed the two cases that quote a `>`. Dropping each of the eight named options failed its own case, and so did dropping the `+` refspec. A `_problems` that never called `_overwrites` failed nine. The weakened line `if line.strip() not in FENCE_OPENINGS:`, which passed all 43 tests of `e9faad8`, failed the new fence case alone.

At the third commit, 46 mutations ran on the final tree, 17 of them the second commit's and 29 new, each in the scratch export and restored byte for byte, and each failed the tests of its own part and no others. In the skill, the old rule, `$SINCE` as `window.since`, failed the rule test and the history cases for a second early and for a young repository. The same day, two days, 24 hours and the dropped words failed the rule test alone, which the history cases pass. Dropping `--min-parents=1` now failed four tests: the young repository, both shallow clones and the repository with one commit. In step 1, dropping the shallow command, dropping its stop sentence, stopping on `false` and running `--is-bare-repository` each failed both shallow clone cases. In step 2, dropping the empty listing paragraph and going on after an empty listing each failed both empty listing cases. In the test, a redirection check that saw nothing and one that read quoted text each failed their two cases, a `_problems` that never called `_overwrites` failed all 17 option cases and no `+` refspec failed its case. Dropping each of the 12 named options failed its own case, and the cases of its prefixes: two for `--discard-changes` and for `--upload-pack`, and three for `--open-files-in-pager`. A check that names only the full options failed the four prefix cases. A reversed prefix direction failed those and the near miss of a longer option, an `_overwrites` that never read a prefix failed the four, and a prefix rule that counts a bare `--` failed the dash case. A clone made without `file://`, or without `--depth`, failed both shallow clone cases. In the fence reader, the closing check removed, made blind to indentation, or widened to any line that starts with a fence, each of which passed all 65 tests of `7a01347`, failed the new case alone. The never-closed check, the language check, the Terminal label, the indented opening, the two line patterns, the toggle and the recorded openings each failed their own cases. Five more mutations of the fence reader failed no test, so four boundaries have no case of their own: a tab-indented fence line, a line that starts with two backticks, a closing line of four or more backticks and a closing line with trailing space. No fence of the skills has such a line.

At the fourth commit, 48 mutations ran on the final tree, the third commit's 46 and the two that drop `--refmap` and `--stdin` from the table, each in the scratch export and restored byte for byte, and each failed the tests of its own part and no others. Dropping `--refmap` failed its case alone, and dropping `--stdin` failed its two cases. Of the third commit's 46, 45 failed the same tests as before, and a `_problems` that never called `_overwrites` failed 20 option cases, from 17, the three new ones. The five more mutations of the fence reader again failed no test.

Observed in the worktree on the fourth commit's tree:

- `./devctl doctor --settings`: exit 0; `doctor: 5 ok, 0 missing, 0 unknown`.
- `uv run pytest tests/test_kit_garden_and_preflight.py tests/test_kit_skills.py tests/test_skill_discovery.py tests/test_kit_templates.py tests/test_kit_sync.py tests/test_kit_dogfood.py tests/test_kit_contents.py tests/devctl/test_devctl_metrics_report.py tests/devctl/test_devctl_metrics_closed_unmerged.py tests/devctl/test_devctl_metrics_corrections.py -q`: exit 0; `275 passed`. The same list in the scratch export had two environmental failures, the dogfood tests that need a `.git`.
- The guardrail test reads 44 agent commands, 30 in `rs-garden`, 13 in `rs-preflight` and 1 in `rs-setup`'s step 10, and 5 Terminal commands. Its file holds 84 tests, from 81 at `40e6f10`, 65 at `7a01347` and 43 at `e9faad8`.
- `uv run pytest -q`: exit 0; `4467 passed in 707.88s (0:11:47)`, to terminal completion without partitions, through the shared slot script. It ran on the fourth commit's tree before this line was filled in, and collects 4,467 tests, from 4,464 at `40e6f10`, 4,448 at `7a01347`, 4,426 at `e9faad8` and 4,381 on `main`.
- `uv run --locked mypy`: exit 0; `Success: no issues found in 225 source files`.
- `uv run --locked vulture --min-confidence 0`: exit 0; no findings.
- `uv run --locked deptry . --no-ansi --json-output <report>`: exit 0; `Success! No dependency issues found.` on 21 files; inspected report `[]`.
- `uv run --locked lint-imports`: exit 0; `Contracts: 3 kept, 0 broken.`
- `uv run rapid-ship sync --in-place`: exit 0; `Kit is current; nothing to sync.` `uv run rapid-ship status --strict`: exit 0; `120 managed files unchanged.`, from 115 on `main`.
- `./devctl check --tier fast`: exit 0; `format`, `lint`, `map`, `exceptions`, `file-size`, `kit` and `vendored` passed. `git diff --check`: exit 0.
- Counted lines against `8adbe19`: 857 of 1,500 by the repository's `counted_lines`, from the `diff` step's function run alone, from 850 at `40e6f10`, 716 at `7a01347` and 560 at `e9faad8`. All of them are test lines: the skills, their vendored copies, the lock and the documents do not count. The largest changed Python file is `tests/test_kit_garden_and_preflight.py`, 855 lines, which `[map] source_roots` leaves out of the 500-line cap; no changed Python file is under `rapid_ship/`.
- No test name is lost: the 4,464 test ids of `40e6f10`, which holds every id of `7a01347`, of `e9faad8` and of `main`, are all on this tree, which has 4,467. The 3 new ones are the cases of the fourth commit.
- Privacy screen of the added lines and the commit message against the private identifier list: no matches.
- `./devctl check --tier full --base origin/main --pr-body <body-file>` and `npm --prefix website run build`: not run locally. The hosted check and Docs build on the pull request head are pending.

The fifth and sixth commits change only this record. Run on git 2.54.0, a fixed-string `git grep` for the plan's file name and for `docs/superpowers` in `tests`, `tools`, `rapid_ship` and `scripts` found no test, check step or script that names the file. The name is in no line there. `docs/superpowers` is in two: a link to another plan in `rapid_ship/AGENTS.md`, and the name of another plan in `tests/test_gitleaks_settings.py`. The documentation site reads the file through its `docs/**/*.md` glob, and the Workers of the fifth and sixth commits ran no site build. `./devctl check --tier fast`, `uv run rapid-ship status --strict` and `git diff --check` passed again on the fifth commit's tree and again on the sixth commit's tree, each time on git 2.54.0.

Plan statements that `main` made false, corrected in the first commit. The file-overlap row for `hook_protocols.HookSettings` and Task 13's test paragraph named a six-field `HookSettings` (`reviewer_app_slug`, `every_pr`, `unit_tests`) that PRO-166 was to add. PRO-166 put the Mode and the unit-test patterns into the merge guard's own settings, which it reads from the pull request's base branch, so `HookSettings` holds `agent_identity`, `protected`, `repository` and `protected_edits`, and `decide` runs only the shell and edit rules. Task 13's test builds `HookSettings(agent_identity=True, protected=(), repository="o/r")` with `ToolCall(shell=command, edits=(), cwd=tmp_path)` and `LocalBranches(default=frozenset({"main"}), current="garden")`, and the plan's snippet and field list now say so. Task 13's Documents list also named the root `AGENTS.md`, Spec 3's status line and the index; this PR leaves them to PR 3.9's documents pass.

Decisions to review:

- `rs-garden` is written for a pass that cannot ask a question. Where Spec 3 leaves a case open, it takes the safe action. With several reachable trackers and none named, it leaves the entries `open` and puts the task drafts in the PR body. A `garden-<date>` branch that exists stops the pass. A failed read stops it, because the pass would otherwise move `through` past a PR it never read.
- Step 4 widens the incident window until `window.since` is no later than the start of the cursor's `date`, where Spec 3 says "on or before" the date. A span that starts later that day would miss that day's earlier incidents.
- `rs-setup` step 10 leaves the first `./devctl metrics` run to `rs-preflight`. That command validates `metrics.toml` and reads GitHub, and with Agent identity on and no agent PR yet it walks the whole history.
- Neither skill runs a GraphQL read. The skills use REST reads, which suffice. When they were written, the hook read `gh api -f` as a write, so a GraphQL read, which sends its query in a field, counted as one. Since PR 92, merged as `427ded7`, the hook reads a call that sends one inline document of queries alone as a read. The decision stands and its reason changes.
- Step 5 of `rs-garden` reads untracked files with `git grep --untracked`, where staging the entries after steps 3 and 4 would also show them. The flag is right whatever is staged and leaves no half-staged tree when a pass stops early. Step 3's grep of `source` lines stays tracked-only: it skips the URLs of earlier passes, and several Corrections of one pass can share a review URL.
- Step 1 of `rs-preflight` stops on a `devctl:` error with no items, where running `doctor --settings` first would also exit 2 on an unknown wiring item, which step 7 reports as a finding.
- The first pass starts at 00:00:00Z of the previous UTC day, as the review proposed, where a margin of seconds would do for the skew seen: the day costs a first pass at most the PRs of a day or two before the window, which step 3 reads like the others, and the skill need not guess GitHub's skew. The skill gives the rule in words with one worked example. One test checks that example against the rule. The history test runs the listing from it for that one `window.since`, so a wrong example fails the first test, and the second fails only for a start later than the oldest PR's merge. The skill uses no shell date arithmetic, because GNU and BSD `date` differ.
- The date-based start has one limit left. `git log --since` compares committer dates and stops at the first commit dated before `$SINCE`, which is between 24 and 48 hours before `window.since`, depending on its time of day. A first-parent commit dated before `$SINCE` still ends the listing early, and step 3 reads no PR from that commit back. A merge made locally and pushed later, or a fast-forward push, can give a commit that old, if GitHub dates such a merge at the push, which no run here read. Run here, a commit that stands for the oldest PR's merge was read when dated 25 hours before `window.since`, and when dated two days before it left the listing at `tip, later`, `$THROUGH` became that commit and its PR went unread. The Kit's own flow, a squash merge that GitHub makes, is dated by GitHub, so it is covered. No test builds that history, and the first live pass is where it would show.
- The listing leaves out each commit that has no parent in the clone, with `--min-parents=1`, which the review did not name. Without it, the first pass of a young repository stopped at `git rev-parse "$SHA^"`, because the first commit of the repository has no parent. A PR's merge commit always has a parent, so that commit is no PR and no PR goes unread. In a shallow clone the option also leaves out the clone's oldest commit, which can be a PR's merge. Step 1 therefore stops the pass when `git rev-parse --is-shallow-repository` prints `true`, and step 2 stops it on an empty listing. Step 7 audits only the files that the range changes, so files that only the first commit holds are not audited on that pass.
- Steps 3 and 4 keep their starts: the day of `window.since` for closed unmerged PRs, and `window.since` for incident records. Both are the start of the metric's own span, and the extra day reaches only merged PRs. An incident dated before `window.since`, for a PR that only the extra day reaches, is not read.
- The test's option table is a list of examples. One pass read the `-h` text of each git subcommand that `FORMS` allows, `status`, `fetch`, `show`, `rev-list`, `log`, `rev-parse`, `switch`, `grep`, `diff`, `add` and `commit`, and the manual of `git fetch`. The table names `--output` of `git diff`, `git log`, `git show` and `git rev-list`; `-O` and `--open-files-in-pager` of `git grep`; `--discard-changes`, `--force` and `-f` of `git switch`; and `--force`, `-f`, `--refmap`, `--stdin` and `--upload-pack` of `git fetch`. That pass did not find every option that writes a named file, runs a named program or throws away local changes or commits, and this record no longer says that it did: a re-review found `--refmap` and `--stdin`, which take a forced refspec in an attached option value or on standard input, where the `+` rule does not read it, and the fourth commit names them. Among the options that the table lacks are `--prune-tags` (`-P`), `--update-head-ok` (`-u`), `--depth`, `--shallow-since` and `--shallow-exclude` of `git fetch`; `--merge` of `git switch`; `--edit` (`-e`) of `git add`; `--amend`, `--edit` (`-e`) and `--gpg-sign` (`-S`) of `git commit`; `--show-signature` of `git log` and `git show`; and `--ext-diff` and `--textconv` of `git diff`, `git log` and `git show`, and `--textconv` of `git grep`. The check also reads a long option as named when a named one starts with it, as git reads `--discard` for `--discard-changes`, and a `+` refspec of `git fetch`. Every other option goes unchecked, and so does a `>` that quotation hides. The comments on `FORMS` and on the table say that the table lists examples and that every other option is unchecked. `ARCHITECTURE.md` and the guide say that an option the test does not name goes unchecked, and they name the prefix. A form that allowed more would need its own check.

Statements that depend on PR 3.5b, which this base holds: `rs-preflight`'s table rows for `closed_unmerged` and `corrections`, and its three mentions of the PRs not gardened yet, which the first commit rechecked against `closed_unmerged.py`, `corrections.py`, `report.py`, `command.py` and `docs/corrections/README.md` on this base.

Not covered: the skills in a Session, which Task 14 runs. Also unrun against the real tools: every `gh` flag and `--jq` filter in the skills, which follow `gh`'s documented options and devctl's own reads; the hook inside each Harness, which `decide` stands for; a live `./devctl metrics --json`, because the statements about the two metrics were checked against the code and its recorded fakes; and GitHub's own dating of merges, which no run here read: the history test builds the one-second difference in a scratch repository, and the nine `merged_at` values are the review's record. A first pass in a real shallow checkout, such as a scheduled CI run, did not run either: the shallow tests use `file://` clones of a scratch repository.

### 3.9

**The documents pass.** This is PR 3.9 without the pages. It checked the statements of Spec 3, this plan, its index and four guides that PRs 3.1 to 3.8 left stale or incomplete against `main` at `7a2cc3f`, and it changed the ones that a check showed to be wrong or incomplete. Its commits on `7a2cc3f` are `b33e9e8` (Spec 3), `8d1f4fe` (this plan and its index), `10b7519` (the root guide, ARCHITECTURE.md, the tools guide and the tests guide), `2cea0b0` (two sentences of the 3.7a and 3.7c records and one of ARCHITECTURE.md, which a second read of the added lines found imprecise) and `2906f21` (the commit that added this record). `main` was `a822854cf478a9a966cdf7bfac307740ec791ace`, which holds #95, when `4dda344` merged it. `a9d6c71` corrects the findings of the independent review of record and makes the statements of remaining work true whichever of PR 3.7b and this work lands first. The commit that updates this record adds the section on those findings, the rows that `4dda344` and `a9d6c71` changed and their observations. Every observation of these commits ran on git 2.54.0 (Apple Git-157) on 2026-12-01. No observation of them used a `gh` command or a GitHub API request, so each statement about GitHub rests on the code and the recorded tests of `main`.

Commands, each with its exit code and its summary line:

- `./devctl doctor --settings`: exit 0; `doctor: 5 ok, 0 missing, 0 unknown`.
- On `7a2cc3f`: `uv run pytest tests/test_kit_garden_and_preflight.py -q`: exit 0; `84 passed in 16.51s`. `uv run rapid-ship status --strict`: exit 0; `120 managed files unchanged.`
- On `10b7519`: `uv run rapid-ship status --strict`: exit 0; `120 managed files unchanged.` `./devctl check --tier fast`: exit 0; `format`, `lint`, `map`, `exceptions`, `file-size`, `kit` and `vendored` passed. `git diff --check 7a2cc3f 10b7519`: exit 0.
- On `10b7519`, through the shared slot script, the site build: `npm --prefix website ci --no-audit --no-fund` and `npm --prefix website run build`: exit 0 for each; `[SUCCESS] Generated static files in "build".`
- On `10b7519`, through the shared slot script: `./devctl check`: exit 0; `format`, `lint`, `map`, `exceptions`, `file-size`, `kit`, `types`, `contracts`, `dead-code`, `tests`, `audit`, `secrets`, `workflows`, `diff`, `vendored`, `distribution` and `python-3.12` passed, and `evidence` was not applicable because the run was outside a pull request. The `diff` step printed `diff cap: 0 of 1,500 counted lines`.
- On `2cea0b0`: `uv run rapid-ship status --strict`: exit 0; `120 managed files unchanged.` `./devctl check --tier fast`: exit 0; `format`, `lint`, `map`, `exceptions`, `file-size`, `kit` and `vendored` passed. `git diff --check 7a2cc3f 2cea0b0`: exit 0.
- On `2cea0b0`, through the shared slot script, the site build again: exit 0 for each of the two commands; `[SUCCESS] Generated static files in "build".`
- On `2cea0b0`: the `gitleaks git` command of the `secrets` step, run by hand over `7a2cc3f..HEAD` with gitleaks 8.30.1: exit 0; `4 commits scanned` and `no leaks found`.
- The `diff` step's `counted_lines` against `7a2cc3f`, run alone on `2cea0b0` with that tree's devctl: 0; the step printed `diff cap: 0 of 1,500 counted lines`.
- The private identifier screen of the lines that `7a2cc3f..2cea0b0` adds and of the messages of its commits, run on CPython 3.15.2: no match in 34 added lines and 4 commit messages.
- On `4dda344`, the merge of `main` at `a822854`: its tree is `6f3b7da12985d6bf931ae60c820e5e662b9ccb0f`, and `git diff --name-only 2906f21 4dda344` lists the 13 files that #95 changed and no other. The 154 lines that the pass added or removed in the seven owned paths are the same against `a822854` as against `7a2cc3f`. `uv run rapid-ship status --strict`: exit 0; `120 managed files unchanged.` `./devctl check --tier fast`: exit 0; `format`, `lint`, `map`, `exceptions`, `file-size`, `kit` and `vendored` passed. `git diff --check 7a2cc3f 4dda344`: exit 0.
- On `4dda344`: `uv run pytest tests/test_kit_garden_and_preflight.py -q`: exit 0; `93 passed in 14.33s`. In a scratch export of that tree, the same file passed 93 tests as it stands and with each of the three changes of `rs-garden` that the tests guide's row names: the agent fetching the history itself in step 1, dropping the owner's fetch there, and going on after an empty listing in step 2. A control that removed `fetch-depth: 0` from the Scheduling section failed one test and passed 92.
- On `a9d6c71`: `uv run rapid-ship sync --in-place`: `Kit is current; nothing to sync.` `uv run rapid-ship status --strict`: exit 0; `120 managed files unchanged.` `./devctl check --tier fast`: exit 0; `format`, `lint`, `map`, `exceptions`, `file-size`, `kit` and `vendored` passed. `git diff --check a822854 a9d6c71`: exit 0. `uv run pytest tests/test_kit_garden_and_preflight.py -q`: exit 0; `93 passed in 2.44s`.
- On `a9d6c71`: the `gitleaks git` command of the `secrets` step, run by hand over `a822854..HEAD` with gitleaks 8.30.1: exit 0; `6 commits scanned` and `no leaks found`.
- The `diff` step's `counted_lines` against `a822854`, run alone on `a9d6c71` with that tree's devctl: 0; the step printed `diff cap: 0 of 1,500 counted lines`.
- The private identifier screen of the lines that `a822854..a9d6c71` adds and of the messages of its commits, run on CPython 3.15.2: no match in 133 added lines and 7 commit messages.

The full check was not run again after `10b7519`, so it did not run on `2cea0b0`, `2906f21`, `4dda344`, `a9d6c71` or the commit that updates this record. `2cea0b0`, `2906f21`, `a9d6c71` and the commit that updates this record change Markdown in the seven owned paths only, and `4dda344` brings in the 13 files that #95 changed, 12 of them as `a822854` holds them and Spec 3 with the lines of both; no observation of these commits read the hosted checks of #95. Of the files that name ARCHITECTURE.md, `check/map.py` reads this repository's own copy, in the `map` step that the fast tier ran on `2cea0b0`, `4dda344` and `a9d6c71`; the site configuration includes it in the site; the tests write fixture copies or read the template seeds, and the lock, `kit.toml` and the docs workflow only list it. No `.py`, `.toml`, `.json`, `.yml` or `.sh` file names this plan, Spec 3 or the index. The site configuration includes `docs/**/*.md` too, and no site build ran on `4dda344`, `a9d6c71` or the commit that updates this record.

Each item of the list, with where it stood on `7a2cc3f` and what was done to it:

| Item | Where | Verdict |
| --- | --- | --- |
| Spec 3's Status line | Spec 3, line 3 | changed; `a9d6c71` took PR 3.7b out of the list of what is not built |
| The content check's budget, its unit and its unknown items; the partial clone | Spec 3, lines 30 and 94 | changed |
| Concurrency: "A run never cancels another" | Spec 3, line 338 | changed; a run that waits in the group is written as a limit |
| The issue body: "the report's JSON in an HTML comment" | Spec 3, line 345 | changed |
| Section 10, step 1: the shallow-clone stop | Spec 3, line 482 | changed |
| Section 10, step 2: the first pass's start, its listing, the empty-listing stop, the limit of the date-based start and a PR on a second parent | Spec 3, line 483 | changed; `a9d6c71` made "The listing has two limits" the label of the two limits that follow |
| Section 10, step 4: incident records start at `window.since`; three reasons for no entry | Spec 3, line 485 | changed |
| Section 10, step 8: "the incident records that name no cause" | Spec 3, line 489 | changed: `a9d6c71` takes the clause of `rs-garden`'s step 8 on `a822854`, each incident record that got no entry, with its reason |
| Section 11, the `closed_unmerged` row | Spec 3, line 560 | changed |
| Section 17 | Spec 3, lines 679 to 685 | not done: it waits for the last Spec 3 PR |
| The index's Spec 3 text | plan index, lines 659 and 663 | changed; `a9d6c71` rewrote the State line without the names 3.7a and 3.7b, which the index's table does not define because it has one row for 3.7, and the line had left out 3.7c, merged as #91 |
| Task 11's document list, which names no root guide | this plan, lines 815 and 906 | not done: left to PR 3.7b |
| Task 12's text: the two stops | this plan, line 919 | changed |
| The 3.5a record: base, commit, managed files, counted lines | this plan, line 1160 | changed: a paragraph for `17dab13`; the 112 managed files and 1,448 counted lines hold, and the base is `66fbf1a` |
| The 3.5a record: the check "reads both" promisor keys | this plan, line 1150 | changed |
| The 3.5b record: RR-1, RR-2 and RR-3 | this plan, lines 1277, 1262 and 1233 | changed |
| The 3.5b record: refreshed in #90 | this plan, lines 1233 to 1280 | true: `8adbe19` has 115 managed files and 1,046 counted lines, as the record says |
| The 3.5c record: what Spec 3 never mentions; C6 | this plan, lines 1166 to 1229 | true: C6 and its reason are on line 1215, and Spec 3 names the budget since `b33e9e8` |
| The 3.7a record: the refreshed head | this plan, line 1451 | changed |
| The 3.7c record: the refresh onto `8adbe19`, the superseded figures | this plan, line 1477 | changed |
| The 3.7c record: the first-run comment | this plan, line 1497 | changed |
| The 3.7c record: "about 50" and "about a thousand" | this plan, line 1457 | changed: "about a thousand" is measured; "about 50" is on no line of `main`; `a9d6c71` wrote the count of restored files as about 1,150 to about 1,530 |
| The 3.8 record: O6, O15 and the four fence boundaries | this plan, lines 1571, 1578 and 1537 | true |
| The task counts | ARCHITECTURE.md, line 12, and the tools guide, line 22 | changed: the counts are gone |
| "Not built yet" | the root guide, line 9 | changed; `a9d6c71` took PR 3.7b out |
| The metrics bullet's last clause | the root guide, line 21 | not done: left to PR 3.7b |
| The requirement sentence | ARCHITECTURE.md, line 259 | changed |
| The Spec 3 bullet: what remains | ARCHITECTURE.md, line 249 | changed; `a9d6c71` took PR 3.7b out and gave the third reason for an unknown Reverts item, a merge commit with no parent in the clone |
| The paging of Closed unmerged | the tools guide, line 22 | changed |
| The cut of an unknown value's reason | the tools guide, line 24 | changed |
| A row for the skills' test file | the tests guide | changed |
| O8: the form that steps 1 to 3 of `rs-garden` keep | ARCHITECTURE.md, line 53 | changed; `rapid_ship/templates/AGENTS.md`, line 6, is not an owned path: not done |
| The prose cases of the skills' test pin phrases only | the tests guide | changed: the limit is in the tests guide's row for the skills' test file; true on `4dda344`, where the file has 93 tests |
| The Corrections row: a blobless and a treeless clone | the tests guide, line 37 | true |
| The git floor of `./devctl doctor` | `doctor_local.py`, line 47 | not done: it is code; `MINIMUM_GIT` is `(2, 31)` where the suite needs 2.34 |
| The commands of the getting-started page | `docs/getting-started.md`, lines 315 to 319 | not done: not Spec 3's |
| `rs-garden`'s Scheduling section: the full history, a PR on a second parent | `rapid_ship/templates/common/.agents/skills/rs-garden/SKILL.md`, lines 255 to 261 | not done here: the edit of a Protected Kit template landed in #95, and its Scheduling section on `a822854` holds both: the full history, with `fetch-depth: 0` for a GitHub Action, and a PR that joined the default branch only through a second parent |

The independent review of record, of `2906f21`, approved it after fixes: one important finding, F-1, and four minor ones, F-2 to F-5. `a9d6c71` corrects them, and each check below ran on `a9d6c71` unless it names another commit.

- F-1: Spec 3's Status line, the root guide's Spec 3 bullet, ARCHITECTURE.md's Spec 3 bullet and the index's State line named PR 3.7b as unbuilt, and a bullet of this record asked PR 3.7b to remove those mentions. The head of PR 3.7b, `40ac777`, changes none of those lines, so the statements would have turned false when PR 3.7b merged. `a9d6c71` names what remains without PR 3.7b in all four, and the bullet says which statements PR 3.7b changes. Checks: against `7a2cc3f`, `40ac777` changes the root guide's line 21, ARCHITECTURE.md's lines 14 and 146, `.github/AGENTS.md`'s line 5 and this plan's lines 815, 906 and 1501, and none of the lines that the four statements occupy. `git merge-tree` of `a9d6c71` and `40ac777` is clean, and on its tree the root guide, ARCHITECTURE.md, `.github/AGENTS.md`, the tools guide and the tests guide hold no "not opted", and none of the four statements names PR 3.7b. The bullet says "in a guide" because `40ac777` holds "not opted" on four lines of this plan, 802, 906, 1501 and 1514. Every other mention of 3.7b in the seven owned paths states the plan's design for PR 3.7b, what the 3.7a record observed or left uncovered, the "Pending." of its own record, or where an item stood on `7a2cc3f`, and holds whichever pull request lands first.
- F-2: Two sentences, in the 3.7a record and the 3.7c record, said that Spec 3 section 8 "still says" what the pass had changed. `a9d6c71` says what section 8 said on `7a2cc3f` and that the documents pass changed it. Check: on `4dda344`, a search of this plan for the word "still" from line 1100 on finds 24 lines. Two are those sentences, one is a bullet about step 8 that this record no longer holds, and the other 21 say what the code, the tests or the skills did in earlier commits, or quote the text that the pass wrote.
- F-3: The sentences on the old issue body said that each restored file after the first, or "from the second file on", added 42 and 56 characters, and that the body passed 65,536 characters at 1,533 and 1,150 files, with no fixture named. A probe of the body builder of `177e6cc`, run in a scratch export under devctl's own environment on CPython 3.15.2, shows that the second file adds 43 and 57 characters for paths of 26 and 40, because "file" becomes "files", and that each later file adds 42 and 56, and one more at the 10th, the 100th and the 1,000th, where the count gains a digit. It shows the crossing of 65,536 at 1,532 and 1,149 files for the repository `o/r` and at 1,531 and 1,149 for a repository name of 22 characters, and it did not reproduce 1,533 and 1,150. `a9d6c71` writes about 1,530 and about 1,150 in the three places that state them: the opening of the 3.7c record, its bullet on the body of 0, 300, 1,000 and 5,000 items, and the limit of this record on the old body, which also names the fixture.
- F-4: Step 2 of Spec 3 introduced two limits as "The start has two limits", and the second, that step 3 lists first-parent commits only, belongs to the listing. `a9d6c71` writes "The listing has two limits" and "dated before the start" where the sentence said "dated before it". Check: both limits are limits of a `git log --first-parent` listing, as `rs-garden`'s steps 2 and 3 run it on `a822854`.
- F-5: The 3.5a record's budget bullet gave 800,000,000 units and the product of the two lengths as the cost of a full ratio, and the promisor bullet beside it had a "Since PR 3.5c" clause where the budget bullet had none. `a9d6c71` adds one to the budget bullet. Check: `partial_reverts.py` on `a822854` holds `CHECK_COST = 1_000`, `CHARACTER_COST = 4` and `COMPARISON_BUDGET = 125_000_000`, and `_Metered.find_longest_match` spends `CHARACTER_COST * (ahi - alo) + scanned` before it runs the search.
- ARCHITECTURE.md's Spec 3 bullet gave two reasons for an unknown Reverts item, a comparison budget that ran out and a partial clone, where Spec 3's section 3 and the tools guide give three. `a9d6c71` adds a merge commit with no parent in the clone. Check: `reverts.py` sets `NO_PARENT`, and `partial_reverts.py` sets `PARTIAL_CLONE` and `CUT_SHORT`.
- Step 8 of Spec 3's section 10 named "the incident records that name no cause", where `rs-garden`'s step 8 lists each incident record that got no entry, with its reason, and Spec 3's step 4 gives three reasons for no entry. The pass left the line to the pull request that edits sections 9 and 10, which is #95. `a9d6c71` changes the clause to the skill's wording and separates the items of the sentence with semicolons. Step 3 of Spec 3 started the PRs closed unmerged at the `date` in `last-pass.toml`, with no first-pass case, where `rs-garden`'s step 3 adds "or on the first pass since the day of `window.since`". `a9d6c71` adds the same clause. The skill's two sentences are the same on `7a2cc3f` and `a822854`.
- Against `a822854`: the statements of the pass about the files that #95 changed were searched for in the seven owned paths, namely `rs-garden`'s steps 6 and 8 and its Scheduling section, `rs-health`'s audit and task shape, the Corrections README and the garden, contents and health test files. Only the row on the Scheduling section changed. The tests guide's row for the skills' test file and ARCHITECTURE.md's account of what the history tests require of steps 1 to 3 hold on `4dda344`: #95 adds 9 tests to the file, which has 93 where `7a2cc3f` had 84, and none pins a phrase of steps 1 to 3, which #95 does not change. The three changes of `rs-garden` that the row names pass all 93. `status --strict` reports 120 managed files on `4dda344` and on `a9d6c71`, as on `7a2cc3f`.

Measured on the commits that landed, each in a scratch clone that shares the object store, with the lock of that commit and the devctl of that tree. Each is one commit on its parent:

| PR | Landed as | Parent | Managed files in the lock | `counted_lines` against the parent |
| --- | --- | --- | --- | --- |
| #86 (3.5a) | `17dab13` | `66fbf1a` | 112 | 1,448 |
| #88 (3.7a) | `177e6cc` | `2b668ba` | 113 | 1,402 |
| #90 (3.5b) | `8adbe19` | `bcab944` | 115 | 1,046 |
| #91 (3.7c) | `cb208f2` | `8adbe19` | 115 | 341 |

On `cb208f2`, `pytest --collect-only` finds 4,397 tests, mypy checks 224 source files and the post module has 54 tests. The managed files are counted as the lock's `kind = "managed"` entries, which equal the 120 that `status --strict` reports on `7a2cc3f`. #89 changed two lines of the root guide only, so the parent of #90 is `bcab944` where its record names the review base `177e6cc`.

Limits that the pass and `a9d6c71` reproduced, in scratch repositories and a scratch export:

- A PR on a second parent. In a history whose tip is the merge of a diverged local branch, with two PR commits on its second parent, `git log --first-parent --format=%s "$THROUGH..$TIP"`, the listing of step 3, shows the merge and the local commit and neither PR, and `git log --no-merges` over the same range shows both.
- The date-based start. With `$SINCE` at `2026-11-07T00:00:00Z`, the one of step 2's worked example, a history whose oldest PR commit is dated `2026-11-06T23:59:59Z` gives a listing of step 2 that holds the later PR alone, so `$THROUGH` is the oldest PR's commit and step 3 reads no PR from it back. With that commit dated `2026-11-07T00:00:00Z`, the listing holds it.
- The prose cases. Three changes of `rs-garden` in a scratch export keep `tests/test_kit_garden_and_preflight.py` passing, with every test of the file passing each time: step 1 tells the agent to run `git fetch --unshallow` and go on; step 1 drops the owner's fetch; step 2 goes on with `$TIP` as `$THROUGH` after an empty listing. Each keeps the phrases that the tests pin.
- The first-run comment. With the post code of `cb208f2`, a Corrections metric with a threshold gives a status-change line when its status is unknown or breached, and none when it is ok or has no threshold.
- The old body. With the body builder of `177e6cc`, the second restored file adds the length of its path plus 17 characters to the issue body, because "file" becomes "files". Each later file adds the length plus 16, and one more where the count of files gains a digit. A counted partial revert with no section therefore passed 65,536 characters at about 1,530 restored files with paths of 26 characters and at about 1,150 with paths of 40. The exact counts depend on the rest of the body. In a report with Agent identity, no window and one Reverts metric that holds that one revert, with a 40-character commit and a 40-character tip on `main`, they were 1,532 and 1,149 for the repository `o/r`, and 1,531 and 1,149 for a repository name of 22 characters.

Decisions to review:

- ARCHITECTURE.md and the tools guide lose their task counts instead of gaining new ones, because the counts of Tasks 5 to 9 went stale with PRs 3.7a and 3.8, which built Tasks 10 to 13. What remains is named once, in ARCHITECTURE.md's Spec 3 bullet.
- Spec 3's section 8 says that GitHub "may still cancel" a run that waits in the group, and that no trial has observed it. The guides say only that the group never cancels a run in progress, and no run of the pass shows what GitHub does with a run that waits.
- The 3.7c record's paragraph on the refresh onto `8adbe19` gives what `main` shows, the parent, the counts and the figures that supersede the ones at `61897b2`. The conflicts of that refresh are not on `main`.

Left to other pull requests:

- PR 3.7b, which opts this repository in to the Action, changes every statement in a guide that says this repository has not opted in: the root guide's metrics bullet, `.github/AGENTS.md`, line 5, and ARCHITECTURE.md, lines 14 and 146. It also names the root guide in Task 11's document list. None of the four statements of remaining work that the documents pass wrote names PR 3.7b: Spec 3's Status line, the root guide's Spec 3 bullet, ARCHITECTURE.md's Spec 3 bullet and the index's State line.
- `rapid_ship/templates/AGENTS.md`, line 6, describes the same test as ARCHITECTURE.md, line 53, and needs the same sentence on the form of steps 1 to 3.

Not covered: whether any page or guide beyond the items matches the code, because no page prose was compared with the code beyond the items; how GitHub treats a run that waits in a concurrency group and how it dates a merge that is pushed later, which no run of the pass read, so Spec 3 states both as limits; the tests, the mypy files and the whole-suite passes of `17dab13` and `177e6cc`, which were not measured again; the conflicts that the refresh of PR 3.7c onto `8adbe19` resolved, which a squash merge keeps off `main`; and the hosted checks, the scoped re-review of `4dda344`, `a9d6c71` and the commit that updates this record, and the Reviewer App's approval of the pull request.

**The pages pass.** This is the rest of PR 3.9. The documents pass and Task 15's integration tests, which PR #101 merged as `3409524`, are its other parts. The pass writes the eight pages of Task 16: two concept pages, three guides and three references. They are `docs/concepts/metrics.md`, `docs/concepts/corrections-and-gardening.md`, `docs/guides/read-your-metrics.md`, `docs/guides/run-a-gardening-pass.md`, `docs/guides/prepare-for-flight.md`, `docs/reference/devctl-metrics.md`, `docs/reference/metrics-toml.md` and `docs/reference/corrections-ledger.md`. It links the pages to each other and lists them in `docs/AGENTS.md`. It says in the root guide, README.md, ARCHITECTURE.md, Spec 3's Status line and the plan index that Spec 3 is built. It changes no code, no seeded file, no setting and no permission, and `.rapid-ship/kit.lock` is untouched. The base is `e7cb455`, which is `main` with the live trial's record. On that base, `a1a3ec3`, `042fd20`, `8e7e9b1`, `6483dc3` and `7ea3649` write the reference and concept pages. `27587a9`, `a1f0c68`, `27e0cda`, `74f10e4`, `7d1efb9` and `ce5c8b8` write the guides, link the pages, list them in `docs/AGENTS.md` and mark Spec 3 built. `51d98e6` and `87e599d` correct four statements. `ac5eb9c`, `4cbb002`, `c035fbb`, `2f2dccb`, `65c5ea9`, `9d82665` and `3fe20fe` fix the findings of the independent review of `ce5c8b8`, which follows. `98b8a45` adds this record. `a4064f9`, `b903652`, `8f8f9a8` and `cc42d2c` fix four findings of the independent review of `98b8a45`, which comes after the review of `ce5c8b8`. The commit that brings this record up to date fixes two more. Every observation of these commits ran on git 2.54.0 (Apple Git-157). None used a `gh` command or a GitHub API request. Each statement about GitHub rests on the trial record, the code and the recorded tests.

Commands, each with its exit code and its summary line:

- `./devctl doctor --settings`: exit 0; `doctor: 5 ok, 0 missing, 0 unknown`.
- On `ce5c8b8`: `./devctl check --tier fast`: exit 0; `format`, `lint`, `map`, `exceptions`, `file-size`, `kit` and `vendored` passed. `uv run rapid-ship status --strict`: exit 0; `121 managed files unchanged.` `git diff --check e7cb455 ce5c8b8`: exit 0.
- On `ce5c8b8`, the site build: `npm --prefix website ci --no-audit --no-fund` and `npm --prefix website run build`: exit 0 for each; `[SUCCESS] Generated static files in "build".`
- On `ce5c8b8`: `./devctl check`: exit 0. Passed: `format`, `lint`, `map`, `exceptions`, `file-size`, `kit`, `types`, `contracts`, `dead-code`, `tests`, `audit`, `secrets`, `workflows`, `diff`, `vendored`, `distribution` and `python-3.12`. `evidence` was not applicable because the run was outside a pull request. The whole suite ran in its `tests` step. The `diff` step printed `diff cap: 0 of 1,500 counted lines`.
- On `ce5c8b8`: the `gitleaks git` command of the `secrets` step, run by hand over `e7cb455..ce5c8b8` with gitleaks 8.30.1: exit 0; `11 commits scanned` and `no leaks found`.
- The `diff` step's `counted_lines` against `e7cb455`, run alone on `ce5c8b8` with that tree's devctl: 0. The step printed `diff cap: 0 of 1,500 counted lines` and listed `AGENTS.md` and `docs/AGENTS.md` as protected.
- The private identifier screen of the range `e7cb455..ce5c8b8`, its branch name and every commit message, run on CPython 3.15.2: no finding in 11 commits.
- The page checker over the eight pages on `ce5c8b8`: 0 errors and 0 warnings; words per page: `docs/concepts/metrics.md` 871, `docs/concepts/corrections-and-gardening.md` 890, `docs/guides/read-your-metrics.md` 1,477, `docs/guides/run-a-gardening-pass.md` 1,464, `docs/guides/prepare-for-flight.md` 1,268, `docs/reference/devctl-metrics.md` 1,995, `docs/reference/metrics-toml.md` 1,522 and `docs/reference/corrections-ledger.md` 1,739. PR 7.4's page rules (`website/page-rules.js`, read from its branch and not on `main`) report all eight pages ok on `ce5c8b8`.
- On `cc42d2c`: `./devctl check --tier fast`: exit 0; `format`, `lint`, `map`, `exceptions`, `file-size`, `kit` and `vendored` passed. `uv run rapid-ship status --strict`: exit 0; `121 managed files unchanged.` `git diff --check ce5c8b8 cc42d2c`: exit 0. `uv run rapid-ship sync --in-place`: exit 0; `Kit is current; nothing to sync.`, and `git status --short` printed nothing. The page checker over the eight pages: 0 errors and 0 warnings; words per page, with the figure on `ce5c8b8` in parentheses: `docs/concepts/metrics.md` 871 (871), `docs/concepts/corrections-and-gardening.md` 891 (890), `docs/guides/read-your-metrics.md` 1,500 (1,477), `docs/guides/run-a-gardening-pass.md` 1,497 (1,464), `docs/guides/prepare-for-flight.md` 1,318 (1,268), `docs/reference/devctl-metrics.md` 1,986 (1,995), `docs/reference/metrics-toml.md` 1,524 (1,522) and `docs/reference/corrections-ledger.md` 1,802 (1,739).
- On `98b8a45`: `./devctl check`: exit 0. Passed: `format`, `lint`, `map`, `exceptions`, `file-size`, `kit`, `types`, `contracts`, `dead-code`, `tests`, `audit`, `secrets`, `workflows`, `diff`, `vendored`, `distribution` and `python-3.12`. `evidence` was not applicable because the run was outside a pull request. The whole suite ran in its `tests` step. The `diff` step printed `diff cap: 0 of 1,500 counted lines`.
- On `98b8a45`, the site build: `npm --prefix website ci --no-audit --no-fund` and `npm --prefix website run build`: exit 0 for each; `[SUCCESS] Generated static files in "build".`
- The private identifier screen of the range `e7cb455..98b8a45`, its branch name and every commit message, run on CPython 3.15.2: no finding in 21 commits.

The full check and the site build ran again on `98b8a45`, and this record holds no run of either after it. `a4064f9` changes `docs/guides/prepare-for-flight.md`, `b903652` changes `docs/reference/devctl-metrics.md`, `8f8f9a8` changes `README.md` and `cc42d2c` changes `docs/guides/read-your-metrics.md`. The site build includes all four files. The commit that brings this record up to date changes this plan only, which the site build includes too. The pull request holds the runs on the final head.

Each status document and what was left, with the lines as they stand on `ce5c8b8`:

| Item | Where | Verdict |
| --- | --- | --- |
| The root guide's paragraph and its Not built yet list | `AGENTS.md`, lines 5 and 7 | changed; the Spec 3 bullet is out of the list |
| README.md's two sentences on Spec 3, and a sentence of its Dog-fooding paragraph | `README.md`, lines 17, 23 and 25 | changed; `8f8f9a8` moved the owner-step clause of line 23 into line 25, without the repository names |
| The sentence that said the remaining parts of Spec 3 are designed | `ARCHITECTURE.md`, line 21 | changed |
| The Spec 3 bullet of the Designed, not built section | `ARCHITECTURE.md`, lines 221 to 225 | changed; it moved into its own section, without its last sentence |
| Spec 3's Status line | Spec 3, line 3 | changed |
| The plan index's State line, Goal and sentence on what 3.9 waits for | plan index, lines 661, 663 and 679 | changed; `87e599d` corrects line 679 |
| The listing of the eight pages | `docs/AGENTS.md`, lines 19 to 27 | changed |
| Task 15's step 1, whose wording on `status` and `sync` differed from the code | this plan, line 993 | changed in `87e599d` |
| The row of PR 3.9 in the index's table | plan index, line 675 | not done: the row states no status |
| The sidebar | `website/sidebars.js` | not done: PR 7.4 owns it |
| The quotation of an old Spec 3 sentence in the plan for doctor and Agent identity | that plan, lines 5946 and 5952 | not done: it quotes the text that the plan replaced |
| Task 14's step 7 | this plan, line 981 | not done: an owner step that no record shows as run |
| The loader's missing-file message | `tools/devctl/devctl/metrics/settings.py`, line 313 | not done: see Left to other pull requests |

Where Spec 3 and the code differ, the pages document the code, and Spec 3's text is unchanged:

- `./devctl metrics --json` and `--post` exclude each other. Spec 3's synopsis shows `[--json] [--post]`.
- The text report prints the count of unknown parts only, as `0, 2 unknown`. Spec 3's example names the PRs, as `0, 2 unknown (#240, #262)`, and the JSON `items` name them.
- The loader has no default for `window`, so a file without it fails with exit 2. Spec 3 says that `window` is 30 by default, and the seeded file holds `window = 30`.
- The scan for `not_fetched` pages through every closed PR of the default branch, not only the window's. Spec 3's estimate of about 200 requests counts the commits walked and the window's PRs.
- The loader of `metrics.toml` rejects four cases that Spec 3's list of problems omits. It rejects a field that the source does not read and an `id` that a code metric already defines. It also rejects a value of the wrong type and a missing file.
- A ledger entry's `task` accepts any non-empty text. Spec 3 describes it as the URL of the proposed task.
- devctl does not check the file name `<date>-<category>-<n>.md` that Spec 3 and the seeded README give for an entry. Any `.md` file below `docs/corrections/` other than `README.md` counts.
- The `missing` message of the `metrics.toml` loader tells the reader to run `rapid-ship sync`, as Spec 3 says for a new seed. For a project whose lock lists the seed, `sync` writes nothing and `--revert` refuses the file.

The independent review of `ce5c8b8` approved it after fixes: three important findings, RF-1 to RF-3, and fourteen minor ones, RF-4 to RF-17. `ac5eb9c`, `4cbb002`, `c035fbb`, `2f2dccb`, `65c5ea9`, `9d82665` and `3fe20fe` correct them, except RF-3, which needs no change. Each check below ran on `ce5c8b8` or on `cc42d2c`, as its bullet says.

- RF-1: the lists of messages of `devctl metrics` and of its post were incomplete. The advice for a refused write fitted one of its four cases. `4cbb002` moves both lists into fenced blocks, adds every missing message and gives each of the four refusals its own tail. Check, on `cc42d2c`: `git grep -n -e 'MetricsError(' -e 'GitHubError(' -- tools/devctl/devctl/metrics tools/devctl/devctl/ledger.py` finds 23 lines. Two are class definitions, 20 are raise statements and one is a returned error. The grep does not find the messages of `MetricsSettingsError`, `RepoError`, the argument parser or the ledger reader. The check of the pages therefore read every string with a space, outside docstrings, in `tools/devctl/devctl/metrics/`, `tools/devctl/devctl/ledger.py` and `tools/devctl/devctl/repo.py`. No count of messages is given, because no rule for counting them was recorded. Each of those messages that ends `devctl metrics` or its post with exit 2 is on `docs/reference/devctl-metrics.md`, `docs/reference/metrics-toml.md` or `docs/reference/corrections-ledger.md`, except three. `window unavailable; rerun devctl metrics` is on no page, and `command.py` raises it only when the oldest PR of a window has no merge time. `metrics.toml: expected a table` is on no page, and `load_metrics` raises it when the parsed file is not a table. No test or run produced either of those two. The texts of the problems of a bad `devctl_project.metrics()` are on no page; the reference gives them as `<problem>`.
- RF-2: the line for a full window gave an example that no run printed, and 30 merged PRs cannot lie in #3 to #26. `ac5eb9c` gives the format as `report.py` builds it, with placeholders, and says that no recorded report had a full window. Check, on `ce5c8b8`: the recorded context lines read `20 of 30 merged agent PRs`, `22 of 30 merged PRs` and `no merged agent PRs yet`.
- RF-3: the status documents say that the integration tests are built. `ce5c8b8` did not hold them, because PR #101 merged them as `3409524` after the branch was made. The statements hold once `main` is merged into the branch, which happens before the pull request lands. No commit changes them.
- RF-4 to RF-17, by commit:
  - `ac5eb9c`, the metrics reference: an unknown reason is cut after 500 characters and ends with `...` (RF-4). The post comments only when a status changed (RF-5).
  - `c035fbb`, the metrics guide: devctl writes a blank line and `-` markers that the record's print lacks (RF-6). The closed issue is read from the code, not observed (RF-7).
  - `2f2dccb`, the gardening guide: Session replaces run (RF-17). The page names what PR #95 changed (RF-12). The Session wrote three where the record lists five, and auto mode for `claude -p` is not known (RF-13). Rules for step 1's commands take a pass past step 1 only (RF-8).
  - `65c5ea9`, the concept page: `read-only` is dropped (RF-9). The agent played the owner (RF-11). A clause each repeats RF-12 and RF-8.
  - `9d82665`, the Prepare for Flight guide: the agent's note gives the commented-out Protected paths as the reason for the unasked edit. The second reason stays unchecked (RF-10).
  - `3fe20fe`, the ledger reference: devctl does not restrict the status of an added entry (RF-14). The merge guard's message differs by Mode (RF-15). `prevented_by` items resolve only under `implemented` (RF-16).

The independent review of `98b8a45` approved it after fixes. It found no blocking or important finding and seven small ones, F-1 to F-7: six minor and one nit. `a4064f9`, `b903652`, `8f8f9a8` and `cc42d2c` correct four of them. The commit that brings this record up to date corrects two. One is declined.

- F-1: the Prepare for Flight guide wrote an observation of the trial as a rule of the skill. `a4064f9` attributes the decisions to the trial.
- F-2: statements of this record named commits by their position and went stale once a commit followed. The commit that brings this record up to date names each commit.
- F-3: two figures of the RF-1 entry did not hold: the count of raise sites and the count of messages. The commit that brings this record up to date gives what the grep finds and states no count.
- F-4: the corrections part of the report had no format on the metrics reference. `b903652` gives it.
- F-5: README.md named `hello-rapid-ship`, the owner's sample repository, outside its Dog-fooding paragraph. `8f8f9a8` moves the clause into that paragraph and names no repository.
- F-6: Spec 1's Status line still says that part of Spec 3 is unbuilt. Declined: it lies outside this change, and a later documentation pull request updates it.
- F-7: the sentence that introduces the recorded comment in the metrics guide said more than its block showed. `cc42d2c` says that the guide sets the recorded comment out as lines.

Task 15's tests. PR #101 merged as `3409524` on 2026-12-10. It extends `test_new_project_passes_devctl_check` and `test_a_python_backend_and_a_typescript_frontend_pass_devctl_check`. It adds `test_init_seeds_the_metrics_and_ledger_files_for_each_stack`, over `python`, `agnostic`, `typescript` and `python=backend` with `typescript=frontend`, and `test_sync_adds_the_new_seeds_keeps_gate_toml_and_lists_the_changed_guides`. All four are in `tests/devctl/test_devctl_check_integration.py`, and `tests/AGENTS.md` gains one row. The pass copies the evidence of PR #101 and did not run it again. At its reviewed head `0949f73`, in a clean worktree, `./devctl check` passed with 17 steps, and `evidence` does not apply outside a pull request. `./devctl check --tier fast` passed with 7 steps. `uv run rapid-ship status --strict` reported 121 managed files unchanged, and `git diff --check` printed nothing. The four test functions run alone passed (4, 1, 3 and 1 tests). The `diff` step run alone passed with 209 of 1,500 counted lines. Six regressions, each applied alone to a scratch copy, each failed the matching test: sync that stopped listing the changed guides, sync that stopped recording their new templates in the lock, sync that stopped adding a seed, status that never reported `template updated`, a root guide template without its Session Rule, and a ledger README template that was gone. Not covered: a sync from a released older Kit. The older Kit is generated from the current templates, so it differs from a real one by one blank separator line in `AGENTS.md` and `docs/AGENTS.md`. Also not covered: Node.js majors other than 24; the three tests of the module that PR #101 leaves unchanged, which ran only inside the full check; and regressions of init and sync other than those six. The plan's wording of step 1 differed from the code, and `87e599d` corrects it.

Decisions to review:

- The pages say that the unattended refusals were observed, and that their cause is the TypeScript trial's reading of Claude Code's documentation, not a test. They say that the Kit seeds no allow rules, which the trial record recommends.
- The status documents say that the integration tests are built, and that step 7 is an owner step that no record shows as run. The first statement holds on the branch only once `main` is merged into it.
- ARCHITECTURE.md's Spec 3 bullet moved into its own section with every sentence unchanged except the last, which listed what was not built and was dropped. The section's first paragraph says what is built and what remains.
- The deleted-seed example documents the mismatch between a message and the code, and changes neither.
- Cut for the word limit of `docs/guides/read-your-metrics.md`: the sentence on which copy of `metrics.toml` is read; the sentence on a shallow or partial clone and a spent rate limit; `A window with few PRs makes every number noisy.`; and words of `Its window held 20 of the 30 PRs allowed, so it was never full` and `exit 2 means that devctl could not build the report`.
- Cut for the word limit of `docs/reference/devctl-metrics.md`: `It cannot combine with --post.` and `A threshold is an upper limit.`
- Cut for the word limit of `docs/guides/run-a-gardening-pass.md`: `Your clone is clean and holds the full history.`; `It starts no work on a task.`; the reason that a shallow clone's oldest commit has no parent; `Its acceptance criteria include a run that shows the prevention catching the mistake.`; the Next bullet on the `corrections` row; and words of other Next bullets.
- Cut for the word limit of `docs/concepts/corrections-and-gardening.md`: the copy of step 1's command block; `of the same day`; and `The Kit's seeded Claude Code settings hold hooks and`.

Left to other pull requests:

- Plan 7's PR 7.4 installs the page templates in `docs/AGENTS.md` and lists the eight pages in the sidebar. It merges `main` after this pull request and fixes any failure of its page rules. It links the pages that the eight pages name in plain text, such as the Modes concept page.
- A change to the code or the message for a deleted seed: the owner decides, and none was made.
- The default refusal message of `--post` tells the reader to rerun, although a rerun cannot post a status-change comment that a refused write left out. The code is `_refusal` in `tools/devctl/devctl/metrics/post.py`. The owner decides, and none was made.
- The plan for doctor and Agent identity quotes an old sentence of ARCHITECTURE.md about Spec 3, at lines 5946 and 5952. It quotes the text that the plan replaced, so it stays.

Not covered: whether each page's prose matches the code beyond its recorded examples. No live Codex or agy run exists, and the trial ran one scratch repository with an agent as the owner. The incident label on the trial's #27 and the Action token's permissions rest on an agent's notes. No recorded read-back or log line shows either. No run showed the metrics issue's title, `rapid-ship metrics`, or that closing the issue stops nothing and the next run opens a new one. Both come from the code and the reference. No scheduled run of the metrics Action was observed. The trial record does not name the model of three Sessions, G15.1, G15.2 and GA.1. The trial ran `rs-garden` as it stood on `7a2cc3f`, and `a822854` changed it afterwards; `rs-preflight` has not changed since `7a2cc3f`. The pages give no allow-rule syntax, and the cause of the refusals was not tested. The advice to restore a deleted seed from Git history was not run. The hosted checks and the Reviewer App's approval are pending, and the site's sidebar does not list the pages.

Pending: Task 14's step 7, the dog-food runs on this repository and on hello-rapid-ship, an owner step that no record shows as run. Plan 7's PR 7.4, which lands after this pull request, installs the page templates and the sidebar.
