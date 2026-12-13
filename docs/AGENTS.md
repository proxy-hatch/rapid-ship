# Documentation

Use this directory for user-facing guides and development records.

- The site's pages are in `start/`, `concepts/`, `reference/` and `guides/`; the rules for them are below. [credits.md](credits.md) and [branding.md](branding.md) are current pages; update them as needed. The tag `archive/controller-2026-10` keeps the controller-era guides.
- Put worked examples of larger feature kinds in [golden-paths](golden-paths/README.md) and one file per Pattern in [patterns](patterns/README.md). A golden path points to real code from a merged change and has no check and no command; a Pattern enforces code style or smaller problems and starts with YAML front matter (`task`, `reference`, `enforced_by`) and a non-empty `## Lessons` section. The two READMEs define the formats. The Kit seeded them, so this repository owns them now: a change to their template shows as `template updated` in `rapid-ship status` and sync never rewrites them. There are no Pattern files yet; the `map` step of `./devctl check` validates them when they appear.
- Put approved specifications and implementation plans in [superpowers](superpowers/AGENTS.md).
- Put observed experiments, failures, limitations, and reproduction evidence in [trials](trials/AGENTS.md).
- Put one decision per file in `adr/`, numbered in order, when it is hard to reverse, surprising without context, and the result of a real trade-off. So far: [0002 GitHub gates merges; Agent identity is optional](adr/0002-github-gates-merges-reviews-run-locally.md) and [0004 the team-management boundary](adr/0004-team-management-boundary.md). 0001, this repository's subscription sign-ins, and 0003, which deferred rapid-orchestrator, were withdrawn before merge; ADR numbers do not change. [0003's text](https://github.com/proxy-hatch/rapid-ship/blob/401b57ddfba495efebb6fbbc647293bbc4cf2542/docs/adr/0003-walk-on-bare-sessions-orchestrator-deferred.md) stays at commit `401b57d`.
- Consult [ARCHITECTURE.md](../ARCHITECTURE.md) for current implementation boundaries and [GLOSSARY.md](../GLOSSARY.md) for shared terms.

Keep implemented behavior, selected future work, and experimental observations distinct.
A pull request that changes user-visible behaviour updates its pages, their status and its row in [The journey](start/the-journey.md) in the same pull request.
The [website](../website/AGENTS.md) builds these Markdown files directly; keep relative links valid for both repository readers and the site.
Add a page under `start/` to the Start list in [sidebars.js](../website/sidebars.js); `concepts/`, `reference/` and `guides/` fill their sections in `sidebar_position` order.
Maintainer `AGENTS.md` files are excluded from publication; public pages should link to public documents.

- [corrections](corrections/README.md) holds the Corrections ledger, one file per Correction. Its README defines the format and which changes need the owner.

## Site pages

- A page under `start/`, `concepts/`, `reference/` or `guides/` begins with front matter: `title`, `sidebar_position`, `status` and `status_detail`. `status` is `built` when the behaviour that the page describes is merged, `in-review` when an open pull request implements it, and `designed` when it is only specified. A page takes the least-built status among the behaviours it describes. `status_detail` names the plan or spec, such as `plan 5` or `Spec 1`. The site shows both as a badge.
- [page-rules.js](../website/page-rules.js) fails the build on a missing or invalid `status`, a blank `status_detail`, and the words `100x`, `powerful`, `seamless` and `effortless` in any case. Only Home sells. Every other page is plain and professional, and none cites a Linear issue.
- A concept page has 500 to 900 words: a title, a one-sentence subtitle, a concrete case before the concept is named, the definition, the model, who does what, limits and next. A reference page has the synopsis, options with their defaults, exit codes and one example from a real run or a trial record. A guide page has a title that states the outcome, a one-sentence subtitle, Works with, Before you start, the example, numbered steps, What you have now, Your own project, Recorded with and Next.
- Label each command block `Terminal` or `Your coding agent`, and follow it with `Expected result:` and the output of a real run. After the last example of a guide or reference page, write `Recorded with Kit <version> on <UTC date>.`
- Spec 3's eight pages are built, with `status: built` and `status_detail: Spec 3`:
  - [concepts/metrics.md](concepts/metrics.md) explains how to read a metrics row, with the two reports of one trial as the case.
  - [concepts/corrections-and-gardening.md](concepts/corrections-and-gardening.md) explains how agents record Corrections and how a gardening pass finds repeats.
  - [reference/devctl-metrics.md](reference/devctl-metrics.md) lists the options, report fields, exit codes and errors of `./devctl metrics`.
  - [reference/metrics-toml.md](reference/metrics-toml.md) lists every key of `.rapid-ship/metrics.toml` and its validation rule.
  - [reference/corrections-ledger.md](reference/corrections-ledger.md) holds the entry format, the statuses, `last-pass.toml` and the Protected changes.
  - [guides/read-your-metrics.md](guides/read-your-metrics.md) runs the report, reads a row, sets a Suggested threshold and opts into the metrics Action.
  - [guides/run-a-gardening-pass.md](guides/run-a-gardening-pass.md) starts `rs-garden`, reviews its pull request and proposals, and says what an unattended pass needs.
  - [guides/prepare-for-flight.md](guides/prepare-for-flight.md) runs the advisory `rs-preflight` review before the owner widens the Mode.
