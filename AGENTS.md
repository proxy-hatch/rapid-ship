# rapid-ship

rapid-ship is a Kit that a repository vendors: a project CLI called devctl, an AGENTS.md tree, starter Patterns, guardrail settings, a CI workflow and `rs-` skills. The `rapid-ship` command writes and updates the Kit. Nothing runs as a service, and the owner's Harness runs the agents ([ADR 0004](docs/adr/0004-team-management-boundary.md)). The [rapid-ship design](docs/superpowers/specs/2026-10-14-rapid-ship-design.md) describes the product. [Spec 1](docs/superpowers/specs/2026-10-14-kit-and-setup-design.md) is built in the seven plans of its [plan index](docs/superpowers/plans/2026-10-14-kit-and-setup.md), and [ARCHITECTURE.md](ARCHITECTURE.md) describes what exists today.

Plans 1 to 7 are built: `rapid-ship init`, `status`, `sync` and `app`, and `devctl check`, `doctor`, `as` and `hook`. Plan 4 and its follow-ups are merged in PRs #31 to #33, and the owner tagged `v0.1.0`: `rapid-ship app` supports repositories that an organisation owns, and `app --import-key` stores a developer's own key. Plan 5 is built in PRs 5.1 to 5.5: the hook spike (PRO-139); `devctl hook claude pre-tool` with G1 to G5, G7, G8, the merge guard and the seeded Claude Code wiring; the README.md and ARCHITECTURE.md seeds with map rule 8, `doctor --settings`, the Pattern `task` key and Lessons section, the Python starter Patterns, the `SKILL.md` rule, the 1,500-line diff cap, the Corrections ledger rule and one CI concurrency group for each push run; settings seeds that comment each key's contract, with loaders that name what each key accepts; and the `dead-code` check step for Python, with vulture and deptry. A plan 5 follow-up wires Codex without G5 through `.codex/hooks.json`; Shawn must review and trust it in `/hooks`. A plan 5 follow-up wires agy: `devctl hook agy pre-tool`, without G5, and the seeded `.agents/hooks.json` (PRO-155). Plan 6 is built in PRs #65 and #67 to #71, then 6.3: devctl reads several stacks and runs each stack's steps in its directory, `rapid-ship init` renders each stack in its directory, and the TypeScript stack adds its check steps, installation, CI Node setup, doctor floors, templates and starter Patterns. Its [live trial](docs/trials/2026-12-10-typescript-and-stacks.md) passed on 2026-12-10. [Plan 7](docs/superpowers/plans/2026-10-26-rs-setup-and-rs-health.md) is built: the engineering skills, `rs-setup` and `rs-health` with their [live trial](docs/trials/2026-12-10-rs-setup-and-rs-health.md) of 2026-12-10 in Claude Code, and the documentation site. [Spec 3](docs/superpowers/specs/2026-10-16-metrics-and-gardening-design.md) is built, as [Metrics and gardening](docs/superpowers/plans/2026-10-26-metrics-and-gardening.md) plans it: `./devctl metrics`, the Corrections ledger, `rs-garden`, `rs-preflight`, the integration tests and [eight pages](docs/AGENTS.md). Its [live trial](docs/trials/2026-12-10-metrics-and-gardening.md) ran steps 1 to 6 of Task 14 on 2026-12-10, with an agent as the owner and the Codex passes not run. Step 7, the dog-food runs on this repository and on hello-rapid-ship, is an owner step that no record shows as run. GA includes Spec 3, and rapid-ship reached GA with `v1.0.0`. The policy after GA is not designed yet: `sync` never edits a seeded file, and a new check fails at once ([Spec 1](docs/superpowers/specs/2026-10-14-kit-and-setup-design.md) section 3). This repository vendors its own Kit, so `devctl`, `tools/devctl/`, `.githooks/`, `.github/workflows/devctl-check.yml` and the settings in `.rapid-ship/` come from its templates.

The settings hold the code owner, the Mode (`[escalation] every_pr`), whether `devctl hook` asks before an agent edits a Protected path (`[escalation] protected_edits`) and each App's ID and slug. devctl refuses the `[agents]`, `[linear]`, `[dispatch]` and `[release]` tables from before the re-scope, and the `[roster]` table that plan 4 built. rapid-ship does not run agents across several Providers, so nothing replaces `[agents]` or `[roster]`. The Kit no longer seeds or reads `gate.toml`. The design sets no cap on the number of agents; it only advises at most 3 agents at work at once in Walk.

