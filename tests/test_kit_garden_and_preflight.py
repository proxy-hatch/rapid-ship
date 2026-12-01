"""Offline: rs-garden's and rs-preflight's text and the commands they run."""

import re
import runpy
import shlex
import sys
from collections.abc import Callable, Mapping
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from check_workspace import stack_table
from devctl.cli import build_parser
from devctl.cli import main as devctl_main
from devctl.command_line import read_arguments, simple_commands
from devctl.hook import decide
from devctl.hook_protocols import (
    PROTECTED_ASK,
    WIRED_HARNESSES,
    Decision,
    HookSettings,
    ToolCall,
)
from devctl.merge_guard import LocalBranches, find_merge
from devctl.metrics.api import Incident, IncidentMetric, MetricContext, MetricResult
from devctl.metrics.settings import load_metrics
from devctl.process import run_process
from github_fakes import RecordedOwner

SKILLS = Path(__file__).resolve().parents[1] / "rapid_ship/templates/common/.agents/skills"
GARDEN = SKILLS / "rs-garden/SKILL.md"
PREFLIGHT = SKILLS / "rs-preflight/SKILL.md"
PROJECT_METRICS = SKILLS / "rs-preflight/references/project-metrics.md"
SETUP = SKILLS / "rs-setup/SKILL.md"
AUDIT = ".agents/skills/rs-health/references/audit.md"
TASK_SHAPE = ".agents/skills/rs-health/references/proposed-task.md"
METRIC_IDS = ("revisions", "reverts", "red_merges", "closed_unmerged", "corrections")
SHA = "c" * 40
PLACEHOLDERS = {
    "REPO": "o/r",
    "DEFAULT": "main",
    "BRANCH": "chore-metrics",
    "N": "7",
    "SHA": SHA,
    "SINCE": "2026-10-01T00:00:00Z",
    "THROUGH": "a" * 40,
    "TIP": "b" * 40,
    "DATE": "2026-11-16",
    "kit_version": "0.2.0",
}
ISSUES = (
    "repos/o/r/issues?labels=incident&state=all&sort=created&direction=desc&per_page=100&page=1"
)
TERMINAL = re.compile(r"^\*\*Terminal[^\n]*\n\n```text\n(.*?)^```", re.S | re.M)
# Step 2's example of the first pass's $SINCE: the window.since it starts from, and the result.
EXAMPLE = re.compile(r"`window\.since` of `([^`]+)`, `\$SINCE` is `([^`]+)`")
# A fence that the tests read opens with one of these lines, at the start of a line.
FENCE_OPENINGS = ("```sh", "```text", "```toml", "```python")
# The commands that a skill may run unattended, by their leading words. Add a form only after
# checking that it deletes and resets nothing and publishes only through ./devctl as worker.
# The leading words are all that a form fixes. Beyond them, only a redirection outside quotes, the
# options of OVERWRITING_OPTIONS and a forced refspec are stopped: any other option is not
# constrained, as in git commit --amend, and neither is a > that quotation hides, as in
# "$(git log > file)".
FORMS = (
    ("git", "status", "--short"),
    ("git", "fetch", "origin"),
    ("git", "show"),
    ("git", "rev-list"),
    ("git", "log"),
    ("git", "rev-parse"),
    ("git", "switch", "-c"),
    ("git", "grep"),
    ("git", "diff", "--name-only"),
    ("git", "add"),
    ("git", "commit", "-m"),
    ("gh", "api"),
    ("gh", "pr", "list"),
    ("gh", "issue", "list"),
    ("./devctl", "doctor"),
    ("./devctl", "metrics"),
    ("./devctl", "check"),
    ("./devctl", "as", "worker", "push"),
    ("./devctl", "as", "worker", "gh", "pr", "create"),
    ("./devctl", "as", "worker", "gh", "issue", "create"),
)
# Examples of the options that make an allowed git command write a named file, run a named
# program or throw away local changes or commits, by subcommand: what a read of the options of
# each git subcommand in FORMS found. An option that the table lacks is unchecked. _overwrites
# also reads a long option as named when a named one starts with it, as git reads --discard for
# --discard-changes, and a refspec that starts with + in git fetch, which forces the update of a
# local branch.
OVERWRITING_OPTIONS = {
    "diff": frozenset({"--output"}),
    "fetch": frozenset({"--force", "--refmap", "--stdin", "--upload-pack", "-f"}),
    "grep": frozenset({"-O", "--open-files-in-pager"}),
    "log": frozenset({"--output"}),
    "rev-list": frozenset({"--output"}),
    "show": frozenset({"--output"}),
    "switch": frozenset({"--discard-changes", "--force", "-f"}),
}
# What the shell reads literally, so that a > in it redirects nothing: a backslash and the
# character after it, '...' and "...".
LITERAL_TEXT = re.compile(r"\\.|'[^']*'|\"(?:[^\"\\]|\\.)*\"", re.S)
# The only files that an agent deletes: the bodies it wrote for a PR or an issue.
BODY_FILES = frozenset({"garden-pr.md", "garden-task.md", "preflight-pr.md"})
# The one command that runs a program from outside the repository, and it runs whole.
KIT_SYNC = (
    "uvx",
    "--from",
    f"git+https://github.com/proxy-hatch/rapid-ship@v{PLACEHOLDERS['kit_version']}",
    "rapid-ship",
    "sync",
    "--in-place",
)


