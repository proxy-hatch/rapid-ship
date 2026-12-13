---
title: Agent identity
sidebar_position: 5
status: built
status_detail: plan 4
---

# Agent identity

Agent identity lets your agents act on GitHub as two Apps of their own, so GitHub can tell their work from yours.

## A case

A solo owner's agent opens a pull request under the owner's account. [ADR 0002](../adr/0002-github-gates-merges-reviews-run-locally.md) says GitHub never lets a pull request's author approve it. Under a ruleset that needs approval, only the admin bypass merges it.

With Agent identity on, the agent acts as two Apps instead. A [trial on 2026-10-21](../trials/2026-10-21-agent-identity.md#step-10-walk-with-agent-identity) recorded this sequence in Walk:

| Command | Exit | Result |
| --- | --- | --- |
| `./devctl as worker push` | 0 | Pushed the branch |
| `./devctl as worker gh pr create ...` | 0 | Opened a pull request, authored by `app/<worker slug>` |
| `./devctl as reviewer gh pr review <n> --approve ...` | 0 | A review by the Reviewer App, state `APPROVED` |
| `./devctl as worker gh pr merge <n> --squash --admin` | 1 | `devctl as: refused: gh pr merge --admin is not allowed; merge through the ruleset` |
| `./devctl as worker gh pr merge <n> --squash` | 1 | GitHub refused: `the base branch policy prohibits the merge` |

The owner then approved, and the Worker App merged it; the output is not recorded.

Recorded with Kit 0.1.0 on 2026-10-21.

## What Agent identity is

Agent identity is the optional pair of GitHub Apps that agents act as. The Worker App opens and merges pull requests, and the Reviewer App posts reviews. It is on when `[github]` in `.rapid-ship/project.toml` records both Apps. Neither App is a code owner, so an App's approval never replaces yours.

Without it, agents act as you:

**Terminal**

```sh
./devctl as worker push
```

Expected result:

```text
devctl: Agent identity is off: .rapid-ship/project.toml records no Apps. Push and open pull requests under your own sign-in, or turn Agent identity on with rs-setup: run rapid-ship app, install both Apps, and record each App's ID and slug under [github]
```

Recorded with Kit 0.2.0 on 2026-11-12.

## How it works

[`rapid-ship app`](../superpowers/specs/2026-10-14-kit-and-setup-design.md#rapid-ship-app) creates each missing App through GitHub's manifest flow. It stores the App's private key in the macOS Keychain.

[`devctl as`](../superpowers/specs/2026-10-14-kit-and-setup-design.md#agent-identity-and-devctl-as) runs `git push` or `gh` with an App's short-lived token, held only in memory. While Agent identity is on, the guardrails deny a `git push` and a `gh` write made as you. The merge guard also requires the Reviewer App's approval of the head commit before an agent merges.

### What it buys

1. You can formally approve agent pull requests, so merges need no admin bypass.
2. The Reviewer App's reviews are real GitHub reviews.
3. Agent pull requests can be told apart from yours.
4. CODEOWNERS binds agents in Flight while they act through `devctl as`, because an App cannot use your bypass.

### Do you need it?

Advice from [ADR 0002](../adr/0002-github-gates-merges-reviews-run-locally.md#when-to-set-up-agent-identity):

| Your setup | Agent identity | Why |
| --- | --- | --- |
| Solo owner, public repository or paid plan | Recommended | It is the only way you can approve agent pull requests |
| Solo owner, GitHub Free private repository | Recommended, for real reviews | There is no ruleset, so the merge guard holds the bar with or without it |
| Team | Optional | Teammates approve agent pull requests anyway |

## Who does what

- The owner runs `rapid-ship app`, installs both Apps and records them. For an organisation, an admin runs it once.
- A team shares one pair of Apps for each repository owner. [An organisation admin generates a key for each developer and hands it over](../adr/0002-github-gates-merges-reviews-run-locally.md#when-to-set-up-agent-identity). On a personal account, which has no App managers, the owner generates each collaborator's key or moves the Apps to an organisation ([ADR 0002](../adr/0002-github-gates-merges-reviews-run-locally.md#when-to-set-up-agent-identity)). Each developer imports their key with `rapid-ship app --import-key`.
- Agents act through `devctl as` and review only a change they did not write. `devctl doctor` checks each App's installation and key.

What the trials show:

- **Organisation:** in a [trial on 2026-10-26](../trials/2026-10-26-organisation-trial.md#step-10-doctor-with-a-team-as-the-code-owner), an admin created both Apps on an organisation and imported a key for each. `./devctl doctor` then passed with a team as code owner. Not covered: a non-admin App manager generating a key, and agents at work on an organisation repository.
- **Claude Code:** a [trial on 2026-10-23](../trials/2026-10-23-harness-guardrails.md#step-6-owner-agent-identity-on) recorded denials in a Session and in a subagent. The guardrails denied an agent's `git push` and `gh pr create` made as the owner. The merge guard denied a head that the Reviewer App had not approved. Every Session was headless. A push denial looks like this:

```text
PreToolUse:Bash hook error: G7: Agent identity is on, so the Worker App pushes; run ./devctl as worker push
```

Recorded with Kit 0.2.0 on 2026-10-23.

- **agy and Codex:** Not covered: no trial record shows these guardrails or the Reviewer App check in agy or Codex.

## Limits

- The keys live in the macOS Keychain, so Agent identity works on macOS only.
- Any process you run can read both keys, so any agent can act as the Reviewer App, even on its own change. The seeded instructions forbid that, and no technical barrier is planned until misuse is observed.
- In the [2026-10-21 trial](../trials/2026-10-21-agent-identity.md#limits), GitHub did not take the Reviewer App's approval as approval of the most recent push. The trial cites GitHub's documentation that only someone with write permission counts, but did not isolate that. In Flight with Agent identity, `devctl doctor` reports a ruleset that requires an approval count or latest-push approval as missing.
- A misbehaving agent can act as you, with or without Agent identity.

## Next

- [Modes: Walk to Flight](modes.md)
- [Give your agents their own GitHub identity](../guides/give-your-agents-their-own-github-identity.md)
- [devctl doctor and devctl as](../reference/devctl-doctor-and-as.md)
