---
title: Supported setups
sidebar_position: 7
status: built
status_detail: plans 5 and 6
---

# Supported setups

This page lists, for each setup you can choose, what a record covers and what no record covers. A setup with no record is Not covered: no record shows it working. A record is a trial under `docs/trials/` or a run made for this page. A row that cites a trial gives its date, and the Kit version when the row records Kit behaviour and the trial names one. A row that cites a file, a workflow, a specification or an ADR gives no date.

## Check your setup

Check these before you install the Kit. `devctl doctor` expects git 2.31 or later, `uv` and `gh` on `PATH`, `gh` signed in, and gitleaks 8.30.1. A TypeScript stack also needs Node.js and npm. After the install, `./devctl doctor` reports any that is missing ([devctl doctor and devctl as](devctl-doctor-and-as.md#items)).

**Terminal**

```sh
git --version
uv --version
gh --version | head -1
gitleaks version
```

Expected result, on the machine of these runs:

```text
git version 2.39.5 (Apple Git-154)
uv 0.13.6 (Homebrew 2026-10-26 aarch64-apple-darwin)
gh version 2.103.3 (2026-10-26)
8.30.1
```

`gh auth status` must also exit 0.

Recorded with Kit 0.2.0 on 2026-11-13.

## Operating system

| Setup | Recorded | Not covered |
| --- | --- | --- |
| macOS | macOS 15.7.7 in the [hello-rapid-ship](../trials/2026-10-26-hello-rapid-ship.md#versions) and [organisation](../trials/2026-10-26-organisation-trial.md#setup-and-versions) trials (2026-10-26, Kit 0.2.0) | Other macOS versions |
| Linux | CI passed all 15 full-tier steps in the [hello-rapid-ship trial](../trials/2026-10-26-hello-rapid-ship.md#8-the-setup-pr) (2026-10-26, Kit 0.2.0) | A Linux machine of your own. Agent identity on Linux |
| Windows | Nothing | Everything |

The [workflow](https://github.com/proxy-hatch/rapid-ship/blob/main/rapid_ship/templates/common/.github/workflows/devctl-check.yml) runs CI on GitHub's `ubuntu-24.04`, and the hello-rapid-ship trial's run was for a Python project. The [design](../superpowers/specs/2026-10-14-rapid-ship-design.md#what-rapid-ship-ships) lists Windows as not supported yet, because git there can check the skill links out as plain files.

## Tools

| Tool | What the Kit checks | Recorded versions | Not covered |
| --- | --- | --- | --- |
| git | 2.31 or later | 2.39.5 (Apple Git-154) in the trials of 2026-10-23 and 2026-10-26, and in these runs. 2.54.0 (Apple Git-157) in the [trial of 2026-12-10](../trials/2026-12-10-typescript-and-stacks.md#versions) | Another version |
| uv | On `PATH` | 0.11.0 in the trials of 2026-10-21 to 2026-10-26. 0.13.6 in the [agy trial](../trials/2026-10-28-agy-hook-outside-repository.md#revision-and-environment-record) of 2026-10-28 and these runs | Another version |
| gh | On `PATH`, and `gh auth status` exits 0 | 2.102.1 in the trials of 2026-10-23 and 2026-10-26. 2.103.3 in these runs | Another version |
| gitleaks | Exactly 8.30.1. CI installs that release and checks its SHA-256 | 8.30.1 in the hello-rapid-ship trial (2026-10-26) and in these runs | Another version: doctor reports it as missing |
| Python | The seeded `pyproject.toml` says `>=3.12` | CPython 3.14.3 in the [hello-rapid-ship trial](../trials/2026-10-26-hello-rapid-ship.md#versions) (2026-10-26). 3.15.2 in the several-stacks run under Stacks | Another version |
| Node.js and npm | A TypeScript stack: the Node.js major that its `engines.node` names, at least its minimum, and npm | Node.js 24.19.0 and npm 11.17.0 in the [trial of 2026-12-10](../trials/2026-12-10-typescript-and-stacks.md#versions) | Another version |

CI sets up Node.js 24 only when a `package-lock.json` exists ([workflow](https://github.com/proxy-hatch/rapid-ship/blob/main/rapid_ship/templates/common/.github/workflows/devctl-check.yml)).

## Stacks

| Stack | Recorded | Not covered |
| --- | --- | --- |
| `python` | One stack at the root. The [hello-rapid-ship trial](../trials/2026-10-26-hello-rapid-ship.md#8-the-setup-pr) (2026-10-26, Kit 0.2.0) passed the full tier in CI | A Python version not listed under Tools |
| `agnostic` | CI passed `devctl check` in the [guardrails trial](../trials/2026-10-23-harness-guardrails.md) (2026-10-23, Kit 0.2.0) and the [organisation trial](../trials/2026-10-26-organisation-trial.md) (2026-10-26, Kit 0.2.0) | A full-tier run on your own machine |
| Several Python stacks | A run for this page passed the fast tier with two `--stack python=` options | A trial. The full tier |
| Python in `backend` and TypeScript in `frontend` | The [trial of 2026-12-10](../trials/2026-12-10-typescript-and-stacks.md#results) (Kit 0.2.0): detection, `init`, doctor, the full check and a hosted check | A TypeScript stack alone or at the root. More than one TypeScript stack. Codex or agy on TypeScript |
| Any other stack | Nothing | Everything |

The trial's hosted check failed `evidence` on its first run, then passed all 22 steps after one edit of the pull request's body.

In the run of an `agnostic` project for this page, `doctor --settings` printed `5 ok` and the fast tier passed. The several-stacks run was `init --stack python=backend --stack python=worker`, then `uv lock` in each directory and the fast tier. `format` and `lint` passed for each stack, then `map`, `exceptions`, `file-size` and `kit`, exit 0. Both stacks ran CPython 3.15.2.

Recorded with Kit 0.2.0 on 2026-11-13.

Before the Kit exists, run `rapid-ship` as `uvx --from git+https://github.com/proxy-hatch/rapid-ship@v<version> rapid-ship <command>` ([rapid-ship CLI](rapid-ship-cli.md#synopsis)). `init` accepts `python`, `typescript` and `agnostic`. Any other name exits 2 and writes nothing ([rapid-ship CLI](rapid-ship-cli.md#init)).

## Harnesses

| Harness | Recorded | Not covered |
| --- | --- | --- |
| Claude Code | Wired by `.claude/settings.json`; `G5` asks unless [`protected_edits`](settings-files.md#projecttoml) is `false`. Sessions in trials of 2026-10-23, 2026-10-26 and 2026-12-10, all Kit 0.2.0 | Another Claude Code version. More, below |
| agy | Wired by `.agents/hooks.json`. One CLI-mode Session (2026-10-28) | Another agy version. agy's ACP mode. More, below |
| Codex | Wired by `.codex/hooks.json`; `G5` absent. A stand-in hook ran in interactive, subagent and headless Sessions (Codex CLI 0.163.0, 2026-10-21 and 2026-10-22) | A live Session guarded by the Kit's wiring. The Codex desktop app and IDE extensions. Another Codex version. More, below |
| Any other Harness | The Kit wires none | Everything |

**Claude Code.** The [guardrails trial](../trials/2026-10-23-harness-guardrails.md) (Kit 0.2.0, Claude Code 2.1.304, 2026-10-23) and the [hello-rapid-ship trial](../trials/2026-10-26-hello-rapid-ship.md#the-guardrails) (Kit 0.2.0, 2026-10-26) ran headless Sessions. They recorded `G1` to `G5`, `G7`, `G8` and the merge guard's check, review, Protected-set and head denials. `G1` met only `commit -n` and `--no-verify`. The [trial of 2026-12-10](../trials/2026-12-10-typescript-and-stacks.md#results) (Kit 0.2.0) ran a headless Session on Claude Code 2.1.341. It ran its five commands only after the owner approved an allow rule for each. The first run, on 2.1.325, ran none: each call needed approval, and a headless Session cannot answer a prompt. The Kit seeds no allow rule: `.claude/settings.json` holds only the hook. The [rs-setup trial](../trials/2026-12-10-rs-setup-and-rs-health.md) (2026-12-10, Kit 0.2.0) ran interactive Sessions. They showed the Walk denial and a `G5` ask, which an agent answered. Not covered:

- An owner declining the `G5` ask.
- Another Claude Code version.
- The declaration denials, and `G1` for `-c core.hooksPath` or an alias, in any recorded Session.
- A live Session with `protected_edits` set to `false`.
- Whether the Kit's hook runs in a headless Session for a folder that the owner has not trusted ([limits](../trials/2026-12-10-typescript-and-stacks.md#limits)).

**agy.** One [CLI-mode Session](../trials/2026-10-28-agy-hook-outside-repository.md#live-cli-mode-acceptance) on 2026-10-28 ran `doctor --settings`, which printed `4 ok`, and the hook denied a force push with `G2`. The agy trial records one agy version, 1.4.7, from its [first investigation](../trials/2026-10-28-agy-hook-outside-repository.md#revision-and-environment-record), not from that Session. Not covered:

- agy's ACP mode: two ACP Workers with the earlier seed [reported a hook failure](../trials/2026-10-28-agy-hook-outside-repository.md#original-failures-and-trust-evidence), and the cause is unverified.
- Another agy version.
- Any rule but `G2` in a live agy Session, the merge guard included.

**Codex.** The [hook spike](../trials/2026-10-21-hook-spike.md) ran a stand-in hook in an interactive Session, a subagent and a headless Session. The hook fired and denied in each, and an ask ran the call with no prompt. Exit 1 let the call through in the interactive Session and the subagent. Exit 2 blocked it, and a timeout let it through, in the interactive Session only. The headless Session recorded only the deny and the ask ([answers](../trials/2026-10-21-hook-spike.md#answers-step-3)). Four events recovered from the spike's files are the test fixtures ([recovered events](../trials/2026-10-21-hook-spike.md#recovered-codex-events-added-2026-10-28)). They are a `Bash` event from each Session kind and one `apply_patch` event from the interactive Session. In the spike, the Codex agent wrote and edited files with shell commands in every Session kind, and used `apply_patch` once ([other observations](../trials/2026-10-21-hook-spike.md#other-observations)). A shell command's file writes reach a hook only as that command, and `devctl hook` does not work out which files it writes ([Limits](../concepts/guardrails-and-their-limits.md#limits)). Not covered:

- A live Session guarded by the Kit's `.codex/hooks.json`, and the owner's `/hooks` review of it.
- A patch event from a subagent or a headless Session. Add, Delete and Move patches are offline simulations ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#harness-guardrails)).
- The Codex desktop app and IDE extensions: the spike left them out of scope.
- Another Codex version.

Any other Harness gets `AGENTS.md`, `.agents/skills`, the pre-commit hook and CI, and runs without the guardrails ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#harness-guardrails)). In the [agy trial](../trials/2026-10-28-agy-hook-outside-repository.md#remaining-limits), each new worktree asked for explicit hook trust.

## GitHub

| Setup | Recorded | Not covered |
| --- | --- | --- |
| Public repository, personal account | [Agent identity trial](../trials/2026-10-21-agent-identity.md) (2026-10-21, Kit 0.1.0): the owner applied the ruleset and `doctor` read it back | The account's plan |
| Public repository, organisation on GitHub Free | [Organisation trial](../trials/2026-10-26-organisation-trial.md) (2026-10-26, Kit 0.2.0): the ruleset applied and `doctor` reported every item ok | The items listed below |
| Private repository on a plan without rulesets (GitHub returned 403) | No ruleset, so the merge guard is the enforcement ([ADR 0002](../adr/0002-github-gates-merges-reviews-run-locally.md)). The [hello-rapid-ship trial](../trials/2026-10-26-hello-rapid-ship.md) (2026-10-26, Kit 0.2.0) ran Agent identity this way | A ruleset: GitHub offers none on this plan. The account's plan |
| Private repository on a paid plan | [ADR 0002](../adr/0002-github-gates-merges-reviews-run-locally.md) says rulesets are available | Everything: no trial used a paid plan |
| Organisation | An admin created both Apps, a team was the code owner, and keys the admin generated were imported ([organisation trial](../trials/2026-10-26-organisation-trial.md#summary), 2026-10-26, Kit 0.2.0) | The items listed below |
| Another Git host | Nothing | Everything: the Kit reads GitHub through `gh` |

Not covered for an organisation:

- A non-admin App manager's key, and a key handed to another developer.
- A developer's own `doctor`, and `rapid-ship app` run by a member.
- Agents at work, and Flight with a team.
- A private repository, and a paid plan.

## Agent identity

Agent identity needs these ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#rapid-ship-app)):

- macOS, for the Keychain.
- To create the Apps, `gh` signed in as the account that owns the repository, or as an active admin of the organisation.
- A browser, for GitHub's manifest flow.
- A private key for each App, which each developer keeps in their own Keychain. A solo owner's own key comes from `rapid-ship app` itself ([rapid-ship CLI](rapid-ship-cli.md#app)). In an organisation an admin generates a key for each developer. On a personal account the owner generates one for each collaborator ([ADR 0002](../adr/0002-github-gates-merges-reviews-run-locally.md#when-to-set-up-agent-identity)).

Both Apps then need an installation on the repository, and `[github]` must record both and `repository` ([Agent identity](../concepts/agent-identity.md)). This table shows what a record covers:

| Step | Recorded | Not covered |
| --- | --- | --- |
| Creating the Apps | An organisation: an admin created both ([organisation trial, Step 4](../trials/2026-10-26-organisation-trial.md#step-4-rapid-ship-app-second-run), 2026-10-26, Kit 0.2.0) | A personal account: the Apps predate the [agent identity trial](../trials/2026-10-21-agent-identity.md#step-3-create-the-apps) (2026-10-21, Kit 0.1.0), which did not record Step 3 |
| Installing both Apps, organisation | Both on that repository alone ([Step 8](../trials/2026-10-26-organisation-trial.md#step-8-install-both-apps), 2026-10-26, Kit 0.2.0) | None listed in the trial |
| Installing both Apps, personal account | `doctor` found both installed ([Step 5](../trials/2026-10-21-agent-identity.md#step-5-doctor-reads-both-apps), 2026-10-21, Kit 0.1.0) | The install through the printed URL: both Apps were already installed on every repository |
| A key for each developer | An organisation: the admin generated a key for each App ([Step 14](../trials/2026-10-26-organisation-trial.md#step-14-the-owner-generates-a-key-for-each-app)) and `--import-key` stored them ([Step 15](../trials/2026-10-26-organisation-trial.md#step-15-the-owner-imports-both-keys)); 2026-10-26, Kit 0.2.0 | A key handed to another developer. A non-admin App manager's key. A personal account's owner handing a key to a collaborator |
| `devctl as` at work | A personal account, public repository: Walk ([Step 10](../trials/2026-10-21-agent-identity.md#step-10-walk-with-agent-identity)) and Flight ([Step 11](../trials/2026-10-21-agent-identity.md#step-11-flight-with-agent-identity)) in the agent identity trial (2026-10-21, Kit 0.1.0) | An organisation repository: the organisation trial opened no pull request |
| The merge guard with Agent identity on | A personal account, private repositories: the [guardrails trial](../trials/2026-10-23-harness-guardrails.md) (2026-10-23, Kit 0.2.0) and the [hello-rapid-ship trial](../trials/2026-10-26-hello-rapid-ship.md#the-guardrails) (2026-10-26, Kit 0.2.0) | A public repository. An organisation repository |

## Next

See [Guardrails and their limits](../concepts/guardrails-and-their-limits.md) for what the guardrails stop, and [rapid-ship CLI](rapid-ship-cli.md) for `init`.