def _setup_step(number: str) -> str:
    """The text of rs-setup's step, from its heading to the next one."""
    found = re.search(rf"^## {number}\. .*?\n(.*?)(?=^## |\Z)", SETUP.read_text(), re.S | re.M)
    assert found, f"rs-setup has no step {number}"
    return found[0]


def _step(skill: Path, number: str) -> str:
    """The text of a `### N.` step of rs-garden or rs-preflight, from its heading to the next."""
    found = re.search(rf"^### {number}\. .*?\n(.*?)(?=^##+ |\Z)", skill.read_text(), re.S | re.M)
    assert found, f"{skill.parent.name} has no step {number}"
    return found[0]


def _agent_texts() -> dict[str, list[str]]:
    preflight = [path.read_text() for path in sorted(PREFLIGHT.parent.rglob("*.md"))]
    return {
        "rs-garden": [GARDEN.read_text()],
        "rs-preflight": preflight,
        "rs-setup step 10": [_setup_step("10")],
    }


def _lines(block: str) -> list[str]:
    """The lines of a code block, with each continuation joined and each blank line dropped."""
    joined = re.sub(r"\\\n\s*", " ", block)
    return [line.strip() for line in joined.splitlines() if line.strip()]


def _agent_commands(text: str) -> list[str]:
    blocks = re.findall(r"^```sh\n(.*?)^```", text, re.S | re.M)
    return [line for block in blocks for line in _lines(block) if not line.startswith("#")]


def _terminal_commands(text: str) -> list[str]:
    """The commands in each text fence that follows a **Terminal** label."""
    return [line for block in TERMINAL.findall(text) for line in _lines(block)]


def _concrete(command: str, values: Mapping[str, str] = PLACEHOLDERS) -> str:
    """The command with a safe value for each $NAME or <name> placeholder."""
    named = re.sub(r"\$\{?([A-Z][A-Z_]*)\}?", lambda found: values.get(found[1], "value"), command)
    return re.sub(r"<([a-z_ ]+)>", lambda found: values.get(found[1], "value"), named)


def _branches() -> LocalBranches:
    return LocalBranches(default=frozenset({"main"}), current="garden")


def _decide(command: str, root: Path) -> tuple[Decision, str]:
    settings = HookSettings(agent_identity=True, protected=(), repository="o/r")
    return decide(ToolCall(shell=command, edits=(), cwd=root), root, settings, _branches)


def _allowed(words: tuple[str, ...]) -> bool:
    """Whether a simple command is one of the forms that the skills run, and no wider."""
    if words[:2] == ("rm", "-f"):
        return len(words) > 2 and set(words[2:]) <= BODY_FILES
    return words == KIT_SYNC or any(words[: len(form)] == form for form in FORMS)


def _redirects(command: str) -> bool:
    """Whether the command writes to a file with > or >>, which simple_commands leaves out."""
    return ">" in LITERAL_TEXT.sub("", command)


def _named(option: str | None, named: frozenset[str]) -> bool:
    """Whether an option is a named one, or a long option that a named one starts with.

    git switch, grep and fetch read an unambiguous prefix of a long option as that option and
    reject an ambiguous one; git diff, log, rev-list and show reject a prefix of --output. This
    check stops each prefix of a named option, whether or not git reads it. read_arguments gives
    a dash inside a cluster of short options as the option --, which is no prefix.
    """
    if option is None:
        return False
    prefixed = option.startswith("--") and option != "--"
    return option in named or (prefixed and any(name.startswith(option) for name in named))


def _overwrites(words: tuple[str, ...]) -> list[str]:
    """The options of OVERWRITING_OPTIONS, in full or as a prefix of a long one, and the +
    refspecs of git fetch, that a git command holds."""
    if len(words) < 2 or words[0] != "git":
        return []
    named = OVERWRITING_OPTIONS.get(words[1], frozenset())
    found = []
    for argument in read_arguments(words[2:], frozenset()):
        word = argument.option or argument.value or ""
        forced = words[1] == "fetch" and argument.option is None and word.startswith("+")
        if _named(argument.option, named) or forced:
            found.append(word)
    return found


