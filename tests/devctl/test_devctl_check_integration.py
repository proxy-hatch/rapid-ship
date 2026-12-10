"""Integration test: needs network access (PyPI, npm and pip-audit), gitleaks on PATH,
Node.js 24 and npm.

No GitHub access.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import pytest

from check_workspace import Workspace, new_workspace
from devctl.check.stacks.agnostic import WorkflowsStep
from devctl.check.stacks.python import AuditStep
from devctl.check.steps import tool_environment
from devctl.process import run_process
from rapid_ship.kit.init import init_repository, resolve_variables
from rapid_ship.kit.stacks import parse_stack
from rapid_ship.kit.templates import packaged_templates

# The agnostic seed has no source roots; a local run has no base commit and no PR body.
NOT_APPLICABLE: dict[tuple[str, str], set[str]] = {
    ("python", "fast"): set(),
    ("typescript", "fast"): set(),
    ("mixed", "fast"): set(),
    ("typescript", "full"): {"diff", "evidence"},
    ("agnostic", "fast"): {"file-size"},
    ("python", "full"): {"diff", "evidence"},
    ("agnostic", "full"): {"file-size", "diff", "evidence"},
}

# The --stack options of `rapid-ship init` for each kind of new project.
MIXED = ("python=backend", "typescript=frontend")
CONFIGURATIONS: dict[str, tuple[str, ...]] = {
    "python": ("python",),
    "agnostic": ("agnostic",),
    "typescript": ("typescript",),
    "mixed": MIXED,
}
# What each stack needs before ./devctl check: its dependencies, then the run that fills the
# caches and the build output that the project's .gitignore keeps out of its commits.
PREPARATION: dict[str, tuple[tuple[str, ...], ...]] = {
    # pytest imports the package, so it writes __pycache__ under the source root.
    "python": (("uv", "sync", "--quiet"), ("uv", "run", "--locked", "pytest", "-q")),
    "typescript": (("npm", "install", "--no-audit", "--no-fund"), ("npm", "run", "build")),
    "agnostic": (),
}

# The files that init seeds for metrics and the Corrections ledger, and that sync adds to a
# project from an older Kit.
LEDGER_README = "corrections/README.md"
SEEDS = (".rapid-ship/metrics.toml", f"docs/{LEDGER_README}")
# What the root guide's Rule for a Correction that the owner gives in a Session names.
SESSION_RULE = "`source: session`"
# The guides that gained a line with the seeds, each with what names its line.
ADDED_LINES = (
    ("AGENTS.md", SESSION_RULE),
    ("docs/AGENTS.md", LEDGER_README),
    (".github/CODEOWNERS", LEDGER_README),
)


def assert_check_passes(project: Workspace, stack: str, tier: str) -> None:
    result = run_process(
        ["./devctl", "check", "--tier", tier, "--json"], project.root, 1200, env=tool_environment()
    )
    assert result.returncode == 0, result.stdout + result.stderr
    statuses = {step["name"]: step["status"] for step in json.loads(result.stdout)}
    assert set(statuses.values()) <= {"passed", "not_applicable"}
    skipped = {name for name, status in statuses.items() if status == "not_applicable"}
    assert skipped == NOT_APPLICABLE[(stack, tier)]


def scratch_repository(path: Path) -> Workspace:
    project = new_workspace(path)
    # init commits the Kit, and a CI runner has no git identity of its own.
    for key, value in (("user.name", "devctl tests"), ("user.email", "devctl@example.invalid")):
        project.git("config", key, value)
    return project


def rapid_ship(project: Workspace, *args: str) -> str:
    """Run `rapid-ship` with args in the project, which must exit 0, and return what it printed."""
    ran = run_process([sys.executable, "-m", "rapid_ship", *args], project.root, 120)
    assert ran.returncode == 0, ran.stdout + ran.stderr
    return ran.stdout


def init_project(path: Path, *stacks: str) -> Workspace:
    project = scratch_repository(path)
    options = [option for stack in stacks for option in ("--stack", stack)]
    rapid_ship(project, "init", *options, "--owner", "test-owner")
    return project


def prepare_project(project: Workspace, *stacks: str) -> None:
    """Install and build, as a person does before ./devctl check, in each stack's directory."""
    for option in stacks:
        name, _, directory = option.partition("=")
        for command in PREPARATION[name]:
            ran = run_process(
                list(command), project.root / (directory or "."), 600, env=tool_environment()
            )
            assert ran.returncode == 0, ran.stdout + ran.stderr


