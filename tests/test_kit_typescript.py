"""Offline: the TypeScript templates rendered for a frontend stack."""

import re
from collections.abc import Callable
from pathlib import Path

import pytest
import yaml
from test_kit_contents import VARIABLES

from rapid_ship.kit.stacks import ProjectStack
from rapid_ship.kit.templates import render_files

# The floor rule that each preset in eslint.config.js enables. Offline there are no packages to
# evaluate a preset, so a preset the file names stands for its rule.
PRESET_RULES = {
    "js.configs.recommended": "no-empty",
    "tseslint.configs.strictTypeChecked": "@typescript-eslint/no-floating-promises",
    "reactHooks.configs.flat.recommended": "react-hooks/rules-of-hooks",
}
OWN_RULES = (
    "complexity",
    "no-console",
    "@typescript-eslint/switch-exhaustiveness-check",
    "@typescript-eslint/ban-ts-comment",
)


def eslint_print_config(source: str) -> dict[str, object]:
    """What `eslint --print-config` shows for the floor, read from eslint.config.js's own text."""
    from devctl import jsonc

    code = re.sub(r"//.*", "", source)

    def setting(name: str) -> object:
        found = re.search(rf'"?{re.escape(name)}"?:\s*(\[[^\]]*\]|"\w+")', code)
        assert found, f"eslint.config.js does not set {name}"
        return jsonc.loads(found[1])

    rules: dict[str, object] = {
        rule: "error" for preset, rule in PRESET_RULES.items() if preset in code
    }
    rules.update({rule: setting(rule) for rule in OWN_RULES})
    return {
        "rules": rules,
        "linterOptions": {
            "reportUnusedDisableDirectives": setting("reportUnusedDisableDirectives")
        },
    }


def test_the_typescript_files_render_under_the_stack_directory() -> None:
    templates = render_files((ProjectStack("typescript", "frontend"),), VARIABLES, ())
    files = {t.path: t for t in templates}
    typescript = [
        t for t in templates if t.path.startswith(("frontend/", "docs/patterns/typescript-"))
    ]
    assert {t.path for t in typescript if not t.new_project} == {"frontend/AGENTS.md"}
    assert files["frontend/AGENTS.md"].kind == "seeded"
    for path in (
        ".gitignore",
        ".prettierignore",
        ".prettierrc.json",
        "package.json",
        "tsconfig.json",
        "eslint.config.js",
        "vite.config.ts",
        "knip.jsonc",
        "index.html",
        "src/AGENTS.md",
        "src/main.tsx",
        "src/App.tsx",
        "src/App.test.tsx",
    ):
        assert files[f"frontend/{path}"].kind == "seeded"


def test_the_typescript_settings_meet_the_floor() -> None:
    import json
    from typing import Any

    from devctl import jsonc
    from devctl.doctor_rules import TYPESCRIPT_PROTECTED_PATHS
    from devctl.doctor_typescript import TSCONFIG_FLOOR, floor_gaps
    from rapid_ship.kit.stacks import KITS

    files = {
        t.path: t for t in render_files((ProjectStack("typescript", "frontend"),), VARIABLES, ())
    }

    def text(name: str) -> str:
        return (files[name].content or b"").decode()

    def read(name: str) -> dict[str, Any]:
        value = jsonc.loads(text(f"frontend/{name}"))
        assert isinstance(value, dict)
        return value

    tsconfig, package, knip = (read(n) for n in ("tsconfig.json", "package.json", "knip.jsonc"))
    eslint = eslint_print_config(text("frontend/eslint.config.js"))
    assert floor_gaps(tsconfig, eslint, package, knip, True) == []
    assert set(TSCONFIG_FLOOR) <= set(tsconfig["compilerOptions"])
    assert package["name"] == "demo_app"
    for group in ("dependencies", "devDependencies"):
        assert all(re.fullmatch(r"\d+\.\d+\.\d+", v) for v in package[group].values())
    assert set(knip) == {"$schema"}
    assert json.loads(files["frontend/.prettierrc.json"].content or b"") == {}
    assert KITS["typescript"].protected == TYPESCRIPT_PROTECTED_PATHS
    workflow = yaml.safe_load(text(".github/workflows/devctl-check.yml"))
    node_versions = [
        int(step["with"]["node-version"])
        for job in workflow["jobs"].values()
        for step in job["steps"]
        if str(step.get("uses", "")).startswith("actions/setup-node@")
    ]
    engine = re.match(r"\D*(\d+)", package["engines"]["node"])
    assert engine
    assert node_versions == [int(engine[1])]