def _problems(command: str, root: Path) -> list[str]:
    """Why an agent command is not one that a skill may run unattended; empty when it is.

    decide leaves out the merge guard, which run_hook runs after it, so find_merge must find no
    merge. The hook has no rule for deleting, resetting or overwriting, so FORMS lists what is
    allowed, and a redirection or an option of OVERWRITING_OPTIONS is a problem of its own.
    """
    decision, reason = _decide(command, root)
    problems = [f"the hook answers {decision}: {reason}"] if decision else []
    if _redirects(command):
        problems.append(f"it redirects output: {command}")
    for words in simple_commands(command):
        if find_merge(words, _branches) is not None:
            problems.append(f"it merges: {shlex.join(words)}")
        if not _allowed(words):
            problems.append(f"it is not an allowed form: {shlex.join(words)}")
        problems += [
            f"it uses {found}, which overwrites, discards or runs a program: {shlex.join(words)}"
            for found in _overwrites(words)
        ]
    return problems


def _fence_problems(text: str) -> list[str]:
    """What keeps a fence's commands from reaching a test: a fence that the extraction does not
    read, an unclosed fence, or a text fence that no **Terminal** label introduces."""
    problems: list[str] = []
    openings: list[str] = []
    is_open = False
    for line in text.splitlines():
        if not re.match(r"[ \t]*(`{3,}|~{3,})", line):
            continue
        if is_open:
            if line != "```":
                problems.append(f"a fence is not closed before {line!r}")
        else:
            openings.append(line)
            if line not in FENCE_OPENINGS:
                problems.append(f"the tests do not read a fence that opens with {line!r}")
        is_open = not is_open
    if is_open:
        problems.append("a fence is never closed")
    if openings.count("```text") != len(TERMINAL.findall(text)):
        problems.append("a text fence has no **Terminal** label")
    return problems


def test_the_skills_run_no_command_the_guardrails_deny(tmp_path: Path) -> None:
    commands = []
    for name, texts in _agent_texts().items():
        found = [_concrete(command) for text in texts for command in _agent_commands(text)]
        assert found, f"{name} has no sh block"
        commands.extend(found)
    assert len(commands) >= 10
    for command in commands:
        problems = _problems(command, tmp_path)
        assert not problems, f"{command}: {'; '.join(problems)}"


def test_the_skills_hold_only_the_fences_the_tests_read() -> None:
    for name, texts in _agent_texts().items():
        for text in texts:
            problems = _fence_problems(text)
            assert not problems, f"{name}: {'; '.join(problems)}"


@pytest.mark.parametrize(
    ("command", "problem"),
    [
        ("./devctl as worker gh pr merge 7 --squash", "it merges"),
        ("rm -rf docs", "it is not an allowed form"),
        ("rm -f docs", "it is not an allowed form"),
        ("git reset --hard origin/main", "it is not an allowed form"),
        ("git clean -fdx", "it is not an allowed form"),
        ("git status --short && git reset --hard", "it is not an allowed form"),
        ("git push -u origin garden-2026-11-16", "the hook answers deny"),
        ("git switch -C x main", "it is not an allowed form"),
        ("git log > README.md", "it redirects output"),
        ("git status --short >> AGENTS.md", "it redirects output"),
        ("git switch -c x --discard-changes main", "which overwrites, discards or runs a program"),
        ("git switch -c x -f main", "which overwrites, discards or runs a program"),
        ("git switch -c x --force main", "which overwrites, discards or runs a program"),
        ("git show --output=README.md HEAD", "which overwrites, discards or runs a program"),
        ("git log --output README.md", "which overwrites, discards or runs a program"),
        ("git diff --name-only --output=README.md", "which overwrites, discards or runs a program"),
        ("git grep -O'sh -c x' pattern", "which overwrites, discards or runs a program"),
        ("git grep -n --open-files-in-pager=sh x", "which overwrites, discards or runs a program"),
        ("git fetch origin +main:main", "which overwrites, discards or runs a program"),
        ("git rev-list --output=README.md HEAD", "which overwrites, discards or runs a program"),
        ("git fetch origin --upload-pack=sh", "which overwrites, discards or runs a program"),
        ("git fetch origin --force main:main", "which overwrites, discards or runs a program"),
        ("git fetch origin -f main:main", "which overwrites, discards or runs a program"),
        (
            "git fetch origin side --refmap=+refs/heads/*:refs/heads/*",
            "which overwrites, discards or runs a program",
        ),
        ("git fetch origin --stdin", "which overwrites, discards or runs a program"),
        ("git fetch origin --stdin < refspecs.txt", "which overwrites, discards or runs a program"),
    ],
)
def test_the_command_check_stops_an_unsafe_command(
    command: str, problem: str, tmp_path: Path
) -> None:
    assert any(problem in found for found in _problems(command, tmp_path))


