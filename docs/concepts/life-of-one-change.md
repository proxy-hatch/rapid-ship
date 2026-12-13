---
title: The life of one change
sidebar_position: 1
status: built
status_detail: plans 3 to 7
---

# The life of one change

Every change passes through the same steps from request to merge, and each step after the request leaves evidence that others can check.

## A case

You ask a coding agent for a small command: "Add a `hello` command. Write the test first."

In the [hello-rapid-ship trial](../trials/2026-10-26-hello-rapid-ship.md), a Worker Session in a new Python project wrote the test, made it pass and opened a pull request. A second Session reviewed it, and CI ran the full check.

Recorded with Kit 0.2.0 on 2026-10-26.

At the commit, the Kit's pre-commit hook runs the fast tier of `devctl check`, and a failing step stops the commit. This example assumes locked dependencies and `core.hooksPath` set to `.githooks`. `hello_project`, `hello-command` and the hash are the example project's own.

**Terminal**

```sh
git commit -m "feat: add the hello command"
```

Expected result:

```text
passed         format
passed         lint
passed         map
passed         exceptions
passed         file-size
passed         kit
[hello-command 7277ba6] feat: add the hello command
 3 files changed, 55 insertions(+)
 create mode 100644 src/hello_project/__main__.py
 create mode 100644 src/hello_project/hello.py
 create mode 100644 tests/test_hello.py
```

Recorded with Kit 0.2.0 on 2026-11-12.

## What the life of one change is

One change is a Task: the work of exactly one pull request, small enough for one review and within devctl's 1,500-line diff cap. Before the first change, `rs-setup` sets the repository up once; see [Set up a repository with rs-setup](../guides/set-up-a-repository-with-rs-setup.md).

## The steps

| Step | Who acts | What happens | Evidence it leaves |
| --- | --- | --- | --- |
| 1. Ask | You | You describe the change; your Harness runs the agent | None from rapid-ship |
| 2. Orient | The Worker | Runs `./devctl doctor --settings` first, as the root guide asks | `doctor: 5 ok, 0 missing, 0 unknown` |
| 3. Build | The Worker | Writes a failing test, then the code, as the `rs-tdd` skill says | The test run, red then green |
| 4. Commit | The Worker and the pre-commit hook | The hook runs `./devctl check --tier fast` | The fast tier's lines, six for a Python stack |
| 5. Open | The Worker | Runs `./devctl check`, pushes, and opens the pull request with an Evidence section, as `rs-pr` says | The pull request. With [Agent identity](agent-identity.md), the Worker App authors it |
| 6. Check | CI | Runs the full tier of `devctl check` on each push and body edit of the pull request, on GitHub's merge commit | A check run named `devctl check` on the head commit |
| 7. Review | A Reviewer, in a Session that did not write the change | Reads the change. The Reviewer App approves or requests changes; a Session posting as the pull request's author can only comment ([ADR 0002](../adr/0002-github-gates-merges-reviews-run-locally.md)) | A GitHub review. With Agent identity, the Reviewer App posts it |
| 8. Merge | You in Walk. In Flight, an agent merges what passes the checks, and you merge the rest | See the next section | The merge commit, and a CI run on it |

## What a Mode changes at the merge

Steps 1 to 7 are the same in both Modes. The Mode decides who merges.

- **Walk** (`every_pr = true`): you merge every pull request. With Agent identity off, the merge guard denies each agent's `gh pr merge`.
- **Flight** (`every_pr = false`): an agent merges once `devctl check` passed on the head commit. With Agent identity off, it runs `gh pr merge <number> --squash --match-head-commit <sha>`. You still merge a pull request that touches the Protected set or declares a removed behavioural test or an overage of the diff cap.

With Agent identity on, agents run `./devctl as worker gh pr merge ...`, because the hook denies a direct `gh pr merge` with G8. The merge guard then applies as above, and in Flight the Reviewer App must also have approved the head commit.

[Modes: Walk to Flight](modes.md) shows the guard's answers and what the trials cover.

## Who does what

rapid-ship starts no agent to do work, and it never reviews or merges ([ADR 0004](../adr/0004-team-management-boundary.md)). It seeds the instructions every Session reads and supplies the check, the guardrails and the merge guard. Your Harness runs the agents; you start the Sessions, choose the Mode and merge what it leaves to you. A Worker implements a change, and a Reviewer reviews one it did not write ([design](../superpowers/specs/2026-10-14-rapid-ship-design.md), [Spec 1](../superpowers/specs/2026-10-14-kit-and-setup-design.md)).

## Limits

- The [trial](../trials/2026-10-26-hello-rapid-ship.md) ran in Claude Code with Agent identity on, and every Session was headless. Not covered: Sessions that follow only the seeded root guide, and a merge in Flight in any recorded Session. Also not covered: any other Harness, and agy's ACP mode.
- Nothing stops one Session from reviewing its own change. The root guide forbids it, and with Agent identity any agent can act as the Reviewer App.
- The guardrails and the merge guard run only in a Harness wired to `devctl hook`: Claude Code, agy and Codex. The [guardrails trial](../trials/2026-10-23-harness-guardrails.md) recorded both in Claude Code, and the [agy trial](../trials/2026-10-28-agy-hook-outside-repository.md#live-cli-mode-acceptance) one force-push denial in CLI mode. The [hook spike](../trials/2026-10-21-hook-spike.md#answers-step-3) recorded a stand-in hook's denial in Codex. Not covered: a live Codex Session guarded by the Kit's wiring. In any other Harness only the pre-commit hook, CI and any ruleset hold.

## Next

- [Evidence, not reports](evidence-not-reports.md) explains the check's result and the Evidence section.
- [Modes: Walk to Flight](modes.md) covers the merge in detail.
- [Guardrails and their limits](guardrails-and-their-limits.md) covers what the hook denies and what it misses.
