"""Offline: the merge guard against RecordedOwner, a simulated owner reader. No live GitHub."""

from __future__ import annotations

import base64
import builtins
import io
import os
from dataclasses import replace
from itertools import count
from pathlib import Path
from typing import NoReturn

import pytest

from check_workspace import new_workspace, stack_table
from devctl import doctor_rules
from devctl.codeowners import FileChange, patterns_in
from devctl.command_line import simple_commands
from devctl.doctor_items import OWNER_GET_TIMEOUT_SECONDS, OwnerGet, OwnerReadError, gh_get
from devctl.hook import run_hook
from devctl.hook_protocols import Decision, HookSettings, ToolCall
from devctl.merge_guard import LocalBranches, Merge, find_merge, guard
from devctl.merge_guard_github import PullRequest, changed_files
from devctl.process import ProcessResult
from devctl.settings import SettingsError, parse_project
from github_fakes import FakeRun, RecordedOwner
from rapid_ship.kit.stacks import ProjectStack
from rapid_ship.kit.templates import render_files

HEAD = "a" * 40
OTHER = "b" * 40
BASE = "c" * 40
PR = "repos/o/r/pulls/7"
SETTINGS = f"repos/o/r/contents/.rapid-ship/project.toml?ref={BASE}"
CODEOWNERS = f"repos/o/r/contents/.github/CODEOWNERS?ref={BASE}"
FILES = "repos/o/r/pulls/7/files?per_page=100&page=1"
FILE_FIELDS = "[.[] | {filename, status, previous_filename}]"
REVIEWS = "repos/o/r/pulls/7/reviews?per_page=100&page=1"
RUNS = f"repos/o/r/commits/{HEAD}/check-runs?check_name=devctl%20check&filter=latest&per_page=100"
BY_BRANCH = "repos/o/r/pulls?head=o:task&state=open&per_page=100"
# GitHub gives a pull request without a body "body": null.
PULL = {"number": 7, "head": {"sha": HEAD}, "base": {"ref": "main", "sha": BASE}, "body": None}
OWNERS = "* @o\n# /.github/ @o\n# /**/AGENTS.md @o\n"
TASK = LocalBranches(frozenset({"main"}), "task")
# The work tree's settings, which give the guard only the repository.
TREE = HookSettings(agent_identity=False, protected=(), repository="o/r")
CHECKED = f"merge denied: devctl check on PR #7 at {HEAD} is {{}}; "
CHECKED += "wait for it to pass or fix what it reports, then merge again"
UNAPPROVED = f"merge denied: PR #7 has no Reviewer App approval of its head {HEAD}; "
UNAPPROVED += "have the Reviewer review that commit, then merge again"
TOUCHES = "merge denied: PR #7 touches the Protected set ({}); "
TOUCHES += "the owner merges it in GitHub's web interface"
CANNOT = "merge denied: the merge guard cannot check this merge: {}; fix that, then merge again"
NO_REPOSITORY = "no repository: set [github] repository in .rapid-ship/project.toml "
NO_REPOSITORY += "or pass -R OWNER/NAME"
BUDGET = "its GitHub reads would pass the 300-second budget; fix that, then merge again"
ON_MAIN = "on the base branch main, "
IN_WALK = "merge denied: in Walk the owner merges every pull request; ask the owner to merge "
IN_WALK += "PR #7"
DECLARES = "merge denied: PR #7 declares {}, so the owner merges it"
REMOVED_BEHAVIOURAL = "a removed behavioural test"
OVER_CAP = "an overage of the diff cap"
APPS = (
    'worker_app_id = 1\nworker_app_slug = "o-worker"\n'
    'reviewer_app_id = 2\nreviewer_app_slug = "o-reviewer"\n'
)
EVERY_TEST_UNIT = '\n[tests]\nunit = ["tests/**"]\n'


def project_toml(github: str = "", mode: str = "every_pr = false", tests: str = "") -> str:
    """A project.toml for o/r, in Flight with Agent identity off unless told otherwise."""
    return (
        stack_table("python")
        + f'\n[escalation]\n{mode}\n\n[github]\nrepository = "o/r"\n{github}{tests}'
    )


FLIGHT = project_toml()
IDENTITY = project_toml(APPS)  # Flight, with Agent identity on
WALK = project_toml(mode="every_pr = true")
WALK_IDENTITY = project_toml(APPS, "every_pr = true")


def contents(text: str) -> object:
    """A file as GitHub's Contents API answers with it."""
    return {"encoding": "base64", "content": base64.b64encode(text.encode()).decode()}


def run(status: str = "completed", conclusion: str | None = "success", **fields: object) -> object:
    found = {"id": 1, "name": "devctl check", "status": status, "conclusion": conclusion}
    return {**found, "app": {"id": 15368}, **fields}


def review(state: str = "APPROVED", commit: str = HEAD, **fields: object) -> object:
    found = {"id": 1, "user": {"login": "o-reviewer[bot]"}, "state": state, "commit_id": commit}
    return {**found, **fields}


def evidence(*lines: str) -> str:
    """A PR body whose Evidence section holds a command, these lines and Not covered."""
    section = ["## Evidence", "", "- `uv run pytest`: 12 passed", *lines, "", "Not covered: none"]
    return "\n".join(section) + "\n"


REMOVES_BEHAVIOURAL = evidence(
    "", "Removed tests:", "- `tests/test_api.py::TestApi::test_delete`: gone"
)
REMOVES_UNIT = evidence("", "Removed tests:", "- `tests/unit/test_core.py::test_old`: replaced")
OVER = evidence("", "Over the diff cap: a generated client, accepted by the owner")


def owner(
    files: object = None,
    runs: object = None,
    reviews: object = None,
    body: str | None = None,
    base: str = FLIGHT,
) -> RecordedOwner:
    """GitHub with PR #7 on o/r, whose base branch main holds base as project.toml."""
    return RecordedOwner(
        {
            PR: {**PULL, "body": body},
            SETTINGS: contents(base),
            CODEOWNERS: contents(OWNERS),
            FILES: files or [{"filename": "src/app/core.py", "status": "modified"}],
            REVIEWS: [review()] if reviews is None else reviews,
            RUNS: {"check_runs": [run()] if runs is None else runs},
        }
    )


def guarded(line: str, reader: RecordedOwner, settings: HookSettings | None = TREE) -> str | None:
    merge = find_merge(simple_commands(line)[0], lambda: TASK)
    assert merge is not None
    return guard(merge, settings, reader, lambda: TASK, lambda: 0.0)


