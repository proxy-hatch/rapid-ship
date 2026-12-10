---
name: rs-setup
description: Set up a new repository, or adopt an existing one, after rapid-ship init vendored the Kit.
disable-model-invocation: true
---

# Set up the Kit

Guide the owner through each step. Stop at the first failure and preserve its output. Explain the problem and propose a fix before applying it. Never silently rewrite the repository, increase permissions to evade a refusal, or change Protected settings without the owner's yes. State each outside write and wait for the owner's yes. Re-read outside state before retrying an uncertain write. Record unresolved gaps in the Setup PR.

Read `.rapid-ship/kit.lock` for `kit_version`. Run rapid-ship as `uvx --from git+https://github.com/proxy-hatch/rapid-ship@v<kit_version> rapid-ship <command>`. If the tag does not exist, ask for the checkout used by init. Run sync only with `--in-place`.

## 1. New or existing

A repository with source beyond the Kit is existing. Read each `[[stack]]` table's `name` and `directory`; the owner already confirmed these roots. Do not ask again.

## 2. Documents

For a new project, ask what it does, who uses it and how it runs. Fill README.md, the root AGENTS.md introduction, and ARCHITECTURE.md's purpose and context. Add parts when code exists. For an existing project, merge the skeleton sections into existing documents using the code as evidence; preserve project text. Add the maintained-directory guides the map step reports, including each stack's `<directory>/AGENTS.md`, and link them from the root guide. Name the project's actual terms and decision files in its root guide. Record what code cannot establish as a gap for `rs-health`.

## 3. Patterns

For a new project, walk through each starter Pattern and adapt its reference and Lessons. Agree further Patterns and write each Pattern, minimal reference and enforcing check. If a reference needs product code, offer it as a task. For an existing project offer each starter Pattern as a task, including, once TypeScript starter Patterns ship, `typescript-error-handling.md`, `typescript-configuration.md`, `typescript-input-validation.md` and `typescript-performance.md` where applicable. Shape proposals using `.agents/skills/rs-health/references/proposed-task.md`. State each write and write the tasks the owner picks to a tracker the Harness can reach; use `./devctl as worker gh` for GitHub issues when Agent identity is on. If no tracker is reachable, leave them in the conversation.

## 4. Checks

Before each `./devctl check`, stage the files Setup has written with `git add`; map checks tracked files.

Confirm `gitleaks version` is 8.30.1. For TypeScript confirm Node.js 24 and npm, with `engines.node = ">=24.15.0 <25"`; ask the owner to install missing tools. For a new project run `uv sync` in each Python stack and `npm install` in each TypeScript stack, then `./devctl check`.

For an existing project, show overlaps in settings, hooks and workflows that init listed. Offer to fold them into `devctl_project`; duplicate checks are harmless, but checks that both write a file can race. Do not block on either. Keep existing tool settings unchanged in the Setup PR and record missing check tools as blocked. Exclude `tools/devctl` from project lint, type, test, dead-code and format scans, and `.agents` from format scans. `.agents/skills` holds Kit-managed files that the project does not own. Ruff formats the Python fences in Markdown, so a project with its own Ruff style fails `format` on a Kit skill file. If workspace members cover `tools/devctl`, add `exclude = ["tools/devctl"]` under the root `[tool.uv.workspace]`.

For every suppression reported by `exceptions`, add its `rs-exception` marker and entry with reason `Existed at Setup on <date>` and removal condition `Remove when this code next changes`. Repeat the fast check until it passes.

In each Python stack's `pyproject.toml`, add vulture and deptry to the dev group, `[tool.vulture] paths` for source and tests, Ruff `lint.external = ["V"]`, and deptry's exclusion for `tools/devctl` and `known_first_party` for packages below the root. Run `uv lock`. Fix each dead-code finding or mark it with the tool's suppression and an `rs-exception` marker on the reported line, or a marked `per_rule_ignores` item for a dependency. Each entry uses reason `Existed at Setup on <date>` and removal condition `Delete it, or replace this reason with what uses it`. Repeat both dead-code commands until they pass.

For each TypeScript knip finding, fix it or mark the reported export with `/** @public */` and its `rs-exception` marker, or add an item under the matching top-level `ignore*` key of `knip.jsonc`, alone on its line with its marker. Use the dead-code reasons above. Mark TypeScript suppressions reported by `exceptions` with the suppression reasons above.

For existing hooks, wait for the owner's decision on combining them before `git config core.hooksPath .githooks`. Run `./devctl check` until it passes; record blocked tools rather than changing their existing settings.

## 5. Harness guardrails

