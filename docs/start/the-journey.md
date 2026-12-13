---
title: The journey
sidebar_position: 2
status: built
status_detail: plans 1 to 7 and Spec 3
---

# The journey

[Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md) is built in seven plans and [Spec 3](../superpowers/specs/2026-10-16-metrics-and-gardening-design.md) adds metrics, and this page says which parts work today and what comes next.

## What you can do today

You can take a Python repository from its first check to Flight. In Walk you merge every pull request. In Flight agents merge those that pass the checks, and you merge the rest.

- Vendor the Kit with `rapid-ship init --stack python` or `--stack typescript`, or with `--stack agnostic` for a repository without a language stack. Repeat `--stack NAME=DIRECTORY` for each stack of a repository with several. Run `./devctl check` yourself. The pre-commit hook and CI run it too.
- The Kit wires the guardrails and the merge guard to Claude Code, agy and Codex; the recorded runs below show what each covered. Optionally, give your agents two GitHub Apps of their own with Agent identity.
- Stay in Walk, or choose Flight ([Modes: Walk to Flight](../concepts/modes.md)).
- Run [`./devctl metrics`](../reference/devctl-metrics.md) to read Revisions (which need Agent identity), Reverts, Red merges, Closed unmerged, Corrections and project-defined metrics.

Recorded runs cover the Kit on a new Python project ([hello-rapid-ship, 2026-10-26](../trials/2026-10-26-hello-rapid-ship.md)) and Agent identity ([2026-10-21](../trials/2026-10-21-agent-identity.md) and the [organisation trial of 2026-10-26](../trials/2026-10-26-organisation-trial.md)). They also cover the guardrails in headless Claude Code Sessions ([2026-10-23](../trials/2026-10-23-harness-guardrails.md)) and one agy CLI-mode run that denied a force push ([2026-10-28](../trials/2026-10-28-agy-hook-outside-repository.md)). A [trial of 2026-12-10](../trials/2026-12-10-typescript-and-stacks.md) ran a Python backend with a TypeScript frontend. Its headless Session ran its five commands only after the owner approved an allow rule for each. A [trial of the same day](../trials/2026-12-10-metrics-and-gardening.md) ran `devctl metrics`, the scheduled Action started by hand, and `rs-garden` and `rs-preflight` in Claude Code. Another [trial of that day](../trials/2026-12-10-rs-setup-and-rs-health.md) ran `rs-setup` on three repositories and `rs-health` on one, in Claude Code. One of its Sessions showed the Walk denial.

Not covered: a live Codex Session guarded by the Kit's wiring, the merge guard in agy and Codex, and agy's ACP mode. Also not covered: live Sessions in Flight, and Sessions of `rs-setup`, `rs-health`, `rs-garden` and `rs-preflight` in Codex or agy. Plan 6's trial left out more than one TypeScript stack, and the merge guard and ruleset of its pull request.

## The plans

The State column describes the repository's main branch. Built means that the plan's pull requests are merged. A built plan can still lack a live run, and its cell says so. The [plan index](../superpowers/plans/2026-10-14-kit-and-setup.md) lists each plan.

| Plan | What it gives you | State | Documented in |
| --- | --- | --- | --- |
| 1. Remove the old controller | A clean base: the earlier local orchestrator, called the controller, is removed | Built | [Plan 1](../superpowers/plans/2026-10-14-remove-controller.md) |
| 2. The `rapid-ship` CLI | `init` vendors the Kit, `status` compares it with its lock and `sync` proposes updates | Built | [rapid-ship CLI](../reference/rapid-ship-cli.md) |
| 3. `devctl check` | One check for the pre-commit hook and CI, with the diff policy and the Evidence section | Built | [Evidence, not reports](../concepts/evidence-not-reports.md) |
| 4. Doctor and Agent identity | `devctl doctor`, and `rapid-ship app` with `devctl as`, which give agents two GitHub Apps | Built. Trials: a user account and an organisation | [Agent identity](../concepts/agent-identity.md) |
| 5. Kit standards and Harness guardrails | Seeded documents, starter Patterns, `devctl hook` and the merge guard | Built. Wired for Claude Code, agy and Codex. Not covered: a live Codex Session, the merge guard in agy, and agy's ACP mode | [Modes: Walk to Flight](../concepts/modes.md), [The four rungs](../concepts/four-rungs.md) |
| 6. Several stacks and TypeScript | Several stacks in one repository, each checked in its stack's directory; TypeScript templates and check steps | Built. A [live trial](../trials/2026-12-10-typescript-and-stacks.md) of a Python backend with a TypeScript frontend passed. Not covered: more than one TypeScript stack | [Stacks](../concepts/stacks.md) |
| 7. Skills and this site | Seven engineering skills, `rs-setup`, `rs-health`, `rs-garden`, `rs-preflight` and the optional `rs-contribute`; this site | Built. Not covered: `rs-setup`, `rs-health`, `rs-garden` and `rs-preflight` in Codex or agy | [Skills](../reference/skills.md) |
| Spec 3. Metrics and gardening | `devctl metrics` with basic and project-defined metrics and Suggested thresholds, an optional scheduled Action, the Corrections ledger, `rs-garden` and `rs-preflight` | Built. A [trial](../trials/2026-12-10-metrics-and-gardening.md) ran on 2026-12-10. Not covered: dog-food runs, Codex or agy, an unattended `rs-garden` pass | [Metrics](../concepts/metrics.md), [Corrections and gardening](../concepts/corrections-and-gardening.md), [Spec 3](../superpowers/specs/2026-10-16-metrics-and-gardening-design.md) |

## What comes next

rapid-ship reached GA with `v1.0.0`, the documentation release that ends plan 7 ([design](../superpowers/specs/2026-10-14-rapid-ship-design.md)). The policy after GA is not designed yet. Spec 3's dog-food runs are an owner step that no record shows as run.

You can choose Flight now. It is a setting, which you change in one Protected pull request. `rs-preflight` helps you choose: it reviews your readiness and never gates. A [trial of 2026-12-10](../trials/2026-12-10-metrics-and-gardening.md) ran it in live Claude Code Sessions and in no other Harness.

## Limits

- The Kit wires Claude Code, agy and Codex. A Session in any other Harness gets the instructions, the pre-commit hook and CI, and runs without the guardrails.
- The Kit has templates for Python, TypeScript and a stack-agnostic setup. A [trial](../trials/2026-12-10-typescript-and-stacks.md) ran a Python backend with a TypeScript frontend; its record lists what it did not cover.
- rapid-ship works with GitHub through `gh`. Agent identity keeps its keys in the macOS Keychain, so it works on macOS only.