def project(
    tmp_path: Path, github: str = "", mode: str = "every_pr = false", tests: str = ""
) -> Path:
    """A work tree whose own project.toml a branch may have changed."""
    workspace = new_workspace(tmp_path / "main")
    workspace.write(".rapid-ship/project.toml", project_toml(github, mode, tests))
    return workspace.root


def hooked(root: Path, line: str, reader: OwnerGet) -> tuple[Decision, str]:
    return run_hook(ToolCall(line, (), root), reader)


def unread_github(path: str, jq: str | None = None) -> object:
    raise AssertionError(f"GitHub was read: {path}")


def load_error(text: str) -> str:
    """What devctl's settings loader says of a project.toml that does not load."""
    with pytest.raises(SettingsError) as error:
        parse_project(text)
    return str(error.value)


@pytest.mark.parametrize(
    ("base", "paths"),
    [
        (FLIGHT, [PR, SETTINGS, CODEOWNERS, FILES, RUNS]),
        (IDENTITY, [PR, SETTINGS, CODEOWNERS, FILES, REVIEWS, RUNS]),
    ],
    ids=["identity-off", "identity-on"],
)
def test_a_passing_unprotected_merge_at_the_checked_head_gets_no_decision(
    base: str, paths: list[str]
) -> None:
    reader = owner(base=base)
    assert guarded(f"gh pr merge 7 --squash --match-head-commit {HEAD}", reader) is None
    assert reader.paths == paths


@pytest.mark.parametrize(
    ("runs", "state"),
    [
        ([run("queued", None)], "queued"),
        ([run("in_progress", None)], "in_progress"),
        ([run(conclusion="failure")], "failure"),
        ([run(conclusion="cancelled")], "cancelled"),
        ([run(conclusion="skipped")], "skipped"),
        ([], "missing"),
        ([run(app={"id": 999})], "missing"),
        ([run(), run(conclusion="failure", id=2)], "failure"),
    ],
)
def test_a_check_that_has_not_passed_denies(runs: list[object], state: str) -> None:
    line = f"gh pr merge 7 --match-head-commit {HEAD}"
    assert guarded(line, owner(runs=runs)) == CHECKED.format(state)


@pytest.mark.parametrize(
    ("change", "paths"),
    [
        ({"filename": ".github/workflows/x.yml", "status": "modified"}, ".github/workflows/x.yml"),
        ({"filename": "docs/AGENTS.md", "status": "added"}, "docs/AGENTS.md"),
        (
            {"filename": "x.md", "status": "renamed", "previous_filename": ".github/x.md"},
            ".github/x.md",
        ),
        ({"filename": "docs/corrections/c1.md", "status": "modified"}, "docs/corrections/c1.md"),
        ({"filename": "docs/corrections/c1.md", "status": "removed"}, "docs/corrections/c1.md"),
    ],
)
def test_a_protected_change_at_the_base_denies(change: object, paths: str) -> None:
    assert guarded("gh pr merge 7", owner(files=[change])) == (
        f"merge denied: PR #7 touches the Protected set ({paths}); "
        "the owner merges it in GitHub's web interface"
    )


@pytest.mark.parametrize("status", ["open", "implemented"])
def test_an_added_ledger_entry_is_not_protected_whatever_its_status(status: str) -> None:
    reader = owner(files=[{"filename": f"docs/corrections/{status}.md", "status": "added"}])
    assert guarded(f"gh pr merge 7 --match-head-commit {HEAD}", reader) is None
    assert not any("corrections" in path for path in reader.paths)


@pytest.mark.parametrize(
    ("line", "retry"),
    [
        ("gh pr merge 7 --squash", "gh pr merge 7 --squash"),
        (f"gh pr merge 7 --squash --match-head-commit {OTHER}", "gh pr merge 7 --squash"),
        ("./devctl as worker gh pr merge 7 --squash", "./devctl as worker gh pr merge 7 --squash"),
        ("nohup env gh pr merge 7 --squash", "nohup env gh pr merge 7 --squash"),
        ("env -S 'gh pr merge 7' --squash", "env gh pr merge 7 --squash"),
    ],
)
def test_a_merge_not_pinned_to_the_checked_head_is_denied_with_the_exact_retry(
    line: str, retry: str
) -> None:
    assert guarded(line, owner()) == (
        f"merge denied: PR #7 merges only at the checked head {HEAD}; "
        f"run {retry} --match-head-commit {HEAD}"
    )


@pytest.mark.parametrize(
    "reviews",
    [
        [],
        [review(user={"login": "octo"})],
        [review(user={"login": "o-reviewer"})],
        [review(commit=OTHER)],
        [review(), review("CHANGES_REQUESTED", id=2)],
        [review("COMMENTED")],
        [review("DISMISSED")],
    ],
)
def test_with_agent_identity_a_head_without_the_reviewer_apps_approval_is_denied(
    reviews: list[object],
) -> None:
    line = f"gh pr merge 7 --squash --match-head-commit {HEAD}"
    assert guarded(line, owner(reviews=reviews, base=IDENTITY)) == UNAPPROVED


def test_comments_and_dismissed_reviews_do_not_decide() -> None:
    reviews = [review(), review("COMMENTED", OTHER, id=2), review("DISMISSED", id=3)]
    line = f"gh pr merge 7 --squash --match-head-commit {HEAD}"
    assert guarded(line, owner(reviews=reviews, base=IDENTITY)) is None


@pytest.mark.parametrize(
    ("line", "first"),
    [
        ("gh pr merge task", BY_BRANCH),
        ("gh pr merge", BY_BRANCH),
        ("gh pr merge fork:task", "repos/o/r/pulls?head=fork:task&state=open&per_page=100"),
        ("gh pr merge 'fix#1'", "repos/o/r/pulls?head=o:fix%231&state=open&per_page=100"),
        ("gh pr merge '#7'", PR),
        ("gh pr merge https://github.com/x/y/pull/7", "repos/x/y/pulls/7"),
        ("gh pr merge https://github.com/x/y/pull/7/files", "repos/x/y/pulls/7"),
        # gh merges the PR a URL names, in the URL's repository, whatever -R says.
        ("gh pr merge https://github.com/x/y/pull/7 -R a/b", "repos/x/y/pulls/7"),
        ("gh pr merge 7 -R x/y", "repos/x/y/pulls/7"),
        ("gh pr -R x/y merge 7", "repos/x/y/pulls/7"),
    ],
)
def test_each_target_reads_its_pull_request(line: str, first: str) -> None:
    reader = owner()
    reader.serve(BY_BRANCH, [PULL])
    guarded(line, reader)
    assert reader.paths[0] == first


