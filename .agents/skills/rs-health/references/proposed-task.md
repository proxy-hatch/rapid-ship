# Proposed task

Each task fits one pull request within the 1,500 counted line diff cap. Give it:

- A title stating the outcome.
- The finding, with file:line or command output.
- The rung that carries the prevention.
- Acceptance criteria and a test plan.
- Tasks it waits on.

A Pattern finding cites that Pattern's Lessons. In a tracker, use one record per task and link the records it waits on.

## A task that proposes a prevention

A prevention must show that it catches the mistake it prevents. Add this run to the task's acceptance criteria:

1. Run the new or changed check or test on the corrected code's original form: the commit before the fix, or a fixture copied from it. Show that it fails there.
2. Show that the same check or test passes on the fix.

The Corrections ledger entries the task covers become `implemented` only in the pull request that shows that run in its Evidence section.

The run applies to every prevention that adds or changes a check or a test. That includes the check or test that proves a safe interface bans the misuse. A prevention with neither, such as an advisory Rule, a skill or an owner step, says in its task that it has no such run.