Show the owner the guardrails and merge guard. Claude Code is wired. The Kit seeds the agy wiring in `.agents/hooks.json`, without G5; its live trial is incomplete. The Kit seeds the Codex wiring in `.codex/hooks.json`, without G5; that wiring has not been trialed. Their hooks do not ask before Protected edits. Other unwired Harnesses lack these guardrails. Merge the Kit entries where init skipped `.claude/settings.json`, `.agents/hooks.json` or `.codex/hooks.json`. For Codex, the owner trusts the project and reviews hooks in `/hooks`; preserve `/.codex/` in CODEOWNERS.

## 6. Sandbox

Explain the boundary and offer a sandbox; wait for the owner's yes. Claude Code confines shell calls and their children, including subagent shell calls; file tools, MCP servers and hooks run outside that boundary. Obtain approval for each domain, write path and command exclusion. Write only uncommitted Harness settings; never commit them.

For Claude Code, put settings under `sandbox` with `enabled: true` in `.claude/settings.local.json`. Propose `network.allowedDomains` for `github.com`, `api.github.com`, `codeload.github.com`, `objects.githubusercontent.com`, `pypi.org`, `files.pythonhosted.org`, and exact tracker, mirror and download hosts needed. Propose `filesystem.allowWrite` for the actual cache from `uv cache dir`, including `UV_CACHE_DIR` overrides, and any extra output paths. Leave the uv tools directory read-only: audit and workflows use isolated tools. Run other bootstrap operations that need it in the owner's terminal. For TypeScript, resolve `npm config get cache` and the configured registry's exact hosts; obtain approval for them too.

On macOS with the observed gh TLS failure, offer `excludedCommands` for `gh *`, `./devctl as *` and `./devctl doctor *`. Excluded calls have full filesystem and network access and stored credentials. Keep the `devctl as` exclusion pending live proof; the doctor exclusion is inferred and unverified, and `doctor --settings` makes no GitHub request. Keychain access and sandboxed Worker pushes remain unverified. Do not weaken network isolation or enable automatic unsandboxed retries.

An exclusion matches the whole shell call; every command in a compound call must match. Redirection, `cd` and command substitution can prevent matching. Run each excluded command as a separate call without appended commands. Pass long text using `--body-file` in the working directory; sandboxed and excluded temporary directories can differ. Exclusion is not proof of sandboxed execution.

Run `git check-ignore -q .claude/settings.local.json`; if needed add that path to the file from `git rev-parse --git-path info/exclude`. Codex uses `sandbox_mode` in its own uncommitted configuration; agy uses its terminal sandbox setting and needs network access enabled first. Do not copy Claude's JSON into either.

After each settings change, restart in a new sandbox Session. Run `./devctl --version`, `./devctl doctor --settings`, `./devctl check --tier fast` and `gh auth status` as separate calls, and validate the full `./devctl check` and applicable TypeScript tools. Record the Harness version, effective settings, output, exit code and whether each call was sandboxed or excluded. A blocked or excluded call is not a passing sandboxed check. Report failures and request approval before changing access; restart and repeat. Live sandbox, doctor exclusion and Keychain validation remain pending. Consult [known failures](references/known-failures.md).

## 7. GitHub

Find the repository or, after the owner confirms visibility and the write, create it. Read `gh api repos/<owner>/<name>/branches/<default>` and `gh api 'repos/<owner>/<name>/rulesets?targets=branch'` first. If the remote default branch is missing, stop and ask the owner to push it from their own terminal. Agents cannot push the default branch. Re-read the branch before enabling a ruleset.

After the owner's yes for each outside write, create the ruleset when none is named `rapid-ship`:

```sh
gh api --method POST repos/<owner>/<name>/rulesets --input .agents/skills/rs-setup/ruleset.json
```

For an existing `rapid-ship` ruleset, update it instead:

```sh
gh api --method PUT repos/<owner>/<name>/rulesets/<id> --input .agents/skills/rs-setup/ruleset.json
```

Enable branch deletion with `gh api --method PATCH repos/<owner>/<name> -F delete_branch_on_merge=true`. For a public repository require approval of external contributor workflows with `gh api --method PUT repos/<owner>/<name>/actions/permissions/fork-pr-contributor-approval -f approval_policy=all_external_contributors`. If Agent identity is on, G8 denies these writes: give each exact command to the owner for their terminal. Agent GitHub writes otherwise use `./devctl as`. Re-read uncertain results before retrying.

If `[github] repository` is empty, record `owner/name` before Agent identity. Record the code owner and the Walk `* @owner` line in CODEOWNERS. Protect the Kit and each stack's settings, prefixed by `/<directory>/` for a subdirectory. The ruleset requires code-owner review, resolved threads, a passing `devctl check`, squash merges and no force push or deletion. The approval count is zero; the admin bypass is pull-request only. If the default branch is neither main nor master, record the CI push coverage gap. A 403 naming the GitHub Free private plan limit is a gap: the merge guard enforces agent merges there.

## 8. Agent identity