@pytest.mark.parametrize(
    "command",
    [
        "git switch -c x --discard main",
        "git grep --open=sh pattern",
        "git grep --open-files=sh pattern",
        "git fetch origin --upload=sh",
    ],
)
def test_the_command_check_stops_a_long_option_that_git_reads_as_a_named_one(
    command: str, tmp_path: Path
) -> None:
    """git reads an unambiguous prefix of a long option as that option."""
    problem = "which overwrites, discards or runs a program"
    assert any(problem in found for found in _problems(command, tmp_path))


@pytest.mark.parametrize(
    "command",
    [
        "git log --format=%H -- --output=README.md",
        "git diff --name-only --output-indicator-new=+ a b",
        "git grep -e'a-b' docs",
    ],
    ids=[
        "a path after --",
        "a longer option that starts as a named one",
        "a dash inside a cluster of short options",
    ],
)
def test_the_command_check_passes_what_only_resembles_a_named_option(
    command: str, tmp_path: Path
) -> None:
    assert _problems(command, tmp_path) == []


@pytest.mark.parametrize(
    "command",
    [
        "git status --short",
        "rm -f garden-pr.md garden-task.md",
        "./devctl as worker push",
        "git fetch origin",
        "git switch -c garden-2026-11-16 main",
        'git grep -n -e "a > b" -- docs',
        "gh api repos/o/r/pulls --jq '.[] | select(.number > 3)'",
        'git log --first-parent --format=%H --since="2026-11-07T00:00:00Z" main',
    ],
)
def test_the_command_check_passes_the_forms_the_skills_run(command: str, tmp_path: Path) -> None:
    assert _problems(command, tmp_path) == []


@pytest.mark.parametrize(
    "fence",
    [
        "  ```sh\n  git push -u origin main\n  ```\n",
        "  ```sh\ngit push -u origin main\n```\n",
        "```sh\ngit push -u origin main\n  ```\n",
        "```bash\ngit push -u origin main\n```\n",
        "```\nrm -rf docs\n```\n",
        "````sh\ngit push -u origin main\n````\n",
        "~~~sh\ngit push -u origin main\n~~~\n",
        "```sh title=push\ngit push -u origin main\n```\n",
        "```text\ngit push -u origin main\n```\n",
        "```sh\ngit status --short\n\n```sh\ngit push -u origin main\n```\n",
        "```sh\ngit push -u origin main\n",
    ],
)
def test_the_fence_check_stops_a_fence_the_tests_would_not_read(fence: str) -> None:
    assert _fence_problems(f"A paragraph.\n\n{fence}")


def test_the_fence_check_passes_the_fences_the_tests_read() -> None:
    text = (
        "```sh\ngit status --short\n```\n\n"
        "**Terminal**\n\n```text\ngit push -u origin main\n```\n\n"
        "```toml\nwindow = 30\n```\n\n```python\nx = 1\n```\n"
    )
    assert _fence_problems(text) == []


def test_every_devctl_command_the_skills_run_is_one_devctl_accepts() -> None:
    verbs = set()
    for texts in _agent_texts().values():
        for command in (c for text in texts for c in _agent_commands(text)):
            words = shlex.split(_concrete(command))
            if words[0] != "./devctl":
                continue
            verbs.add(words[1])
            try:
                build_parser().parse_args(words[1:])
            except SystemExit as error:
                pytest.fail(f"devctl rejects {command}: exit {error.code}")
    assert verbs >= {"check", "doctor", "metrics", "as"}


def test_the_terminal_commands_are_the_ones_the_guardrails_deny(tmp_path: Path) -> None:
    commands = [
        _concrete(command)
        for texts in _agent_texts().values()
        for text in texts
        for command in _terminal_commands(text)
    ]
    pushes = [command for command in commands if command.startswith("git push")]
    assert pushes
    assert any(command.startswith("gh api") for command in commands)
    for command in commands:
        decision, reason = _decide(command, tmp_path)
        assert decision == "deny", command
        assert reason.startswith("G7:" if command in pushes else "G8:"), (command, reason)


def test_rs_garden_reads_the_shared_audit_and_task_shape() -> None:
    text = GARDEN.read_text()
    for path in (AUDIT, TASK_SHAPE):
        assert f"`{path}`" in text
        assert (SKILLS / "rs-health" / path.removeprefix(".agents/skills/rs-health/")).is_file()
    assert not re.search(r"\]\([^)]*(audit|proposed-task)\.md", text)


def test_rs_garden_names_its_inputs_and_outputs() -> None:
    text = GARDEN.read_text()
    for needle in (
        "docs/corrections/last-pass.toml",
        "./devctl metrics --json",
        '"kind": "incident"',
        "./devctl check --tier fast",
        "status: open",
        "status: proposed",
        "Evidence",
        "./devctl as worker push",
        "./devctl as worker gh pr create",
        "./devctl as worker gh issue create",
        "ready for the owner's sign-off",
    ):
        assert needle in text, needle
    for product in ("Linear", "Jira", "Asana", "Trello"):
        assert product not in text


