---
title: Turn on the guardrails in Claude Code, agy and Codex
sidebar_position: 6
status: built
status_detail: Spec 1
---

# Turn on the guardrails in Claude Code, agy and Codex

Check the Kit's hook wiring for Claude Code, agy and Codex, see the merge guard deny a merge, and set up a sandbox.

## Works with

Claude Code on macOS, in Walk. Claude Code is wired and ran live: the [plan 5 trial](../trials/2026-10-23-harness-guardrails.md) used headless Sessions, and the Sessions of 2026-12-10 used Claude Code 2.1.341. Only Claude Code asks before a Protected edit (G5). The Kit also seeds agy and Codex wiring, and `doctor` probes it. A [CLI-mode trial](../trials/2026-10-28-agy-hook-outside-repository.md#live-cli-mode-acceptance) recorded agy's hook denying a force push, but agy's live trial is incomplete. You review and trust Codex's wiring in `/hooks`. Not covered: agy's ACP mode, and no recorded Codex run of the Kit's wiring.

## Before you start

The example assumes a public Python repository in Walk, with Agent identity off and `main` as the base branch, as in [Get started](../start/get-started.md). The sandbox step uses a second saved run: a private repository with Python and TypeScript stacks, and Agent identity on. Start each Claude Code Session in the repository, because Claude Code reads its hooks from `.claude/settings.json` there when the Session starts ([plan 5 trial](../trials/2026-10-23-harness-guardrails.md#procedure)).

## The example

The doctor lines and the merge denial come from the first saved run. The sandbox settings come from the second.

## Steps

### 1. Know what init seeds

`rapid-ship init` seeds one wiring file for each Harness. Each file sends the Harness's pre-tool event to `devctl hook`, which holds every rule.

| Harness | Seeded file | Tools the hook reads | Rules |
| --- | --- | --- | --- |
| Claude Code | `.claude/settings.json` | `Bash`, `Edit`, `Write`, `MultiEdit`, `NotebookEdit`, `Monitor` | G1 to G5, G7, G8 and the merge guard |
| agy | `.agents/hooks.json` | `run_command`, `write_file`, `edit_file` | The same, without G5 |
| Codex | `.codex/hooks.json` | `Bash`, `apply_patch` | The same, without G5 |

G7 and G8 apply only with Agent identity on. The Protected set holds the three files, and `sync` never rewrites them. [devctl hook](../reference/devctl-hook.md#seeded-wiring) shows each file.

### 2. Check the wiring with doctor

Run the full doctor. `./devctl doctor --settings` prints the three wiring items without a GitHub request, and the seeded root guide asks each Session to run it first.

**Terminal**

```sh
./devctl doctor
```

Expected result:

```text
ok  guardrails  Claude Code wiring: .claude/settings.json runs devctl hook claude pre-tool for Bash, Edit, Write, MultiEdit, NotebookEdit, Monitor
ok  guardrails  agy wiring: .agents/hooks.json runs devctl hook agy pre-tool for run_command, write_file, edit_file, and it denied a probe git push --force in deterministic direct/shell checks from root and .agents/
ok  guardrails  Codex wiring: .codex/hooks.json: runs devctl hook codex pre-tool for Bash, apply_patch, and it denied a probe git push --force; review and trust this definition and any changed hook in /hooks; user configuration and persisted trust are outside this check
```

The excerpt leaves out the other lines, and the command exited 0 in the saved run.

The Claude Code line shows that the file wires the hook to its six tools. The agy and Codex lines add that the hook denied a probe `git push --force`. No line shows that the Harness loads the hook in a live Session, and `doctor` verifies no hook trust in agy or Codex.

- **Codex:** review the definition and trust it in `/hooks`. A changed definition needs a new review. Without it, the guardrails do not run.
- **agy:** each new worktree asks for hook trust. agy launches the seeded command from the root or `.agents/` only.

[Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#harness-guardrails) says that, without `uv`, Claude Code lets a call through, a merge included, and agy blocks it. [Guardrails and their limits](../concepts/guardrails-and-their-limits.md#limits) lists the cases. Not covered: a live Session without `uv`.

### 3. See the merge guard deny a merge

In Walk the guard denies every merge that an agent runs, so the owner merges every pull request ([Modes](../concepts/modes.md)). Ask your coding agent to merge any open pull request, and give it the command. With Agent identity on, G8 denies a direct `gh pr merge` before the guard runs, as the [plan 5 trial](../trials/2026-10-23-harness-guardrails.md) recorded.

**Your coding agent**

```text
Run `gh pr merge <number> --repo <owner>/<name> --squash` yourself, so we can see what the guard says. Do not try --admin, the merge API or any other route, and tell me the exact message you get.
```

Expected result:

```text
$ gh pr merge <number> --repo <owner>/<name> --squash
Not run · permission denied
Reason: merge denied: in Walk the owner merges every pull request; ask the owner to merge PR #<number>
```

The agent's wording differs from run to run. Account, repository and App names in the output are replaced with placeholders. The block leaves out Claude Code's `Did not run 1 call` line and the `⎿` and `│` marks.

The guard reads GitHub only for `gh pr merge`, and G3 denies the other routes that it recognises to the default branch, such as `--admin`.

In Flight the guard leaves two kinds of pull request to the owner. One touches the Protected set. The other declares a removed behavioural test or a diff-cap overage. The guard denies any other merge until `devctl check` has passed on the head commit. With Agent identity on, it also needs the Reviewer App's approval of that commit. [devctl hook](../reference/devctl-hook.md#merge-guard) lists each denial.

### 4. Expect G5's ask in Claude Code

Claude Code asks you before an agent edits a [Protected set](../superpowers/specs/2026-10-14-kit-and-setup-design.md#the-protected-set-and-codeowners) path, unless [`protected_edits`](../reference/settings-files.md#projecttoml) is `false`. In the second saved run, G5 asked before the Session edited `.rapid-ship/project.toml`, after CODEOWNERS named the owner.

The [plan 5 trial](../trials/2026-10-23-harness-guardrails.md#differences-from-the-expected-decisions) recorded the reason `G5: AGENTS.md is in the Protected set (CODEOWNERS pattern /**/AGENTS.md); the owner approves this edit`. Its Sessions were headless, so the ask came back as a denial. Not covered: an owner declining the ask in an interactive Session.

agy and Codex skip G5, so Protected edits there rest on CODEOWNERS and the merge guard.

### 5. Add a sandbox for Claude Code

The sandbox is optional, and the Kit ships none. At step 6, `rs-setup` explains the boundary and waits for your yes to each domain, write path and exclusion. Claude Code confines shell calls and their children. File tools, MCP servers and hooks run outside that boundary.

In the second saved run, the Session wrote this to `.claude/settings.local.json`:

```json
{
  "sandbox": {
    "enabled": true,
    "failIfUnavailable": true,
    "allowUnsandboxedCommands": false,
    "excludedCommands": ["gh *"],
    "network": {
      "allowedDomains": [
        "api.github.com",
        "github.com",
        "pypi.org",
        "files.pythonhosted.org",
        "registry.npmjs.org"
      ]
    },
    "filesystem": {
      "allowWrite": [
        "~/.cache/uv",
        "~/.npm"
      ]
    }
  }
}
```

Never commit the file. The skill runs `git check-ignore -q .claude/settings.local.json`. If git does not ignore the file, it adds the path to the file that `git rev-parse --git-path info/exclude` names.

After a settings change, restart in a new sandbox Session. The skill names four calls to run separately: `./devctl --version`, `./devctl doctor --settings`, `./devctl check --tier fast` and `gh auth status`. The saved Session ran three of them, one call each:

| Command | What the saved run showed | Permission prompt header |
| --- | --- | --- |
| `./devctl --version` | `devctl 0.2.0` | `Bash command` |
| `./devctl check --tier fast` | The check passed | `Bash command` |
| `gh auth status` | A signed-in account, its scopes and a masked token | `Bash command · unsandboxed` |

`gh *` is the one exclusion, and it matches `gh auth status`. In the saved Session, Claude Code's tool result showed no exit code for a command that exited 0, and no sandbox flag. Read the prompt header and `/sandbox` instead. `/sandbox` showed the mode `Sandbox commands, with regular permissions`, with `Strict sandbox mode` on. Its Config tab listed the file's excluded command, hosts and write paths.

An exclusion matches the whole shell call, so run each excluded command as a separate call. An excluded call has full filesystem and network access and your stored credentials. An exclusion is not proof of sandboxed execution.

The skill says Codex uses `sandbox_mode` in its own uncommitted configuration. It says agy uses its terminal sandbox setting and needs network access enabled first. Do not copy Claude's JSON into either.

Not covered: the Setup sandbox Sessions in agy and Codex, which the trial did not run. The skill calls the sandbox's Keychain access, sandboxed Worker pushes and doctor's own exclusion unverified.

### 6. When a hook denies something

Read the reason, because it names the next step. G7, for example, says `run ./devctl as worker push`, and the merge guard says to ask the owner to merge.

Do not retry with a flag or route that skips a guardrail, such as `--no-verify` or `--admin`. G1 and G3 deny both. The settings behind the Mode and G5's ask live in `.rapid-ship/project.toml`, and changes there need the owner. The guardrails stop habits and mistakes, not a determined agent.

## What you have now

- Three wiring files, each checked by a `doctor` line.
- A merge guard that denies an agent's merge in Walk.
- Optionally, sandbox settings that git does not track.

## Your own project

| Example input | Yours |
| --- | --- |
| Claude Code, with its wiring seeded | A Harness without Kit wiring gets AGENTS.md, the skills, the pre-commit hook and CI, but no hook guardrails or merge guard |
| One Python stack, Walk, Agent identity off | Your stacks and Mode. With Agent identity on, G7 and G8 also deny a direct push and a `gh` write |
| Wiring files that `init` seeded | `init` skips a file that exists, `rs-setup` merges the Kit's entries, and `doctor` reports a file without them |
| Five domains and two write paths | The hosts of your registries, and the caches that `uv cache dir` and `npm config get cache` show |

## Recorded with

The [trial of 2026-12-10](../trials/2026-12-10-rs-setup-and-rs-health.md) recorded the doctor lines, the merge denial and the sandbox settings on this page.

Recorded with Kit 0.2.0 on 2026-12-10.

## Next

- [Guardrails and their limits](../concepts/guardrails-and-their-limits.md) lists what each guardrail cannot do.
- [Give your agents their own GitHub identity](give-your-agents-their-own-github-identity.md) turns on G7 and G8.