def test_a_pr_found_by_its_branch_is_checked_by_its_number() -> None:
    reader = owner()
    reader.serve(BY_BRANCH, [PULL])
    assert guarded(f"gh pr merge --match-head-commit {HEAD}", reader) is None
    assert reader.paths == [BY_BRANCH, SETTINGS, CODEOWNERS, FILES, RUNS]


def test_a_pr_the_guard_cannot_identify_or_read_is_denied() -> None:
    unreadable = owner()
    unreadable.fail(PR, OwnerReadError(404, "HTTP 404: Not Found"))
    assert guarded("gh pr merge 7", unreadable) == CANNOT.format("HTTP 404: Not Found")

    nowhere = owner()
    assert guarded("gh pr merge 7", nowhere, replace(TREE, repository=None)) == (
        CANNOT.format(NO_REPOSITORY)
    )
    assert nowhere.paths == []

    unopened = owner()
    unopened.serve(BY_BRANCH, [])
    assert guarded("gh pr merge task", unopened) == (
        CANNOT.format("no open pull request has head o:task")
    )

    doubled = owner()
    doubled.serve(BY_BRANCH, [PULL, {**PULL, "number": 8}])
    assert guarded("gh pr merge task", doubled) == (
        CANNOT.format("2 open pull requests have head o:task; name one by number")
    )

    detached = LocalBranches(frozenset({"main"}), None)
    loose = owner()
    merge = Merge("pr-merge", command=("gh", "pr", "merge"))
    assert guard(merge, TREE, loose, lambda: detached, lambda: 0.0) == (
        CANNOT.format("HEAD is detached and the command names no pull request")
    )
    assert loose.paths == []


def test_a_pull_request_body_that_is_not_text_is_denied() -> None:
    reader = owner()
    reader.serve(PR, {**PULL, "body": 12})
    assert guarded("gh pr merge 7", reader) == CANNOT.format(
        "the guard failed: GitHubError: GitHub request failed: the pull request's body is not text"
    )
    assert reader.paths == [PR]


def test_an_error_inside_the_guard_is_denied() -> None:
    reader = owner()
    reader.serve(PR, [])
    denial = guarded("gh pr merge 7", reader)
    assert denial is not None
    assert denial.startswith(
        "merge denied: the merge guard cannot check this merge: the guard failed: "
    )
    assert denial.endswith("; fix that, then merge again")


def test_files_are_read_page_by_page() -> None:
    page = [{"filename": f"src/app/m{at}.py", "status": "modified"} for at in range(100)]
    reader = owner(files=page)
    second = "repos/o/r/pulls/7/files?per_page=100&page=2"
    reader.serve(second, [{"filename": ".github/x", "status": "added"}])
    assert guarded("gh pr merge 7", reader) == TOUCHES.format(".github/x")
    assert reader.paths == [PR, SETTINGS, CODEOWNERS, FILES, second]
    assert reader.filters == {FILES: FILE_FIELDS, second: FILE_FIELDS}


def test_gh_prints_only_the_fields_of_the_files_that_the_guard_reads(fake_run: FakeRun) -> None:
    """Simulated gh: the whole page, patches included, passes gh_get's output cap."""
    whole = ["gh", "api", "--method", "GET", FILES]
    fake_run.answer(whole, ProcessResult(whole, 0, "[", "", 0.0, stdout_truncated=True))
    page = '[{"filename": "a.py", "status": "renamed", "previous_filename": "b.py"}]'
    fake_run.answer([*whole, "--jq", FILE_FIELDS], ProcessResult(whole, 0, page, "", 0.0))
    pull = PullRequest("o/r", 7, HEAD, "main", BASE, body="")
    assert changed_files(gh_get, pull) == [FileChange("a.py", "renamed", "b.py")]


def test_a_pr_with_more_files_than_github_lists_is_denied() -> None:
    page = [{"filename": f"src/app/m{at}.py", "status": "modified"} for at in range(100)]
    reader = owner(files=page)
    for number in range(2, 32):
        reader.serve(f"repos/o/r/pulls/7/files?per_page=100&page={number}", page)
    assert guarded(f"gh pr merge 7 --match-head-commit {HEAD}", reader) == CANNOT.format(
        "GitHub lists at most 3,000 files of a pull request, and this one has more"
    )
    assert reader.paths[-1] == "repos/o/r/pulls/7/files?per_page=100&page=30"


def test_codeowners_is_read_where_github_reads_it() -> None:
    root_file = f"repos/o/r/contents/CODEOWNERS?ref={BASE}"
    docs_file = f"repos/o/r/contents/docs/CODEOWNERS?ref={BASE}"
    guide = [{"filename": "docs/AGENTS.md", "status": "modified"}]
    reader = owner(files=guide)
    reader.fail(CODEOWNERS, OwnerReadError(404, "Not Found"))
    reader.serve(root_file, contents(OWNERS))
    assert guarded("gh pr merge 7", reader) == TOUCHES.format("docs/AGENTS.md")
    assert reader.paths == [PR, SETTINGS, CODEOWNERS, root_file, FILES]

    unowned = owner(files=guide)
    unowned.fail(CODEOWNERS, OwnerReadError(404, "Not Found"))
    assert guarded(f"gh pr merge 7 --match-head-commit {HEAD}", unowned) == (
        TOUCHES.format("docs/AGENTS.md")
    )
    assert unowned.paths == [PR, SETTINGS, CODEOWNERS, root_file, docs_file, FILES]


def test_codeowners_that_cannot_be_read_denies() -> None:
    reader = owner()
    reader.fail(CODEOWNERS, OwnerReadError(403, "Resource not accessible by integration"))
    assert guarded(f"gh pr merge 7 --match-head-commit {HEAD}", reader) == CANNOT.format(
        "Resource not accessible by integration"
    )
    assert reader.paths == [PR, SETTINGS, CODEOWNERS]


def test_each_merge_on_the_line_is_guarded(tmp_path: Path) -> None:
    root = project(tmp_path)
    reader = owner()
    line = f"gh pr merge 7 --match-head-commit {HEAD} && gh pr merge 8 --squash"
    assert hooked(root, line, reader) == ("deny", CANNOT.format("Not Found"))
    assert reader.paths == [PR, SETTINGS, CODEOWNERS, FILES, RUNS, "repos/o/r/pulls/8"]


