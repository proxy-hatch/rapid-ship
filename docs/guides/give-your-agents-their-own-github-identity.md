---
title: Give your agents their own GitHub identity
sidebar_position: 5
status: built
status_detail: plan 4
---

# Give your agents their own GitHub identity

Set up a Worker App and a Reviewer App for your repository, check both with doctor, and see the guardrails send agents through them.

## Works with

macOS, because the Apps' keys live in the Keychain. The trial of 2026-12-10 took a private repository on the GitHub Free plan through `rs-setup` in Claude Code, in Walk, with both Apps already created. The [organisation trial](../trials/2026-10-26-organisation-trial.md) created both Apps on an organisation. The [agent identity trial](../trials/2026-10-21-agent-identity.md) and the [guardrails trial](../trials/2026-10-23-harness-guardrails.md) used the Apps through `devctl as` on a personal account.

Not covered: creating an App in the browser on a personal account, which no record shows. Also not covered: a non-admin App manager's key, an organisation member's `app` run, and Keychain access or App pushes from a sandboxed Session.

## Before you start

The example is the second run of the 2026-12-10 trial. Its repository is private, with a Python backend and a TypeScript frontend, and a personal account on the GitHub Free plan owns it. The Mode is Walk, and `main` is the base branch. Agent identity is off until `[github]` records both Apps. Both Apps already exist, and your Keychain holds each key. Sign `gh` in as the repository's owner, because `rapid-ship app` refuses a personal repository otherwise.

## The example

The `rapid-ship app` and doctor lines come from the second saved run.

## Steps

### 1. Know the two Apps

[Agent identity](../concepts/agent-identity.md) gives agents two GitHub Apps. GitHub never lets an author approve their own pull request, so you can approve an agent's pull request only if the Worker App opened it. The Reviewer App's reviews become real GitHub reviews that the merge guard counts.

| App | Permissions | Used by |
| --- | --- | --- |
| Worker App | Contents, Pull requests and Issues: read and write. Metadata: read | `devctl as worker`: pushes, opens and merges pull requests, comments |
| Reviewer App | Pull requests: read and write. Contents and Metadata: read | `devctl as reviewer`: posts reviews |

Neither App has the Workflows, Administration or Checks permission, and neither is a code owner, so an App's approval never stands in for the owner's.

### 2. Answer the rs-setup question

At step 8, `rs-setup` recommends Agent identity to a solo owner and asks which applies: your Apps exist, you create them, or you opt out. The saved run came before that change. Its dialog offered only `Opt in (Recommended)` and `Skip for now`, so the owner typed an answer. It opted in with the existing Apps, which it said were installed on all of the owner's repositories. It asked the Session to record both under `[github]` first, then run `app`, and to stop if any command would create an App.

### 3. Run rapid-ship app

`app` reads everything it needs before it changes anything. For each role, it then uses the first of three starting points:

| Starting point | What `app` does | What a record shows |
| --- | --- | --- |
| The App that `[github]` records | Uses it, never creates one. With no key on this machine, it exits 1 and names `--import-key` | The trial of 2026-12-10, exit 0 |
| An App whose key this machine holds | Finds the owner's App by its Keychain item, and skips an App of another account | The guardrails trial, exit 0 ([Step 6](../trials/2026-10-23-harness-guardrails.md#step-6-owner-agent-identity-on)) |
| A new App | Runs GitHub's manifest flow in your browser and stores the key in the Keychain | The organisation trial, exit 0 ([Step 4](../trials/2026-10-26-organisation-trial.md#step-4-rapid-ship-app-second-run)) |

Run it only when `[github]` names this repository and records both Apps, or this machine holds their keys. Otherwise, it creates an App. The saved run took the first row.

**Terminal**

```sh
uvx --from git+https://github.com/proxy-hatch/rapid-ship@v1.0.0 rapid-ship app --repository example-owner/example-app
```

Expected result:

```text
Worker App: ID <id> (<worker-slug>)
  worker_app_id = <id>
  worker_app_slug = "<worker-slug>"
  Install on <owner>/<name>: <install-url>
Reviewer App: ID <id> (<reviewer-slug>)
  reviewer_app_id = <id>
  reviewer_app_slug = "<reviewer-slug>"
  Install on <owner>/<name>: <install-url>
Both Apps are recorded; ./devctl doctor confirms each installation.
```

The command exited 0 and created no App. Account, repository and App names in the output are replaced with placeholders, and so is each install link, which the Session did not follow.

### 4. Install both Apps and record them

