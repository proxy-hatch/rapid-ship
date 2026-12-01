# Proposed task

Each task fits one pull request within the 1,500 counted line diff cap. Give it:

- A title stating the outcome.
- The finding, with file:line or command output.
- The rung that carries the prevention.
- Acceptance criteria and a test plan.
- Tasks it waits on.

A Pattern finding cites that Pattern's Lessons. In a tracker, use one record per task and link the records it waits on.

## A task that proposes a prevention

The run below applies to every prevention that adds or changes a check or a test. That includes the check or test that proves a safe interface bans the misuse. A safe interface comes with that check or test, so it always has the run. A prevention that adds or changes neither a check nor a test says in its task that it has no such run. Examples are an advisory Rule, a skill or an owner step.

A prevention must show that it catches the mistake it prevents. Add this run to the task's acceptance criteria:

1. Run the new or changed check or test on the corrected code's original form: the commit before the fix, or a fixture copied from it. If no commit holds the mistake, the original form is a fixture that reproduces the mistake as the entry describes it. This happens, for example, when the owner gave a Correction in a Session about work that was never committed. Show that the check or test fails there.
2. Show that the same check or test passes on the fix.

A check fails when it reports the mistake. A test fails when it does not pass. When the proof is a test that feeds the original form to a check, the check must report the mistake there, so the test passes.

The Corrections ledger entries the task covers become `implemented` only in the pull request that shows that run in its Evidence section.
