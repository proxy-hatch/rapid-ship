# rapid-ship's GitHub settings: Task 10 record

## Purpose

Record the GitHub settings that `rs-setup` applies, as they stand on `proxy-hatch/rapid-ship`, and the output of a full `./devctl doctor` over them. [Task 10 of plan 7](../superpowers/plans/2026-10-26-rs-setup-and-rs-health.md) asks for this record. The settings were already live, so the record is a read-only verification. Results states each reading and the full doctor, Findings states what they show, and Limits states what the record does not cover.

## Versions

Every reading that this record made, and the doctor run, belong to 2026-12-10. The doctor ran in a clean checkout of `main` at commit `e7cb4557a905841ac2955c372fc28b8466c826ae`. Its lines record git 2.54.0, gitleaks 8.30.1 and Kit 0.2.0.

## Setup

`proxy-hatch/rapid-ship` is a public repository of a personal account, so no organisation ruleset applies. It runs Flight with Agent identity on. `.rapid-ship/project.toml` records both Apps, `proxy-hatch-rs-worker` and `proxy-hatch-rs-reviewer`.

[Plan 7](../superpowers/plans/2026-10-26-rs-setup-and-rs-health.md) puts Task 10's writes in the owner's terminal, because `G8` denies them to an agent here. An agent read the settings with GET requests only. The full doctor ran afterwards: it reads GitHub, and it mints an installation token for each App with a POST.

The readings and the doctor are live. Finding 3 also rests on the text of the `rs-setup` skill and the code of doctor, which this record read and did not run. The owner's run of 2026-11-03 is inferred, and Limits says why.

## Results

### The decision and its outcome

On 2026-12-10 the owner chose "Apply before GA" for Task 10. Everything that Task 10 sets was already live, so no setting was written. This record does not claim that an agent applied anything.

### The settings, before and after

An agent read the settings on 2026-12-10. The ruleset was created on 2026-11-03 at 13:43Z and never updated. No setting was written, so each setting after is the setting before.

| Setting | Before | After | `rs-setup` applies |
| --- | --- | --- | --- |
| Rulesets on branches | One: `main: devctl check and code-owner review`, active, created 2026-11-03 at 13:43Z, never updated | Unchanged | One, named `rapid-ship` |
| The ruleset's bypass list | The repository admin role, for pull requests only | Unchanged | The same |
| Effective rules on `main` | The four rules of that one ruleset only | Unchanged | The same |
| Delete branch on merge | On | Unchanged | On |
| Fork pull request workflow approval | `all_external_contributors` | Unchanged | `all_external_contributors` |
| Repository merge methods, outside the ruleset | Squash only; merge commits and rebase are off | Unchanged | Not set |

An earlier snapshot, of 2026-11-03 at 03:32Z, which this repository does not hold, showed no ruleset and the fork approval `first_time_contributors`. The ruleset holds four rules:

- `deletion` and `non_fast_forward`: no deletion of `main` and no force push to it.
- `pull_request`: the approval count is 0, and approval of the last push is off. Stale approvals are dismissed on push. Code-owner review is required, and review threads must be resolved. Squash is the only merge method. On read-back, GitHub adds `require_extra_approval_for_unattributed_changes` true and `required_reviewers` as an empty list.
- `required_status_checks`: `devctl check`, reported by GitHub Actions, not strict, with `do_not_enforce_on_create` false.

### The merges under the ruleset

Under the ruleset, 47 pull requests merged between 2026-11-07 and 2026-12-10. The owner's sign-in merged 45 of them, and the Worker App merged 2. The 18 rule evaluations of the 30 days before 2026-12-10 all passed, and none was a bypass.

### The full doctor

An agent ran `./devctl doctor` from the root of a clean checkout of `main`, at the commit that Versions names. It started at 2026-12-10T15:34:27Z and exited 0. These are its 22 items and its summary line, with local paths replaced by `<path>`:

