"""A small stand-in for GitHub Actions, to prove what the refresh workflow does without GitHub (SLICE-004).

`load_workflow(name)` reads a workflow file from `.github/workflows/`. `simulate(...)` replays GitHub's
rules for which jobs and steps run and how the run concludes, from the parsed YAML alone:

- jobs run in `needs` order; a job runs when its `if` holds, and by default (`success()`) only when every
  job it needs succeeded, so a job whose need failed or was skipped is skipped;
- steps run in order; a step runs when its `if` holds, and by default only when no earlier step of the
  job failed;
- a step listed in `failing_steps` fails when it runs, and fails its job unless the step has
  `continue-on-error` (then it counts as succeeded, as GitHub's conclusion does);
- the run concludes `failure` when any job failed, else `success`.

The `if` grammar is `success()`, `always()`, `failure()`, `needs.<job>.outputs.<name> == 'true'` and
`steps.<id>.outputs.<name> == 'true'`, joined by `&&`, optionally inside `${{ }}`. Anything else raises
`ValueError`, so a test fails rather than guesses. A step is named by its `id`, else its `name`.

It also holds the checks of SLICE-030: `workflow_files()` lists the workflow files, and
`check_workflow(file_name, text)` reports an outside action not fixed to a full commit identifier with its
tag comment, and a workflow value (`${{ }}`) inside a step's shell command.
"""

from __future__ import annotations

import re
from collections.abc import Collection, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS_DIR = REPO_ROOT / ".github" / "workflows"

_STATUS_FUNCTIONS = ("success()", "always()", "failure()")
_OUTPUT_TEST = re.compile(r"^(needs|steps)\.([A-Za-z0-9_-]+)\.outputs\.([A-Za-z0-9_-]+) == 'true'$")
_WRAPPED = re.compile(r"^\$\{\{(.*)\}\}$", re.DOTALL)
_FIXED_ACTION = re.compile(r"^[^\s@/]+/[^\s@/]+(?:/[^\s@]+)?@[0-9a-f]{40}$")
_USES_LINE = re.compile(r"^[ \t]*(?:-[ \t]+)?uses:[ \t]*(?P<reference>\S+)")

# Test scaffolding shared by the SLICE-030 tests: the reference of the "Set up uv" step with its tag comment,
# and a keepalive command that puts a workflow value inside the shell command.
UV_REFERENCE = re.compile(r"astral-sh/setup-uv@\S+(?:[ \t]+#[^\n]*)?")
SHELL_VALUE = 'bash .github/scripts/refresh-git.sh keepalive "${{ github.event.repository.default_branch }}"'


def load_workflow(name: str) -> dict[str, Any]:
    """Parse `.github/workflows/<name>`; a missing or malformed file raises."""
    parsed = yaml.safe_load((WORKFLOWS_DIR / name).read_text(encoding="utf-8"))
    if not isinstance(parsed, dict):
        raise ValueError(f"workflow {name} is not a mapping")
    return parsed


def triggers(workflow: Mapping[str, Any]) -> dict[str, Any]:
    """The `on` section, whether PyYAML parsed its key as the string "on" or as the boolean True."""
    section = workflow["on"] if "on" in workflow else workflow[True]
    if isinstance(section, str):
        return {section: None}
    if isinstance(section, list):
        return dict.fromkeys(section)
    return dict(section)


def step_key(step: Mapping[str, Any]) -> str:
    """How a test names a step: its `id`, else its `name`."""
    key = step.get("id") or step.get("name")
    if not isinstance(key, str):
        raise ValueError(f"step has neither an id nor a name: {dict(step)!r}")
    return key


def workflow_files() -> list[Path]:
    """Every `.yml` and `.yaml` file in `.github/workflows/`, sorted."""
    return sorted(path for path in WORKFLOWS_DIR.iterdir() if path.suffix in (".yml", ".yaml"))


def _steps(parsed: Mapping[str, Any]) -> list[dict[str, Any]]:
    return [step for job in parsed.get("jobs", {}).values() for step in job.get("steps", [])]