def root_rules(project: Workspace) -> list[str]:
    """The bullets of the root guide's Rules section."""
    guide = (project.root / "AGENTS.md").read_text()
    section = guide.split("\n## Rules\n", 1)[1].split("\n## ", 1)[0]
    return [line for line in section.splitlines() if line.startswith("- ")]


def assert_seeded(project: Workspace) -> None:
    """The project has the metrics settings, the ledger README and the Rule for the Session."""
    for seed in SEEDS:
        assert (project.root / seed).is_file(), f"{seed} is not a file"
    assert any(SESSION_RULE in rule for rule in root_rules(project)), (
        f"no Rule of the root guide names {SESSION_RULE}"
    )


@pytest.mark.parametrize("stack", ["python", "typescript", "agnostic"])
def test_new_project_passes_devctl_check(tmp_path: Path, stack: str) -> None:
    project = init_project(tmp_path / "project", stack)
    assert_seeded(project)
    prepare_project(project, stack)
    assert_check_passes(project, stack, "fast")
    project.commit("rapid-ship init")
    assert "__pycache__" not in project.git("ls-files")
    assert_check_passes(project, stack, "full")


@pytest.mark.parametrize("configuration", list(CONFIGURATIONS))
def test_init_seeds_the_metrics_and_ledger_files_for_each_stack(
    tmp_path: Path, configuration: str
) -> None:
    """Offline except for uv, npm and gitleaks: init and sync on scratch repositories."""
    stacks = CONFIGURATIONS[configuration]
    project = init_project(tmp_path / "project", *stacks)
    assert_seeded(project)
    prepare_project(project, *stacks)
    # Fast tier only: the other tests of this module run the full tier on each kind of project.
    assert_check_passes(project, configuration, "fast")


# A project's replacement for the seeded tools/devctl/devctl_project/__init__.py.
PROJECT_EXTENSION = r'''"""This project's devctl verbs and check steps."""

from __future__ import annotations

import argparse
import sys

from devctl.check.steps import CheckContext, Step, StepResult, Tier, passed


def greet(args: argparse.Namespace) -> int:
    sys.stdout.write(f"hello {args.name}\n")
    return 0


class ReleaseNotesStep:
    name = "release-notes"
    tier: Tier = "full"

    def run(self, context: CheckContext) -> StepResult:
        return passed(self.name, "release notes are current")


def register(commands: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    verb = commands.add_parser("greet", help="Print a greeting")
    verb.add_argument("name")
    verb.set_defaults(handler=greet)


def check_steps() -> list[Step]:
    return [ReleaseNotesStep()]
'''


def run_devctl(project: Workspace, *args: str) -> tuple[int, str, str]:
    result = run_process(["./devctl", *args], project.root, 1200, env=tool_environment())
    return result.returncode, result.stdout, result.stderr


def test_a_project_verb_and_check_step_extend_devctl(tmp_path: Path) -> None:
    project = init_project(tmp_path / "project", "agnostic")
    project.write("tools/devctl/devctl_project/__init__.py", PROJECT_EXTENSION)
    project.commit("rapid-ship init, then a project verb and check step")

    greeted = run_devctl(project, "greet", "world")
    fast = run_devctl(project, "check", "--tier", "fast", "--json")
    full = run_devctl(project, "check", "--tier", "full", "--json")

    assert greeted[:2] == (0, "hello world\n"), greeted
    assert "release-notes" not in {step["name"] for step in json.loads(fast[1])}
    assert full[0] == 0, full
    assert json.loads(full[1])[-1] == {
        "name": "release-notes",
        "status": "passed",
        "details": ["release notes are current"],
    }


