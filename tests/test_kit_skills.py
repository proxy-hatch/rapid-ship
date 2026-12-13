"""Offline: the Kit's skills as the templates hold them and as init vendors them."""

import re
from pathlib import Path

import pytest

from devctl.check.map_skills import skill_alias_errors, skill_errors, skill_file_errors
from devctl.check.tracked import TrackedFiles
from devctl.repo import Repo
from rapid_ship.cli import main
from rapid_ship.kit.templates import load_manifest

REPOSITORY = Path(__file__).resolve().parents[1]
USER_INVOKED = frozenset({"rs-setup", "rs-health", "rs-contribute", "rs-garden", "rs-preflight"})


def test_only_the_user_invoked_kit_skills_disable_model_invocation() -> None:
    skills_dir = REPOSITORY / "rapid_ship/templates/common/.agents/skills"
    for skill_path in sorted(skills_dir.glob("*/SKILL.md")):
        name = skill_path.parent.name
        text = skill_path.read_text(encoding="utf-8")
        parts = text.split("---", 2)
        front_matter = parts[1] if len(parts) >= 3 else ""
        has_disable = "disable-model-invocation: true" in front_matter
        assert has_disable == (name in USER_INVOKED), f"{name}: disable-model-invocation mismatch"


def test_each_skill_the_rapid_ship_cli_names_ships_in_the_kit() -> None:
    package = REPOSITORY / "rapid_ship"
    skills = package / "templates/common/.agents/skills"
    for path in [*package.glob("*.py"), *(package / "kit").glob("*.py")]:
        for name in set(re.findall(r"\brs-[a-z0-9-]+", path.read_text())) - {"rs-exception"}:
            assert (skills / name / "SKILL.md").is_file(), f"{path}: {name}"


def test_every_kit_skill_mention_resolves() -> None:
    templates = REPOSITORY / "rapid_ship/templates"
    skills_dir = templates / "common/.agents/skills"
    names = {path.parent.name for path in skills_dir.glob("*/SKILL.md")} | {"rs-exception"}
    for path in [*skills_dir.glob("**/*.md"), *templates.glob("*/AGENTS.md")]:
        for name in re.findall(r"\brs-[a-z0-9-]+", path.read_text(encoding="utf-8")):
            assert name in names, f"{path}: {name} is not a Kit skill"


def test_the_root_guides_name_the_writing_and_ponytail_skills() -> None:
    templates = REPOSITORY / "rapid_ship/templates"
    for guide in (templates / "common/AGENTS.md", templates / "python/AGENTS.md"):
        for name in ("rs-writing", "rs-ponytail"):
            assert name in guide.read_text()
            assert (templates / "common/.agents/skills" / name / "SKILL.md").is_file()