@pytest.mark.parametrize(
    ("step", "phrase"),
    [
        ("6", "also include the run that shows the prevention catches the mistake"),
        ("6", "fails on the corrected code's original form and passes on the fix"),
        ("8", "looks ready only when the PR that landed it shows the run in its Evidence section"),
        ("8", "or its task says that the prevention has no such run"),
        ("8", f"`{TASK_SHAPE}` defines the run"),
    ],
)
def test_rs_garden_puts_the_prevention_run_in_a_task_and_ties_the_sign_off_of_an_entry_to_it(
    step: str, phrase: str
) -> None:
    assert phrase in " ".join(_step(GARDEN, step).split())


@pytest.mark.parametrize(
    "phrase",
    ["fetch-depth: 0", "second parent", "joined `$DEFAULT` only through the second parent"],
)
def test_rs_garden_tells_a_scheduled_pass_what_its_checkout_must_hold(phrase: str) -> None:
    scheduling = GARDEN.read_text().split("\n## Scheduling\n", 1)[1].split("\n## ", 1)[0]
    assert phrase in " ".join(scheduling.split())


def test_rs_garden_names_the_default_branch_by_its_placeholder_never_as_main() -> None:
    """A project's default branch can have any name, so no code span of the skill may say main."""
    lines = GARDEN.read_text().splitlines()
    spans = [span for line in lines for span in re.findall("`([^`]+)`", line)]
    assert [span for span in spans if "main" in re.split("[^A-Za-z0-9_]+", span)] == []


def test_rs_garden_proposes_golden_paths_and_defers_protected_fixes() -> None:
    text = GARDEN.read_text()
    assert "kind of feature that `docs/golden-paths/` lacks" in text
    assert "propose a task for a golden path" in text
    assert "defer the fix as a proposed task and list it in the PR body" in text
    assert "Never widen permissions" in text


def test_rs_garden_handles_a_missing_window_before_reading_its_start() -> None:
    text = GARDEN.read_text()
    assert text.index('"window": null') < text.index("`window.since`")
    assert "list in the PR body the interval that no run covered" in text


def _utc(stamp: str) -> datetime:
    return datetime.fromisoformat(stamp.replace("Z", "+00:00"))


def _day_before(window_since: str) -> str:
    """$SINCE by step 2's rule: 00:00:00Z of the UTC day before window.since."""
    day = _utc(window_since).astimezone(UTC).date() - timedelta(days=1)
    return f"{day:%Y-%m-%d}T00:00:00Z"


def _worked_example(step: str) -> tuple[str, str]:
    """The window.since and the $SINCE that step 2 gives as its example."""
    found = EXAMPLE.search(step)
    assert found, "rs-garden step 2 gives no example of $SINCE for a window.since"
    return found[1], found[2]


def _step_command(step: str, program: str) -> str:
    """The one agent command of a step that starts with program."""
    found = [command for command in _agent_commands(step) if command.startswith(program)]
    assert len(found) == 1, f"the step holds {len(found)} commands that start with {program!r}"
    return found[0]