def test_a_merge_on_a_line_that_shell_rules_cannot_split_is_denied(tmp_path: Path) -> None:
    root = project(tmp_path)
    line = "gh pr merge 7 --squash; echo 'unclosed"
    assert hooked(root, line, unread_github) == (
        "deny",
        CANNOT.format("shell rules cannot split the command line: No closing quotation"),
    )
    with pytest.raises(ValueError, match="No closing quotation"):
        hooked(root, "git push -f origin task; echo 'unclosed", unread_github)


def test_the_guard_denies_before_a_read_could_pass_its_budget() -> None:
    clock = iter([0.0, 250.0])
    merge = find_merge(simple_commands("gh pr merge 7")[0], lambda: TASK)
    assert merge is not None
    reader = owner()
    denial = guard(merge, TREE, reader, lambda: TASK, lambda: next(clock))
    assert reader.paths == [PR]
    assert denial is not None
    assert denial.endswith(BUDGET)

    edge = owner()  # a read that could end at the budget itself is still made
    assert guard(merge, TREE, edge, lambda: TASK, lambda: 240.0) is not None
    assert edge.paths == [PR, SETTINGS, CODEOWNERS, FILES, RUNS]


def test_the_merges_on_a_line_share_one_budget(tmp_path: Path) -> None:
    root = project(tmp_path)
    reader = owner()
    clock = iter([0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 240.1])  # the run's start, then one per read
    line = f"gh pr merge 7 --match-head-commit {HEAD}; gh pr merge 7 --match-head-commit {HEAD}"
    decision, reason = run_hook(ToolCall(line, (), root), reader, clock=lambda: next(clock))
    assert decision == "deny"
    assert reason.endswith(BUDGET)
    assert reader.paths == [PR, SETTINGS, CODEOWNERS, FILES, RUNS]


def test_when_each_read_takes_its_longest_the_budget_holds_five_reads() -> None:
    """A merge with Agent identity on needs six, so it is denied before the sixth."""
    merge = find_merge(
        simple_commands(f"gh pr merge 7 --match-head-commit {HEAD}")[0], lambda: TASK
    )
    assert merge is not None
    flight = owner()
    flight_reads = count(0.0, OWNER_GET_TIMEOUT_SECONDS)  # the elapsed seconds at each read
    assert guard(merge, TREE, flight, lambda: TASK, lambda: next(flight_reads)) is None
    assert flight.paths == [PR, SETTINGS, CODEOWNERS, FILES, RUNS]

    identity = owner(base=IDENTITY)
    identity_reads = count(0.0, OWNER_GET_TIMEOUT_SECONDS)
    denial = guard(merge, TREE, identity, lambda: TASK, lambda: next(identity_reads))
    assert denial is not None
    assert denial.endswith(BUDGET)
    assert identity.paths == [PR, SETTINGS, CODEOWNERS, FILES, REVIEWS]


def test_only_gh_pr_merge_reads_github(tmp_path: Path) -> None:
    root = project(tmp_path)
    for line in [
        "git status",
        "gh pr view 7",
        "gh api repos/o/r/pulls/7",
        "git push origin task",
        "gh pr merge 7 --admin",
    ]:
        hooked(root, line, unread_github)

    reader = RecordedOwner({})
    hooked(root, "gh pr merge 7", reader)
    assert reader.paths[:1] == [PR]


@pytest.mark.parametrize(
    "line",
    [
        "env gh pr merge 7",
        "env -a x gh pr merge 7",
        "env -S 'gh pr merge 7'",
        "nohup gh pr merge 7 &",
        "echo 1 | xargs gh pr merge 7",
        "command gh pr merge 7",
        "noglob gh pr merge 7",
        "builtin command gh pr merge 7",
        "exec gh pr merge 7",
        "time gh pr merge 7",
        "time -p -- gh pr merge 7",
        "timeout 60 gh pr merge 7",
        "caffeinate -t 600 stdbuf -o L setsid gh pr merge 7",
    ],
)
def test_a_wrapped_merge_reaches_the_guard(tmp_path: Path, line: str) -> None:
    reader = RecordedOwner({})
    assert hooked(project(tmp_path), line, reader) == ("deny", CANNOT.format("Not Found"))
    assert reader.paths[:1] == [PR]


@pytest.mark.parametrize(
    "line", ["gh pr merge 7 --help", "gh pr merge -h", "./devctl as worker gh pr merge 7 --help"]
)
def test_a_help_request_reads_no_github(tmp_path: Path, line: str) -> None:
    assert hooked(project(tmp_path), line, unread_github) == (None, "")


@pytest.mark.parametrize(
    "line",
    [
        "gh pr merge 7 -b --help",
        "gh pr merge 7 $(printf %s --subject) --help",
        "env gh pr merge 7 $(printf %s --subject) --help",
        "./devctl as worker gh pr merge 7 $(printf %s --subject) --help",
        "env ./devctl as worker gh pr merge 7 $(printf %s --subject) --help",
    ],
)
def test_a_help_flag_that_is_an_options_value_is_guarded(tmp_path: Path, line: str) -> None:
    reader = RecordedOwner({})
    assert hooked(project(tmp_path), line, reader) == ("deny", CANNOT.format("Not Found"))
    assert reader.paths == [PR]


def test_with_agent_identity_a_direct_merge_is_denied_before_the_guard_runs(tmp_path: Path) -> None:
    root = project(tmp_path, APPS)
    decision, reason = hooked(root, "gh pr merge 7", unread_github)
    assert (decision, reason[:4]) == ("deny", "G8: ")

    reader = RecordedOwner({})
    assert hooked(root, "./devctl as worker gh pr merge 7", reader) == (
        "deny",
        CANNOT.format("Not Found"),
    )
    assert reader.paths == [PR]


def test_reviews_are_read_page_by_page() -> None:
    crowd = [review(user={"login": "octo"}, id=at) for at in range(1, 101)]
    reader = owner(reviews=crowd, base=IDENTITY)
    second = "repos/o/r/pulls/7/reviews?per_page=100&page=2"
    reader.serve(second, [review(id=101)])
    assert guarded(f"gh pr merge 7 --match-head-commit {HEAD}", reader) is None
    assert reader.paths == [PR, SETTINGS, CODEOWNERS, FILES, REVIEWS, second, RUNS]


