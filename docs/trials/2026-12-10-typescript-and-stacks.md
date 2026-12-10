# TypeScript and multiple stacks: live trial

## Purpose

Validate detection, empty-repository Setup, real Python and TypeScript checks,
and a restarted Claude Code sandbox Session. The trial ran on 2026-12-10 and passed.
The headless Session ran its five commands only after the owner approved an allow rule
for each, and the hosted check passed only after one edit of the trial PR's body.
Results states each step, and Findings states what the trial found.

## Versions

The trial ran against rapid-ship commit `3095b5f8b973a8947819bed3f44fbce74e462523`,
which builds `rapid-ship` 0.2.0 and the Kit 0.2.0. It used Node.js 24.19.0, npm 11.17.0,
uv 0.13.6, git 2.54.0 (Apple Git-157), Python 3.15.2 and gitleaks 8.30.1 on macOS (aarch64).
Claude Code was 2.1.325 for `prepare` and the first headless run, and 2.1.341 for the
second; Homebrew updated it between the two runs.
That commit is PR 6.3 before its merge with main `ab32f51`. At the head that PR 6.3
publishes, the Kit's code is the same: under `rapid_ship/` and `tools/` only Markdown
differs, namely main's skill and document templates and two guides.

The seed uses the exact packages in the approved
[plan's Tech Stack](../superpowers/plans/2026-10-26-typescript-and-stacks.md)
with two exceptions. It pins `eslint` 10.16.0 and `typescript-eslint` 8.74.0 where
the plan lists 10.13.0 and 8.72.0; Setup gives the reason. It also adds
`@types/node` 24.19.2, which the owner approved for 6.3.
The local validation of 2026-12-01 in Limits used Node.js 24.19.0 and npm 11.17.0.
Gitleaks must be 8.30.1; Node must be at least 24.15.0 within major 24.

## Setup

The implementer hands the owner a trial script with this record; this repository
does not keep it. The script that ran on 2026-12-10 has SHA-256
`ad9b32e481857a323e0bdebc6ce6f4bf71060258408b17083aa9384577111dfa`.
The script accepts a phase, the implementation checkout and two
distinct new private repository names. Run it in the owner's terminal, with existing sign-ins
and Python 3.11 or later. A name holds letters, digits, `-`, `_` and `.`, and starts and ends
with a letter or a digit. `rapid-ship init` turns a name into a Python package name:
lowercase, with each run of `-`, `_` and `.` replaced by `_`. That package name must be a
Python identifier and not a keyword, so `2026-12-01-trial` and `class` fail. The script
refuses a name that fails this rule before it runs any command.
The script keeps its numbered logs, state, a clone of the checkout and both trial clones in
its own directory. Run a copy that sits outside every git repository: `prepare` refuses
otherwise. Each attempt of a command has its own log and exit code, such as `doctor.1.log`
and `doctor.2.log`. The script never overwrites either, so every earlier failure stays.
uv 0.13.6 reuses its earlier build of a local directory after a change to source only.
So `prepare` clones the checkout into `rapid-ship-<head>` in the script's directory, checks
out the checkout's head there, detached, and runs every `uvx` call from that clone.
The `checks` phase accepts `--heavy-slot <path>` and then runs the full check that it starts
as `python3 -I <path> -- ./devctl check --tier full`; this suits a machine that limits
concurrent full checks through a slot script. The option does not reach the checks that the
headless Session runs.
It refuses existing targets and records external mutations before sending them.
An uncertain operation requires inspection before manual recovery; never delete
or reuse a trial repository to hide a failed attempt.

Package changes require explicit owner approval before downloads. The owner
approved `@types/node` 24.19.2 for 6.3; this record approves no other package.
A project rendered from the plan's `eslint` 10.13.0 and `typescript-eslint` 8.72.0
fails the `audit` step on the moderate minimatch advisory GHSA-g3hv-75wg-m249,
which their dependencies pull in. `eslint` 10.16.0 and `typescript-eslint` 8.74.0
were chosen on 2026-12-01 to fix GHSA-g3hv-75wg-m249 without an override, and the
owner approved both versions on 2026-12-09, before the trial. The seed pins them with no
override, and their dependencies resolve minimatch 11.0.8 or later (11.0.10 on 2026-12-01).
The seed ships no lockfile, so npm resolves transitive packages afresh and the packages
that `npm audit` lists can change between runs. Limits records the validation of the
final seed.
The script changes no authentication, permissions or rulesets.

## Procedure

1. Run `python3 <owner-script> prepare <checkout> <detection-name> <trial-name>`.
   Preparation checks the toolchain and logs the versions of Node, npm, uv, git, Claude Code,
   Python and gitleaks. It clones the checkout, builds `rapid-ship` from that clone with
   `uvx --from <clone> rapid-ship --version`, and then creates two private repositories and
   clones each empty.
   The first commits backend and frontend markers, captures the no-stack detection
   proposal and verifies that detection changes neither files nor HEAD.
   The second initializes Python in `backend` and TypeScript in `frontend`.
   Verify the empty first commit on the default branch, its Setup-commit child
   on `rapid-ship/init`, and the repository default derived from `origin`.
2. Run the same command with phase `checks`, and with `--heavy-slot <path>` when the
   machine limits concurrent full checks. It writes both locks and builds the frontend.
   It runs the fast check and commits both locks only when `git status` lists a lock file
   as new or changed. Then it runs doctor and the full check. With `--heavy-slot`, the script first
   prints that the full check may wait for a slot; the end of the full check's log records
   the wait. Doctor exits 2 when an item is unknown, 1 when an item is missing, as in a new
   repository, and 0 otherwise. The phase continues after exit 0 or 1 only when doctor prints
   a summary line `doctor: <n> ok, <n> missing, 0 unknown`; it stops after exit 2 or without
   that line. Inspect doctor's Node, npm, both guardrail settings and CODEOWNERS items in
   the last `doctor.<n>.log`. Inspect the commented Protected paths under both stack
   directories in the captured CODEOWNERS. Each command has a numbered log and exit code;
   any other failure stops the phase. After any stop, including Ctrl-C, run the same command
   again. The phase starts over, skips the lock commit when the lock files are committed,
   and keeps every earlier log. Only the latest run counts: a stopped run leaves nothing
   passed, and a passing run saves the trial's HEAD.
3. Apply only owner-accepted sandbox settings from
   [Spec 1 section 8](../superpowers/specs/2026-10-14-kit-and-setup-design.md#8-rs-setup).
   Preserve its exact uv cache path, network domains, proxy behavior and exclusions.
   Obtain approval for `~/.npm` in `filesystem.allowWrite` and
   `registry.npmjs.org` in `network.allowedDomains`. Record any additional needs;
   never add a denied path or domain automatically. Leave uv's tools directory
   read-only for checks. Bootstrap uvx operations belong in the owner's terminal.
4. Stop and restart the Session after changing settings. Record the Harness
   version, effective settings and evidence of the restart in a JSON file with
   `settings_accepted`, `session_restarted` and `npm_access_accepted` set to true,
   plus an `evidence` field identifying the observations. These are attestations
   of actual actions, not defaults to copy before performing them.
5. Run phase `headless` with `--restart-record <record>`. It starts a fresh
   headless Claude Code Session in the trial clone. The Session runs each of
   `./devctl --version`, `./devctl doctor --settings`, `./devctl check --tier fast`,
   `gh auth status` and `./devctl check --tier full --install` separately.
   Inspect the transcript for each exit code and sandboxed or excluded status.
   A successful Harness process alone does not establish successful checks.
   If access fails, retain the failure, obtain approval, restart and repeat
   the affected validation. Do not enable unsandboxed retries.
6. Verify the logs, then provide an acceptance JSON record with
   `all_checks_passed`, `sandbox_full_install_passed` and `transcript_verified`
   set to true, and `evidence` identifying the actual results. Commit any owner
   settings changes with normal hooks and rerun checks before publication.
7. Run phase `publish` with `--acceptance-record <record>` in the owner's terminal.
   It refuses unless the trial clone has no uncommitted change and the latest `checks` run
   passed at the trial's current HEAD. It pushes
   the default branch **before any ruleset**, then the Setup branch,
   and opens a PR with `## Evidence` and `Not covered:`. Ruleset setup belongs
   to plan 7 and is not exercised by this script. Never merge during the trial.
8. After hosted checks finish, run phase `ci`. It runs
   `gh pr checks --json name,state,bucket,link`, accepts its exit 0, 1 or 8, keeps the
   output, and then lists the runs. The exit code does not show the checks' result: in this
   trial the command exited 0 while the check was pending, after it failed and after it
   passed. Read each check's `bucket` in the last `ci-checks.<n>.log`. Retain the CI
   URL, exact head and `devctl check` job conclusion. Pending or blocked is not passed. Sanitize
   public reports: no credentials, private repository identifiers or local paths.

## Results

An agent ran every step on 2026-12-10, from 08:22 to 11:01 UTC, with the owner's GitHub
sign-in. The owner decided that day that an agent may run the trial end to end, limited to
the trial repositories. So the agent did each Owner step: it ran each phase, wrote the
restart and acceptance records, and made the one edit of the trial PR's body. The owner
approved the sandbox settings before the first headless run, and the five allow rules after
it. Each result below comes from the script's numbered logs or from the headless Session's
transcript. The two trial repositories are private, and this record names neither.

1. `prepare` exited 0 at 08:23 UTC and logged the versions that Versions lists. In the
   detection repository, `rapid-ship init` without `--stack` exited 2 and wrote nothing.
   It proposed `--stack python=backend --stack typescript=frontend` from
   `backend/pyproject.toml`, `frontend/package.json` and `frontend/tsconfig.json`.
   HEAD did not change, and `git status` listed nothing. In the trial repository, `init`
   made an empty first commit on `main` and the Setup commit as its child on
   `rapid-ship/init`. It set `repository` from `origin`.
2. `checks` exited 0 on its first run, with `--heavy-slot`, and ended at 08:28 UTC.
   It wrote both locks, built the frontend and committed the locks. Doctor exited 1 with
   `doctor: 17 ok, 4 missing, 0 unknown`. The four missing items are those of a new private
   repository before Setup ends: `core.hooksPath`, the ruleset (GitHub answered 403 on the
   owner's plan), CODEOWNERS on `main` and delete branch on merge. Doctor reported Node
   24.19.0, npm 11.17.0, both guardrail settings, and the Claude Code, agy and Codex wiring
   as ok. The captured CODEOWNERS comments 23 Protected paths under `/backend/` and
   `/frontend/`. The full check passed 19 steps in 54 s. `diff` and `evidence` were not
   applicable: there was no base commit and no pull request.
3. The owner approved these sandbox settings, written to the trial clone's uncommitted
   `.claude/settings.local.json`: `network.allowedDomains` with `github.com`,
   `api.github.com`, `codeload.github.com`, `objects.githubusercontent.com`, `pypi.org`,
   `files.pythonhosted.org` and `registry.npmjs.org`; `filesystem.allowWrite` with
   `~/.cache/uv` and `~/.npm`, the paths that `uv cache dir` and `npm config get cache`
   print; and `excludedCommands` with `gh *`, `./devctl as *` and `./devctl doctor *`.
   uv's tools directory stayed read-only.
4. Each run of `headless` starts a new Session, which loads the settings. The agent wrote
   a restart record before each run, with the Harness version and the effective settings.
5. `headless` ran twice, and each run exited 0. The Session set `dangerouslyDisableSandbox`
   on no call.
   - Run 1, on Claude Code 2.1.325 at 08:39 UTC, ran none of the five commands. Claude Code
     refused each call with "This command requires approval": the settings held no
     permission rule, and a headless Session cannot answer a prompt. Finding 1 gives the cause.
   - The owner then approved an allow rule for each of the five commands, such as
     `Bash(./devctl check --tier fast)`, in the same uncommitted file. The sandbox settings
     did not change.
   - Run 2, on Claude Code 2.1.341, ended at 10:40 UTC and ran all five.
     `./devctl --version` printed `devctl 0.2.0`. `./devctl doctor --settings` printed
     `doctor: 5 ok, 0 missing, 0 unknown`. `./devctl check --tier fast` passed 8 steps.
     `gh auth status` reported a sign-in, with the token masked.
     `./devctl check --tier full --install` passed 20 steps; `diff` and `evidence` were not
     applicable.
   - No result of the five commands was an error, and no tool result reported a sandbox
     violation. The Session also sent `./devctl --version; echo "exit=$?"`, which Claude
     Code refused, because no allow rule covers its `echo` part. After the full check it
     also ran `git status --short`, which Claude Code allowed without a rule as a read-only
     command; it printed nothing. The Bash tool prints no exit code for a call that
     succeeds, so each exit code is inferred as 0.
     Of the five, the three commands that match no exclusion ran in the sandbox. The
     exclusions run `./devctl doctor --settings` and `gh auth status` outside it, but the
     transcript does not show where they ran.
6. The agent read the transcript and wrote the acceptance record at 10:50 UTC. The sandbox
   settings and the allow rules stay in the trial clone's `.claude/settings.local.json`,
   which the owner's global git ignore file excludes. So step 6 committed nothing, and
   `checks` did not run again.
7. `publish` pushed `main`, then `rapid-ship/init`, and opened pull request #1 at 10:51 UTC.
   No ruleset existed. The first hosted `devctl check` run passed 21 of 22 steps
   and failed `evidence`, because the body lists no command with its result (Finding 2).
   Its `diff` step counted 907 of 1,500 lines. The agent added five lines under
   `## Evidence`, one for each command of run 2, such as
   ``- `./devctl check --tier fast`: 8 passed, run in the sandboxed headless Session``.
   It changed nothing else. The edit started a second run, which passed all 22 steps and
   finished at 11:00 UTC.
8. `ci` ran three times, and `gh pr checks --json` exited 0 each time. The first run read
   the check's bucket as `pending`, the second as `fail` and the third, after the edit, as
   `pass`. The run list showed the failed run and the passed run on the same head. The
   trial merged nothing.

## Findings

1. **A headless Session needs allow rules.** In run 1 every command needed approval.
   Claude Code's documentation for 2.1.325 says that `sandbox.autoAllowBashIfSandboxed`
   defaults to false since 2.1.324, so a sandboxed command goes through the permission flow.
   This cause was read, not tested. An allow rule for each command made run 2 pass.
   Spec 1 section 8, step 6, does not say that a headless Session needs allow rules or
   `autoAllowBashIfSandboxed`, and plan 7's `rs-setup` reference must carry that section's
   whole access contract. Whether the Kit or `rs-setup` proposes such rules is the
   owner's decision; this record changes no Kit file.
2. **The script's PR body fails the Kit's `evidence` step.** It holds `## Evidence` and
   `Not covered:` but no ``- `<command>`: <result>`` line. So each run of `publish` opens a
   PR whose hosted check fails until someone edits the body.
3. **The script's `ci` message gives exit codes that `--json` does not.** It says that
   `gh pr checks` exits 1 when a check failed and 8 while one is pending. In this trial,
   with `--json`, the command exited 0 in each case. Procedure step 8 says to read each check's `bucket`.
4. **The script records `headless` after any Session.** Its state file says
   `"headless": true` after run 1, in which no command ran, because the Harness process
   exited 0. `publish` needs that flag, so after run 1 only the acceptance record, which
   the owner writes after reading the transcript, would have stopped a publication.
5. **Claude Code changed between the headless runs.** Run 1 used 2.1.325 and run 2 used
   2.1.341, so the acceptance holds for 2.1.341. Claude Code 2.1.341 also printed that
   sandboxed commands cannot read SSH, AWS, Google Cloud and Azure credentials by default.
   No command of the trial needed one.
6. **The trial's commits carry the owner's git identity.** The script runs `init` and
   `git commit` with the owner's global git settings. So the empty first commit, the Setup
   commit and the lock commit name the owner, in private repositories.

## Limits

On 2026-12-01 an implementer rehearsed the script in scratch repositories whose `origin`
is a placeholder URL. Every command of `prepare` and `checks` ran there except the
GitHub calls, and the full checks ran through a slot script. A stand-in for `gh` answered
the GitHub calls (login, the preflight of each name, create, clone and doctor's reads), so
those answers are simulated. The `checks` phase ran three times on one trial. Doctor exited
2 in the first run, after the lock commit, because the stand-in failed its reads. The second
run resumed, skipped the lock commit and passed. The third run passed again. No log of an
earlier run changed. A test commit that changed only source showed in the build from the
fresh clone, and did not show in a build of the checkout itself. The script's refusals were
exercised for a bad name, equal names, names that `init` rejects (`2026-12-01-trial`,
`class` and `2026-det`), an unclean checkout, a directory inside a git repository and
Python before 3.11. Simulated unit checks replaced the command runner, so no process
started. They covered the `publish` check of the HEAD, the exits of `ci`, doctor's summary
line, the numbered logs and the redaction of secrets. A probe sent a real SIGINT to a
running command: the script kept a log of the interruption and refused. In the rehearsal no
phase ran against GitHub, and `headless`, `publish` and `ci` did not run. The script also
passes `py_compile`, `ruff check` and `ruff format --check`.

The live trial leaves these Not covered:

- Several TypeScript stacks that need different Node majors.
- The trial PR's merge guard and ruleset setup. Plan 7 owns rulesets, and the trial merged
  nothing.
- The headless Session's exit codes as recorded values; step 5 infers them.
- Where `./devctl doctor --settings` and `gh auth status` ran.
- Whether the Kit's `PreToolUse` hook runs in a headless Session for a folder that the
  owner has not trusted. The hook prints nothing when it has no decision, and no call of
  the trial needed a denial or an ask, so the transcript neither shows nor refutes it.
- Codex's and agy's sandboxes, which the procedure does not use.

Local fixture tests are offline or simulated. Real seed-tool checks are separate
network/runtime evidence from scratch projects rendered from the seed; they do
not qualify the seed or replace the live trial. In those projects Prettier,
ESLint, `tsc`, knip, Vitest and the Vite build exit 0, and `tsc` passes because
the seed holds the approved `@types/node` 24.19.2. On 2026-12-01, `npm install`
wrote a lockfile whose one minimatch entry is 11.0.10, and `npm audit` found 0
vulnerabilities.

The integration tests `test_new_project_passes_devctl_check[typescript]` and
`test_a_python_backend_and_a_typescript_frontend_pass_devctl_check` pass locally.
With the plan's `eslint` and `typescript-eslint` versions they failed on `audit`
and `audit (frontend)` alone, because of that advisory. `types` and
`types (frontend)` pass with `@types/node` 24.19.2.