def test_the_typescript_guides_spell_the_stack_name() -> None:
    files = {
        t.path: (t.content or b"").decode()
        for t in render_files((ProjectStack("typescript", "frontend"),), VARIABLES, ())
    }
    assert files["frontend/AGENTS.md"].splitlines()[0] == "# demo-app: The TypeScript stack"
    assert "| The TypeScript stack | [frontend/](frontend/AGENTS.md) |" in files["AGENTS.md"]


def test_the_typescript_skeleton_exports_only_what_another_module_imports() -> None:
    files = {
        t.path: (t.content or b"").decode()
        for t in render_files((ProjectStack("typescript", "frontend"),), VARIABLES, ())
        if t.path.startswith("frontend/src/")
    }
    for path, text in files.items():
        for name in re.findall(r"export (?:const|function|class|interface|type) (\w+)", text):
            assert any(
                re.search(r"import\s*\{[^}]*\b" + name + r"\b[^}]*\}", other)
                for other_path, other in files.items()
                if other_path != path
            ), (path, name)


@pytest.mark.parametrize("directory", [".", "app", "apps/web"])
def test_python_and_typescript_in_one_directory_keep_status_and_sync_working(
    git_repo: Path, directory: str, commit_all: Callable[..., None], run_git: Callable[..., str]
) -> None:
    from devctl.check.map import MapStep
    from devctl.check.steps import CheckContext
    from devctl.repo import Repo
    from devctl.settings import load_project
    from rapid_ship.kit.init import init_repository
    from rapid_ship.kit.status import classify
    from rapid_ship.kit.sync import sync_repository

    folder = git_repo / directory
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "pyproject.toml").write_text('[project]\nname = "demo-app"\n')
    (folder / "package.json").write_text("{}")
    (folder / "tsconfig.json").write_text("{}")
    (folder / "src/demo_app").mkdir(parents=True)
    (folder / "src/demo_app/__init__.py").write_text('"""Existing source."""\n')
    (folder / "src/demo_app/AGENTS.md").write_text("# Python source\n")
    (folder / "src/AGENTS.md").write_text("# Source\n[Python](demo_app/AGENTS.md)\n")
    (folder / "tests").mkdir()
    (folder / "tests/AGENTS.md").write_text("# Tests\n")
    commit_all(git_repo)
    stacks = (ProjectStack("python", directory), ProjectStack("typescript", directory))
    init_repository(git_repo, stacks=stacks, variables=VARIABLES)
    guide = folder / "AGENTS.md"
    assert guide.read_text().count("The React app's code") == 1
    if directory != ".":
        assert "Python and TypeScript" in guide.read_text()
        root_guide = (git_repo / "AGENTS.md").read_text()
        assert root_guide.count(f"]({directory}/AGENTS.md)") == 1
        assert f"| The Python and TypeScript stacks | [{directory}/]({directory}/AGENTS.md) |" in (
            root_guide
        )
    assert classify(git_repo).strict_ok
    assert not sync_repository(git_repo, in_place=True).changed
    run_git(git_repo, "add", ".")
    context = CheckContext(Repo.discover(git_repo), load_project(git_repo), None, None)
    result = MapStep().run(context)
    assert result.status == "passed", result.details