Explain the trade-offs in [Agent identity](references/agent-identity.md) and recommend from its table. Ask which applies: the owner's Worker and Reviewer Apps already exist, the owner creates them, or the owner opts out. If only one App exists, stop and ask the owner; recording one App breaks devctl.

If the Apps exist:

1. Ask for each App's ID and slug. The owner finds them in an earlier repository's `.rapid-ship/project.toml` under `[github]`, or on the App's settings page on GitHub.
2. Record both Apps' IDs and slugs under `[github]`. Set `[github] repository` to this repository. If `[github] repository` names another repository, `rapid-ship app` ignores the recorded Apps and may create a second App for a role.
3. Run `rapid-ship app --repository <owner>/<name>` using the versioned command above. It creates no App: it prints each App's install URL, or stops when this machine has no key for a recorded App. After a stop, the developer imports a key for each missing role with `rapid-ship app --import-key <worker|reviewer>`, giving the key on stdin. Then run the command again.
4. Run `./devctl doctor`. The owner installs each App that it reports as not installed on the repository. Run doctor again.

If the owner creates the Apps, run `rapid-ship app` using the versioned command above. For an organisation's repository, an organisation admin creates them. The owner installs both Apps; record their IDs and slugs in `[github]`, then run doctor.

If the owner opts out, explain the missing metrics, reviews and enforcement described in the reference.

## 9. Mode

Walk sets `every_pr = true`: `merge denied: in Walk the owner merges every pull request; ask the owner to merge PR #` is the merge guard's denial. The owner starts and manages Sessions; at most 3 agents at once is advised in Walk. The owner can widen toward Flight in one Protected PR setting `every_pr = false` and changing CODEOWNERS. Offer `rs-preflight` first: the owner invokes it by name, and it reviews the metrics, Alarms, gardening and what holds each Mode, without a verdict.

## 10. Metrics

Show the owner the default Suggested thresholds, the `[thresholds]` table of `.rapid-ship/metrics.toml`, and what each limit means. Record the owner's values in that file; it is in the Protected set, so they go in the Setup PR. Leave the first `./devctl metrics` run to `rs-preflight`: it validates the file and reads GitHub.

Offer the metrics Action, a daily GitHub Action that posts the report to one issue with `GITHUB_TOKEN` alone. If the owner accepts, add `.github/workflows/rapid-ship-metrics.yml` to `[kit] optional` in `.rapid-ship/project.toml` and run the versioned sync. The Setup PR then holds a workflow that the Worker App cannot push, so the owner pushes it (step 13).

```sh
uvx --from "git+https://github.com/proxy-hatch/rapid-ship@v<kit_version>" rapid-ship sync --in-place
```

With Agent identity off, tell the owner that Revisions report `needs Agent identity`, because without the Apps devctl cannot tell agent PRs from the owner's. Tell the owner that Alarms and incidents are project-defined metrics the owner sets up, and that `rs-preflight` guides that before Flight.

## 11. Optional skills

Offer `rs-contribute` once. Add accepted skills to `[kit] optional` and run the versioned `rapid-ship sync --in-place`.

## 12. Doctor

Run `./devctl doctor --skills`; it probes Claude Code alone when `claude` is on PATH. Resolve or record each gap using [known failures](references/known-failures.md).

## 13. Setup PR

Commit and offer the owner terminal commands to push `rapid-ship/init` and open the PR; the branch contains a workflow the Worker App cannot push. The owner merges it. End the body with the Evidence section required by `devctl check`. Add `Over the diff cap: dead code marked at Setup` only when those marks put the PR over the cap.

For an existing project, the Setup PR's required `devctl check` can fail on steps that stay blocked until step 14's PR adds their settings. `contracts` is one: the project does not install import-linter. If the failed check blocks the merge, the owner uses the ruleset's admin bypass from their own terminal: `gh pr merge <number> --squash --admin --match-head-commit <sha>`. G3 denies `gh pr merge --admin` to an agent. After that merge, the default branch's CI stays red until a PR makes those steps pass. Step 14's PR does so only when the owner selects the settings that those steps need.

## 14. Tool-settings PR

For an existing project, after Setup merges, compare its settings with each stack's Kit settings. Exclude stylistic choices listed in [stylistic options](references/stylistic-options.md). Explain each remaining rule and let the owner pick. From `origin/<default branch>`, merge selected rules into existing settings in a separate Protected PR. Run linters and fix findings within the cap. Drop any rule whose findings exceed it and offer a task for those findings. The owner reviews and merges the PR.

## 15. Next

For an existing repository offer `rs-health`. Before the owner widens the Mode toward Flight, offer `rs-preflight`. The Kit is ready: the owner starts and manages their own Sessions, which follow AGENTS.md, its Pull requests section included, and the engineering skills. `./devctl check`, the guardrails and the merge guard hold the bar.
