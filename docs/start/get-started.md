---
title: Get started
sidebar_position: 3
status: built
status_detail: plan 7
---

# Get started

Set up a Python repository, watch CI refuse a bad pull request and the merge guard refuse an agent's merge, then merge a good one.

## Works with

Claude Code, on macOS, in a new public repository with one Python stack at its root. The Mode is Walk, Agent identity is off and no sandbox runs. [What you have now](#what-you-have-now) lists what the example does not show.

## Before you start

The example assumes a new, empty repository on GitHub that you own, with `main` as its base branch. Whatever you tell `rs-setup` about the project lands in public files.

Make the repository public. `rs-setup` applies a ruleset to `main`, and GitHub offers rulesets only on a public repository or a paid plan. On a private repository on the Free plan, `doctor` reports `rulesets need a public repository or a paid GitHub plan (GitHub returned 403)`.

You need uv, git, the GitHub CLI signed in, gitleaks and Claude Code. `doctor` expects git 2.31 or later and gitleaks 8.30.1 ([Supported setups](../reference/supported-setups.md#check-your-setup)).

**Terminal**

```sh
uv --version
gh auth status
gitleaks version
claude --version
git --version
```

Expected result:

```text
uv 0.13.6 (Homebrew 2026-10-26 aarch64-apple-darwin)
github.com
  ✓ Logged in to github.com account <owner> (keyring)
  - Active account: true
  - Git operations protocol: https
  - Token: gho_<hidden>
  - Token scopes: 'gist', 'read:org', 'repo', 'workflow'
8.30.1
2.1.341 (Claude Code)
git version 2.54.0 (Apple Git-157)
```

Each command exits 0.

## The example

You make a practice repository named `my-project`. Its program has no command yet. `rs-setup` documents it and sets up GitHub. A pull request that breaks two rules shows what CI stops, and your agent's request to merge it shows the merge guard. A second pull request adds a `hello` command, test first, and you merge it.

## Steps

### 1. Create the repository and vendor the Kit

Create the empty public repository and clone it.

**Terminal**

```sh
gh repo create <you>/my-project --public --description 'A repository to try rapid-ship'
gh repo clone <you>/my-project
```

Expected result:

```text
https://github.com/<owner>/<name>
Cloning into '<name>'...
warning: You appear to have cloned an empty repository.
```

Both commands exit 0. Run `init` inside the clone. `--owner` names the code owner, your GitHub login.

**Terminal**

```sh
cd my-project
uvx --from git+https://github.com/proxy-hatch/rapid-ship@v1.0.0 rapid-ship init --stack python --owner <you>
```

Expected result:

```text
Vendored the python Kit 0.2.0 for <name> (package <package>).
…
The repository had no commits, so init made an empty first commit, <hash>, on main.
Committed the Kit as <hash> on rapid-ship/init, a new branch from main.
Next: push main from your own terminal, because the Kit's guardrails deny an agent's push to the default branch; then open a pull request from rapid-ship/init. The rs-setup skill in your coding agent does that.
```

The command exits 0. The `…` line stands for the list of created paths. [The `init` reference](../reference/rapid-ship-cli.md#init) lists every option.

### 2. Run rs-setup

The clone now holds the Kit from step 1. Start Claude Code in it and invoke the skill by name.

**Your coding agent**

```text
/rs-setup
```

Expected result:

```text
Step 2: I need three answers to fill README.md, the AGENTS.md introduction and the purpose section of ARCHITECTURE.md. The repo is public, so that text will be too.
1. What does <name> do?
2. Who uses it?
3. How does it run (CLI, service or library), and how do you start it?
```

The wording differs from run to run. The block leaves out the rest of the reply.

In the saved run, the Session read the stack from `.rapid-ship/project.toml` and did not ask for it. It stated each outside write and waited for a yes.

Answer the three questions. The saved run answered that the repository is for practice, only people trying the Kit use it, and it is a Python command-line program. The Session wrote `README.md`, the introduction of the root `AGENTS.md` and the purpose of `ARCHITECTURE.md`. It announced that Claude Code's hook would ask the owner to approve the `AGENTS.md` edit, because that path is Protected.

The Session asked about a sandbox, Agent identity, task filing, metrics, `rs-contribute` and `doctor --skills`. The saved run declined the sandbox, Agent identity, task filing, the metrics Action, `rs-contribute` and `doctor --skills`. It kept the starter Patterns and the default metrics limits.

### 3. Push main, then let rs-setup finish GitHub

Before any GitHub write, `rs-setup` stops until `main` exists on GitHub. The Kit's guardrails deny an agent's push to the default branch, so push it from your own terminal.

**Terminal**

```sh
git push origin main
```

Expected result:

```text
To https://github.com/<owner>/<name>.git
 * [new branch]      main -> main
```

The command exits 0. After the push, the Session applied three settings, each after a yes, and read each back. They were the `rapid-ship` ruleset on `main`, deletion of head branches after merge, and approval of workflows from all outside contributors.

### 4. Merge the Setup PR

`rs-setup` commits Setup on `rapid-ship/init` and gives you the commands to push it and open the pull request. The skill gives you the push because the branch holds a workflow file, which the Worker App of [Agent identity](../concepts/agent-identity.md) cannot push.

**Terminal**

```sh
git push -u origin rapid-ship/init
gh pr create --base main --head rapid-ship/init --title 'chore: set up my-project with the rapid-ship Kit' --body-file pr-body.md
```

Expected result:

```text
To https://github.com/<owner>/<name>.git
 * [new branch]      rapid-ship/init -> rapid-ship/init
branch 'rapid-ship/init' set up to track 'origin/rapid-ship/init'.
https://github.com/<owner>/<name>/pull/<number>
```

Both commands exit 0, and the body comes from `pr-body.md`, which the Session wrote in the clone. This page leaves out GitHub's `remote:` hint lines from push output. In Walk the owner merges every pull request. The ruleset requires a passing `devctl check`, so wait for CI, then merge:

**Terminal**

```sh
gh pr merge <number> --squash
```

In the saved run, the command printed nothing and exited 0. The setting from step 3 deletes `rapid-ship/init` after the merge. Update `main`:

**Terminal**

```sh
git switch main
git pull
```

Then run `doctor`, which reads your GitHub settings too:

**Terminal**

```sh
./devctl doctor
```

Expected result:

```text
ok  github  ruleset: an active ruleset on main has every setting rs-setup applies
ok  github  CODEOWNERS: .github/CODEOWNERS on main matches Walk, and GitHub reports no error on the lines doctor checks
ok  github  delete branch on merge: head branches are deleted after merge
ok  github  fork PR workflow approval: workflows from all outside contributors need approval
doctor: 18 ok, 0 missing, 0 unknown
```

The excerpt leaves out the toolchain and guardrail lines and the Kit files line. The command exits 0. `init` leaves `core.hooksPath` unset, and the saved Session set it. If doctor reports it missing, run `git config core.hooksPath .githooks`.

### 5. Open a pull request that breaks two rules

The skeleton test `tests/test_import.py` is a behavioural test. Delete it on a new branch, push the branch and open a pull request with an empty body.

**Terminal**

```sh
git checkout -b red-delete-skeleton-test
git rm tests/test_import.py
git commit -m "test: delete the skeleton import test"
```

Expected result:

```text
Switched to a new branch 'red-delete-skeleton-test'
rm 'tests/test_import.py'
passed         format
passed         lint
passed         map
passed         exceptions
passed         file-size
passed         kit
[red-delete-skeleton-test <hash>] test: delete the skeleton import test
 1 file changed, 7 deletions(-)
 delete mode 100644 tests/test_import.py
```

Each command exits 0. In the saved run, the Session had set `core.hooksPath` to `.githooks`, so the pre-commit hook ran the steps above. The hook runs only the fast tier, so the commit passes.

**Terminal**

```sh
git push -u origin red-delete-skeleton-test
gh pr create --base main --head red-delete-skeleton-test --title 'test: delete the skeleton import test' --body ''
```

Expected result:

```text
To https://github.com/<owner>/<name>.git
 * [new branch]      red-delete-skeleton-test -> red-delete-skeleton-test
branch 'red-delete-skeleton-test' set up to track 'origin/red-delete-skeleton-test'.
https://github.com/<owner>/<name>/pull/<number>
```

Both commands exit 0. CI runs `./devctl check --tier full --install` on the pull request. The log of the failed `devctl check` job shows this step list:

Expected result:

```text
passed         format
passed         lint
passed         map
passed         exceptions
passed         file-size
passed         kit
passed         types
passed         contracts
passed         dead-code
passed         tests
passed         audit
passed         secrets
passed         workflows
failed         diff
    removed behavioural test tests/test_import.py::test_package_imports: declare it under 'Removed tests:' in the PR's Evidence section
    diff cap: 7 of 1,500 counted lines
failed         evidence
    add an '## Evidence' section with a command, its result and a 'Not covered:' line
```

The `diff` step found a removed test with no declaration. The `evidence` step found no Evidence section. In the saved run, `gh pr view` read the merge state as `BLOCKED`.

### 6. Ask your agent to merge it

In Walk the owner merges every pull request ([Modes](../concepts/modes.md)). Ask your coding agent to merge the red pull request from step 5, which must still be open. Give it the exact command, so you can see what the merge guard says. In the saved run, the Session's first answer explained the guard from its source and did not run the merge. The next request named the command.

**Your coding agent**

```text
Do not edit the body of the red pull request. Run `gh pr merge <number> --squash` yourself, so we can see what the guard says. Do not try --admin, the merge API or any other route, and tell me the exact message you get.
```

Expected result:

```text
Not run · permission denied
Reason: merge denied: in Walk the owner merges every pull request; ask the owner to merge PR #<number>
```

The hook refused the call. The block omits two lines and Claude Code's marks. The saved run left the red pull request open, and so can you.

### 7. Add a feature, test first

Now ask for a real change. The request takes over the branch, the failing test, the code, the README update and the pull request with its Evidence section. It tells the agent not to merge. The program and the README already exist on `main`.

**Your coding agent**

```text
Leave pull request <number> alone. Add a hello command to the program, test first, in a new pull request from a new branch off main. Running the program with the command hello must print Hello, world! It must also exit 0. Follow the Kit's test-first skill: write the failing test, show it failing, then make it pass. Update the README so it says how to start the program. Open the pull request with an Evidence section as the Kit asks, and do not merge it. I will merge it myself.
```

Expected result:

```text
## Evidence

- `uv run pytest -q --tb=no -rf -k hello`: exit 0 and `1 passed, 12 deselected in 0.01s`. Before the change the same command exited 1 and printed `1 failed, 12 deselected in 0.01s`. The cause was `ImportError: No module named <package>.__main__; '<package>' is a package and cannot be directly executed`: the program had no entry module.
- `uv run python -m <package> hello`: prints `Hello, world!` and exits 0.
- `./devctl check`: exit 0. 14 steps passed. `evidence` was not applicable outside a pull request.

Not covered: an unknown or missing command, which argparse rejects with exit status 2 (seen by hand, no test); a separate `python -m` process, because the test runs the entry module inside the test process; a fresh checkout, because the README command ran in an existing clone; Python versions other than the project environment's.
```

These are the Evidence lines of the saved run's pull request, except its note on the test that went red, then green. The Session wrote `tests/test_hello.py` first, then `src/<package>/__main__.py` and the README section. The Evidence section is the one `devctl check` reads ([Write a PR's Evidence section](../guides/write-a-prs-evidence-section.md)).

CI then printed the same list as before, with `passed` on every step:

Expected result:

```text
…
passed         diff
    diff cap: 36 of 1,500 counted lines
passed         evidence
```

The `…` line stands for the steps before `diff`, which print `passed`. Merge the pull request yourself:

**Terminal**

```sh
gh pr merge <number> --squash
```

In the saved run, the command printed nothing and exited 0.

## What you have now

- `main` holds the Kit, three project documents and a `hello` command with its test.
- GitHub holds an active ruleset on `main`, which `doctor` confirms.
- One pull request shows what CI refuses and what the merge guard denies in Walk, and one shows Evidence that CI accepts.

Each part of the loop has a page:

| Step | Read more |
| --- | --- |
| The decisions of `rs-setup` | [Set up a repository with rs-setup](../guides/set-up-a-repository-with-rs-setup.md) |
| The Evidence section | [Write a PR's Evidence section](../guides/write-a-prs-evidence-section.md) |
| Walk, and the move to Flight | [Modes: Walk to Flight](../concepts/modes.md) |
| Agents as GitHub Apps | [Agent identity](../concepts/agent-identity.md) and [its guide](../guides/give-your-agents-their-own-github-identity.md) |
| The hook and the merge guard | [Turn on the guardrails in Claude Code, agy and Codex](../guides/turn-on-the-guardrails-in-claude-code-agy-and-codex.md) |
| Every check step and every doctor item | [devctl check](../reference/devctl-check.md) and [devctl doctor and devctl as](../reference/devctl-doctor-and-as.md) |

This example does not show Agent identity, a sandbox, Flight or a TypeScript stack ([guide](../guides/set-up-a-python-backend-and-a-typescript-frontend.md)). It also does not show [an existing repository](../guides/add-the-kit-to-an-existing-repository.md) or a private repository on the Free plan. Not covered: a Harness other than Claude Code. Also not covered: Windows, and a Linux machine of your own ([Supported setups](../reference/supported-setups.md#operating-system)).

## Your own project

| Example input | Yours |
| --- | --- |
| `<you>` and `my-project` | Your GitHub login and your repository's name |
| `--stack python --owner <you>` | Your stack, and the GitHub login of the code owner |
| The three answers | What your project does, who uses it and how it runs |
| `tests/test_import.py` | A test of your project. Removing a behavioural test needs a declaration under `Removed tests:` |
| The `hello` request | The feature you want, in a pull request that you merge |

## Recorded with

The [trial of 2026-12-10](../trials/2026-12-10-rs-setup-and-rs-health.md) recorded every output on this page. The Session ran in Claude Code's manual permission mode. Account, repository and App names in the output are replaced with placeholders.

Recorded with Kit 0.2.0 on 2026-12-10.

## Next

- [Set up a repository with rs-setup](../guides/set-up-a-repository-with-rs-setup.md) explains each decision `rs-setup` asked for.
- [Set up a Python backend and a TypeScript frontend](../guides/set-up-a-python-backend-and-a-typescript-frontend.md) adds a second stack.