def uses_lines(text: str) -> list[tuple[dict[str, Any], str]]:
    """Each step of the workflow text that has a `uses`, paired with its own `uses:` line, in file order.

    The two are matched by position, so a pinned reference named by several steps is judged once per step.
    A file whose `uses:` lines do not line up with its steps' `uses` values (a job-level `uses`, say)
    raises `ValueError`, so a test fails rather than guesses.
    """
    steps = [step for step in _steps(yaml.safe_load(text)) if isinstance(step.get("uses"), str)]
    lines = [line for line in text.splitlines() if _USES_LINE.match(line)]
    if len(lines) != len(steps):
        raise ValueError(f"{len(lines)} `uses:` lines do not match the {len(steps)} steps that use an action")
    for step, line in zip(steps, lines, strict=True):
        match = _USES_LINE.match(line)
        if match is None or match.group("reference") != step["uses"]:
            raise ValueError(f"{line.strip()!r} is not the `uses:` line of the step using {step['uses']!r}")
    return list(zip(steps, lines, strict=True))


def _is_fixed(action: str, line: str) -> bool:
    """An action is fixed when it names a 40-hex commit and its own `uses` line has a `# <tag>` comment."""
    return _FIXED_ACTION.match(action) is not None and re.search(r"[ \t]# \S", line) is not None


def keepalive_run(text: str) -> str:
    """The `run` value of the step `keepalive` in the keepalive job, read from the parsed workflow."""
    steps = yaml.safe_load(text)["jobs"]["keepalive"]["steps"]
    return next(step["run"] for step in steps if step.get("id") == "keepalive")


def _label(step: Mapping[str, Any]) -> object:
    return step.get("id") or step.get("name") or step.get("uses") or step.get("run")


def check_workflow(file_name: str, text: str) -> list[str]:
    """What is wrong with one workflow file's text: unfixed outside actions first, then shell values."""
    unfixed = [
        f"{file_name}: step {_label(step)} uses {step['uses']} without a full commit identifier and its tag"
        for step, line in uses_lines(text)
        if not step["uses"].startswith("./") and not _is_fixed(step["uses"], line)
    ]
    shell_values = [
        f"{file_name}: step {_label(step)} puts a workflow value inside its shell command"
        for step in _steps(yaml.safe_load(text))
        if isinstance(step.get("run"), str) and "${{" in step["run"]
    ]
    return unfixed + shell_values


def _can_write(job: Mapping[str, Any]) -> bool:
    permissions = job.get("permissions")
    if isinstance(permissions, str):
        return permissions == "write-all"
    return isinstance(permissions, Mapping) and permissions.get("contents") == "write"


def _may_restore_cache(step: Mapping[str, Any]) -> bool:
    uses = step.get("uses")
    if not isinstance(uses, str):
        return False
    settings = step.get("with") or {}
    if uses.startswith("astral-sh/setup-uv@"):
        return settings.get("enable-cache") is not False
    if uses.startswith("actions/setup-"):
        return "cache" in settings
    return uses.startswith("actions/cache")


def cache_restores(workflow: Mapping[str, Any]) -> list[str]:
    """The steps of jobs that hold `contents: write` that may restore an Actions cache (INV-02).

    The untrusted build can write cache entries on the same branch, so a write job must restore none:
    an `actions/cache` step, a `cache` setting on a `actions/setup-*` step, or a `setup-uv` that does not
    say `enable-cache: false` is reported as `<job>: step <key> may restore an Actions cache`.
    """
    return [
        f"{name}: step {step_key(step)} may restore an Actions cache"
        for name, job in workflow["jobs"].items()
        if _can_write(job)
        for step in job.get("steps", [])
        if _may_restore_cache(step)
    ]


@dataclass
class JobResult:
    """How one job ended: `success`, `failure` or `skipped`, and each of its steps the same way."""

    status: str
    steps: dict[str, str] = field(default_factory=dict)


@dataclass
class RunResult:
    """How a simulated run ended."""

    conclusion: str
    jobs: dict[str, JobResult]

    def ran_steps(self) -> list[tuple[str, str]]:
        """Every (job, step) that ran, whether it then succeeded or failed."""
        return [
            (job, key)
            for job, result in self.jobs.items()
            for key, status in result.steps.items()
            if status != "skipped"
        ]

    def step_status(self, job: str, key: str) -> str:
        """The status of one step of `job`, or "skipped" when the whole job was skipped."""
        if self.jobs[job].status == "skipped":
            return "skipped"
        return self.jobs[job].steps[key]