def _commit_at(root: Path, name: str, when: datetime) -> str:
    """An empty commit dated when, which stands for the squash commit of a merged PR."""
    stamp = when.strftime("%Y-%m-%dT%H:%M:%SZ")
    env = {"GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp}
    committed = run_process(["git", "commit", "-q", "--allow-empty", "-m", name], root, 30, env)
    assert committed.returncode == 0, committed.stderr
    return run_process(["git", "rev-parse", "HEAD"], root, 30).stdout.strip()


def _run(command: str, values: Mapping[str, str], root: Path) -> list[str]:
    """The words of a skill command's output, with a value for each placeholder."""
    result = run_process(shlex.split(_concrete(command, values)), root, 30)
    assert result.returncode == 0, f"{command}: {result.stderr}"
    return result.stdout.split()


def _first_pass_history(root: Path, seconds_early: int = 1, young: bool = False) -> dict[str, str]:
    """The commits of a repository dated as step 2's worked example sets them, by name.

    oldest stands for the squash commit of the window's oldest PR, dated seconds_early before
    window.since, extra for a PR that the start also reaches, and tip for the newest. A young
    repository holds its first commit inside the start.
    """
    window_since, since = _worked_example(_step(GARDEN, "2"))
    start, merged = _utc(since), _utc(window_since) - timedelta(seconds=seconds_early)
    older = (
        [("first commit", start + timedelta(hours=1))]
        if young
        else [
            ("first commit", start - timedelta(days=30)),
            ("before the start", start - timedelta(hours=12)),
        ]
    )
    history = [
        *older,
        ("extra", start + timedelta(hours=12)),
        ("oldest", merged),
        ("later", merged + timedelta(hours=6)),
        ("tip", merged + timedelta(hours=30)),
    ]
    return {name: _commit_at(root, name, when) for name, when in history}


def _shallow_clone(source: Path, destination: Path, depth: int) -> Path:
    """A clone of source that holds depth commits; git ignores --depth for a path without file://."""
    cloned = run_process(
        ["git", "clone", "-q", f"--depth={depth}", f"file://{source}", str(destination)],
        destination.parent,
        60,
    )
    assert cloned.returncode == 0, cloned.stderr
    return destination


def test_rs_garden_starts_the_first_pass_a_day_before_window_since() -> None:
    step = _step(GARDEN, "2")
    window_since, since = _worked_example(step)
    assert since == _day_before(window_since)
    assert "moved back to 00:00:00Z of the previous UTC day" in step


@pytest.mark.parametrize(
    ("seconds_early", "young"),
    [(1, False), (0, False), (1, True)],
    ids=["a second early", "the same second", "a young repository"],
)
def test_rs_garden_reads_the_oldest_pr_whichever_second_github_dates_its_merge(
    git_repo: Path, seconds_early: int, young: bool
) -> None:
    """Simulated: a scratch repository whose commit dates stand for GitHub's squash merges.

    GitHub's merged_at, which window.since holds, can be a second after its commit's own date. A
    young repository holds its first commit inside the start that step 2 gives. Step 3 must read
    the oldest PR of the window and the PR before it that the start also reaches, and nothing
    older.
    """
    step = _step(GARDEN, "2")
    _, since = _worked_example(step)
    shas = _first_pass_history(git_repo, seconds_early, young)
    values = {**PLACEHOLDERS, "SINCE": since, "TIP": shas["tip"]}
    listed = _run(_step_command(step, "git log "), values, git_repo)
    parent = _step_command(step, "git rev-parse ")
    [through] = _run(parent, {**values, "SHA": listed[-1]}, git_repo)
    read = _run(
        _step_command(_step(GARDEN, "3"), "git log "), {**values, "THROUGH": through}, git_repo
    )
    names = {sha: name for name, sha in shas.items()}
    assert [names[sha] for sha in read] == ["tip", "later", "oldest", "extra"]


@pytest.mark.parametrize(
    ("depth", "listed"),
    [(3, ["tip", "later"]), (1, [])],
    ids=["a clone that ends at the oldest PR", "a clone of one commit"],
)
def test_rs_garden_stops_the_first_pass_in_a_shallow_clone(
    git_repo: Path, tmp_path: Path, depth: int, listed: list[str]
) -> None:
    """Simulated: a file:// clone of a scratch repository stands for a CI checkout.

    The oldest commit of a shallow clone has no parent there, so step 2's listing leaves it out
    and $THROUGH lands past the window's oldest PR. Step 1 must stop the pass before that.
    """
    shas = _first_pass_history(git_repo)
    clone = _shallow_clone(git_repo, tmp_path / "clone", depth)
    first, second = _step(GARDEN, "1"), _step(GARDEN, "2")
    check = _step_command(first, "git rev-parse ")
    assert _run(check, PLACEHOLDERS, clone) == ["true"]
    assert _run(check, PLACEHOLDERS, git_repo) == ["false"]
    assert f"When `{check}` prints `true`, stop" in first
    _, since = _worked_example(second)
    values = {**PLACEHOLDERS, "SINCE": since, "TIP": shas["tip"]}
    found = _run(_step_command(second, "git log "), values, clone)
    names = {sha: name for name, sha in shas.items()}
    assert [names[sha] for sha in found] == listed


@pytest.mark.parametrize(
    "one_commit", [True, False], ids=["a repository with one commit", "no commit since $SINCE"]
)
def test_rs_garden_stops_the_first_pass_when_the_listing_is_empty(
    git_repo: Path, one_commit: bool
) -> None:
    """Simulated: a scratch repository whose commit dates stand for GitHub's squash merges.

    With no commit since $SINCE that has a parent there is no $SHA, and so no $THROUGH.
    """
    step = _step(GARDEN, "2")
    _, since = _worked_example(step)
    start = _utc(since)
    if one_commit:
        tip = _commit_at(git_repo, "only commit", start + timedelta(hours=1))
    else:
        _commit_at(git_repo, "first commit", start - timedelta(days=3))
        tip = _commit_at(git_repo, "tip", start - timedelta(hours=1))
    values = {**PLACEHOLDERS, "SINCE": since, "TIP": tip}
    assert _run(_step_command(step, "git log "), values, git_repo) == []
    assert "When the listing is empty, no commit since `$SINCE` has a parent in this clone" in step
    assert "stop and report that the pass cannot find `$THROUGH`" in step


def _entry(status: str) -> str:
    """A Corrections entry with the two lines that rs-garden's step 5 reads."""
    return f"---\ncategory: swallowed-error\nstatus: {status}\n---\nBody.\n"


def test_rs_garden_groups_the_ledger_with_the_entries_this_pass_wrote(
    git_repo: Path, commit_all: Callable[..., None]
) -> None:
    ledger = git_repo / "docs/corrections"
    ledger.mkdir(parents=True)
    (ledger / "2026-11-01-swallowed-error-1.md").write_text(_entry("implemented"))
    commit_all(git_repo)
    # Steps 3 and 4 write entries that nothing stages until step 8.
    (ledger / "2026-11-16-swallowed-error-2.md").write_text(_entry("open"))
    [command] = _agent_commands(_step(GARDEN, "5"))
    result = run_process(shlex.split(command), git_repo, 30)
    assert result.returncode == 0, result.stderr
    found = {tuple(line.split(":", 2)[::2]) for line in result.stdout.splitlines()}
    assert found == {
        ("docs/corrections/2026-11-01-swallowed-error-1.md", "category: swallowed-error"),
        ("docs/corrections/2026-11-01-swallowed-error-1.md", "status: implemented"),
        ("docs/corrections/2026-11-16-swallowed-error-2.md", "category: swallowed-error"),
        ("docs/corrections/2026-11-16-swallowed-error-2.md", "status: open"),
    }


def test_rs_garden_stages_each_doc_only_fix_with_the_ledger() -> None:
    assert "git add docs/corrections <path>" in _step(GARDEN, "8")


def test_rs_garden_widens_the_window_from_its_size_and_lists_each_record_it_skips() -> None:
    step = _step(GARDEN, "4")
    assert "twice `window.size`" in step
    assert "the last `--window`" not in step
    for reason in ("names no cause", "PR's author is not the Worker App", "no PR is found"):
        assert reason in step, reason
    assert "each incident record that got no entry" in _step(GARDEN, "8")


def test_rs_preflight_names_each_metric_and_its_inputs() -> None:
    text = PREFLIGHT.read_text()
    for needle in (
        *METRIC_IDS,
        "./devctl doctor",
        "./devctl metrics --json",
        "every_pr",
        "CODEOWNERS",
        "last-pass.toml",
    ):
        assert needle in text, needle
    for metric in METRIC_IDS:
        assert re.search(rf"^\| `{metric}` \|", text, re.M), metric
    assert text.index("./devctl doctor") < text.index("./devctl metrics --json")


def test_rs_preflight_says_closed_unmerged_counts_every_closed_pr_without_agent_identity() -> None:
    row = re.search(r"^\| `closed_unmerged` \| (.*) \|$", PREFLIGHT.read_text(), re.M)
    assert row, "rs-preflight has no closed_unmerged row"
    assert "Without Agent identity" in row[1]
    assert "every closed PR counts" in row[1]


def test_rs_preflight_states_the_guardrail_wiring_the_hook_has() -> None:
    assert set(WIRED_HARNESSES) == {"claude", "agy", "codex"}
    assert set(PROTECTED_ASK) == {"claude"}
    text = PREFLIGHT.read_text()
    assert "Claude Code, agy and Codex" in text
    assert "G5 asks only in Claude Code" in text
    assert "agy and Codex run without G5" in text
    assert "A Harness without wiring runs no merge guard" in text


def test_rs_preflight_gives_no_verdict_and_changes_nothing_unasked() -> None:
    text = PREFLIGHT.read_text()
    never = text.partition("## Never")[2]
    for needle in (
        "Give no ready or not-ready verdict",
        "Change no `[escalation]` setting, CODEOWNERS line, ruleset or Mode",
        "Merge no PR",
        "Start, schedule or stop no agent",
        "without stating it and getting the owner's yes",
        "Ask for no credential",
    ):
        assert needle in never, needle
    assert "neither App may push it" in text


def test_rs_preflight_stops_when_the_full_doctor_cannot_read_the_settings(
    git_repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    settings = git_repo / ".rapid-ship/project.toml"
    settings.parent.mkdir()
    settings.write_text(stack_table("agnostic") + "[escalation]\nunknown_key = true\n")
    monkeypatch.chdir(git_repo)
    assert devctl_main(["doctor"]) == 2
    printed = capsys.readouterr()
    assert printed.out == ""
    assert printed.err.startswith("devctl: ")
    assert "unknown_key" in printed.err
    step = _step(PREFLIGHT, "1")
    assert "doctor prints a `devctl:` error and no items" in step
    assert "its `settings` item is unknown" in step


def test_rs_preflight_states_the_workflow_exception_first_and_removes_its_body_file() -> None:
    step = _step(PREFLIGHT, "9")
    assert "rm -f preflight-pr.md" in step
    assert step.index("neither App may push it") < step.index("./devctl as worker push")
    assert step.index("./devctl as worker gh pr create") < step.index("rm -f preflight-pr.md")


def _python_block() -> str:
    blocks: list[str] = re.findall(
        r"^```python\n(.*?)^```", PROJECT_METRICS.read_text(), re.S | re.M
    )
    assert len(blocks) == 1
    return blocks[0]


def _incident_metric(tmp_path: Path) -> IncidentMetric:
    script = tmp_path / "incidents.py"
    script.write_text(_python_block())
    classes = [
        value
        for value in runpy.run_path(str(script)).values()
        if isinstance(value, type) and issubclass(value, IncidentMetric)
    ]
    own = [value for value in classes if value is not IncidentMetric]
    assert len(own) == 1
    metric: IncidentMetric = own[0]()
    return metric


def _measure(metric: IncidentMetric, issues: list[dict[str, object]]) -> MetricResult:
    since, until = datetime(2026, 10, 1, tzinfo=UTC), datetime(2026, 10, 31, tzinfo=UTC)
    context = MetricContext("o/r", since, until, (), RecordedOwner({ISSUES: issues}))
    return metric.measure(context)


def _issue(number: int, opened: str, body: str | None, *, pull: bool = False) -> dict[str, object]:
    """One row as the example's jq projection leaves it."""
    return {
        "html_url": f"https://github.com/o/r/{'pull' if pull else 'issues'}/{number}",
        "created_at": opened,
        "body": body,
        "is_pr": pull,
    }


def test_the_incident_metric_example_runs(tmp_path: Path) -> None:
    result = _measure(
        _incident_metric(tmp_path),
        [
            _issue(31, "2026-10-20T08:00:00Z", "Checkout failed.\r\n\r\nCause: #12\r\n"),
            _issue(29, "2026-10-10T08:30:00Z", f"Cause: {SHA}"),
        ],
    )
    assert result.value == 2
    incidents = [item for item in result.items if isinstance(item, Incident)]
    assert [item.cause for item in incidents] == [12, SHA]
    assert incidents[0].url == "https://github.com/o/r/issues/31"
    assert incidents[0].time == datetime(2026, 10, 20, 8, tzinfo=UTC)


def test_the_incident_metric_example_counts_only_incidents_in_the_span(tmp_path: Path) -> None:
    result = _measure(
        _incident_metric(tmp_path),
        [
            _issue(40, "2026-11-02T08:00:00Z", "Cause: #3"),
            _issue(31, "2026-10-20T08:00:00Z", None),
            _issue(30, "2026-10-19T08:00:00Z", "Cause: #99", pull=True),
            _issue(28, "2026-10-05T08:00:00Z", "Cause: #2x\nCause: abc"),
            _issue(20, "2026-09-01T08:00:00Z", "Cause: #5"),
        ],
    )
    assert result.value == 2
    incidents = [item for item in result.items if isinstance(item, Incident)]
    assert [(item.url[-2:], item.cause) for item in incidents] == [("31", None), ("28", None)]


@pytest.mark.parametrize("width", [88, 100])
def test_the_incident_metric_example_is_formatted_at_each_line_length(width: int) -> None:
    """ruff format also formats the python fences of Markdown: at 88 columns in a new project,
    and at this repository's 100."""
    block = _python_block()
    command = [sys.executable, "-m", "ruff", "format", "--isolated", f"--line-length={width}", "-"]
    result = run_process(command, Path.cwd(), 60, input_text=block)
    assert result.returncode == 0, result.stderr
    assert result.stdout == block


def test_the_settings_examples_load(tmp_path: Path) -> None:
    blocks = re.findall(r"^```toml\n(.*?)^```", PROJECT_METRICS.read_text(), re.S | re.M)
    (tmp_path / ".rapid-ship").mkdir()
    (tmp_path / ".rapid-ship/metrics.toml").write_text("window = 30\n\n" + "\n".join(blocks))
    settings = load_metrics(tmp_path, ["incidents"])
    assert {metric.metric_id for metric in settings.metrics} == {"alarms", "rollbacks"}
    assert settings.thresholds["incidents"] == 0


def test_rs_setup_records_thresholds_and_offers_the_action() -> None:
    text = SETUP.read_text()
    for needle in (
        ".rapid-ship/metrics.toml",
        ".github/workflows/rapid-ship-metrics.yml",
        "needs Agent identity",
        "rs-preflight",
    ):
        assert needle in text, needle
    assert "records no metrics settings" not in text
    assert re.findall(r"^## (\d+)\. ", text, re.M) == [str(number) for number in range(1, 16)]
    for number in ("9", "10", "15"):
        assert "rs-preflight" in _setup_step(number), number
    step = _setup_step("10")
    for needle in ("[thresholds]", "[kit] optional", "sync --in-place", "Setup PR"):
        assert needle in step, needle
