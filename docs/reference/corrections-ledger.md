---
title: Corrections ledger
sidebar_position: 11
status: built
status_detail: Spec 3
---

# Corrections ledger

The Corrections ledger is the directory `docs/corrections/`. It holds one Markdown file for each Correction, a `README.md` that states the format, and `last-pass.toml`, the gardening cursor ([Spec 3, section 9](../superpowers/specs/2026-10-16-metrics-and-gardening-design.md#9-the-corrections-ledger)).

Agents write the entries: [`rs-garden`](../concepts/corrections-and-gardening.md) from reviews and incident records, and an agent that the owner corrected in a Session. [`./devctl metrics`](devctl-metrics.md) counts them, so Corrections is an agent-reported metric. The Kit seeds the ledger's [README](https://github.com/proxy-hatch/rapid-ship/blob/main/docs/corrections/README.md), which states the format below.

## An entry

An entry is a Markdown file below `docs/corrections/`, at any depth, other than `README.md`. The README names files `<date>-<category>-<n>.md`, with the lowest free `n`. devctl does not check file names. The file starts with YAML front matter between `---` lines, and its body holds the explanation.

| Field | Type | Needed | Rule |
| --- | --- | --- | --- |
| `date` | date | always | A date without a time: a YAML date or ISO date text |
| `by` | string | always | `reviewer`, `human` or `incident` |
| `source` | string | always | `session`, or a URL that starts with `https://` |
| `category` | string | always | Kebab case matching `[a-z0-9]+(?:-[a-z0-9]+)*` |
| `rungs` | list | always | A non-empty list of distinct integers from 1 to 4 |
| `prevention` | string | always | Non-empty text that names the prevention |
| `status` | string | always | `open`, `proposed`, `implemented`, `rejected` or `closed` |
| `pr` | integer | no | At least 1. A boolean is refused |
| `path` | string | no | Non-empty text |
| `task` | string | with `proposed` | Non-empty text. The README says it is the task's URL |
| `prevented_by` | list | with `implemented` | A non-empty list of reference or path strings |
| `reason` | string | with `rejected` or `closed` | Non-empty text |

Any other field is an error. A field that is present is checked under every status.

- `date`: the day of the Correction, in UTC.
- `by`: `reviewer` for a review or comment that the Reviewer App posted. `human` for a person's review or comment, or a Correction that the owner gave in a Session. `incident` for an incident record. Without Agent identity, an agent's review comes from a person's account, so it is `human`.
- `source`: the URL of the review, thread, comment or incident record, or `session`.
- `pr` and `path`: the PR whose work was corrected, and the file that the Correction is about.
- `category`: a short name that the repeats of one mistake share.
- `rungs`: the rungs that would have prevented it. A Correction that needs a safe interface and a check names both. The rungs are safe interfaces (1), automated checks (2), judgement (3) and the owner (4).
- `prevention`: one sentence that names the mechanism that would prevent a repeat.

### `prevented_by`

Each item is a reference that resolves, or a repository path that git tracks. An untracked file does not count: stage it with `git add`. devctl resolves items only for an `implemented` entry; under another status it checks only that `prevented_by`, if present, is a non-empty list of non-empty strings. A reference reads `<kind>:<value>`:

- `check:<step>` names a `devctl check` step. With several stacks, a step may need its directory, as in `check:lint (backend)`.
- `test:<path>::<name>` names a test in a tracked file.
- `ruff:<code>`, `banned:<member>`, `contract:<name>` and `type:<path>` read `pyproject.toml`.
- For a TypeScript stack, `eslint:` and `type:` read the stack's ESLint and tsc settings.

## Statuses

| Status | Meaning | Who sets it |
| --- | --- | --- |
| `open` | Recorded; nothing decided yet | Whoever adds the entry |
| `proposed` | A task in the tracker proposes a prevention | [`rs-garden`](../guides/run-a-gardening-pass.md), on a new entry or, as a Protected change, on an existing one |
| `implemented` | A mechanism now prevents a repeat | The PR that lands the prevention, signed off by the owner |
| `rejected` | The owner chose no prevention, or judged it no Correction | The owner |
| `closed` | No prevention is needed any more | The owner, or a PR the owner signs off |

- `rs-garden` adds entries as `open` or `proposed` only. It skips a URL that is already a `source`.
- An agent that the owner corrected in a Session adds an `open` entry with `by: human` and `source: session`. An advisory Rule in the Kit's root AGENTS.md asks for it, and devctl cannot check that it happens.
- The PR that lands a prevention sets `implemented` and `prevented_by`.

devctl checks the form of `status`, not who set it. It does not restrict the status of an added entry, so an agent could add an entry that is already `implemented`, `rejected` or `closed`. The owner accepts that limit.

## last-pass.toml

`last-pass.toml` holds exactly two keys:

- `through`: a full 40-character hexadecimal SHA of a commit in the repository.
- `date`: the day of the pass, as a TOML date or ISO date text without a time.

`rs-garden` writes it: `through` is the default-branch commit that its last pass covered, in quotes, and `date` is an unquoted TOML date. A project with no pass has no file. The Corrections metric reads `through` to tell which PRs are gardened.

## The format check

The `map` step of the fast tier checks every entry and `last-pass.toml` that git tracks. A staged file counts and an untracked file does not. It reads the work tree and lists every problem of every file. It checks the format only: it cannot tell whether an agent missed a Correction.

The loader's messages follow. `<file>` is the entry's path. `<value>` is the field's value as Python writes it, and `None` stands for a missing field. `<error>` is the parser's message, which can span several lines:

```text
<file>: front matter: <error>; use a YAML mapping between --- lines
<file>: front matter: missing or not a mapping; use required fields date, by, source, category, rungs, prevention, status between --- lines
<file>: <key>: unknown field; allowed fields: date, by, source, category, rungs, prevention, status, pr, path, task, prevented_by, reason
<file>: date: <value> is invalid or missing; use a date without a time, as YAML date or ISO date text
<file>: by: <value> is invalid or missing; use reviewer, human, incident
<file>: source: <value> is invalid or missing; use session or a URL starting with https://
<file>: category: <value> is invalid or missing; use a kebab-case name matching [a-z0-9]+(?:-[a-z0-9]+)*
<file>: rungs: <value> is invalid or missing; use a non-empty list of distinct integers from 1 to 4
<file>: prevention: <value> is invalid or missing; use non-empty text naming the prevention
<file>: status: <value> is invalid or missing; use open, proposed, implemented, rejected, closed
<file>: pr: <value> is invalid or missing; use an integer of at least 1
<file>: path: <value> is invalid or missing; use non-empty text
<file>: task: <value> is invalid or missing; use non-empty text
<file>: reason: <value> is invalid or missing; use non-empty text
<file>: prevented_by: <value> is invalid or missing; use a non-empty list of reference or repository path strings
docs/corrections/last-pass.toml: format: <error>; use TOML with exactly through and date
docs/corrections/last-pass.toml: <key>: unknown field; allowed fields: through, date
docs/corrections/last-pass.toml: through: use a full 40-character hexadecimal commit SHA
docs/corrections/last-pass.toml: date: use a date without a time, as TOML date or ISO date text
docs/corrections/last-pass.toml: through: through names no commit in this repository; use a full commit SHA
<file>: format: cannot read UTF-8 text: <error>
<file>: prevented_by: <reason>; or a repository path that exists (tracked by git); missing tracked repository path <item>: <problem>
```

In the last line, `<reason>` says why the item is no reference, such as `check:nonesuch: no devctl check step is named nonesuch`. `<problem>` says that the path does not exist or is not tracked, and how to track it.

## Protected changes

| Change in `docs/corrections/` | Protected | Held by |
| --- | --- | --- |
| Adding an entry, whatever its status | No | Not checked |
| Updating `last-pass.toml` | No | Not checked |
| Editing, renaming or removing an existing entry, including a change of status | Yes | devctl's ledger rule |
| Any change to `README.md` | Yes | Its line in CODEOWNERS |

- The ledger rule counts every `.md` file below `docs/corrections/`, at any depth, other than `README.md`. An entry in a subdirectory counts too, because a wider rule fails safe.
- A rename lists the entry's old path. Its new path is not checked as an entry.
- The diff step of `devctl check` lists each such path as `protected: <path>`, and never fails on it. Without a CODEOWNERS file, it first prints `no CODEOWNERS file; only Corrections ledger entries are listed as Protected`.
- The merge guard counts the same paths and denies an agent's merge of a PR that touches them. In Flight, the message reads `merge denied: PR #<n> touches the Protected set (<paths>); the owner merges it in GitHub's web interface`. In Walk, the guard denies every merge before it checks the Protected set. The Walk message reads `merge denied: in Walk the owner merges every pull request; ask the owner to merge PR #<n>`.
- The Kit's CODEOWNERS lists `/docs/corrections/README.md` in the Protected set. CODEOWNERS matches paths, so it cannot tell a new entry from a changed one.

The merge guard is a guardrail, which a misbehaving agent could get around.

## What the Corrections metric counts

The metric reads the ledger at the window's tip, never the work tree. [What each metric counts](devctl-metrics.md#what-each-metric-counts) gives its place among the others, and [Thresholds](metrics-toml.md#thresholds) gives its limit.

- `corrections` counts the entries dated on or after the first UTC day of the span. `by_rung` counts them for each rung, so an entry with two rungs counts under both.
- `repeats` lists the counted entries whose category already has an earlier entry anywhere in the ledger. Entries are ordered by date, then by file name.
- `not_gardened` lists the window's PRs whose merge commit is not an ancestor of `through`. The count is complete only when that list is empty.
- An entry or a `last-pass.toml` that fails the format is an unknown item, with the problem as its detail.
- A partial clone makes the whole metric unknown. The reason reads `this clone is partial, and reading the ledger would fetch it: clone again without --filter and rerun`.

The recorded report in [devctl metrics](devctl-metrics.md#example) reads `0, 20 PRs not gardened` for `corrections`.

## Examples

Not covered: no recorded entry. The [trial record](../trials/2026-12-10-metrics-and-gardening.md#cases-g1-to-g16) describes its entries by their fields and prints no file. The block shows the format that the README states and the loader accepts. It is the example of Spec 3, section 9:

```text
---
date: 2026-10-16
by: reviewer
source: https://github.com/owner/name/pull/42#discussion_r1234567890
pr: 42
path: src/app/links.py
category: env-read-outside-settings
rungs: [1, 2]
prevention: Read configuration only through settings, and ban os.environ elsewhere.
status: open
---

The agent read `LINKS_URL` with `os.environ` inside `links.py`. The review required it to come from `settings`.
```

The trial record gives the values of the cursor that its seed pull request recorded, but not the file's text. The block writes them in the format that step 8 of `rs-garden` states and the loader reads:

```toml
through = "13318c8a46d8d76a3041f9c92d309a422090643b"
date = 2026-12-10
```

Recorded with Kit 0.2.0 on 2026-12-10.

## Entries in the trial

One gardening pass in Claude Code wrote or changed these entries in the trial's scratch repository:

- `float-money-2`: `by: reviewer`, `pr` 33, `path` set, category `float-money`, status `proposed`.
- `float-money-1`: the session entry. The pass added no second entry for it, moved it to `proposed` and reused its category.
- `missing-boundary-test-1`: `by: human`, with the owner's comment as `source`, status `open`, no task.
- `stale-base-merge-1` and `rate-change-1`: `by: incident`, from two incident issues, with `pr` 25 and 5. Each has its own task.
- The pass pull request said that the status change of an existing entry is Protected and that the owner signs it off. The trial closed it, #43, without merging, so that the next pass could start again.

## Not covered

- No recorded entry and no recorded `last-pass.toml`: the trial prints neither file.
- The trial's entries had the status `open` or `proposed`. No recorded run set `implemented`, `rejected` or `closed`, or wrote `prevented_by`.
- No recorded run of the format check fails on an entry. The messages come from the code and its tests.
- The merge guard is not recorded as exercised on a ledger change. The trial's merges were made from the command line.
- The first pass, which has no `last-pass.toml`, was not exercised: the trial's seed wrote a cursor first.
- The trial's passes ran in Claude Code only. The live Codex passes were not run.