@pytest.mark.parametrize("directory", [".", "app", "apps/web"])
@pytest.mark.parametrize("link", [False, True])
def test_shared_existing_stack_guides_are_create_only(
    git_repo: Path, directory: str, link: bool, commit_all: Callable[..., None]
) -> None:
    from rapid_ship.kit.init import init_repository
    from rapid_ship.kit.lock import read_lock
    from rapid_ship.kit.sync import sync_repository

    folder = git_repo / directory
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "pyproject.toml").write_text('[project]\nname = "demo-app"\n')
    (folder / "package.json").write_text("{}")
    (folder / "tsconfig.json").write_text("{}")
    # One tracked file in src/demo_app/ satisfies both lookups: the Python package directory
    # and the TypeScript source root.
    (folder / "src/demo_app").mkdir(parents=True)
    (folder / "src/demo_app/__init__.py").write_text("")
    guide = folder / "AGENTS.md"
    original = b"# Existing shared project\n"
    if link:
        (folder / "authored.md").write_bytes(original)
        guide.symlink_to("authored.md")
    else:
        guide.write_bytes(original)
    commit_all(git_repo)
    stacks = (ProjectStack("python", directory), ProjectStack("typescript", directory))
    init_repository(git_repo, stacks=stacks, variables=VARIABLES)
    sync_repository(git_repo, in_place=True)
    assert guide.read_bytes() == original
    assert guide.is_symlink() == link
    path = "AGENTS.md" if directory == "." else f"{directory}/AGENTS.md"
    assert sum(entry.path == path for entry in read_lock(git_repo).entries) == 1


@pytest.mark.parametrize("directory", [".", "app", "apps/web"])
def test_colliding_new_stacks_leave_a_commitless_repository_untouched(
    tmp_path: Path, directory: str, run_git: Callable[..., str]
) -> None:
    from rapid_ship.kit.init import init_repository
    from rapid_ship.kit.templates import KitError

    run_git(tmp_path, "init", "-b", "main")
    stacks = (ProjectStack("python", directory), ProjectStack("typescript", directory))
    path = ".gitignore" if directory == "." else f"{directory}/.gitignore"
    with pytest.raises(KitError) as caught:
        init_repository(tmp_path, stacks=stacks, variables=VARIABLES)
    assert (
        str(caught.value)
        == f"python and typescript both write {path}; give one stack its own directory"
    )
    assert not (tmp_path / ".git/refs/heads/main").exists()
    assert sorted(p.name for p in tmp_path.iterdir()) == [".git"]


def test_codeowners_lists_both_stacks_settings() -> None:
    from devctl.doctor_rules import PYTHON_PROTECTED_PATHS, TYPESCRIPT_PROTECTED_PATHS
    from rapid_ship.kit.stacks import KITS

    files = {
        t.path: (t.content or b"").decode()
        for t in render_files(
            (ProjectStack("python", "backend"), ProjectStack("typescript", "frontend")),
            VARIABLES,
            (),
        )
    }
    lines = files[".github/CODEOWNERS"].splitlines()
    names = ("error-handling", "configuration", "input-validation", "performance")
    patterns = [
        f"# /docs/patterns/{stack}-{name}.md @octo"
        for stack in ("python", "typescript")
        for name in names
    ]
    first = lines.index("# /.rapid-ship/ @octo") + 1
    assert lines[first : first + len(patterns)] == patterns
    settings = [
        *(f"# /backend/{path} @octo" for path in PYTHON_PROTECTED_PATHS),
        *(f"# /frontend/{path} @octo" for path in TYPESCRIPT_PROTECTED_PATHS),
    ]
    assert lines[-len(settings) :] == settings
    assert KITS["typescript"].protected == TYPESCRIPT_PROTECTED_PATHS
    guide = files["AGENTS.md"].splitlines()
    for rule in ("- Delete commented-out code.", "- Give each TODO its author and the issue"):
        assert next(line for line in guide if line.startswith(rule)).endswith(" advisory")