def test_every_kit_skill_has_its_named_skill_md_and_claude_link_in_a_new_project(
    git_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(git_repo)
    assert main(["init", "--stack", "agnostic", "--owner", "octo"]) == 0
    tracked = TrackedFiles.read(Repo.discover(git_repo))
    assert skill_errors(tracked) == []
    assert skill_file_errors(tracked) == []
    assert skill_alias_errors(tracked) == []
    templates = REPOSITORY / "rapid_ship/templates/common/.agents/skills"
    optional = load_manifest().optional
    expected = {p.parent.name for p in templates.glob("*/SKILL.md")} - optional
    assert {p.name for p in (git_repo / ".claude/skills").iterdir()} == expected


SETUP_SKILL = REPOSITORY / "rapid_ship/templates/common/.agents/skills/rs-setup"
SETUP_SENTENCES = (
    (
        4,
        "Exclude `tools/devctl` from project lint, type, test, dead-code and format scans, and "
        "`.agents` from format scans.",
    ),
    (4, "`.agents/skills` holds Kit-managed files that the project does not own."),
    (
        4,
        "Ruff formats the Python fences in Markdown, so a project with its own Ruff style fails"
        " `format` on a Kit skill file.",
    ),
    (
        4,
        'If workspace members cover `tools/devctl`, add `exclude = ["tools/devctl"]` under the '
        "root `[tool.uv.workspace]`.",
    ),
    (
        8,
        "Explain the trade-offs in [Agent identity](references/agent-identity.md) and recommend"
        " from its table.",
    ),
    (
        8,
        "Ask which applies: the owner's Worker and Reviewer Apps already exist, the owner "
        "creates them, or the owner opts out.",
    ),
    (8, "If only one App exists, stop and ask the owner; recording one App breaks devctl."),
    (8, "If the Apps exist:"),
    (8, "1. Ask for each App's ID and slug."),
    (
        8,
        "The owner finds them in an earlier repository's `.rapid-ship/project.toml` under "
        "`[github]`, or on the App's settings page on GitHub.",
    ),
    (8, "2. Record both Apps' IDs and slugs under `[github]`."),
    (8, "Set `[github] repository` to this repository."),
    (
        8,
        "If `[github] repository` names another repository, `rapid-ship app` ignores the "
        "recorded Apps and may create a second App for a role.",
    ),
    (8, "3. Run `rapid-ship app --repository <owner>/<name>` using the versioned command above."),
    (
        8,
        "It creates no App: it prints each App's install URL, or stops when this machine has no"
        " key for a recorded App.",
    ),
    (
        8,
        "After a stop, the developer imports a key for each missing role with `rapid-ship app "
        "--import-key <worker|reviewer>`, giving the key on stdin.",
    ),
    (8, "Then run the command again."),
    (8, "4. Run `./devctl doctor`."),
    (8, "The owner installs each App that it reports as not installed on the repository."),
    (8, "Run doctor again."),
    (8, "If the owner creates the Apps, run `rapid-ship app` using the versioned command above."),
    (8, "For an organisation's repository, an organisation admin creates them."),
    (8, "The owner installs both Apps; record their IDs and slugs in `[github]`, then run doctor."),
    (
        8,
        "If the owner opts out, explain the missing metrics, reviews and enforcement described "
        "in the reference.",
    ),
    (
        13,
        "For an existing project, the Setup PR's required `devctl check` can fail on steps that"
        " stay blocked until step 14's PR adds their settings.",
    ),
    (13, "`contracts` is one: the project does not install import-linter."),
    (
        13,
        "If the failed check blocks the merge, the owner uses the ruleset's admin bypass from "
        "their own terminal: `gh pr merge <number> --squash --admin --match-head-commit <sha>`.",
    ),
    (13, "G3 denies `gh pr merge --admin` to an agent."),
    (13, "After that merge, the default branch's CI stays red until a PR makes those steps pass."),
    (13, "Step 14's PR does so only when the owner selects the settings that those steps need."),
)
SETUP_REPLACED = (
    (4, "Exclude `tools/devctl` from project lint, type, test and dead-code scans."),
    (4, "If workspace members cover it,"),
    (4, "Exclude `tools/devctl` and `.agents`"),
    (4, "`.agents` holds Kit-managed"),
    (8, "recommend from its table and ask whether the owner opts in"),
    (8, "If yes,"),
    (8, "If no,"),
    (8, "Where Apps exist, the developer imports"),
    (8, "does not yet cover the repository"),
    (8, "and check that `[github] repository`"),
    (8, "install link"),
    (8, "An organisation admin creates them."),
    (13, "`[tool.importlinter]`"),
    (13, "turns the check green"),
)


def _setup_step(number: int) -> str:
    """The text of rs-setup's step, from its heading to the next one."""
    text = (SETUP_SKILL / "SKILL.md").read_text(encoding="utf-8")
    found = re.search(rf"^## {number}\. .*?(?=^## |\Z)", text, re.S | re.M)
    assert found, f"rs-setup has no step {number}"
    return found[0]


def test_rs_setup_steps_carry_the_sentences_an_agent_follows() -> None:
    for number, sentence in SETUP_SENTENCES:
        assert sentence in _setup_step(number), f"step {number} lacks: {sentence}"
    for number, sentence in SETUP_REPLACED:
        assert sentence not in _setup_step(number), f"step {number} keeps: {sentence}"


def test_rs_setup_asks_then_records_then_runs_rapid_ship_app_once() -> None:
    step = _setup_step(8)
    explains, asks, one, exists, creates, opts_out = (
        step.index(marker)
        for marker in (
            "Explain the trade-offs",
            "Ask which applies:",
            "If only one App exists,",
            "\n\nIf the Apps exist:",
            "\n\nIf the owner creates the Apps",
            "\n\nIf the owner opts out",
        )
    )
    assert explains < asks < one < exists < creates < opts_out
    outside = step[:exists] + step[creates:]
    assert outside.count("rapid-ship app") == 1, "only the creates paragraph names a bare run"
    branch = step[exists:creates]
    rest = branch
    for mention in (
        "`rapid-ship app` ignores the recorded Apps",
        "`rapid-ship app --repository <owner>/<name>`",
        "`rapid-ship app --import-key <worker|reviewer>`",
    ):
        assert rest.count(mention) == 1, f"the Apps branch lacks exactly one: {mention}"
        rest = rest.replace(mention, "")
    assert "rapid-ship app" not in rest, "the Apps branch names another run of rapid-ship app"
    positions = [
        branch.index(marker)
        for marker in (
            "1. Ask for each App's ID and slug.",
            "2. Record both Apps",
            "Set `[github] repository`",
            "Run `rapid-ship app --repository",
            "It creates no App:",
            "`rapid-ship app --import-key",
            "Then run the command again.",
            "4. Run `./devctl doctor`.",
            "The owner installs each App",
            "Run doctor again.",
        )
    ]
    assert positions == sorted(positions), "step 8 changed the order of the Apps branch"


def test_rs_setup_names_the_admin_merge_only_as_the_owners_command_and_the_deny() -> None:
    assert _setup_step(13).count("--admin") == 2


def test_agent_identity_says_that_a_new_repository_reuses_the_owners_apps() -> None:
    text = (SETUP_SKILL / "references/agent-identity.md").read_text(encoding="utf-8")
    assert (
        "A new repository of that owner reuses them. It records their IDs and slugs in "
        "`[github]`, and an installation of each App must cover the repository."
    ) in text
