# Project-defined metrics

A project-defined metric counts events in the window's span. It belongs to no PR, its population is `repository`, and its Suggested threshold goes in `[thresholds]` under its `id`. An empty source is not zero. A metric reports 0 only after it read its source and found nothing, and reports unknown with a reason when it cannot read it.

## From settings

Two sources need no code. Both read GitHub with the token that the basic metrics use. Add each metric to `.rapid-ship/metrics.toml`. Its `id` has lowercase letters, digits and `_`, starts with a letter, and is no basic metric's `id`.

| `source` | Fields | Counts |
| --- | --- | --- |
| `issues` | `label` | Issues with that label opened during the span. PRs are not counted |
| `deployments` | `environment`; `count`, either `rollbacks` (the default) or `failures` | Deployments to `environment` that rolled back or failed. A rollback reached `success` with a commit that is an ancestor of the previous successful deployment's commit, and not the same commit. A failure's last status is `failure` or `error`. A deployment whose commit is not in the local history is unknown |

An `issues` metric:

```toml
[[metric]]
id = "alarms"
title = "Alarms"
source = "issues"
label = "alarm"
```

A `deployments` metric:

```toml
[[metric]]
id = "rollbacks"
title = "Deploy rollbacks"
source = "deployments"
environment = "production"
count = "rollbacks"
```

A Suggested threshold is an upper limit, a number of at least 0, written under the metric's `id`. This table covers the two metrics above and the incident metric under "From code":

```toml
[thresholds]
alarms = 0
rollbacks = 1
incidents = 0
```

## From code

`devctl_project.metrics()` returns the project's code metrics, as `devctl_project` returns its check steps. A `Metric` has an `id`, a `title` and `measure(context) -> MetricResult`. The context holds `repository`, the span's `since` and `until`, the window's `prs`, and `get`, a read-only helper for GitHub's API that works only while `measure` runs.

- Return a number with the `items` behind it, or `None` with a `reason` when the metric is unknown.
- A metric that raises or runs longer than 60 seconds is unknown, with the error as its reason, and the rest of the report stands. Let a failed read raise. Never return 0 for a source that was not read.
- Keep each metric deterministic, and run no model in it. devctl cannot check either.
- A metric that needs a credential other than the GitHub token reads it from the environment. The Action passes no other secret, so such a metric is unknown there unless the project takes the workflow over.

An incident is something users saw go wrong, such as an outage or corrupted data. Teams track incidents in their own tools and by their own rules, so the Kit has no incident source. An incident metric is an `IncidentMetric`. Its items are `Incident` records with a `url`, a `time` and, when the record names one, a `cause`: a PR number, or a commit's full SHA. `rs-garden` reads those records as a source of Corrections. devctl marks the metric `"kind": "incident"` by its class, so the mark shows even when the metric found no incident or is unknown.

This incident metric reads GitHub issues labelled `incident` that were opened in the span, and takes each cause from a body line, `Cause: #<n>` or `Cause: <full SHA>`. Adapt the read to the owner's own incident tool. Save it as a module of `tools/devctl/devctl_project/`, and return `[Incidents()]` from `metrics()` in its `__init__.py`:

```python
import re
from datetime import datetime
from typing import cast

from devctl.metrics.api import Incident, IncidentMetric, MetricContext, MetricResult

# GitHub ends the lines of an issue body with \r\n.
CAUSE_LINE = r"^Cause: (?:#(?P<pr>[1-9][0-9]{0,14})|(?P<sha>[0-9a-f]{40}))[ \t\r]*$"
CAUSE = re.compile(CAUSE_LINE, re.MULTILINE)
FIELDS = "[.[] | {html_url, created_at, body, is_pr: (.pull_request != null)}]"


def cause_of(body: object) -> int | str | None:
    found = CAUSE.search(body) if isinstance(body, str) else None
    if found is None:
        return None
    return int(found["pr"]) if found["pr"] else found["sha"]


class Incidents(IncidentMetric):
    id = "incidents"
    title = "Incidents"

    def measure(self, context: MetricContext) -> MetricResult:
        found: list[Incident] = []
        page = 1
        while True:
            path = (
                f"repos/{context.repository}/issues?labels=incident&state=all"
                f"&sort=created&direction=desc&per_page=100&page={page}"
            )
            reply = context.get(path, jq=FIELDS)
            rows = cast("list[dict[str, str | bool | None]]", reply)
            for row in rows:
                opened = datetime.fromisoformat(str(row["created_at"]))
                if opened < context.since:
                    return MetricResult(len(found), items=tuple(found))
                if not row["is_pr"] and opened <= context.until:
                    url, cause = str(row["html_url"]), cause_of(row["body"])
                    found.append(Incident(url, opened, cause))
            if len(rows) < 100:
                return MetricResult(len(found), items=tuple(found))
            page += 1
```

Check the new metric once it is registered. In the report, it needs `"kind": "incident"` and a `value` that is not `null`:

```sh
./devctl metrics --json
```