def test_audit_and_workflows_pass_when_uv_cannot_write_its_tools_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A sandbox can let uv write its cache and nothing else in the owner's home.
    project = init_project(tmp_path / "project", "python")
    locked = run_process(["uv", "lock", "--quiet"], project.root, 600, env=tool_environment())
    assert locked.returncode == 0, locked.stdout + locked.stderr
    tools = tmp_path / "uv-tools"
    tools.mkdir(mode=0o555)
    monkeypatch.setenv("UV_TOOL_DIR", str(tools))

    try:
        # Prove the restriction applies to this process, including on privileged CI runners.
        with pytest.raises(PermissionError):
            (tools / "write-probe").write_text("denied")
        for package, command in (("pip-audit==2.10.1", "pip-audit"), ("zizmor==1.30.1", "zizmor")):
            control = run_process(
                ["uv", "tool", "run", "--from", package, command, "--version"],
                project.root,
                600,
                env=tool_environment(),
            )
            assert control.returncode != 0
            assert str(tools) in control.stderr
            assert (
                "Permission denied" in control.stderr or "Operation not permitted" in control.stderr
            )
        results = [step.run(project.context()) for step in (AuditStep(), WorkflowsStep())]

        statuses = [(result.name, result.status) for result in results]
        assert statuses == [("audit", "passed"), ("workflows", "passed")], results
        assert list(tools.iterdir()) == []
    finally:
        tools.chmod(0o755)


UNUSED_FUNCTION = '''def unused_helper() -> None:
    """Nothing calls this function."""
'''


def test_a_new_project_fails_the_dead_code_step_on_unused_code_and_a_dependency(
    tmp_path: Path,
) -> None:
    # The vendored devctl imports yaml, so the DEP002 line also shows that deptry leaves
    # tools/devctl out, and the absence of any other deptry line that the seed passes every rule.
    project = init_project(tmp_path / "project", "python")
    [package] = [path.parent.name for path in (project.root / "src").glob("*/__init__.py")]
    project.write(f"src/{package}/extra.py", UNUSED_FUNCTION)
    pyproject = project.root / "pyproject.toml"
    seeded = pyproject.read_text()
    assert "dependencies = []" in seeded
    pyproject.write_text(
        seeded.replace("dependencies = []", 'dependencies = ["pyyaml>=6.0.3,<7"]', 1)
    )
    for command in (["uv", "lock", "--quiet"], ["uv", "sync", "--quiet"]):
        ran = run_process(command, project.root, 600, env=tool_environment())
        assert ran.returncode == 0, ran.stdout + ran.stderr
    project.commit("an unused function and an unused dependency")

    code, out, err = run_devctl(project, "check", "--tier", "full", "--json")

    assert code == 1, out + err
    steps = {step["name"]: step for step in json.loads(out)}
    dead_code = steps.pop("dead-code")
    assert dead_code["status"] == "failed", dead_code
    statuses = {name: step["status"] for name, step in steps.items()}
    assert set(statuses.values()) <= {"passed", "not_applicable"}, steps
    skipped = {name for name, status in statuses.items() if status == "not_applicable"}
    assert skipped == NOT_APPLICABLE[("python", "full")]
    details: list[str] = dead_code["details"]
    unused = "unused function 'unused_helper' (60% confidence)"
    assert any(d.startswith("vulture: ") and d.endswith(unused) for d in details), details
    deptry = [d for d in details if d.startswith("deptry: ")]
    assert len(deptry) == 1, details
    assert deptry[0].startswith("deptry: pyproject.toml: DEP002 'pyyaml'"), details


