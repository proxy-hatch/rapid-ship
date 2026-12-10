# Specifications and plans

- [specs/2026-10-14-rapid-ship-design.md](specs/2026-10-14-rapid-ship-design.md) is the rapid-ship design; its status line records each revision. [specs/2026-10-14-kit-and-setup-design.md](specs/2026-10-14-kit-and-setup-design.md) is Spec 1, Kit and Setup; [plans/2026-10-14-kit-and-setup.md](plans/2026-10-14-kit-and-setup.md) indexes the seven plans that build it. Plans 1 to 6 are built and merged: plans 1 to 3 in PRs #28 to #30, plan 4 in PRs #31 to #33, plan 5 in PRs #35 and #37 to #40, and plan 6 in PRs #65 and #67 to #71, then 6.3; [plan 6’s document](plans/2026-10-26-typescript-and-stacks.md) merged in #52. [Plan 7’s document](plans/2026-10-26-rs-setup-and-rs-health.md) awaits owner approval in its own PR; implementation is unbuilt. [specs/2026-10-16-metrics-and-gardening-design.md](specs/2026-10-16-metrics-and-gardening-design.md) is Spec 3, metrics and gardening, which GA includes; [plans/2026-10-26-metrics-and-gardening.md](plans/2026-10-26-metrics-and-gardening.md) is its plan. The owner descoped Spec 2, the delivery skills, on 2026-10-26, and its document was deleted.
- `specs/` holds design requirements and acceptance criteria.
- `plans/` holds dated implementation steps, scoped ownership, and verification records.
- [trials](../trials/AGENTS.md) holds observed experiments; [docs](../AGENTS.md) holds user-facing instructions.

Reuse the existing spec or plan when continuing the same work.
Keep proposed work, approved scope, and completed steps distinguishable.
Mark steps complete only when their stated verification has run; record any remaining limits beside the result.
Update user guides and architecture references when implementation changes them; a plan is not their replacement.