def test_the_denials_come_in_the_order_protected_check_review_head() -> None:
    line = f"gh pr merge 7 --match-head-commit {HEAD}"
    protected = owner(
        files=[{"filename": ".github/x", "status": "modified"}],
        reviews=[],
        runs=[run(conclusion="failure")],
        base=IDENTITY,
    )
    assert guarded(line, protected) == TOUCHES.format(".github/x")

    failed = owner(reviews=[], runs=[run(conclusion="failure")], base=IDENTITY)
    assert guarded(line, failed) == CHECKED.format("failure")

    assert guarded("gh pr merge 7 --squash", owner(reviews=[], base=IDENTITY)) == UNAPPROVED


@pytest.mark.parametrize(
    ("line", "read"),
    [
        (f"gh pr merge 7 --squash --match-head-commit {HEAD}", PR),
        ("gh pr merge https://github.com/o/r/pull/7", PR),
        ("gh pr merge task", BY_BRANCH),
        ("gh pr merge", BY_BRANCH),
    ],
)
@pytest.mark.parametrize("base", [WALK, WALK_IDENTITY], ids=["identity-off", "identity-on"])
def test_in_walk_every_merge_is_denied_once_the_mode_on_the_base_is_read(
    line: str, read: str, base: str
) -> None:
    reader = owner(base=base)
    reader.serve(BY_BRANCH, [PULL])
    assert guarded(line, reader) == IN_WALK
    assert reader.paths == [read, SETTINGS]


def test_in_walk_with_agent_identity_a_merge_through_devctl_as_is_denied(tmp_path: Path) -> None:
    root = project(tmp_path, APPS, mode="every_pr = true")
    reader = owner(base=WALK_IDENTITY)
    assert hooked(root, "./devctl as worker gh pr merge 7", reader) == ("deny", IN_WALK)
    assert reader.paths == [PR, SETTINGS]


@pytest.mark.parametrize(
    ("body", "what"),
    [
        (REMOVES_BEHAVIOURAL, REMOVED_BEHAVIOURAL),
        (OVER, OVER_CAP),
        (
            evidence(
                "",
                "Over the diff cap: a generated client, accepted by the owner",
                "",
                "Removed tests:",
                "- `tests/unit/test_core.py::test_old`: replaced",
                "- tests/test_api.py::test_delete: gone",
            ),
            f"{REMOVED_BEHAVIOURAL} and {OVER_CAP}",
        ),
    ],
)
@pytest.mark.parametrize("base", [FLIGHT, IDENTITY], ids=["identity-off", "identity-on"])
def test_in_flight_a_body_that_declares_a_removed_behavioural_test_or_an_overage_is_denied(
    body: str, what: str, base: str
) -> None:
    reader = owner(body=body, base=base)
    line = f"gh pr merge 7 --squash --match-head-commit {HEAD}"
    assert guarded(line, reader) == DECLARES.format(what)
    assert reader.paths == [PR, SETTINGS, CODEOWNERS, FILES]


@pytest.mark.parametrize(
    "body",
    [
        None,
        "",
        REMOVES_UNIT,
        evidence("", "Over the diff cap:"),
        evidence("", "```", "Over the diff cap: a generated client", "```"),
        evidence("", "Removed tests:", ""),
        evidence("", "```", "Removed tests:", "- `tests/test_api.py::test_delete`: gone", "```"),
        # The Evidence parsers read only the Evidence section.
        "## Notes\n\nOver the diff cap: a generated client\n\n"
        "Removed tests:\n- `tests/test_api.py::test_delete`: gone\n",
        evidence() + "\n## Notes\n\nOver the diff cap: a generated client\n",
    ],
)
def test_in_flight_a_body_without_either_declaration_passes_to_the_next_rule(
    body: str | None,
) -> None:
    line = f"gh pr merge 7 --match-head-commit {HEAD}"
    assert guarded(line, owner(body=body, runs=[run(conclusion="failure")])) == (
        CHECKED.format("failure")
    )
    assert guarded(line, owner(body=body)) is None


def test_the_unit_patterns_decide_which_declared_removals_stop_the_merge() -> None:
    line = f"gh pr merge 7 --match-head-commit {HEAD}"
    every_test_unit = project_toml(tests=EVERY_TEST_UNIT)
    assert guarded(line, owner(body=REMOVES_BEHAVIOURAL, base=every_test_unit)) is None
    no_unit_tests = project_toml(tests="\n[tests]\nunit = []\n")
    assert guarded(line, owner(body=REMOVES_UNIT, base=no_unit_tests)) == (
        DECLARES.format(REMOVED_BEHAVIOURAL)
    )


def test_walk_comes_first_and_the_declarations_after_the_protected_set() -> None:
    line = f"gh pr merge 7 --match-head-commit {HEAD}"
    protected = [{"filename": ".github/x", "status": "modified"}]
    failing = [run(conclusion="failure")]

    walk = owner(files=protected, reviews=[], runs=failing, body=OVER, base=WALK_IDENTITY)
    assert guarded(line, walk) == IN_WALK
    flight = owner(files=protected, reviews=[], runs=failing, body=OVER, base=IDENTITY)
    assert guarded(line, flight) == TOUCHES.format(".github/x")
    declared = owner(reviews=[], runs=failing, body=OVER, base=IDENTITY)
    assert guarded(line, declared) == DECLARES.format(OVER_CAP)


def test_a_branch_that_flips_every_pr_does_not_change_the_guards_mode(tmp_path: Path) -> None:
    line = f"gh pr merge 7 --match-head-commit {HEAD}"
    walk = owner(base=WALK)
    to_flight = project(tmp_path / "to-flight", mode="every_pr = false")
    assert hooked(to_flight, line, walk) == ("deny", IN_WALK)
    assert walk.paths == [PR, SETTINGS]

    flight = owner()
    to_walk = project(tmp_path / "to-walk", mode="every_pr = true")
    assert hooked(to_walk, line, flight) == (None, "")
    assert flight.paths == [PR, SETTINGS, CODEOWNERS, FILES, RUNS]