def test_a_python_backend_and_a_typescript_frontend_pass_devctl_check(tmp_path: Path) -> None:
    from devctl.doctor_typescript import floor_item
    from devctl.settings import ProjectStack

    mixed = init_project(tmp_path / "mixed", *MIXED)
    assert_seeded(mixed)
    prepare_project(mixed, *MIXED)
    mixed.commit("commit both locks")
    assert (mixed.root / "frontend/dist").is_dir()
    code, out, err = run_devctl(mixed, "check", "--tier", "full", "--json")
    assert code == 0, out + err
    statuses = {step["name"]: step["status"] for step in json.loads(out)}
    assert {
        "lint (backend)",
        "lint (frontend)",
        "dead-code (frontend)",
        "audit (frontend)",
    } <= statuses.keys()
    assert {name for name, status in statuses.items() if status == "not_applicable"} == {
        "diff",
        "evidence",
    }
    assert floor_item(mixed.root, ProjectStack("typescript", "frontend"), True).status == "ok"


def drop_line(file: Path, marker: str) -> None:
    """Remove the one line of file that holds marker."""
    lines = file.read_text().splitlines(keepends=True)
    holding = [line for line in lines if marker in line]
    assert len(holding) == 1, f"{file.name} has {len(holding)} lines with {marker}"
    lines.remove(holding[0])
    file.write_text("".join(lines))


def older_kit(path: Path) -> Path:
    """A copy of the packaged templates as they stood before the seeds: it lacks the seeds, their
    manifest entries and the one line of each guide that names them."""
    shutil.copytree(packaged_templates(), path)
    for seed in SEEDS:
        (path / "common" / seed).unlink()
        drop_line(path / "kit.toml", f'"{seed}"')
    for guide, marker in ADDED_LINES:
        drop_line(path / "common" / guide, marker)
    return path


def listing(heading: str, paths: list[str]) -> str:
    """The paths below a heading, as `rapid-ship sync` prints them."""
    return f"{heading}\n" + "".join(f"  {path}\n" for path in paths)


# A project's own file in .rapid-ship/ that the Kit no longer seeds or reads, so sync leaves it.
GATE = 'mode = "walk"\n'


def test_sync_adds_the_new_seeds_keeps_gate_toml_and_lists_the_changed_guides(
    tmp_path: Path,
) -> None:
    """Offline except for uv, npm and gitleaks: init and sync on scratch repositories."""
    project = scratch_repository(tmp_path / "project")
    init_repository(
        project.root,
        stacks=[parse_stack("agnostic")],
        variables=resolve_variables(project.root, owner="test-owner"),
        templates_root=older_kit(tmp_path / "older-kit"),
    )
    gate = project.write(".rapid-ship/gate.toml", GATE)
    for seed in SEEDS:
        assert not (project.root / seed).exists(), f"{seed} exists before the sync"
    for guide, marker in ADDED_LINES:
        assert marker not in (project.root / guide).read_text(), f"{guide} names {marker}"
    guides = {guide: (project.root / guide).read_bytes() for guide, _ in ADDED_LINES}
    changed = sorted(guides)

    before = rapid_ship(project, "status", "--strict")
    updated = [line for line in before.splitlines() if line.startswith("template updated")]
    assert updated == [f"template updated  {guide}" for guide in changed]

    synced = rapid_ship(project, "sync", "--in-place")
    heading = "Seeded files whose template changed; sync did not change them:"
    assert listing("Added:", sorted(SEEDS)) in synced
    assert listing(heading, changed) in synced
    for seed in SEEDS:
        assert (project.root / seed).is_file(), f"{seed} is not a file"
    assert gate.read_text() == GATE
    for guide, content in guides.items():
        assert (project.root / guide).read_bytes() == content, guide
    # sync records each new guide template in the lock, so only the run before it lists them.
    assert "template updated" not in rapid_ship(project, "status", "--strict")
