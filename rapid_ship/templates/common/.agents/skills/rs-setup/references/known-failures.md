# Known failures

Preserve the failing command's output. Explain the cause and offer the fix before acting; never increase permissions to bypass a refusal.

## Init

| Output or condition | Cause | Fix |
| --- | --- | --- |
| `rapid-ship init wrote nothing. These Kit files conflict with the repository:`; exit 1 | Init writes nothing on a conflict. | Inspect the paths with the owner before resolving them. |
| `init wrote nothing: confirm the stacks first.`; exit 2 | The proposed roots need confirmation. | Show the proposal and rerun only with the owner's confirmed roots. |
| `init wrote nothing: cannot read pyproject.toml (<error>).`; exit 2 | Init could not read the root `pyproject.toml`, for example because it is invalid TOML or a symlink. It reads that file for the package name before it looks at any stack. | Show the owner the error, and apply a way out only with the owner's yes. Offer first to fix `pyproject.toml` and commit the fix, then rerun the same init command. If the owner keeps the file as it is, offer `--package` with a valid package name. Init then does not read the file for the package name. Use the package directory's name, not its path, when the repository has one; otherwise ask the owner for the name. |
| `package '<package>' is not a Python package name. It comes from the [project] name '<name>' in pyproject.toml; pass --package to override it.`; exit 2 | Init derives the package from the root `pyproject.toml`'s `[project]` name, and the result, such as `3d_engine`, is not a Python identifier or is a keyword. Init wrote nothing. | Show the owner the name and its source, and apply the way out only with the owner's yes. Offer to rerun init with `--package` and a valid package name, which overrides the derived package. Use the package directory's name when the repository has one; otherwise ask the owner for the name. |
| `package '<package>' is not a Python package name. It comes from the project name '<name>'; pass --package to override it.`; exit 2 | The root `pyproject.toml` is missing or has no `[project]` name, so init derived the package from the project name. The result, such as `3d_engine`, is not a Python identifier or is a keyword. Init wrote nothing. | Show the owner the project name and the package derived from it, and apply the way out only with the owner's yes. Offer to rerun init with `--package` and a valid package name, which overrides the derived package. Use the package directory's name when the repository has one; otherwise ask the owner for the name. |
| `package '<package>' is not a Python package name; --package takes the package directory's name, not a path.`; exit 2 | The `--package` value is not a Python identifier or is a keyword, for example a path such as `src/acme_core`. Init wrote nothing. | Show the owner the value, and apply the way out only with the owner's yes. Offer to rerun init with `--package` set to a valid package name. Use the package directory's name alone, such as `acme_core` for `src/acme_core`, when the repository has one; otherwise ask the owner for the name. |
| `init wrote nothing: the python stack in . has no package directory: init looked in src/<package> or <package> and found no tracked file.`; exit 2 | The root has a `pyproject.toml`, but no tracked file lies in `src/<package>` or `<package>`; an empty directory, or one that git ignores, does not count. Init takes `<package>` from `--package`, else the root `pyproject.toml`'s `[project]` name as an import name, else the project name. Init reports one stack's error per run. | Show the owner the error, and apply a way out only with the owner's yes. Offer first to create `src/<package>/__init__.py`, move the product code into `src/<package>/` and commit, then rerun the same init command. If the product code already sits in a package directory with another name, offer to rerun init with `--package` and that directory's name instead. If the root holds no Python product code (for example, `src/` holds only TypeScript), offer to leave `--stack python` out of the init command. When no other stack remains, offer a `--stack` option for each stack that has product code instead, or `--stack agnostic` when none has. |
| `init wrote nothing: the python stack in <directory> has no package directory: init looked in <directory>/src/<package> or <directory>/<package> and found no tracked file.`; exit 2 | The stack's package, `<package>`, is its own `[project]` name as an import name. No tracked file lies in `<directory>/src/<package>` or `<directory>/<package>`, and `--package` does not change the package. Init reports one stack's error per run. | Show the owner the error, and apply a way out only with the owner's yes. Offer first to create `<directory>/src/<package>/__init__.py`, move the stack's product code into `<directory>/src/<package>/` and commit, then rerun the same init command. If `<directory>` holds no Python product code, offer to leave `--stack python=<directory>` out of the init command. When no other stack remains, offer a `--stack` option for each stack that has product code instead, or `--stack agnostic` when none has. |
| `init wrote nothing: the python stack in <directory> has no package directory: <directory>/pyproject.toml has no [project] name, so init could not tell where to look.`; exit 2 | The `pyproject.toml` in `<directory>` has no `[project]` name, for example because it holds only `[tool.ruff]`, so init cannot tell which package directory to look for. Init reports one stack's error per run. | Show the owner the error, and apply a way out only with the owner's yes. Offer first to add a `[project]` name to `<directory>/pyproject.toml`, create `<directory>/src/<name>/__init__.py`, move the product code into `<directory>/src/<name>/` and commit, then rerun the same init command. `<name>` is that name in lowercase, with each run of `-`, `_` or `.` replaced by `_`. If `<directory>` holds no Python product code, offer to leave `--stack python=<directory>` out of the init command. When no other stack remains, offer a `--stack` option for each stack that has product code instead, or `--stack agnostic` when none has. |
| `init wrote nothing: cannot read <directory>/pyproject.toml (<error>).`; exit 2 | Init could not read the `pyproject.toml` of the existing Python stack in `<directory>`. It reads that file for the stack's package name, so the error names no package directory. Init reports one stack's error per run. | Show the owner the error, and apply a way out only with the owner's yes. Offer first to fix `<directory>/pyproject.toml` and commit the fix, then rerun the same init command. If `<directory>` holds no Python product code, offer to leave `--stack python=<directory>` out of the init command. When no other stack remains, offer a `--stack` option for each stack that has product code instead, or `--stack agnostic` when none has. |
| `init wrote nothing: the typescript stack in <directory> has no source root: init looked in <source root> and found no tracked file.`; exit 2 | The stack in `<directory>` has a `package.json`, but no tracked file lies in `src` below that directory. Init reports one stack's error per run. | Show the owner the error, and apply a way out only with the owner's yes. Offer first to move the product code into `src/` below the stack's directory and commit, then rerun the same init command. For a stack at the root, if the root holds no TypeScript product code, offer to leave `--stack typescript` out of the init command. For a stack in a subdirectory, if that subdirectory holds no TypeScript product code, offer to leave `--stack typescript=<directory>` out of the init command. When no other stack remains, offer a `--stack` option for each stack that has product code instead, or `--stack agnostic` when none has. |

