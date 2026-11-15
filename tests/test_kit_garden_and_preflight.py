"""Offline: rs-garden's and rs-preflight's text and the commands they run."""

import re
import runpy
import shlex
import sys
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

import pytest

from check_workspace import stack_table
from devctl.cli import build_parser
from devctl.cli import main as devctl_main
from devctl.command_line import simple_commands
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
# A fence that the tests read opens with one of these lines, at the start of a line.
FENCE_OPENINGS = ("```sh", "```text", "```toml", "```python")
# The commands that a skill may run unattended, by their leading words. Add a form only after
# checking that it deletes and resets nothing and publishes only through ./devctl as worker.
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


def _concrete(command: str) -> str:
    """The command with a safe value for each $NAME or <name> placeholder."""
    named = re.sub(
        r"\$\{?([A-Z][A-Z_]*)\}?", lambda found: PLACEHOLDERS.get(found[1], "value"), command
    )
    return re.sub(r"<([a-z_ ]+)>", lambda found: PLACEHOLDERS.get(found[1], "value"), named)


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


def _problems(command: str, root: Path) -> list[str]:
    """Why an agent command is not one that a skill may run unattended; empty when it is.

    decide leaves out the merge guard, which run_hook runs after it, so find_merge must find no
    merge. The hook has no rule for deleting or resetting, so FORMS lists what is allowed.
    """
    decision, reason = _decide(command, root)
    problems = [f"the hook answers {decision}: {reason}"] if decision else []
    for words in simple_commands(command):
        if find_merge(words, _branches) is not None:
            problems.append(f"it merges: {shlex.join(words)}")
        if not _allowed(words):
            problems.append(f"it is not an allowed form: {shlex.join(words)}")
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
    ],
)
def test_the_command_check_stops_an_unsafe_command(
    command: str, problem: str, tmp_path: Path
) -> None:
    assert any(problem in found for found in _problems(command, tmp_path))


@pytest.mark.parametrize(
    "command",
    ["git status --short", "rm -f garden-pr.md garden-task.md", "./devctl as worker push"],
)
def test_the_command_check_passes_the_forms_the_skills_run(command: str, tmp_path: Path) -> None:
    assert _problems(command, tmp_path) == []


@pytest.mark.parametrize(
    "fence",
    [
        "  ```sh\n  git push -u origin main\n  ```\n",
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