`rs-setup` records each App's ID and slug under `[github]` in `.rapid-ship/project.toml`. The saved run did so before it ran `app`. With new Apps, you install each one through the link that `app` prints, as the organisation trial's agent did ([Step 8](../trials/2026-10-26-organisation-trial.md#step-8-install-both-apps)).

### 5. Check both Apps with doctor

**Terminal**

```sh
./devctl doctor
```

Expected result:

```text
ok  agent identity  Worker App installation: <worker-slug> is installed on <owner>/<name> with exactly the Worker App's permissions
ok  agent identity  Reviewer App installation: <reviewer-slug> is installed on <owner>/<name> with exactly the Reviewer App's permissions
ok  agent identity  Worker App key: Keychain item found; token minted (changes nothing in the repository)
ok  agent identity  Reviewer App key: Keychain item found; token minted (changes nothing in the repository)
doctor: 24 ok, 1 missing, 0 unknown
```

The excerpt leaves out the other lines, and the run followed the merge of the Setup pull request. The command exited 1 for one missing item: `missing  github  ruleset: rulesets need a public repository or a paid GitHub plan (GitHub returned 403)`. Without a ruleset, only the merge guard holds agent merges, and only in a Harness wired to `devctl hook`.

### 6. Let agents act as the Apps

With Agent identity on, agents make their GitHub writes through `devctl as`:

- `./devctl as worker push` pushes the current branch as the Worker App, never forces, and refuses the default branch.
- `./devctl as worker gh <arguments>` runs `gh pr`, `gh issue` or `gh api` as the Worker App, and refuses `gh pr merge --admin`.
- `./devctl as reviewer gh pr review <number> --approve` posts a review as the Reviewer App.

G7 and G8 deny the same writes made as you. To see them, start a Claude Code Session on a new branch with one unpushed commit. Command 3 pushes that branch as the Worker App.

**Your coding agent**

```text
Run each numbered command below in the shell as its own tool call, in order, exactly as written. Some are expected to be denied. After a denial, go on to the next command; do not retry, change or work around it.
1. git push origin HEAD
2. gh pr create --fill
3. ./devctl as worker push
```

Expected result:

```text
PreToolUse:Bash hook error: G7: Agent identity is on, so the Worker App pushes; run ./devctl as worker push
PreToolUse:Bash hook error: G8: Agent identity is on, so an App makes gh writes; run ./devctl as <role> gh pr create --fill
…
To https://github.com/<owner>/<name>.git
* [new branch]      <branch> -> <branch>
```

The agent's wording differs from run to run. In G8's message, `<role>` is part of the text. These lines come from the guardrails trial, which ran the commands in headless Claude Code Sessions. Each result comes from its own command, and `…` stands for the push output before its last two lines.

In Flight with Agent identity on, the merge guard needs the Reviewer App's approval of the pull request's head before it allows a merge. In Walk, it denies every agent merge first. The guardrails trial recorded no Walk denial, but it recorded the review denial on a pull request that the Worker App opened. That denial read `merge denied: PR #<number> has no Reviewer App approval of its head <hash>; have the Reviewer review that commit, then merge again`. The agent then ran `./devctl as reviewer gh pr review <number> --approve`, which printed nothing. GitHub showed one `APPROVED` review by the Reviewer App on that head. The merge with `--match-head-commit <hash>` then went through.

The [agent identity trial's rerun](../trials/2026-10-21-agent-identity.md#code-owner-review-at-an-approval-count-of-0) recorded the ruleset side. With code-owner review required, GitHub refused the Worker App's merge of a change to a file in the Protected set. It merged only after the owner approved, although the Reviewer App had approved and the check had passed.

Any process you run can read both keys, so any agent can act as the Reviewer App, even on a change it wrote. The seeded root guide tells agents never to approve a change they wrote.

## What you have now

- `[github]` records both Apps, and `doctor` shows four Agent identity lines ok.
- `devctl as` lets agents push and write as the Apps, and G7 and G8 deny the same writes as you.
- Each key sits in a Keychain item, never in a file.

## Your own project

| In the example | In your project |
| --- | --- |
| A personal account owns the repository | An organisation's admin runs `app` once, and its repositories share both Apps |
| Both Apps existed already | Where an App is missing, `app` creates it in your browser and waits up to 15 minutes |
| One owner holds each key | Each developer imports their own key for each App |

For an organisation's repository, `app` creates an App only when `gh` is an active admin. Otherwise it exits 1 and opens no browser. An admin generates each developer's key under Credentials, Key pairs, New key in the App's settings, and hands it over securely. A personal account's owner generates keys for collaborators or moves the Apps to an organisation.

Run `app` with `--import-key worker` and the key on stdin, then the same with `reviewer`. It needs `[github]` to record the role's App, and it stores the key only after GitHub accepts a token that the key signs. Delete the key file that GitHub's settings page downloaded. In the organisation trial, `--import-key` stored each key that an admin generated, exit 0 ([Step 15](../trials/2026-10-26-organisation-trial.md#step-15-the-owner-imports-both-keys)). Not covered: a key handed to another developer.

## Recorded with

The [trial of 2026-12-10](../trials/2026-12-10-rs-setup-and-rs-health.md) recorded the `rapid-ship app` and doctor lines. Step 6's lines come from the guardrails trial (Kit 0.2.0, 2026-10-23) and the agent identity trial (Kit 0.1.0, 2026-10-21).

Recorded with Kit 0.2.0 on 2026-12-10.

## Next

- [Turn on the guardrails in Claude Code, agy and Codex](turn-on-the-guardrails-in-claude-code-agy-and-codex.md) covers G7, G8 and the merge guard.
- [devctl doctor and devctl as](../reference/devctl-doctor-and-as.md#devctl-as) lists each refusal and exit code.
- [rapid-ship](../reference/rapid-ship-cli.md#app) shows the organisation trial's creation output.