## Commands

- Run `./devctl doctor --settings` first in each Session, unless the Session runs the full `./devctl doctor`; it checks the settings files and asks GitHub nothing.
- Setup: `uv sync --locked`, then `git config core.hooksPath .githooks`.
- Full check, the same tier CI runs: `./devctl check`. It and `uv run pytest` need network access, gitleaks 8.30.1, `ssh-keygen` and git 2.34 or later on `PATH`, and Node.js 24.15.0 or later in major 24 with npm.
- Install TypeScript dependencies before checks: `./devctl check --install` runs `npm ci --no-audit --no-fund` in each TypeScript stack first; each needs a committed `package-lock.json`.
- Fast check, which the pre-commit hook runs: `./devctl check --tier fast`.
- Doctor: `./devctl doctor` reports what this machine, this repository and its GitHub settings lack; `--skills` also starts one headless Claude Code Session when `claude` is on `PATH`, and `--settings` checks only git, the settings files and the Claude Code, agy and Codex wiring.
- Metrics: `./devctl metrics [--window <n>] [--json | --post]` reports the basic metrics of Spec 3 and the project-defined ones, read-only except for `--post`, which writes the report to the job summary and one metrics issue and runs only inside GitHub Actions; this repository has opted in to the scheduled metrics Action, which runs `--post` daily at 05:41 UTC and on demand, and `github-actions[bot]` owns the issue.
- Tests: `uv run pytest`; devctl's tests only: `uv run pytest tests/devctl`.
- After changing a Kit template: `uv run rapid-ship sync --in-place`, then `uv run rapid-ship status --strict`.
- Documentation site: `npm --prefix website ci --no-audit --no-fund` once, then `npm --prefix website run build`.

## Find the change

Read the directory guide before editing there; parent instructions still apply. Small resource and reference folders inherit their nearest guide.

| Work | Start here |
| --- | --- |
| What the project does, and how to run and check it | [README](README.md) |
| The `rapid-ship` package and its file helpers | [Source map](rapid_ship/AGENTS.md) |
| `rapid-ship init`, `status` and `sync`, and the lock | [Kit CLI](rapid_ship/kit/AGENTS.md) |
| Kit templates, including the source of the vendored `devctl`, `tools/devctl/devctl/`, hook and CI workflow: edit the template, then sync | [Kit templates](rapid_ship/templates/AGENTS.md) |
| The vendored devctl, and this repository's own check steps in `tools/devctl/devctl_project/` | [Tools](tools/AGENTS.md) |
| This repository's Kit settings (`.rapid-ship/`); `rapid-ship` writes the lock, so never edit it by hand | [project.toml](.rapid-ship/project.toml), [exceptions.toml](.rapid-ship/exceptions.toml), [kit.lock](.rapid-ship/kit.lock) |
| The secrets step's settings: gitleaks's default rules, plus an allowlist for the placeholder key that a plan document quotes. Protected | [.gitleaks.toml](.gitleaks.toml) |
| Tests | [Tests](tests/AGENTS.md) |
| The distribution smoke that the `distribution` check step runs | [Scripts](scripts/AGENTS.md) |
| Designs, plans, ADRs and trials | [Documentation](docs/AGENTS.md) |
| Documentation site and public images | [Website](website/AGENTS.md), [assets](asset/AGENTS.md) |
| CI, documentation deployment and CODEOWNERS, which lists the Protected set | [Workflows](.github/AGENTS.md) |
| Codex hook wiring and owner trust | [`.codex`](.codex/AGENTS.md) |
| Agent skill discovery | [`.agents/skills`](.agents/AGENTS.md), [`.claude/skills`](.claude/AGENTS.md) |

When adding or moving a maintained directory, update its guide and parent navigation in the same change. Keep one canonical implementation and point to it. Build output, caches, worktrees and ignored local state are generated, not source directories to document.

## Writing

Read `.agents/skills/rs-writing/SKILL.md` before writing commits, PRs, documentation or agent reports. Use the terms in [GLOSSARY.md](GLOSSARY.md), and read the [ADRs](docs/adr/) before reopening a settled decision.

Lead with the outcome or problem. Prefer one precise finding over several vague ones; name the problem, consequence and file:line. Keep exact commands, limits and safety conditions.

