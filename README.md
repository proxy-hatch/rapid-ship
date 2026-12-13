<img src="asset/public/logo.jpeg" alt="rapid-ship logo" width="160">

[![devctl check](https://github.com/proxy-hatch/rapid-ship/actions/workflows/devctl-check.yml/badge.svg?branch=main)](https://github.com/proxy-hatch/rapid-ship/actions/workflows/devctl-check.yml)

**Hand more of your delivery to coding agents, and keep the evidence that the work is right.**

rapid-ship does for a team of coding agents what senior engineers do for a team of people: it supplies the standards to build to, keeps each change small enough to review, and sets and holds the code-quality bar. You start and steer the agents in the Harness you work in, such as Claude Code, Codex CLI or Antigravity CLI.

`./devctl check` runs its fast tier in the pre-commit hook and its full tier in CI. A pull request's Evidence section names the results that a machine produced and what they leave out ([Evidence, not reports](https://proxy-hatch.github.io/rapid-ship/docs/concepts/evidence-not-reports/)).

## Status

rapid-ship is a Kit that a repository vendors. [Spec 1](docs/superpowers/specs/2026-10-14-kit-and-setup-design.md) builds it in seven plans, and [Spec 3](docs/superpowers/specs/2026-10-16-metrics-and-gardening-design.md) adds metrics and gardening.

- Built: all seven plans, which give you `rapid-ship init`, `status`, `sync` and `app`, and `devctl check`, `doctor`, `as` and `hook`. The Kit's skills are built too: seven engineering skills, `rs-setup`, `rs-health`, `rs-garden`, `rs-preflight` and the optional `rs-contribute`. So are Spec 3's metrics. A [live trial](docs/trials/2026-12-10-metrics-and-gardening.md) ran `devctl metrics`, the optional scheduled Action started by hand, and `rs-garden` and `rs-preflight` in Claude Code on 2026-12-10. A [trial of the same day](docs/trials/2026-12-10-rs-setup-and-rs-health.md) ran `rs-setup` on three repositories and `rs-health` on one, in Claude Code.
- A repository can hold Python and TypeScript stacks, each with one directory. A [live trial](docs/trials/2026-12-10-typescript-and-stacks.md) of a Python backend with a TypeScript frontend passed.
- Not covered: Sessions of `rs-setup`, `rs-health`, `rs-garden` and `rs-preflight` in Codex or agy, Spec 3's dog-food runs, and the other gaps that [The journey](https://proxy-hatch.github.io/rapid-ship/docs/start/the-journey/) lists.

rapid-ship reached GA, the documentation release that ends plan 7, with `v1.0.0`. The policy after GA is not designed yet. A Kit update can fail a project's checks on files that `init` seeded, and the project fixes them. The package is not on PyPI, and [Architecture](ARCHITECTURE.md) says how to run `rapid-ship` from a tag or a checkout.

[Spec 3](docs/superpowers/specs/2026-10-16-metrics-and-gardening-design.md) is built, and GA includes it: [`./devctl metrics`](docs/reference/devctl-metrics.md) counts how agents' pull requests held up and compares each count with a Suggested threshold ([Metrics](docs/concepts/metrics.md), [Read your metrics](docs/guides/read-your-metrics.md)), `rs-garden` records Corrections in a [ledger](docs/reference/corrections-ledger.md) and proposes a task for each repeat ([Run a gardening pass](docs/guides/run-a-gardening-pass.md)), and `rs-preflight` reviews your project's readiness before you widen the Mode ([Prepare for Flight](docs/guides/prepare-for-flight.md)). Its [live trial](docs/trials/2026-12-10-metrics-and-gardening.md) ran in Claude Code on 2026-12-10 with an agent as the owner; the Codex passes were not run.

*Dog-fooding:* this repository is built with its own Kit, tracks its own tasks in Linear, and records its own Worker App and Reviewer App for Agent identity. Spec 3's dog-food runs remain an owner step.

The earlier version, a local controller also named devctl, was removed on 2026-10-14. Its code and guides are kept at the git tag [`archive/controller-2026-10`](https://github.com/proxy-hatch/rapid-ship/tree/archive/controller-2026-10).

## Documentation

Read the documentation at [proxy-hatch.github.io/rapid-ship](https://proxy-hatch.github.io/rapid-ship/).

## Read more

- [Why rapid-ship](https://proxy-hatch.github.io/rapid-ship/docs/start/why-rapid-ship/): the problem, what the Kit installs and who does what.
- [The journey](https://proxy-hatch.github.io/rapid-ship/docs/start/the-journey/): what works today and what comes next.
- [The four rungs](https://proxy-hatch.github.io/rapid-ship/docs/concepts/four-rungs/): where a new rule belongs and what the Protected set holds.
- [Modes: Walk to Flight](https://proxy-hatch.github.io/rapid-ship/docs/concepts/modes/): who merges each pull request in Walk and in Flight.
- [rapid-ship design](docs/superpowers/specs/2026-10-14-rapid-ship-design.md): the problem, where rapid-ship stops and your Harness takes over, and how the code-quality bar is held.
- [Spec 1: Kit and Setup](docs/superpowers/specs/2026-10-14-kit-and-setup-design.md): what is built first, in [seven plans](docs/superpowers/plans/2026-10-14-kit-and-setup.md).
- [Architecture](ARCHITECTURE.md): what this repository holds today and how to develop it.

## Credits

Our engineering workflows adapt [Matt Pocock's skills](https://github.com/mattpocock/skills/), with [Ponytail](https://github.com/DietrichGebert/ponytail) by Dietrich Gebert. Thank you for sharing them. [Skill sources and credits](docs/credits.md).