@pytest.mark.parametrize(
    ("github", "base", "reviews", "prefix", "reason"),
    [
        ("", WALK, None, "", IN_WALK),
        (APPS, IDENTITY, [], "./devctl as worker ", UNAPPROVED),
    ],
    ids=["walk", "identity-on"],
)
def test_a_work_tree_without_the_protected_edits_ask_still_reaches_the_merge_guard(
    tmp_path: Path, github: str, base: str, reviews: object, prefix: str, reason: str
) -> None:
    without_ask = "every_pr = false\nprotected_edits = false"
    work_tree = project(tmp_path, github, without_ask)
    line = f"{prefix}gh pr merge 7 --match-head-commit {HEAD}"

    assert hooked(work_tree, line, owner(reviews=reviews, base=base)) == ("deny", reason)


def test_a_branch_that_turns_agent_identity_off_still_needs_the_reviewer_apps_approval(
    tmp_path: Path,
) -> None:
    line = f"gh pr merge 7 --match-head-commit {HEAD}"
    identity_at_base = owner(reviews=[], base=IDENTITY)
    turned_off = project(tmp_path / "off")
    assert hooked(turned_off, line, identity_at_base) == ("deny", UNAPPROVED)
    assert identity_at_base.paths == [PR, SETTINGS, CODEOWNERS, FILES, REVIEWS, RUNS]

    none_at_base = owner(reviews=[])
    turned_on = project(tmp_path / "on", APPS)
    assert hooked(turned_on, f"./devctl as worker {line}", none_at_base) == (None, "")
    assert REVIEWS not in none_at_base.paths


def test_the_unit_patterns_on_the_base_class_the_declared_removed_tests(tmp_path: Path) -> None:
    line = f"gh pr merge 7 --match-head-commit {HEAD}"
    widened = project(tmp_path / "widened", tests=EVERY_TEST_UNIT)
    assert hooked(widened, line, owner(body=REMOVES_BEHAVIOURAL)) == (
        "deny",
        DECLARES.format(REMOVED_BEHAVIOURAL),
    )

    unit_at_base = owner(body=REMOVES_BEHAVIOURAL, base=project_toml(tests=EVERY_TEST_UNIT))
    assert hooked(project(tmp_path / "default"), line, unit_at_base) == (None, "")


@pytest.mark.parametrize(
    ("error", "reason"),
    [
        (OwnerReadError(404, "Not Found"), ".rapid-ship/project.toml cannot be read: Not Found"),
        (
            OwnerReadError(403, "Resource not accessible by integration"),
            ".rapid-ship/project.toml cannot be read: Resource not accessible by integration",
        ),
    ],
)
def test_a_base_project_toml_that_cannot_be_read_denies(error: OwnerReadError, reason: str) -> None:
    reader = owner()
    reader.fail(SETTINGS, error)
    line = f"gh pr merge 7 --match-head-commit {HEAD}"
    assert guarded(line, reader) == CANNOT.format(ON_MAIN + reason)
    assert reader.paths == [PR, SETTINGS]


@pytest.mark.parametrize(
    "text",
    [
        "stack = \n",
        stack_table("python") + '\n[escalation]\nevery_pr = "no"\n',
        stack_table("python") + '\n[linear]\nteam = "x"\n',
        FLIGHT + 'worker_app_id = 1\nworker_app_slug = "o-worker"\n',
    ],
    ids=["not-toml", "invalid-mode", "removed-table", "one-app"],
)
def test_a_base_project_toml_that_does_not_load_denies_with_the_loaders_error(text: str) -> None:
    reader = owner(base=text)
    line = f"gh pr merge 7 --match-head-commit {HEAD}"
    assert guarded(line, reader) == CANNOT.format(ON_MAIN + load_error(text))
    assert reader.paths == [PR, SETTINGS]


def test_the_settings_are_read_on_the_pull_requests_own_base_branch() -> None:
    reader = owner()
    reader.serve(PR, {**PULL, "base": {"ref": "release/1.x", "sha": OTHER}})
    on_release = f"repos/o/r/contents/.rapid-ship/project.toml?ref={OTHER}"
    reader.serve(on_release, contents(WALK))
    assert guarded("gh pr merge 7", reader) == IN_WALK
    assert reader.paths == [PR, on_release]


def test_an_invalid_base_project_toml_is_denied_with_the_branch_the_file_and_the_key() -> None:
    reader = owner(base=stack_table("python") + '\n[escalation]\nevery_pr = "no"\n')
    assert guarded("gh pr merge 7", reader) == CANNOT.format(
        "on the base branch main, .rapid-ship/project.toml [escalation] every_pr: "
        "expected true or false"
    )


def test_without_agent_identity_the_guard_reads_no_review() -> None:
    reader = owner(reviews=[])
    assert guarded(f"gh pr merge 7 --match-head-commit {HEAD}", reader) is None
    assert REVIEWS not in reader.paths


def test_unreadable_settings_deny_every_merge(tmp_path: Path) -> None:
    line = f"gh pr merge 7 -R o/r --match-head-commit {HEAD}"
    reader = owner()
    assert guarded(line, reader, None) == CANNOT.format(
        "the hook cannot read .rapid-ship/project.toml or .github/CODEOWNERS"
    )
    assert reader.paths == []

    workspace = new_workspace(tmp_path / "main")
    workspace.write(
        ".rapid-ship/project.toml",
        stack_table("python") + '\n[linear]\nteam = "x"\n',
    )
    decision, reason = hooked(workspace.root, line, reader)
    assert decision == "deny"
    assert reason.startswith("merge denied: the merge guard cannot check this merge: ")
    assert "[linear] was removed" in reason
    assert reason.endswith("; fix that, then merge again")
    assert reader.paths == []


def test_local_flight_cannot_override_walk_on_base(tmp_path: Path) -> None:
    """Offline GitHub simulation: the branch weakens its own Mode before merging."""
    reader = owner()
    text = stack_table("python") + "[escalation]\nevery_pr = true\n"
    reader.serve(
        SETTINGS,
        {"encoding": "base64", "content": base64.b64encode(text.encode()).decode()},
    )
    line = f"gh pr merge 7 --match-head-commit {HEAD}"
    assert hooked(project(tmp_path), line, reader) == ("deny", IN_WALK)


def test_a_branch_cannot_replace_the_base_reviewer_with_its_own_app(tmp_path: Path) -> None:
    """Offline: local and head settings name an App whose approval must not count."""
    impostor = APPS.replace("2\n", "4\n").replace("o-reviewer", "branch-reviewer")
    root = project(tmp_path, impostor)
    reader = owner(base=IDENTITY, reviews=[review(user={"login": "branch-reviewer[bot]"})])
    head_settings = f"repos/o/r/contents/.rapid-ship/project.toml?ref={HEAD}"
    reader.serve(head_settings, contents(project_toml(impostor)))
    line = f"./devctl as worker gh pr merge 7 --match-head-commit {HEAD}"
    assert hooked(root, line, reader) == ("deny", UNAPPROVED)
    assert head_settings not in reader.paths