## Checks

| Output or condition | Cause | Fix |
| --- | --- | --- |
| `install gitleaks 8.30.1; devctl check blocks its secrets step without it` | The pinned tool is missing. | Ask the owner to install it. |
| `gitleaks <version> is installed; devctl check pins 8.30.1` | The installed version differs. | Ask the owner to install the pinned version. |
| `uv sync` cannot reach the network | Dependencies cannot be fetched. | Restore network access and rerun. |
| `uv: [tool.uv.workspace] members match tools/devctl; add it to exclude` | A members glob covers the Kit's own project. | Add `exclude = ["tools/devctl"]` to the root workspace. |
| ``error: Nested workspaces are not supported, but workspace member has a `tool.uv.workspace` table: .../tools/devctl`` | A members glob such as `tools/*` covers `tools/devctl`, which is its own uv workspace. Each `uv run --locked` check step exits 2, which devctl reports as blocked. | Add `exclude = ["tools/devctl"]` to the root workspace. |
| A tool step is blocked | Its tool or configuration is missing. | Record the gap; leave existing tool settings unchanged. |
| Existing hooks under `.git/hooks` | Setting `core.hooksPath` stops them running. | Show the owner and agree how to combine them before setting the path. |
| Project skill copies in `.claude/skills` | Map expects links. | Replace copies with links after reviewing their contents. |

## Guardrails

| Output or condition | Cause | Fix |
| --- | --- | --- |
| `Claude Code wiring`, `agy wiring` or `Codex wiring` reports missing hooks | Existing settings omitted the Kit entries. | Merge the Kit entries into the existing file. |
| agy hook fails before devctl runs | The launcher failed. | Inspect the hook and its launch path; a failure blocks wired calls. |
| Codex skips the hook | The owner has not trusted the project or reviewed the hook in `/hooks`. Doctor cannot check trust, and the Codex wiring has not been trialed. | Ask the owner to trust the project and review the hook in `/hooks`. |

## Sandbox

| Output or condition | Cause | Fix |
| --- | --- | --- |
| `Failed to initialize cache at` | uv cannot write its cache. | Resolve `uv cache dir`, including overrides, and ask the owner to approve that path. |
| `uv tool run` cannot write under `~/.local/share/uv/tools` | Its tools directory is outside writable paths. | Leave the tools directory read-only; run bootstrap operations in the owner's terminal. |
| `x509: OSStatus -26276` | gh cannot use the sandbox proxy's certificate. | Offer the scoped gh exclusion and explain its full filesystem, network and credential access. |
| An exclusion matches only the exact command line | A compound or multiline command line does not match the scoped exclusion. | Run each excluded command as a separate whole call; use `--body-file` for long text. |
| devctl GitHub request fails behind the sandbox proxy | The proxy, network or TLS configuration may be blocking the request. | Inspect the reported error and proxy configuration; use the owner's terminal when appropriate. |
| Local settings are not ignored | The ignore rule is missing. | Use `git check-ignore -q .claude/settings.local.json` and add it to the file from `git rev-parse --git-path info/exclude` if needed. This works in a linked worktree too. |
| Old Session does not use the setting | It started before the change. | Restart the Session and repeat the version, settings doctor, fast check, gh authentication, full check and applicable TypeScript validation; record the evidence described in step 6. |

