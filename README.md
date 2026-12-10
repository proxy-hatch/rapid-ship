![rapid-ship — Ship more. Supervise less.](asset/public/banner.jpeg)

[![devctl check](https://github.com/proxy-hatch/rapid-ship/actions/workflows/devctl-check.yml/badge.svg?branch=main)](https://github.com/proxy-hatch/rapid-ship/actions/workflows/devctl-check.yml)

**Hand more of your delivery to coding agents, and keep the evidence that the work is right.**

rapid-ship does for a team of coding agents what senior engineers do for a team of people: it supplies the standards to build to, keeps each change small enough to review, and sets and holds the code-quality bar. You start and steer the agents in the Harness you work in, such as Claude Code, Codex CLI or Antigravity CLI.

rapid-ship installs a Kit into your repository: a project CLI called devctl, an AGENTS.md tree, starter Patterns, guardrail settings, a CI workflow and a set of skills. A repository can hold several stacks, such as a Python backend and a React TypeScript frontend.

`devctl check` is the one entry point for every check, in the pre-commit hook and in CI. In each Harness wired to the guardrails, the merge guard denies an agent's merge until `devctl check` passes on the PR's head commit. It also leaves every PR that touches the Protected set for you to merge. Where GitHub offers rulesets, a ruleset on your default branch also requires the check and code-owner review. Optional Agent identity gives your agents their own GitHub Apps, on a repository that you or an organisation owns. With it, the merge guard also waits for the Reviewer App's approval of the PR's head commit.

You choose the Mode. In Walk you merge every PR, and the merge guard denies every agent merge. In Flight an agent may merge a PR once its checks pass and, with Agent identity, the Reviewer App has approved its head commit. The merge guard still leaves you every PR that touches the Protected set, such as CI, guardrails, agent instructions and settings, and every PR that declares a removed behavioural test or an overage of the diff cap. Before you widen the Mode toward Flight, `rs-preflight` reviews your project's readiness with you; it advises and never gates. Flight lasts until you change the Mode. rapid-ship sets no cap on how many agents run at once; in Walk, where you watch every PR, it advises at most 3.

## Status

rapid-ship is being rebuilt. [Spec 1](docs/superpowers/specs/2026-10-14-kit-and-setup-design.md) is built in seven plans, and plans 1 to 6 work today: `rapid-ship init` vendors the Kit into a repository, `status` compares the repository with the Kit, `sync` proposes Kit updates as a PR, `./devctl check` runs the checks in the pre-commit hook and in CI, and `./devctl doctor` reports what this machine and repository lack. Plan 5 adds Kit standards, such as the README.md and ARCHITECTURE.md seeds and the Python starter Patterns, settings seeds that comment each key's contract, a `dead-code` check step that fails on Python code and declared dependencies that nothing uses, and the Harness guardrails with the merge guard, which Claude Code, agy and Codex run through `./devctl hook`. Optional Agent identity gives agents their own GitHub Apps, on a repository that you or an organisation owns: `rapid-ship app` creates them, `rapid-ship app --import-key` stores a developer's own key for Apps that already exist, and `./devctl as` runs `gh` and `git push` as one of them. Each developer keeps their own key for each App in the macOS Keychain, in an item named `rapid-ship/<role>-app/<App ID>`. Plan 4 is merged in PRs #31 to #33, and the first release, `v0.1.0`, is tagged; [Architecture](ARCHITECTURE.md) says how to run `rapid-ship` from a tag or a checkout. Before GA, the documentation release that ends plan 7, the Kit keeps no backward compatibility: a Kit update can fail a project's checks on files that `init` seeded, and the project fixes them. Codex needs the owner to review and trust the project hook in `/hooks`, and to review it again after a definition change. Its wiring omits G5 because an ask runs without a prompt. `./devctl doctor --settings` checks wiring and a denial probe, not persisted trust.

Plan 6 adds the TypeScript stack and several stacks in one repository: `rapid-ship init --stack python=backend --stack typescript=frontend` renders each stack in its directory, and `./devctl check` runs each stack's steps there. The TypeScript seed's `tsc` passes with `@types/node` 24.19.2. The seed pins `eslint` 10.16.0 and `typescript-eslint` 8.74.0, whose dependencies resolve minimatch 11.0.8 or later (11.0.10 on 2026-12-01), so `npm audit` reports no minimatch advisory. The owner approved all three versions. Plan 6's [live trial](docs/trials/2026-12-10-typescript-and-stacks.md) passed on 2026-12-10.

The last plan, [Plan 7](docs/superpowers/plans/2026-10-26-rs-setup-and-rs-health.md), plans `rs-setup` and `rs-health`; its document awaits owner approval and implementation is unbuilt.

[Spec 3](docs/superpowers/specs/2026-10-16-metrics-and-gardening-design.md) is built, and GA includes it: [`./devctl metrics`](docs/reference/devctl-metrics.md) counts how agents' pull requests held up and compares each count with a Suggested threshold ([Metrics](docs/concepts/metrics.md), [Read your metrics](docs/guides/read-your-metrics.md)), `rs-garden` records Corrections in a [ledger](docs/reference/corrections-ledger.md) and proposes a task for each repeat ([Run a gardening pass](docs/guides/run-a-gardening-pass.md)), and `rs-preflight` reviews your project's readiness before you widen the Mode ([Prepare for Flight](docs/guides/prepare-for-flight.md)). Its [live trial](docs/trials/2026-12-10-metrics-and-gardening.md) ran in Claude Code on 2026-12-10 with an agent as the owner; the Codex passes were not run, and the dog-food runs on this repository and on hello-rapid-ship remain an owner step.

*Dog-fooding:* this repository is built with its own Kit, tracks its own tasks in Linear, and records its own Worker App and Reviewer App for Agent identity.

The earlier version, a local controller also named devctl, was removed on 2026-10-14. Its code and guides are kept at the git tag [`archive/controller-2026-10`](https://github.com/proxy-hatch/rapid-ship/tree/archive/controller-2026-10). Only its getting-started walkthrough remains on this site, marked historical.

## Read more

- [rapid-ship design](docs/superpowers/specs/2026-10-14-rapid-ship-design.md): the problem, where rapid-ship stops and your Harness takes over, and how the code-quality bar is held.
- [Spec 1: Kit and Setup](docs/superpowers/specs/2026-10-14-kit-and-setup-design.md): what is built first, in [seven plans](docs/superpowers/plans/2026-10-14-kit-and-setup.md).
- [Architecture](ARCHITECTURE.md): what this repository holds today and how to develop it.

## Credits

Our engineering workflows adapt [Matt Pocock's skills](https://github.com/mattpocock/skills/), with [Ponytail](https://github.com/DietrichGebert/ponytail) by Dietrich Gebert. Thank you for sharing them. [Skill sources and credits](docs/credits.md).
