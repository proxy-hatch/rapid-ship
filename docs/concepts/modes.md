---
title: "Modes: Walk to Flight"
sidebar_position: 4
status: built
status_detail: Spec 1
---

# Modes: Walk to Flight

In Walk the owner merges every pull request; in Flight agents merge those that pass the checks, apart from the pull requests the owner keeps.

## A case

With Agent identity off, an agent in a Claude Code Session runs `gh pr merge 12 --squash --match-head-commit <sha>`. Here `<sha>` is the pull request's full head commit.

Before `gh` starts, the Kit's hook reads the pull request and its base settings. These are its answers for three pull requests:

| Mode | The pull request | The hook's answer |
| --- | --- | --- |
| Walk | Any | `merge denied: in Walk the owner merges every pull request; ask the owner to merge PR #12` |
| Flight | Changes `AGENTS.md` | `merge denied: PR #12 touches the Protected set (AGENTS.md); the owner merges it in GitHub's web interface` |
| Flight | Changes one source file, and `devctl check` passed on the head commit | No answer: the hook leaves the command to the Harness's own permissions |

The hook exits 0 each time. Claude Code receives a denial as one line of JSON:

```text
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "merge denied: in Walk the owner merges every pull request; ask the owner to merge PR #12"}}
```

With Agent identity on, the hook denies that direct command at once, with G8, before it reads GitHub:

```text
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "G8: Agent identity is on, so an App makes gh writes; run ./devctl as <role> gh pr merge 12 --squash --match-head-commit 7a1a745983baca4a55bb8f9cdf42d78dc1935c3b"}}
```

The agent runs `./devctl as worker gh pr merge 12 --squash --match-head-commit <sha>` instead. For the third pull request, until the Reviewer App has approved the head commit, the merge guard denies the merge with this reason:

```text
merge denied: PR #12 has no Reviewer App approval of its head 7a1a745983baca4a55bb8f9cdf42d78dc1935c3b; have the Reviewer review that commit, then merge again
```

A stand-in for `gh` answered the hook's GitHub reads, so these decisions are simulated.

Recorded with Kit 0.2.0 on 2026-11-12.

## What a Mode is

The Mode is the owner's choice. The key `[escalation] every_pr` in `.rapid-ship/project.toml` sets it, and CODEOWNERS must match. A new repository starts in Walk.

- **Walk** (`every_pr = true`): CODEOWNERS names the code owner for every path, and the owner merges every pull request.
- **Flight** (`every_pr = false`): CODEOWNERS names only the Protected set. An agent may merge a pull request once `devctl check` passed on its head commit and, with Agent identity, the Reviewer App approved that commit. The owner still merges a pull request that touches the Protected set or declares a removed behavioural test or an overage of the diff cap.
- **Between:** in Flight, the owner can add paths to the Protected set.

Choose Flight when you want agents to merge what passes the checks.

## What enforces it

- The [merge guard](../superpowers/specs/2026-10-14-kit-and-setup-design.md#the-merge-guard) holds each Mode in every setup, in each Harness wired to `devctl hook`. It reads the Mode from `project.toml` at the pull request's base commit, so a pull request cannot change the Mode that judges it.
- With Agent identity and a GitHub ruleset, which public repositories and paid plans have, GitHub also holds the Mode through CODEOWNERS.
- A GitHub Free private repository has no ruleset, so the merge guard alone holds the Mode.
- A Harness without Kit wiring runs no merge guard. Unless Agent identity and a ruleset let GitHub enforce Walk, Walk then rests on advice in the root `AGENTS.md`.

What the trial records show:

**Claude Code.** A [trial on 2026-10-23](../trials/2026-10-23-harness-guardrails.md#step-5-owner-the-merge-guard-agent-identity-off) recorded the merge guard's denials in Sessions. It denied a pending check, a failed check, a Protected-set pull request and a merge without `--match-head-commit`. A Session shows a denial like this:

```text
PreToolUse:Bash hook error: merge denied: PR #2 touches the Protected set (AGENTS.md); the owner merges it in GitHub's web interface
```

Recorded with Kit 0.2.0 on 2026-10-23.

Every Session in [that trial](../trials/2026-10-23-harness-guardrails.md#differences-from-the-expected-decisions) was headless. Not covered: the declaration denials in any recorded Session.

**agy.** A CLI-mode [trial on 2026-10-28](../trials/2026-10-28-agy-hook-outside-repository.md#live-cli-mode-acceptance) recorded `./devctl doctor --settings` passing and the hook denying a force push. Not covered: the merge guard in agy, and agy's ACP mode.

**Codex.** The [hook spike](../trials/2026-10-21-hook-spike.md#answers-step-3) recorded a stand-in hook denying a call in Codex. Not covered: the merge guard in Codex, and a live Session guarded by the Kit's wiring.

**GitHub.** A [trial on 2026-10-21](../trials/2026-10-21-agent-identity.md#rerun-of-the-pending-steps) with Agent identity recorded GitHub refusing a Protected path's merge until the owner approved. It also refused a merge while `devctl check` was pending. Not covered: Walk's `*` line.

## Widen the Mode in one Protected PR

The owner changes the Mode in one pull request, by hand or through any Session. It sets `every_pr = false` and replaces CODEOWNERS' `*` line with the [Protected set](../superpowers/specs/2026-10-14-kit-and-setup-design.md#the-protected-set-and-codeowners), uncommented. This is the settings half, as `git diff -U0` prints it:

```diff
diff --git a/.rapid-ship/project.toml b/.rapid-ship/project.toml
index bb8a77a..d4b134b 100644
--- a/.rapid-ship/project.toml
+++ b/.rapid-ship/project.toml
@@ -22 +22 @@ reviewer_app_slug = ""
-every_pr = true
+every_pr = false
```

Recorded with Kit 0.2.0 on 2026-11-15.

`.rapid-ship/project.toml` and `.github/CODEOWNERS` are both Protected, so the owner merges that pull request in any Mode. Then run `./devctl doctor`. It reads CODEOWNERS on the default branch and reports a mismatch. `./devctl doctor --settings` asks GitHub nothing, so it cannot confirm the live file.

## Who does what

- The owner chooses the Mode and merges what it leaves to them. rapid-ship has no gate into Flight.
- Agents merge with `--match-head-commit`. Without it, the guard denies the merge and names the command to retry.
- `devctl doctor` checks that CODEOWNERS and the ruleset agree with the Mode.

## Limits

- The guard reads `gh pr merge` command lines. A script, or a tool the hook does not see, gets past it.
- It cannot tell which Session wrote a change. With Agent identity it counts any approval from the Reviewer App.

## Next

- [Agent identity](agent-identity.md) covers the Reviewer App's part in Flight.
- [Guardrails and their limits](guardrails-and-their-limits.md) covers what the guardrails miss.
- [Settings files](../reference/settings-files.md) lists the `[escalation]` key.
