---
title: devctl hook
sidebar_position: 4
status: built
status_detail: plans 2 to 6
---

# devctl hook

`devctl hook` is the one command that holds the Kit's Harness guardrails and the merge guard. A Harness calls it before a wired tool runs, and it answers in that Harness's protocol ([Spec 1, devctl hook](../superpowers/specs/2026-10-14-kit-and-setup-design.md#devctl-hook)).

The runs use a new Python project from `rapid-ship init --stack python --owner example-owner --repository example-owner/my-project`. It is in Walk with Agent identity off, unless a run says otherwise. A stand-in for `gh` answered the merge guard's reads, so those decisions are simulated.

## Synopsis

```text
./devctl hook [-h] [harness] [event]
./devctl hook claude pre-tool
./devctl hook agy pre-tool
./devctl hook codex pre-tool
```

| Argument | Accepts | Default | Effect |
| --- | --- | --- | --- |
| `harness` | `claude`, `agy` or `codex` | None | Selects the protocol. A missing or unknown value exits 1 |
| `event` | `pre-tool` | None | A missing or other value is a usage error |
| `-h`, `--help` | None | Off | Prints the help text and exits 0 |

## What it reads

It reads the Harness's pre-tool event from stdin ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#devctl-hook)):

| Harness | Fields it reads | Tools it reads |
| --- | --- | --- |
| Claude Code | `hook_event_name` (`PreToolUse`), `cwd`, `tool_name`, `tool_input` | `Bash` and `Monitor` (`command`), `Edit`, `Write` and `MultiEdit` (`file_path`), `NotebookEdit` (`notebook_path`) |
| agy | The first of `workspacePaths`, `toolCall.name`, `toolCall.args` | `run_command` (`CommandLine`), `write_file` and `edit_file` (`Path`), as agy 1.4.7 sent them ([hook spike](../trials/2026-10-21-hook-spike.md#what-the-runs-show)) |
| Codex | The same four fields as Claude Code | `Bash` (`command`, shell text) and `apply_patch` (`command`, a patch), as Codex CLI 0.163.0 sent them ([hook spike](../trials/2026-10-21-hook-spike.md#other-observations)) |

Any other tool gets no decision. agy sends no `cwd`: a call's `Cwd` argument, resolved against the first workspace path, stands in, else that path does.

For `apply_patch`, the hook reads the file operations of the patch, not its content. It takes each `*** Add File:`, `*** Update File:`, `*** Delete File:` and `*** Move to:` path, so both sides of a move. Each path resolves lexically against `cwd`, without following symlinks.

The repository is the nearest ancestor of the edited path, or of `cwd` for a shell command, that holds `.git`. A `git -C`, `cd` or `gh --repo` target does not change it. A patch can write paths in several repositories, and the hook judges each path in its own. Outside every repository the hook reads no settings: `G5`, `G7` and `G8` give no decision, and the guard denies every merge. From a repository it reads:

| Source | What it reads | When |
| --- | --- | --- |
| `.rapid-ship/project.toml` | Whether both Apps are recorded, `[github] repository` and [`[escalation] protected_edits`](settings-files.md#projecttoml) | Every call |
| CODEOWNERS | The Protected-set patterns, commented out or not, never `*`. The first of `.github/CODEOWNERS`, `CODEOWNERS` and `docs/CODEOWNERS` | Every call |
| Local git | The default branch (`refs/remotes/origin/HEAD`, else `main` and `master`) and the current branch | A `git push`, a `gh api` ref write, or a `gh pr merge` that names no pull request |
| GitHub | The pull request, its base settings, files, check runs and, with Agent identity on, reviews, by `gh api --method GET` | `gh pr merge` only |

## What it answers

| Outcome | Claude Code | agy | Codex |
| --- | --- | --- | --- |
| Deny | One line of JSON, `permissionDecision` `deny` with `permissionDecisionReason`, exit 0 | `{"decision": "deny", "reason": "<reason>"}`, exit 0 | The same line as Claude Code, exit 0 |
| Ask | The same line with `ask`, exit 0 | Never: the hook skips `G5` for agy | Never: the hook skips `G5` for Codex, which runs an ask without a prompt |
| No decision | No output, exit 0 | `{"decision": "allow"}`, exit 0. agy hands the call to its next hook or its own permission flow, so this approves nothing | No output, exit 0 |
| devctl fails | One stderr line, no output, exit 1. The call goes through | The same stderr line, and a deny with that line as the reason, exit 0 | As Claude Code: one stderr line, no output, exit 1. The call goes through |

[Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#harness-guardrails) and the [hook spike](../trials/2026-10-21-hook-spike.md#answers-step-3) describe the exits. The hook's own answers never exit 2.

| Exit | Meaning |
| --- | --- |
| 0 | The hook answered. In agy, a failure or a bad event argument is also an answer: a deny |
| 1 | Claude Code and Codex: devctl failed, or the event argument is bad. Any Harness: the Harness is missing or unknown |
| 2 | No hook answer. Claude Code and Codex read exit 2 as block. argparse (extra argument, unknown option) and `uv` (no Python) exit 2 |
| Other, such as 127 (no `uv`) | No hook answer. [Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#harness-guardrails) says Claude Code lets the call through and agy blocks it. Not covered: Codex |

Save this event as `event.json`. Its `cwd` need not exist, because `G2` reads no settings and needs no repository.

```json
{"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": "git push --force origin HEAD:topic"}, "cwd": "/work/my-project"}
```

**Terminal**

```sh
./devctl hook claude pre-tool < event.json
```

Expected result:

```text
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "G2: a force push rewrites published history; push without --force, -f, --force-with-lease, --force-if-includes or a + refspec, and merge the base branch instead"}}
```

The command exits 0. agy sends a different event, which you save as `agy-event.json`:

```json
{"toolCall": {"name": "run_command", "args": {"CommandLine": "git push --force origin HEAD:topic"}}, "workspacePaths": ["/work/my-project"]}
```

**Terminal**

```sh
./devctl hook agy pre-tool < agy-event.json
```

Expected result:

```text
{"decision": "deny", "reason": "G2: a force push rewrites published history; push without --force, -f, --force-with-lease, --force-if-includes or a + refspec, and merge the base branch instead"}
```

The command exits 0. Codex sends the same fields, and an `apply_patch` event carries a patch in `tool_input.command`. No Codex Session ran for this page: the example pipes an event to the hook. Save this event as `codex-event.json`, with `cwd` set to your project's absolute path, because `G4` needs a repository:

```json
{"hook_event_name": "PreToolUse", "tool_name": "apply_patch", "tool_input": {"command": "*** Begin Patch\n*** Add File: notes.txt\n+hello\n*** Update File: .rapid-ship/kit.lock\n@@\n-x\n+y\n*** End Patch"}, "cwd": "/work/my-project"}
```

**Terminal**

```sh
./devctl hook codex pre-tool < codex-event.json
```

Expected result:

```text
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "G4: rapid-ship writes .rapid-ship/kit.lock; change Kit files with rapid-ship sync instead"}}
```

The command exits 0. The patch's second operation writes `.rapid-ship/kit.lock`, so `G4` denies the whole patch.

Save this Claude Code event as `edit-event.json`, with both paths set to your project's absolute path:

```json
{"hook_event_name": "PreToolUse", "tool_name": "Edit", "tool_input": {"file_path": "/work/my-project/AGENTS.md"}, "cwd": "/work/my-project"}
```

**Terminal**

```sh
./devctl hook claude pre-tool < edit-event.json
```

Expected result, with `protected_edits = true`:

```text
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "ask", "permissionDecisionReason": "G5: AGENTS.md is in the Protected set (CODEOWNERS pattern /**/AGENTS.md); the owner approves this edit"}}
```

With [`protected_edits = false`](settings-files.md#projecttoml) the command prints nothing. Both runs exit 0.

An event that is not JSON makes devctl fail:

**Terminal**

```sh
printf 'not json' | ./devctl hook claude pre-tool
```

Expected result, on stderr only:

```text
devctl hook: internal error: the event is not JSON: Expecting value: line 1 column 1 (char 0); the tool call goes through
```

The command exits 1, and `codex` in its place gives the same output and exit code. With `agy` in its place, the line also goes to stderr, and stdout holds a deny:

```text
{"decision": "deny", "reason": "devctl hook: internal error: the event is not JSON: Expecting value: line 1 column 1 (char 0); devctl hook denies the call until this is fixed"}
```

That command exits 0.

Recorded with Kit 0.2.0 on 2026-11-15.

In headless Claude Code Sessions, a deny showed as `PreToolUse:<tool> hook error: <reason>` and a `G5` ask as the reason alone ([guardrails trial](../trials/2026-10-23-harness-guardrails.md#differences-from-the-expected-decisions)).

Recorded with Kit 0.2.0 on 2026-10-23.

## Rules

`All` means Claude Code, agy and Codex. The first deny wins, and a deny beats an ask. A simple command meets `G1`, `G2`, `G3`, `G7`, `G8` in that order, an edit `G4`, then `G5` unless `protected_edits` is `false`.

| Rule | Condition | Harnesses | Agent identity | Message |
| --- | --- | --- | --- | --- |
| `G1` | Denies `--no-verify` (or a prefix git reads as it), `git commit -n`, and `-c`, `--config-env` or `GIT_CONFIG*` that sets `core.hooksPath` or an alias | All | Either | `G1: --no-verify, git commit -n and a core.hooksPath set on the command line skip the pre-commit hook, and an alias set there hides its command from devctl hook; run the command without them, and fix what the pre-commit hook reports` |
| `G2` | Denies `git push` with `--force`, `-f`, `--force-with-lease`, `--force-if-includes` or a refspec that starts with `+` | All | Either | `G2: a force push rewrites published history; push without --force, -f, --force-with-lease, --force-if-includes or a + refspec, and merge the base branch instead` |
| `G3` | Denies another way to land a change on the default branch | All | Either | `G3: <form> lands a change on the default branch outside the merge guard; open a pull request and merge it with gh pr merge <number>, without --admin` |
| `G4` | Denies a file-edit tool that writes `.rapid-ship/kit.lock`, in any letter case. A shell command that writes it is not seen | All | Either | `G4: rapid-ship writes .rapid-ship/kit.lock; change Kit files with rapid-ship sync instead` |
| `G5` | Asks when a file-edit tool writes a Protected-set path, in any letter case. A shell command that writes it is not seen | Claude Code, unless `protected_edits` is `false` | Either | `G5: <path> is in the Protected set (CODEOWNERS pattern <pattern>); the owner approves this edit` |
| `G7` | Denies `git push` in any form | All | On | `G7: Agent identity is on, so the Worker App pushes; run ./devctl as worker push` |
| `G8` | Denies a `gh pr` or `gh issue` subcommand that is not a read, or a `gh api` call that is not a read | All | On | `G8: Agent identity is on, so an App makes gh writes; run ./devctl as <role> gh <arguments>` |
| Merge guard | Denies an agent's `gh pr merge`, also through a wrapper such as `env` or `timeout`, or through `./devctl as <role> gh` | All | Either | The next table |

`<number>` in `G3` and `<role>` in `G8` are literal text. `<path>` is relative to the repository root, `<pattern>` is the CODEOWNERS pattern that covers it, and `<arguments>` is the denied `gh` command's arguments. `<form>` is `gh pr merge --admin` or `a git push to the default branch`. It can also be `a gh api write to a merge, ref or contents endpoint` or `a GraphQL merge or ref mutation`. `G8` never applies to `./devctl as <role> gh`. In Codex, `G4` judges each path of an `apply_patch` patch. [Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#harness-guardrails) lists the reads of `G8`, and [the merge guard](../superpowers/specs/2026-10-14-kit-and-setup-design.md#the-merge-guard) the forms of `G3`. No rule has the number `G6`.

## Merge guard

The guard reads GitHub only for `gh pr merge` ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#the-merge-guard)). It reads `project.toml` and CODEOWNERS at the pull request's base commit, never its head. From them it takes the Mode, both Apps, `[tests] unit` and the Protected set. With no CODEOWNERS file on the base, it uses the Kit's seeded Protected set. It denies with the first message that applies, else gives no decision.

| Denies when | Message |
| --- | --- |
| In Walk | `merge denied: in Walk the owner merges every pull request; ask the owner to merge PR #<n>` |
| The pull request touches the Protected set, or changes an existing Corrections ledger entry | `merge denied: PR #<n> touches the Protected set (<paths>); the owner merges it in GitHub's web interface` |
| In Flight, the Evidence section declares a removed behavioural test or an overage of the diff cap | `merge denied: PR #<n> declares <what>, so the owner merges it` |
| `devctl check` has not passed on the head commit | `merge denied: devctl check on PR #<n> at <commit> is <state>; wait for it to pass or fix what it reports, then merge again` |
| With Agent identity, the Reviewer App has not approved the head commit | `merge denied: PR #<n> has no Reviewer App approval of its head <commit>; have the Reviewer review that commit, then merge again` |
| The command lacks `--match-head-commit` set to the head commit | `merge denied: PR #<n> merges only at the checked head <commit>; run <command> --match-head-commit <commit>` |
| The guard cannot check the merge | `merge denied: the merge guard cannot check this merge: <reason>; fix that, then merge again` |

`<what>` is `a removed behavioural test`, `an overage of the diff cap`, or both joined by `and`. A declared removed unit test does not stop a merge. `<state>` is `missing` without a run, then the run's status such as `in_progress`, then its conclusion. `<command>` is the denied command without its `--match-head-commit`. `<reason>` is `gh`'s first error line, such as `Not Found`, or the cause that the code names. The guard also denies before a read that could end over 300 seconds after the hook started.

Recorded with Kit 0.2.0 on 2026-11-13.

## When it cannot decide

- **The event is unreadable:** not JSON, the wrong `hook_event_name`, a missing field or a relative `cwd`. The failure answers above apply.
- **A Codex patch is unreadable:** the text is not a patch, lacks `*** End Patch` or holds an unknown file operation. An Add line without `+`, a Delete with content, an Update with no hunk or a malformed hunk also fails. So does an empty or invalid path, or an empty `*** Environment ID:` line. The failure answers apply.
- **The shell cannot split the command line**, as with an unclosed quote. The failure answers apply. If the line holds `gh`, `pr` and `merge` in that order, the guard denies it. The reason starts `shell rules cannot split the command line`.
- **A settings file is unreadable or invalid.** This covers `project.toml` and CODEOWNERS. `G1` to `G4` still apply. `G5`, `G7` and `G8` give no decision, and the guard denies every merge with the reason ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#harness-guardrails)).
- **CODEOWNERS is missing.** The Protected set is empty, so `G5` asks for nothing, and `devctl doctor` reports the file.
- **`protected_edits` is `false`.** `G5` gives no decision, and every other rule applies as before.

With `every_pr = "yes"` in `project.toml`, a force push got the `G2` deny and this line on stderr:

```text
devctl hook: .rapid-ship/project.toml [escalation] every_pr: expected true or false; G5, G7 and G8 give no decision
```

A merge got this denial:

```text
merge denied: the merge guard cannot check this merge: .rapid-ship/project.toml [escalation] every_pr: expected true or false; fix that, then merge again
```

Recorded with Kit 0.2.0 on 2026-11-13.

## Seeded wiring

`rapid-ship init` seeds three files in the Protected set. The project owns them: `sync` never rewrites a seeded file ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#harness-guardrails)). Claude Code reads `.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash|Edit|Write|MultiEdit|NotebookEdit|Monitor",
        "hooks": [
          {
            "type": "command",
            "command": "\"$CLAUDE_PROJECT_DIR\"/devctl hook claude pre-tool"
          }
        ]
      }
    ]
  }
}
```

agy reads `.agents/hooks.json`. The managed `.agents/devctl` forwards to the root `devctl`, so the command launches from the root or from `.agents/`:

```json
{
  "devctl": {
    "PreToolUse": [
      {
        "matcher": "run_command|write_file|edit_file",
        "hooks": [
          {
            "type": "command",
            "command": "./devctl hook agy pre-tool",
            "timeout": 600
          }
        ]
      }
    ]
  }
}
```

Codex reads `.codex/hooks.json`. The seed sets no `timeout`, and Codex's documented default is 600 seconds ([hook spike](../trials/2026-10-21-hook-spike.md#what-each-harness-documents)). The command resolves `devctl` from the Session's Git top level, so a linked worktree runs its own copy:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash|apply_patch",
        "hooks": [
          {
            "type": "command",
            "command": "\"$(git rev-parse --show-toplevel)/devctl\" hook codex pre-tool"
          }
        ]
      }
    ]
  }
}
```

Codex runs the hook only after the owner reviews and trusts this definition in `/hooks`. A changed definition needs a new review ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#harness-guardrails); [hook spike](../trials/2026-10-21-hook-spike.md#codex-review-step-4)).

`devctl doctor` checks them in the items `Claude Code wiring`, `agy wiring` and `Codex wiring`. [devctl doctor and devctl as](devctl-doctor-and-as.md#items) and [Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#devctl-doctor) list what each accepts. No item shows that a live Session runs the hook.

## Not covered

- Any other Harness.
- A live Codex Session guarded by the Kit's wiring, and another Codex version than 0.163.0.
- A patch event from a Codex subagent or headless Session. The recorded events hold one `apply_patch` event, an `Update File` from an interactive Session ([hook spike](../trials/2026-10-21-hook-spike.md#recovered-codex-events-added-2026-10-28)). Add, Delete and Move patches are offline simulations ([Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md#harness-guardrails)).
- agy's ACP mode. The one recorded live Session in which agy launched the seeded hook directly ran in CLI mode ([trial on 2026-10-28](../trials/2026-10-28-agy-hook-outside-repository.md#live-cli-mode-acceptance)).
- The merge guard in agy, and its declaration denials in any recorded Session.
- An owner declining the `G5` ask in an interactive Session.
- A live Claude Code Session with `protected_edits` set to `false`.

## Next

See [Guardrails and their limits](../concepts/guardrails-and-their-limits.md), and [devctl doctor and devctl as](devctl-doctor-and-as.md) for `devctl as`, which `G7` and `G8` name.