def _terms(expression: object) -> list[str]:
    if not isinstance(expression, str):
        raise ValueError(f"unsupported `if` (not a string): {expression!r}")
    text = expression.strip()
    wrapped = _WRAPPED.match(text)
    if wrapped:
        text = wrapped.group(1).strip()
    terms = [term.strip() for term in text.split("&&")]
    for term in terms:
        if term not in _STATUS_FUNCTIONS and not _OUTPUT_TEST.match(term):
            raise ValueError(f"unsupported `if` term {term!r} in {expression!r}")
    return terms


def _holds(
    expression: object,
    *,
    succeeded: bool,
    failed: bool,
    job_outputs: Mapping[str, Mapping[str, str]],
    step_outputs: Mapping[str, Mapping[str, str]],
    known_needs: Collection[str],
    known_steps: Collection[str],
) -> bool:
    terms = _terms(expression)
    if not any(term in _STATUS_FUNCTIONS for term in terms):
        terms.append("success()")
    for term in terms:
        if term == "success()":
            held = succeeded
        elif term == "always()":
            held = True
        elif term == "failure()":
            held = failed
        else:
            match = _OUTPUT_TEST.match(term)
            assert match is not None
            kind, name, output = match.groups()
            if kind == "needs":
                if name not in known_needs:
                    raise ValueError(f"`if` reads needs.{name}, which the job does not need")
                held = job_outputs.get(name, {}).get(output) == "true"
            else:
                if name not in known_steps:
                    raise ValueError(f"`if` reads steps.{name}, which is not a step of the job")
                held = step_outputs.get(name, {}).get(output) == "true"
        if not held:
            return False
    return True


def _needs(job: Mapping[str, Any]) -> list[str]:
    needs = job.get("needs", [])
    return [needs] if isinstance(needs, str) else list(needs)


def _job_order(jobs: Mapping[str, Any]) -> list[str]:
    order: list[str] = []
    while len(order) < len(jobs):
        waiting = [name for name in jobs if name not in order]
        ready = [name for name in waiting if all(need in order for need in _needs(jobs[name]))]
        if not ready:
            raise ValueError(f"the jobs {waiting} need each other or a job that does not exist")
        order.append(ready[0])
    return order


def _run_steps(
    steps: list[dict[str, Any]],
    *,
    failing_steps: Collection[str],
    step_outputs: Mapping[str, Mapping[str, str]],
) -> tuple[dict[str, str], bool]:
    results: dict[str, str] = {}
    known_steps = [step_key(step) for step in steps]
    failed = False
    for step in steps:
        key = step_key(step)
        runs = _holds(
            step.get("if", "success()"),
            succeeded=not failed,
            failed=failed,
            job_outputs={},
            step_outputs=step_outputs,
            known_needs=[],
            known_steps=known_steps,
        )
        if not runs:
            results[key] = "skipped"
        elif key in failing_steps and not step.get("continue-on-error", False):
            results[key] = "failure"
            failed = True
        else:
            results[key] = "success"
    return results, failed


def simulate(
    workflow: Mapping[str, Any],
    *,
    event: str,
    job_outputs: Mapping[str, Mapping[str, str]] | None = None,
    failing_steps: Collection[str] = (),
    step_outputs: Mapping[str, Mapping[str, str]] | None = None,
) -> RunResult:
    """Replay one run of `workflow` started by `event`; see the module notes for the rules."""
    if event not in triggers(workflow):
        raise ValueError(f"the workflow is not triggered by {event!r}")
    outputs = job_outputs or {}
    jobs: Mapping[str, Any] = workflow["jobs"]
    results: dict[str, JobResult] = {}
    for name in _job_order(jobs):
        job = jobs[name]
        needs = _needs(job)
        runs = _holds(
            job.get("if", "success()"),
            succeeded=all(results[need].status == "success" for need in needs),
            failed=any(results[need].status == "failure" for need in needs),
            job_outputs=outputs,
            step_outputs={},
            known_needs=needs,
            known_steps=[],
        )
        if not runs:
            results[name] = JobResult(status="skipped")
            continue
        step_results, failed = _run_steps(
            job.get("steps", []),
            failing_steps=failing_steps,
            step_outputs=step_outputs or {},
        )
        results[name] = JobResult(status="failure" if failed else "success", steps=step_results)
    failed_run = any(result.status == "failure" for result in results.values())
    return RunResult(conclusion="failure" if failed_run else "success", jobs=results)
