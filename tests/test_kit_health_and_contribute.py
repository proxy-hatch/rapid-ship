"""Offline: rs-health references and commands, and rs-contribute opt-in, in scratch repositories."""

import re
from collections.abc import Callable
from pathlib import Path

import pytest

from devctl.check.map_skills import skill_errors
from devctl.check.tracked import TrackedFiles
from devctl.hook import decide
from devctl.hook_protocols import HookSettings, ToolCall
from devctl.merge_guard import LocalBranches
from devctl.repo import Repo
from devctl.settings import load_project
from rapid_ship.cli import main
from rapid_ship.kit.lock import read_lock

SKILLS = Path(__file__).resolve().parents[1] / "rapid_ship/templates/common/.agents/skills"


def test_the_shared_audit_and_proposed_task_references_resolve() -> None:
    root = SKILLS / "rs-health"
    skill = (root / "SKILL.md").read_text()
    for name in ("audit.md", "proposed-task.md"):
        assert (root / "references" / name).is_file()
        assert f"references/{name}" in skill


def test_rs_health_runs_no_command_the_guardrails_deny(tmp_path: Path) -> None:
    root = SKILLS / "rs-health"
    commands: list[str] = []
    for path in root.rglob("*.md"):
        for block in re.findall(r"```sh\n(.*?)```", path.read_text(), re.S):
            block = re.sub(r"\\\n", " ", block)
            commands.extend(
                line.strip()
                for line in block.splitlines()
                if line.strip() and not line.lstrip().startswith("#")
            )
    settings = HookSettings(True, (), "o/r")
    for command in commands:
        assert decide(
            ToolCall(command, (), tmp_path),
            tmp_path,
            settings,
            lambda: LocalBranches(frozenset({"main"}), "feature"),
        ) == (None, "")
    assert len(commands) >= 5
    assert any("./devctl as worker gh issue create" in command for command in commands)


def test_rs_health_reports_an_unread_source_as_unknown() -> None:
    text = (SKILLS / "rs-health/SKILL.md").read_text().lower()
    for phrase in (
        "failed or blocked",
        "unknown",
        "never zero",
        "each unread source",
        "no task",
        "authentication",
        "gitleaks",
        "no merged prs",
        "empty successful",
    ):
        assert phrase in text