@pytest.mark.parametrize(
    "found",
    [
        {"encoding": "none", "content": ""},
        {"encoding": "base64", "content": "%%%"},
        {"encoding": "base64", "content": base64.b64encode(b"\xff").decode()},
        [],
    ],
)
def test_malformed_base_contents_deny_without_reading_checks(found: object) -> None:
    """Offline: invalid GitHub Contents responses must never fall back to local settings."""
    reader = owner()
    reader.serve(SETTINGS, found)
    denial = guarded(f"gh pr merge 7 --match-head-commit {HEAD}", reader)
    assert denial is not None
    assert denial.startswith("merge denied: the merge guard cannot check this merge:")
    assert ".rapid-ship/project.toml" in denial
    assert reader.paths == [PR, SETTINGS]


@pytest.mark.parametrize("directory", ["absent", "symlink"])
@pytest.mark.parametrize(
    ("base", "body", "expected"),
    [
        (WALK, None, IN_WALK),
        (IDENTITY, None, UNAPPROVED),
        (FLIGHT, REMOVES_BEHAVIOURAL, DECLARES.format(REMOVED_BEHAVIOURAL)),
        (project_toml(tests=EVERY_TEST_UNIT), REMOVES_BEHAVIOURAL, None),
    ],
    ids=["mode", "apps", "behavioural-test", "unit-test"],
)
def test_base_policy_does_not_consult_the_head_filesystem(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    directory: str,
    base: str,
    body: str | None,
    expected: str | None,
) -> None:
    base += '\n[map]\nsource_roots = ["base-src"]\n'
    head = project(tmp_path)
    if directory == "symlink":
        target = tmp_path / "outside"
        target.mkdir()
        (head / "base-src").symlink_to(target, target_is_directory=True)
    monkeypatch.chdir(head)
    reader = owner(base=base, body=body, reviews=[])
    line = f"gh pr merge 7 --match-head-commit {HEAD}"

    def forbidden(*args: object, **kwargs: object) -> NoReturn:
        raise AssertionError("base policy consulted the head filesystem")

    with monkeypatch.context() as probe:
        probe.setattr(builtins, "open", forbidden)
        probe.setattr(io, "open", forbidden)
        for name in ("open", "stat", "lstat", "scandir", "listdir", "readlink", "getcwd"):
            probe.setattr(os, name, forbidden)
        actual = guarded(line, reader)

    assert actual == expected
    assert reader.paths[:2] == [PR, SETTINGS]


@pytest.mark.parametrize("base", [FLIGHT, IDENTITY])
def test_flight_leaves_a_declared_spaced_behavioural_removal_to_the_owner(
    base: str,
) -> None:
    line = f"gh pr merge 7 --squash --match-head-commit {HEAD}"
    for path, expected in (
        ("frontend/a.test.ts", DECLARES.format(REMOVED_BEHAVIOURAL)),
        ("tests/unit/a.test.ts", None),
    ):
        body = evidence("", "Removed tests:", f"- `{path}::a > b`: gone")
        assert guarded(line, owner(body=body, base=base)) == expected


@pytest.mark.parametrize("base", [FLIGHT, IDENTITY])
@pytest.mark.parametrize("first_owners", [".github/CODEOWNERS", "CODEOWNERS", "docs/CODEOWNERS"])
def test_setup_and_later_first_codeowners_require_owner_merge(
    tmp_path: Path, base: str, first_owners: str
) -> None:
    # Simulated GitHub: even a head file that exempts the Kit cannot judge its own merge.
    root = project(tmp_path, APPS if base == IDENTITY else "")
    (root / ".github").mkdir()
    (root / ".github/CODEOWNERS").write_text("/unrelated @o\n")
    reader = owner(files=[{"filename": first_owners, "status": "added"}], base=base)
    reader.fail(CODEOWNERS, OwnerReadError(404, "Not Found"))
    reader.serve(
        f"repos/o/r/contents/{first_owners}?ref={HEAD}",
        {"encoding": "base64", "content": base64.b64encode(b"/unrelated @o\n").decode()},
    )
    command = "./devctl as worker gh" if base == IDENTITY else "gh"
    assert hooked(root, f"{command} pr merge 7 --match-head-commit {HEAD}", reader) == (
        "deny",
        TOUCHES.format(first_owners),
    )
    assert reader.paths == [
        PR,
        SETTINGS,
        CODEOWNERS,
        f"repos/o/r/contents/CODEOWNERS?ref={BASE}",
        f"repos/o/r/contents/docs/CODEOWNERS?ref={BASE}",
        FILES,
    ]


@pytest.mark.parametrize(
    "path",
    [
        ".github/workflows/check.yml",
        ".githooks/pre-commit",
        "devctl",
        "tools/devctl/devctl/hook.py",
        ".agents/hooks.json",
        ".claude/settings.json",
        "nested/AGENTS.md",
        "nested/CLAUDE.md",
        ".rapid-ship/project.toml",
        ".gitleaks.toml",
        ".gitleaksignore",
        "zizmor.yml",
        "zizmor.yaml",
        "docs/patterns/python-error-handling.md",
        "docs/patterns/python-configuration.md",
        "docs/patterns/python-input-validation.md",
        "docs/patterns/python-performance.md",
        "docs/patterns/typescript-error-handling.md",
        "docs/patterns/typescript-configuration.md",
        "docs/patterns/typescript-input-validation.md",
        "docs/patterns/typescript-performance.md",
        "pyproject.toml",
        "backend/pyproject.toml",
        "backend/deep/mypy.ini",
        "backend/.mypy.ini",
        "backend/pytest.ini",
        "backend/.pytest.ini",
        "backend/pytest.toml",
        "backend/.pytest.toml",
        "backend/setup.cfg",
        "backend/tox.ini",
        "backend/.importlinter",
        "backend/deep/ruff.toml",
        "backend/deep/.ruff.toml",
    ],
)
def test_without_base_codeowners_kit_paths_require_owner_merge(path: str) -> None:
    reader = owner(files=[{"filename": path, "status": "added"}])
    reader.fail(CODEOWNERS, OwnerReadError(404, "Not Found"))
    assert guarded("gh pr merge 7", reader) == TOUCHES.format(path)