## GitHub

| Output or condition | Cause | Fix |
| --- | --- | --- |
| Ruleset 403 naming the GitHub Free private plan limit | GitHub does not offer the ruleset there. | Record the gap and explain merge-guard enforcement. |
| Default branch is not `main` or `master` | CI push triggers cover those names. | Record the coverage gap. |
| Existing `rapid-ship` ruleset | A POST would create another. | Read its ID and use PUT. |
| `G8: Agent identity is on, so an App makes gh writes; run ./devctl as <role> gh ` | The guard denies a direct write. | Give the exact settings command to the owner for their terminal. |
| gh is signed in as another account | The wrong owner credentials are active. | Ask the owner to correct authentication. |
| `Repository rule violations` | The default branch may not have been bootstrapped before the ruleset. | Re-read the branch and rulesets; ask the owner to bootstrap from their terminal. |
| CODEOWNERS reports an owner without write access or a team not visible | GitHub cannot use that owner. | Ask the owner to correct access or visibility. |

## Mode

| Output or condition | Cause | Fix |
| --- | --- | --- |
| `merge denied: in Walk the owner merges every pull request; ask the owner to merge PR #` | Walk reserves merges to the owner. | Ask the owner to merge. |
| `, so the owner merges it` | In Flight the PR declares a removed behavioural test or an overage. | Ask the owner to review and merge. |

## Agent identity, doctor and pull requests

| Output or condition | Cause | Fix |
| --- | --- | --- |
| `rapid-ship app`: personal repository belongs to another account | gh is signed in as someone other than the repository owner. | Ask the owner to sign gh in as that owner. |
| `rapid-ship app`: an organisation admin is needed | Creating an organisation App requires an active admin. | Ask an admin to run it, or record existing Apps and import keys. |
| `rapid-ship app`: recorded App has no key | Its Keychain item is missing. | Obtain a key and import it for the recorded role. |
| `rapid-ship app`: stored key cannot confirm whose App it is | GitHub refuses the key or it cannot sign. | Follow the output to identify the App before replacing the key or deleting the item. |
| `rapid-ship app`: created App permissions differ | The returned permissions differ from those requested. | Correct them in the App's settings. |
| `rapid-ship app --import-key`: no App is recorded for the role | There is no recorded ID and slug against which to check the key. | Record the App first. |
| `rapid-ship app --import-key`: Keychain item already exists | Import never replaces an item. | Check the existing key with doctor; follow the output if replacement is needed. |
| `rapid-ship app --import-key`: stdin is a terminal | Pasting a key there would expose it. | Give the downloaded key on stdin as the command describes. |
| `rapid-ship app --import-key`: stdin holds no key | Input is empty or closed. | Supply the key on stdin. |
| `rapid-ship app --import-key`: stdin exceeds 64 KiB | Input exceeds the limit. | Supply the correct key. |
| `rapid-ship app --import-key`: key is not an unencrypted RSA PEM private key | The key cannot sign the token. | Obtain a usable key. |
| `rapid-ship app --import-key`: GitHub refuses the token | The key, App or token cannot be confirmed. | Resolve the named cause with the owner. |
| `rapid-ship app --import-key`: GitHub shows another App | The key does not identify the recorded App. | Obtain the key for the recorded App. |
| `claude` is not on PATH | Doctor cannot probe skills. | Install Claude Code or record the missing probe. |
| A skill probe misses a skill | The Harness did not discover it. | Inspect its discovery path and rerun the probe. |
| `G7: Agent identity is on, so the Worker App pushes; run ./devctl as worker push` | The guard denies an agent's direct push. | For the workflow-bearing Setup branch, give the owner the push command. |
| Worker App cannot push a workflow | The App lacks workflow permission. | The owner pushes from their terminal. |
| Sync conflict | A managed target conflicts with local state. | Inspect the reported path and resolve it with the owner. |
| Linter findings exceed the cap | The selected rule needs more than one PR. | Drop it from this PR and propose a task. |

## TypeScript

These cases apply to TypeScript stacks.

| Output or condition | Cause | Fix |
| --- | --- | --- |
| `lint (frontend)` is blocked and says `is not installed; run npm ci there` | Stack dependencies are absent. | Run `npm ci` in that stack after network access is available. |
| Node or TypeScript floor item fails | The stack's tools or required settings differ. | Inspect doctor's item and offer the named fix. |