def test_rs_contribute_installs_only_when_opted_in(
    git_repo: Path, commit_all: Callable[..., None], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(git_repo)
    assert main(["init", "--stack", "agnostic", "--owner", "octo"]) == 0
    assert not (git_repo / ".agents/skills/rs-contribute").exists()
    settings_path = git_repo / ".rapid-ship/project.toml"
    settings_path.write_text(
        settings_path.read_text().replace("optional = []", 'optional = ["rs-contribute"]')
    )
    commit_all(git_repo, "Opt in")
    assert main(["sync", "--in-place"]) == 0
    assert (git_repo / ".agents/skills/rs-contribute/SKILL.md").is_file()
    assert (git_repo / ".claude/skills/rs-contribute").readlink() == Path(
        "../../.agents/skills/rs-contribute"
    )
    lock = read_lock(git_repo)
    entries = {entry.path: entry.kind for entry in lock.entries}
    assert entries[".agents/skills/rs-contribute/SKILL.md"] == "managed"
    assert entries[".claude/skills/rs-contribute"] == "managed"
    project = load_project(git_repo)
    assert project.optional == ("rs-contribute",)
    commit_all(git_repo, "Install optional skill")
    assert skill_errors(TrackedFiles.read(Repo.discover(git_repo))) == []


def test_rs_contribute_hands_the_owner_its_writes(tmp_path: Path) -> None:
    text = (SKILLS / "rs-contribute/SKILL.md").read_text()
    for phrase in (
        "gh repo fork proxy-hatch/rapid-ship --clone=false",
        "gh search issues",
        "gh search prs",
        "--repo proxy-hatch/rapid-ship --state open",
        "rapid-ship sync --revert",
        "rapid_ship/templates/AGENTS.md",
        "Owner terminal commands",
    ):
        assert phrase in text
    settings = HookSettings(True, (), "proxy-hatch/rapid-ship")
    for command in ("git push", "gh pr create --repo proxy-hatch/rapid-ship"):
        assert command in text
        assert (
            decide(
                ToolCall(command, (), tmp_path),
                tmp_path,
                settings,
                lambda: LocalBranches(frozenset({"main"}), "feature"),
            )[0]
            == "deny"
        )


def test_shared_audit_covers_golden_path_drift() -> None:
    audit = (SKILLS / "rs-health/references/audit.md").read_text().lower()
    assert "docs/golden-paths/" in audit
    assert "merged code" in audit
    assert "golden path" in audit


def test_proposed_task_requires_a_run_that_fails_on_the_original_and_passes_on_the_fix() -> None:
    path = SKILLS / "rs-health/references/proposed-task.md"
    text = " ".join(path.read_text().lower().split())
    for phrase in (
        "original form",
        "the commit before the fix, or a fixture copied from it",
        "fails there",
        "passes on the fix",
        "evidence section",
        "only in the pull request that shows that run",
        "adds or changes a check or a test",
        "proves a safe interface bans the misuse",
        "adds or changes neither a check nor a test",
        "no such run",
    ):
        assert phrase in text, phrase


def test_shared_audit_proposes_tasks_for_workarounds_stale_rules_and_unlinked_markdown() -> None:
    audit = (SKILLS / "rs-health/references/audit.md").read_text()
    sections = {
        part.split("\n", 1)[0]: " ".join(part.lower().split()) for part in audit.split("\n## ")[1:]
    }
    items = {
        "Rung 1": (
            "same workaround in more than one place",
            "reads it as the accepted way",
            "removes the cause once, for every copy",
        ),
        "Rung 2": (
            "advisory rule whose mistake can no longer happen",
            "a safe interface or a check now prevents it",
            "propose a task that deletes the rule",
        ),
        "Rung 3": (
            "comment that justifies a workaround or a quick fix",
            "fixes the root cause",
            "verified reason",
            "a verified reason and validation",
            "tracked removal condition",
            "markdown that no guide links to",
            "markdown added in the range",
            "links the file from the guide that owns it",
            "folds it into an existing document",
            "leave out what the kit already indexes",
            "corrections ledger entries, which `docs/corrections/readme.md` defines",
        ),
    }
    for rung, phrases in items.items():
        for phrase in phrases:
            assert phrase in sections[rung], (rung, phrase)


def squashed(text: str) -> str:
    return " ".join(text.lower().split())


def audit_section(rung: str) -> str:
    audit = (SKILLS / "rs-health/references/audit.md").read_text()
    sections = {part.split("\n", 1)[0]: part for part in audit.split("\n## ")[1:]}
    return squashed(sections[rung])


def test_proposed_task_opens_its_prevention_section_with_the_scope() -> None:
    text = (SKILLS / "rs-health/references/proposed-task.md").read_text()
    section = text.split("## A task that proposes a prevention\n", 1)[1]
    scope = squashed(section.strip().split("\n\n", 1)[0])
    assert "adds or changes a check or a test" in scope
    assert "run the new or changed check or test" not in scope


@pytest.mark.parametrize(
    "phrase",
    [
        "add this run to the task's acceptance criteria",
        "if no commit holds the mistake",
        "the original form is a fixture that reproduces the mistake as the entry describes it",
        "a safe interface comes with that check or test, so it always has the run",
        "says in its task that it has no such run",
        "an advisory rule, a skill or an owner step",
        "a check fails when it reports the mistake",
        "a test fails when it does not pass",
        "when the proof is a test that feeds the original form to a check",
        "the check must report the mistake there, so the test passes",
    ],
)
def test_proposed_task_pins_the_original_form_and_what_failing_means(phrase: str) -> None:
    text = squashed((SKILLS / "rs-health/references/proposed-task.md").read_text())
    assert phrase in text


@pytest.mark.parametrize(
    ("rung", "phrase"),
    [
        ("Rung 1", "search the whole repository for the other copies of a workaround"),
        ("Rung 3", "a guide is an `agents.md` file"),
        ("Rung 3", "a guide links a file when the guide links the file"),
        ("Rung 3", "or the directory that directly holds the file"),
        ("Rung 3", "or links a document that links the file in the same way"),
        ("Rung 3", "any chain of links counts"),
        ("Rung 3", "or deletes it"),
        ("Rung 3", "pattern files and golden paths, which the readme in their directory defines"),
        ("Rung 3", "leave out markdown inside a skill directory"),
        ("Rung 3", "a harness reaches a skill through its `skill.md`, not through a guide"),
        ("Rung 3", "leave out a `claude.md` that is a symlink to the guide beside it"),
        ("Rung 3", "or that only imports or links to that guide"),
    ],
)
def test_shared_audit_pins_what_it_flags_and_leaves_out(rung: str, phrase: str) -> None:
    assert phrase in audit_section(rung)


def test_shared_audit_does_not_say_the_map_step_checks_skill_files() -> None:
    assert "which the `map` step checks" not in audit_section("Rung 3")