@pytest.mark.parametrize(
    "path",
    [
        "src/app/core.py",
        "nested/devctl",
        "nested/.github/x.yml",
        "nested/docs/patterns/python-error-handling.md",
        "nested/docs/patterns/typescript-error-handling.md",
        "docs/patterns/custom.md",
    ],
)
def test_without_base_codeowners_unprotected_paths_still_pass(path: str) -> None:
    reader = owner(files=[{"filename": path, "status": "modified"}])
    reader.fail(CODEOWNERS, OwnerReadError(404, "Not Found"))
    assert guarded(f"gh pr merge 7 --match-head-commit {HEAD}", reader) is None


@pytest.mark.parametrize("text", ["", "* @o\n", "/custom @o\n"])
def test_existing_base_codeowners_keeps_its_set(text: str) -> None:
    reader = owner(files=[{"filename": "pyproject.toml", "status": "modified"}])
    reader.serve(
        CODEOWNERS, {"encoding": "base64", "content": base64.b64encode(text.encode()).decode()}
    )
    assert guarded(f"gh pr merge 7 --match-head-commit {HEAD}", reader) is None


@pytest.mark.parametrize(
    "stacks",
    [
        (ProjectStack("python", "."),),
        (ProjectStack("python", "backend"),),
        (ProjectStack("python", "apps/services/backend"),),
        (ProjectStack("python", "backend"), ProjectStack("python", "apps/worker")),
        (ProjectStack("python", "."), ProjectStack("python", "apps/worker")),
        (ProjectStack("typescript", "."),),
        (ProjectStack("typescript", "frontend"),),
        (ProjectStack("python", "backend"), ProjectStack("typescript", "frontend")),
        (ProjectStack("agnostic", "."),),
    ],
    ids=[
        "python-root",
        "python-nested",
        "python-deep",
        "python-multiple",
        "python-root-and-nested",
        "typescript-root",
        "typescript-nested",
        "python-and-typescript",
        "agnostic",
    ],
)
def test_without_base_codeowners_fallback_covers_every_shipped_seed(
    stacks: tuple[ProjectStack, ...], kit_variables: dict[str, str]
) -> None:
    seed = next(
        template
        for template in render_files(stacks, kit_variables, ())
        if template.path == ".github/CODEOWNERS"
    )
    assert seed.content is not None
    text = seed.content.decode()
    assert "{{" not in text
    # Walk's catch-all is not Protected; its commented Protected entries still count.
    patterns = patterns_in(text)
    assert patterns
    for pattern in patterns:
        # Exercise both zero and multiple directories for each recursive seed pattern.
        for directory in ("", "nested/deep/"):
            path = pattern.removeprefix("/").replace("**/", directory)
            if path.endswith("/"):
                path += "guard-probe"
            reader = owner(files=[{"filename": path, "status": "modified"}])
            reader.fail(CODEOWNERS, OwnerReadError(404, "Not Found"))
            assert guarded(f"gh pr merge 7 --match-head-commit {HEAD}", reader) == (
                TOUCHES.format(path)
            ), (stacks, pattern, path)


@pytest.mark.parametrize("declared_stack", ["agnostic", "typescript"])
@pytest.mark.parametrize("directory", ["", "backend/", "backend/deep/"])
def test_without_base_codeowners_tracks_shared_stack_settings_despite_head_declarations(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, declared_stack: str, directory: str
) -> None:
    # Simulate a shipped path-set extension, using the real ProjectStack path-set provider.
    monkeypatch.setattr(
        doctor_rules,
        "PYTHON_PROTECTED_PATHS",
        (*doctor_rules.PYTHON_PROTECTED_PATHS, "guardrail-settings.toml"),
    )
    root = project(tmp_path)
    (root / ".rapid-ship/project.toml").write_text(
        stack_table(declared_stack)
        + '\n[escalation]\nevery_pr = false\n[github]\nrepository = "o/r"\n'
    )
    path = directory + "guardrail-settings.toml"
    reader = owner(files=[{"filename": path, "status": "modified"}])
    reader.fail(CODEOWNERS, OwnerReadError(404, "Not Found"))
    assert hooked(root, f"gh pr merge 7 --match-head-commit {HEAD}", reader) == (
        "deny",
        TOUCHES.format(path),
    )
    assert not any(f"ref={HEAD}" in path for path in reader.paths)


@pytest.mark.parametrize(
    "name",
    [
        "package.json",
        ".npmrc",
        "tsconfig.json",
        "tsconfig.app.json",
        "eslint.config.mjs",
        ".prettierrc",
        ".prettierrc.json",
        "prettier.config.js",
        ".prettierignore",
        "vite.config.ts",
        "vitest.config.ts",
        "knip.json",
        ".knip.jsonc",
    ],
)
@pytest.mark.parametrize("directory", ["", "frontend/", "apps/frontend/deep/"])
@pytest.mark.parametrize("change", ["modified", "removed", "renamed-from", "renamed-to"])
def test_without_base_codeowners_typescript_settings_protect_both_rename_paths(
    name: str, directory: str, change: str
) -> None:
    path = directory + name
    file = {"filename": path, "status": change}
    if change == "renamed-from":
        file = {"filename": "src/ordinary.txt", "status": "renamed", "previous_filename": path}
    elif change == "renamed-to":
        file = {"filename": path, "status": "renamed", "previous_filename": "src/ordinary.txt"}
    reader = owner(files=[file])
    reader.fail(CODEOWNERS, OwnerReadError(404, "Not Found"))
    assert guarded("gh pr merge 7", reader) == TOUCHES.format(path)
    assert not any(f"ref={HEAD}" in request or "ref=main" in request for request in reader.paths)


@pytest.mark.parametrize(
    "name", ["package-lock.json", "tsconfig.txt", "eslint.config", "knip", "vite.ts"]
)
@pytest.mark.parametrize("directory", ["", "apps/frontend/deep/"])
def test_without_base_codeowners_typescript_nonmembers_remain_unprotected(
    name: str, directory: str
) -> None:
    reader = owner(files=[{"filename": directory + name, "status": "modified"}])
    reader.fail(CODEOWNERS, OwnerReadError(404, "Not Found"))
    assert guarded(f"gh pr merge 7 --match-head-commit {HEAD}", reader) is None