Prefer clear names, types, and simple control flow. Add comments only when they convey a contract, rationale, invariant, or external constraint that the code does not adequately express. Keep local explanations beside the relevant code and broader design reasoning in linked documentation; a comment never cites the document, plan, trial or decision behind the code, such as a spec section, ADR, PR or rule ID, because documentation points to code, not the reverse. Update comments with behaviour changes, and investigate existing constraint comments before removing them. The Kit seeds this rule and the Development bullets on workarounds, tests and refactors as Rules in each project's root guide.

## Development

- When the owner corrects you in a Session, add an open entry to the Corrections ledger with `source: session`.
- Before coding or review, read `.agents/skills/rs-ponytail/SKILL.md`. Use `rs-tdd` for tests, `rs-diagnosing-bugs` for debugging, `rs-codebase-design` for architecture and `rs-pr` for pull requests. Reviews follow the Pull requests section, `rs-ponytail` and the Harness’s own review.
- Build what the current plan names. Write the test first, and keep each task small enough to check on its own.
- A comment does not make a workaround acceptable. Fix the root cause within scope, or explicitly report the limitation. A necessary workaround must have a verified reason, appropriate validation, and a tracked removal condition when temporary.
- Do not invent explanations, weaken tests, or suppress correctness checks to make a change appear complete.
- Do not introduce unnecessary abstractions or broaden a refactor just to eliminate a useful comment.
- Work on a branch and merge through a PR after independent review.
- Put each rule that prevents a repeated Correction on the rung that fits its purpose. A safe interface removes structural misuse; a check catches local or stylistic problems; one bad pattern can need both. Use a skill or advisory Rule only for what neither can carry.
- A missing metric is unknown, not zero. A Suggested threshold breach is reported, never acted on.

## Pull requests

- Run `./devctl check` and fix what it reports before you open a pull request.
- With Agent identity on, push with `./devctl as worker push` and open the pull request with `./devctl as worker gh pr create`.
- Review a change from a Session that did not write it. With Agent identity on, approve with `./devctl as reviewer gh pr review <number> --approve`, or request changes with `./devctl as reviewer gh pr review <number> --request-changes --body <findings>`. Never approve a change you wrote.
- Merge with `gh pr merge <number> --squash --match-head-commit <sha>`, or with Agent identity on `./devctl as worker gh pr merge <number> --squash --match-head-commit <sha>`; the merge guard checks the pull request first. In Walk, the owner merges every pull request.
- Declare `Over the diff cap:` in the pull request body only after the owner accepted the overage.
- Undo a merged change only with `git revert`.

## This repository's own rules

These are this repository's choices, not product behaviour. Product text names them only in a section marked as dog-fooding.

- Linear is this repository's tracker. Maintainers keep its tasks there; GitHub holds code, checks and PRs. Connect Linear through its official MCP or API, never a third-party CLI.
- Outside contributors cannot see Linear. They use GitHub issues and PRs, and maintainers triage those into Linear. Do not copy Linear tasks into GitHub issues: backlog item PRO-103 covers exposing selected Linear issues on GitHub.
- Agents sign in with vendor subscriptions only, never an API key, gateway or proxy, because Providers have suspended accounts that used third-party clients or gateways.
- agy is never a Reviewer.
- This repository records its Worker App, `proxy-hatch-rs-worker`, and its Reviewer App, `proxy-hatch-rs-reviewer`, under `[github]` in [project.toml](.rapid-ship/project.toml), so Agent identity is on here.
- This repository dog-foods Flight (`[escalation] every_pr = false` in [project.toml](.rapid-ship/project.toml)). Agents may merge only non-Protected pull requests after checks pass and the Reviewer App approves the exact head, with no open owner question. The owner merges Protected-set pull requests, declared behavioural-test removals and declared diff-cap overages. This Mode-change PR is Protected and waits for the owner.
- G5, the ask before an agent edits a Protected path, is off here by the owner's choice of 2026-11-15, while the project develops quickly: `[escalation] protected_edits = false` in [project.toml](.rapid-ship/project.toml). CODEOWNERS and the merge guard still leave each Protected-set pull request to the owner.

## Safety

- Label offline and simulated tests. A blocked, skipped or simulated check never counts as passed; missing credentials block the step.
- A review applies to one head commit. A Worker's own report is not independent verification.
- Record an external operation before sending it. Resolve an uncertain result before retrying.
- Worktrees isolate source only, not processes, credentials or ports.
- No silent increase in permissions or automatic approval.
- Never write a GitHub App private key or token to disk, a command line or output.