```text
ok  toolchain  git: 2.54.0
ok  guardrails  settings: .rapid-ship/project.toml and .rapid-ship/exceptions.toml are valid; CODEOWNERS lists 61 Protected paths; devctl hook does not ask the owner before an agent edits a Protected path ([escalation] protected_edits = false)
ok  toolchain  uv: <path>/uv
ok  toolchain  gh: <path>/gh
ok  toolchain  gh sign-in: gh auth status exited 0
ok  toolchain  gitleaks: 8.30.1
ok  guardrails  core.hooksPath: .githooks
ok  guardrails  CI workflow: .github/workflows/devctl-check.yml has a job named devctl check
ok  guardrails  Claude Code wiring: .claude/settings.json runs devctl hook claude pre-tool for Bash, Edit, Write, MultiEdit, NotebookEdit, Monitor
ok  guardrails  agy wiring: .agents/hooks.json runs devctl hook agy pre-tool for run_command, write_file, edit_file, and it denied a probe git push --force in deterministic direct/shell checks from root and .agents/
ok  guardrails  Codex wiring: .codex/hooks.json: runs devctl hook codex pre-tool for Bash, apply_patch, and it denied a probe git push --force; review and trust this definition and any changed hook in /hooks; user configuration and persisted trust are outside this check
ok  guardrails  Python guardrail settings: meets the Python guardrail floor
ok  guardrails  tools/devctl exclusions: ruff, mypy, pytest, vulture and deptry not checked: this repository holds the Kit templates
ok  kit  Kit files: Kit 0.2.0: 121 unchanged, 0 modified, 0 excluded; run uvx --from git+https://github.com/proxy-hatch/rapid-ship@v0.2.0 rapid-ship status to see template updates
ok  github  ruleset: an active ruleset on main has every setting rs-setup applies
ok  github  CODEOWNERS: .github/CODEOWNERS on main matches Flight, and GitHub reports no error on the lines doctor checks
ok  github  delete branch on merge: head branches are deleted after merge
ok  github  fork PR workflow approval: workflows from all outside contributors need approval
ok  agent identity  Worker App installation: proxy-hatch-rs-worker is installed on proxy-hatch/rapid-ship with exactly the Worker App's permissions
ok  agent identity  Reviewer App installation: proxy-hatch-rs-reviewer is installed on proxy-hatch/rapid-ship with exactly the Reviewer App's permissions
ok  agent identity  Worker App key: Keychain item found; token minted (changes nothing in the repository)
ok  agent identity  Reviewer App key: Keychain item found; token minted (changes nothing in the repository)
doctor: 22 ok, 0 missing, 0 unknown
```

Doctor's text for the two App key items says that minting the token changes nothing in the repository. Task 10 expected the ruleset, delete branch on merge and fork pull request workflow approval items to be ok. They were, and so was every other item.

## Findings

1. **The plan's consequence is Walk's wording.** Task 10's Step 3 said that every later pull request needs the code owner's approval or the admin bypass. That holds in Walk, where CODEOWNERS names the code owner for every path. In Flight, CODEOWNERS lists only the Protected set. A pull request that touches the Protected set needs the code owner's approval or the admin bypass. It also needs a passing `devctl check`, resolved threads and a squash merge. A pull request that touches none needs no owner approval, and the check, the threads and the squash merge still apply. The Worker App merged two such pull requests on 2026-11-09 with the Reviewer App's approval alone. In the [agent identity trial](2026-10-21-agent-identity.md#summary), on a scratch repository, GitHub refused the Worker App's merge of a Protected-path change until the owner approved it.
2. **The prepared script is stale.** The plan says that the manager prepared an owner-run script for the ruleset and the fork approval. Its payload equals `rs-setup`'s `ruleset.json` in every field except `name`. The comparison was field by field, after removing the two defaults that GitHub adds on read-back. The script reads no ruleset before it writes: it sends the payload with POST. Run again, it would add a second ruleset, or GitHub would refuse it, and no run tested which. It sets no `delete_branch_on_merge`, which is harmless today because the value is already on. Its header says that it applies the two GitHub settings that doctor reports missing, and that no longer holds.
3. **`rs-setup` adds a second ruleset when the name differs.** The [skill](https://github.com/proxy-hatch/rapid-ship/blob/main/.agents/skills/rs-setup/SKILL.md) creates the ruleset when none is named `rapid-ship`, and updates one that is. This repository's ruleset has another name, so by that text a run of the step here would add a second ruleset. Doctor would still report the ruleset item ok, because [its code](https://github.com/proxy-hatch/rapid-ship/blob/main/tools/devctl/devctl/doctor_rules.py) accepts the rulesets when any one has no problem. This is a gap of the skill, and this record changes no skill. A later change would close it.

## Limits

Every number about the settings and the merges comes from a read made on 2026-12-10. This record keeps no command or exit code for the readings, which were GET requests, and the raw output is not stored in this repository.

- The 18 rule evaluations reach back 30 days. They cover the merges from 2026-11-13, all by the owner's sign-in on `main`, so the bypass count covers those 18.
- The 28 earlier merges, from 2026-11-07 to 2026-11-10, are known only from their reviews and merger.
- The count of 47 is the 46 merges that were listed and one that came after the list was made. Two merges of 2026-11-03 came before the ruleset existed, and the count leaves them out.

This record leaves these Not covered:

- Any write of a setting to GitHub.
- GitHub's reply to a second ruleset with the same rules.
- Whether a PUT of the same body changes nothing. It rests on the [live trial of 2026-10-21](2026-10-21-agent-identity.md#the-decided-ruleset), not on a run for this record.
- The owner's run of 2026-11-03. It is inferred from the ruleset's name, body and date. Its name and body equal the script's payload, and no output of the run was found.
