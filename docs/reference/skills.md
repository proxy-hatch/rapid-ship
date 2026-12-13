---
title: Skills
sidebar_position: 8
status: built
status_detail: plan 7 and Spec 3
---

# Skills

The Kit ships twelve skills. `rapid-ship init` installs eleven, and `[kit] optional` adds the twelfth, `rs-contribute`. This page says what each skill is for, who starts it and what it changes ([Spec 1, Skills in the Kit](../superpowers/specs/2026-10-14-kit-and-setup-design.md#7-skills-in-the-kit)).

## Skills for engineering

Seven skills guide an agent through engineering work. None sets `disable-model-invocation`, so the Kit leaves each open to an agent whose task fits its description, and to you by name. They sit on rung 3 of [the four rungs](../concepts/four-rungs.md): advice, not checks.

| Skill | What it is for | Who starts it, and when |
| --- | --- | --- |
| `rs-codebase-design` | Design deep modules: a lot of behaviour behind a small interface, placed at a clean seam, testable through that interface. | An agent or you, to design or improve a module's interface, find deepening opportunities or decide where a seam goes |
| `rs-diagnosing-bugs` | Diagnosis loop for hard bugs and performance regressions. | An agent or you, when something is broken, throwing, failing or slow, or you say "diagnose" or "debug this" |
| `rs-ponytail` | Build only what the task needs while keeping required behaviour, validation and checks. | An agent or you, before implementing or reviewing a change. The seeded root guide names it |
| `rs-pr` | The template for a pull request body: Summary, Evidence and Merge Danger. | An agent or you, when writing a pull request body |
| `rs-tdd` | Test-driven development: the red → green loop, and the reference that makes it produce tests worth keeping. | An agent or you, to build a feature or fix a bug test-first, or when you want integration tests |
| `rs-writing` | Clear technical writing: guidance for commits, PRs, reviews, documentation, code comments, agent reports and instructions. | An agent or you, when writing prose such as commits, PRs, reviews, documentation and comments. The seeded root guide names it |
| `rs-writing-for-agents` | Reference for writing any document an agent consumes: a skill, an `AGENTS.md` or `CLAUDE.md`, a doc reached by a pointer. | An agent or you, when creating or editing skills, or changing `AGENTS.md` or `CLAUDE.md` |

The seven write nothing of their own. The agent applies them to the code, tests, pull request bodies and documents of your task.

## Skills you start

Five skills set `disable-model-invocation: true`, which marks each one for you to start by name. Spec 1 calls [`rs-setup`](../superpowers/specs/2026-10-14-kit-and-setup-design.md#8-rs-setup), [`rs-health`](../superpowers/specs/2026-10-14-kit-and-setup-design.md#9-rs-health) and [`rs-contribute`](../superpowers/specs/2026-10-14-kit-and-setup-design.md#rs-contribute) user-invoked, and Spec 3 says the same of [`rs-garden`](../superpowers/specs/2026-10-16-metrics-and-gardening-design.md#10-gardening-and-rs-garden) and [`rs-preflight`](../superpowers/specs/2026-10-16-metrics-and-gardening-design.md#11-rs-preflight).

| Skill | What it is for | When you start it |
| --- | --- | --- |
| `rs-setup` | Set up a new repository, or adopt an existing one, after `rapid-ship init` vendored the Kit. | After `rapid-ship init`, in a Session on the `rapid-ship/init` branch |
| `rs-health` | Audit a repository against rapid-ship's standards and return proposed tasks. | When `rs-setup` offers it for an existing repository, and any time after |
| `rs-garden` | [Run a gardening pass](../guides/run-a-gardening-pass.md): record new Corrections, find drift, propose prevention tasks and fix doc-only drift in one PR. | By hand, or from a scheduler you choose. rapid-ship advises a pass at least weekly and before each Pre-flight |
| `rs-preflight` | Run a [Pre-flight](../guides/prepare-for-flight.md): review metrics, Alarms, gardening and what holds each Mode before widening it toward Flight. | Before each step toward Flight, once PRs are merged to measure, and after an incident or a change in how the project runs |
| `rs-contribute` (optional) | Send a fix for a rapid-ship Kit file back to rapid-ship as a pull request. | When a Kit file has a problem that you want fixed in rapid-ship itself |

What each one writes or changes:

| Skill | Writes or changes |
| --- | --- |
| `rs-setup` | Documents, Patterns, check settings, Suggested thresholds, CODEOWNERS and `project.toml`, committed on `rapid-ship/init`. Each outside write, such as the ruleset, waits for your yes |
| `rs-health` | Nothing in the repository. It returns proposed tasks and, for the ones you pick, writes them to a tracker the Harness reaches |
| `rs-garden` | One pull request with new Corrections ledger entries, doc-only fixes and an updated `last-pass.toml`. Proposed tasks go to a tracker |
| `rs-preflight` | A review and, with your yes, one pull request: Suggested thresholds, project-defined metrics and the metrics Action. Proposed tasks go to a tracker |
| `rs-contribute` | After your yes: a fork, a clone and a branch with the template fix. You run the push and pull request commands |

Neither `rs-garden` nor `rs-preflight` merges a pull request or changes the Mode. The specs describe [`rs-setup`](../superpowers/specs/2026-10-14-kit-and-setup-design.md#8-rs-setup), [`rs-health`](../superpowers/specs/2026-10-14-kit-and-setup-design.md#9-rs-health), [`rs-garden`](../superpowers/specs/2026-10-16-metrics-and-gardening-design.md#10-gardening-and-rs-garden) and [`rs-preflight`](../superpowers/specs/2026-10-16-metrics-and-gardening-design.md#11-rs-preflight).

## How the Kit installs and updates a skill

- Each skill is one directory, `.agents/skills/<name>/`. Claude Code reads a relative symlink to it, `.claude/skills/<name>` ([Spec 1, Skills layout](../superpowers/specs/2026-10-14-kit-and-setup-design.md#skills-layout)).
- `rapid-ship init` installs every skill except the optional one.
- `rapid-ship sync` replaces a skill file that you have not edited with the new template. A file that you edit or delete becomes yours, and `sync --revert <path>` gives it back ([rapid-ship CLI](rapid-ship-cli.md#sync)).
- `[kit] optional` in `.rapid-ship/project.toml` names the optional skill, and the next `sync` installs it. The key also names a Kit file, the metrics workflow ([Settings files](settings-files.md#projecttoml)).
- `[kit] exclude` lists a Kit file or directory that you own instead. Excluding a skill's directory also excludes its `.claude/skills` link ([Spec 1, Who owns what](../superpowers/specs/2026-10-14-kit-and-setup-design.md#who-owns-what)).
- `sync` never touches a skill of your own under `.agents/skills/` ([Spec 1, Who owns what](../superpowers/specs/2026-10-14-kit-and-setup-design.md#who-owns-what)).

A [research report](../trials/2026-10-16-skills-layout.md#0-local-tests-primary-evidence) tested this layout on scratch projects. Claude Code 2.1.287 discovered the link, and agy 1.4.0 and Codex CLI 0.162.0 listed the directory.

The examples assume a project from `rapid-ship init --stack python`. They write `rapid-ship`; run it with `uvx`, as the [rapid-ship CLI](rapid-ship-cli.md#synopsis) page shows. The first lists the skills that `init` installed:

**Terminal**

```sh
ls .agents/skills
```

Expected result:

```text
rs-codebase-design
rs-diagnosing-bugs
rs-garden
rs-health
rs-ponytail
rs-pr
rs-preflight
rs-setup
rs-tdd
rs-writing
rs-writing-for-agents
```

The command exits 0. The next reads one Claude Code link:

**Terminal**

```sh
readlink .claude/skills/rs-garden
```

Expected result:

```text
../../.agents/skills/rs-garden
```

The command exits 0. To install `rs-contribute`, set `optional = ["rs-contribute"]` under `[kit]` in `.rapid-ship/project.toml`, then run:

**Terminal**

```sh
rapid-ship sync --in-place
```

Expected result:

```text
Added:
  .agents/skills/rs-contribute/SKILL.md
  .claude/skills/rs-contribute
Wrote the changes to the work tree.
```

The command exits 0.

Recorded with Kit 0.2.0 on 2026-12-01.

## Where the engineering skills come from

Five of the seven are edited copies of skills by Matt Pocock, pinned at one upstream commit: `rs-tdd`, `rs-diagnosing-bugs`, `rs-pr`, `rs-codebase-design` and `rs-writing-for-agents`. `rs-ponytail` adapts Dietrich Gebert's Ponytail. `rs-writing` adapts skills by Vinnie Mazza and Dustin Yuchen Teng. `rs-pr` also credits Dex Horthy's HumanLayer skill. The [credits page](../credits.md) links each source.

## Not covered

- A live Session in agy or Codex that ran `rs-setup` or `rs-health`. No trial record shows one. The [rs-setup and rs-health trial](../trials/2026-12-10-rs-setup-and-rs-health.md) ran both in Claude Code.
- A Session of `rs-garden` or `rs-preflight` in Codex or agy. No record shows one either. The [metrics and gardening trial](../trials/2026-12-10-metrics-and-gardening.md) ran both in Claude Code, and its unattended `claude -p` pass of `rs-garden` stopped at its first step.
- A recorded Session that ran `rs-diagnosing-bugs`, `rs-codebase-design` or `rs-contribute`, and what each Harness does with `disable-model-invocation`. The research report listed skills and ran none.
- An agent that follows a skill. Tests run the agent commands of `rs-health`, `rs-garden`, `rs-preflight` and step 10 of `rs-setup` through the hook's rules. That checks the commands only.

## Next

See [Modes: Walk to Flight](../concepts/modes.md) for the Mode that `rs-preflight` reviews, [Settings files](settings-files.md) for `[kit]`, and [The journey](../start/the-journey.md) for what is built. [Metrics](../concepts/metrics.md) and [Corrections and gardening](../concepts/corrections-and-gardening.md) explain what `rs-garden` and `rs-preflight` read.
