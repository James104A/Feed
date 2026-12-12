"""The decision matrix of SLICE-041: rules R1 to R7, 16 cases, built from `fixtures/slice041_matrix_cases.json`,
a copy of the cell's `matrix-cases.json` (ADR-0004).

Requirements traced here: FR-01, FR-02, FR-03, FR-04, FR-05, FR-06, FR-07, FR-08, FR-09, FR-10 and
INV-01, INV-02, INV-03, INV-04, INV-05, INV-06.

Each case is turned into two replays: `refresh.yml` through `simulate` (the steps `save-memory`, `deploy`
and `vercel-deploy` fail when the case says so) and, for the key and tool conditions, a real run of
`vercel-publish.sh deploy` against a stand-in tool. Nothing here needs Vercel, GitHub or the network.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest

from refresh_workflow import RunResult, load_workflow, simulate
from slice041_scaffolding import (
    HOSTING_CONFIG,
    NOT_STORED_WARNING,
    VERCEL_JOB,
    VERCEL_KEY,
    VERCEL_PROJECT,
    VERCEL_STEP,
    VERCEL_TEAM,
    PublishRun,
    files_under,
    make_site,
    run_deploy,
    run_prepare,
)

MATRIX_FILE = Path(__file__).parent / "fixtures" / "slice041_matrix_cases.json"
FAILED_LINE = "vercel-publish.sh: the Vercel publish failed; the last Vercel deployment stays in place"
LIMIT_LINE = "Publishing to Vercel; it is stopped after 600 seconds."  # INV-05, FR-06: the bound is announced
TOOL = "vercel@66.6.0"  # INV-04: one exact release


@dataclass(frozen=True)
class Case:
    id: str
    rule: str
    memory_saved: bool
    pages_succeeds: bool
    key_stored: bool
    vercel_succeeds: bool
    outcome: str
    message: str
    effects: str


def load_cases() -> list[Case]:
    """Every case of the saved copy of `matrix-cases.json`, as written there."""
    raw: list[dict[str, Any]] = json.loads(MATRIX_FILE.read_text(encoding="utf-8"))
    return [
        Case(
            id=row["id"],
            rule=row["rule"],
            memory_saved=row["conditions"]["Memory saved"] == "Yes",
            pages_succeeds=row["conditions"]["Pages publish succeeds"] == "Yes",
            key_stored=row["conditions"]["Vercel key stored"] == "Yes",
            vercel_succeeds=row["conditions"]["Vercel publish succeeds"] == "Yes",
            outcome=row["expected_outcome"],
            message=row["message"],
            effects=row["side_effects"],
        )
        for row in raw
    ]


CASES = load_cases()


def test_the_matrix_file_holds_the_16_cases_of_rules_r1_to_r7() -> None:
    """FR-01 to FR-10, INV-01 to INV-06: 8, 2, 2, 1, 1, 1 and 1 cases, none repeated."""
    counts: dict[str, int] = {}
    for case in CASES:
        counts[case.rule] = counts.get(case.rule, 0) + 1
    assert counts == {"R1": 8, "R2": 2, "R3": 2, "R4": 1, "R5": 1, "R6": 1, "R7": 1}
    assert len({case.id for case in CASES}) == 16
    assert len({(c.memory_saved, c.pages_succeeds, c.key_stored, c.vercel_succeeds) for c in CASES}) == 16


@dataclass(frozen=True)
class Observed:
    run: RunResult
    publish: PublishRun | None
    out_before: dict[str, bytes]
    out_after: dict[str, bytes]
    prepared: dict[str, bytes] | None = None
    site: dict[str, bytes] | None = None


def replay(case: Case, tmp_path: Path) -> Observed:
    """The one small function that turns a case into calls of the code under test."""
    failing = {
        step
        for step, fails in (
            ("save-memory", not case.memory_saved),
            ("deploy", not case.pages_succeeds),
            (VERCEL_STEP, case.key_stored and not case.vercel_succeeds),
        )
        if fails
    }
    run = simulate(
        load_workflow("refresh.yml"),
        event="schedule",
        job_outputs={"guard": {"due": "true"}},
        failing_steps=failing,
    )
    out = tmp_path / "vercel"
    if not case.memory_saved:  # the Vercel job is skipped, so the script never runs
        return Observed(run, None, {}, {})
    site_files = prepared = None
    if case.rule == "R4":  # FR-09, FR-10, INV-06: the site handed to Vercel is the built site
        site = make_site(tmp_path / "site")
        site_files = files_under(site)
        assert run_prepare(site, out).returncode == 0, case.id
        prepared = files_under(out / ".vercel" / "output" / "static")
    out.mkdir(parents=True, exist_ok=True)
    before = files_under(out)
    publish = run_deploy(
        out,
        tmp_path,
        token=VERCEL_KEY if case.key_stored else None,
        tool="succeeds" if case.vercel_succeeds else "refuses",
    )
    return Observed(run, publish, before, files_under(out), prepared, site_files)


def check_workflow_side(case: Case, seen: Observed) -> None:
    run = seen.run
    publish, vercel = run.jobs["publish"], run.jobs[VERCEL_JOB]
    failed = (
        (not case.memory_saved) or (not case.pages_succeeds) or (case.key_stored and not case.vercel_succeeds)
    )
    assert run.conclusion == ("failure" if failed else "success"), case.id  # FR-05, FR-07, FR-08
    assert ("refresh recorded as failed" in case.effects.lower()) == failed, case.id
    if not case.memory_saved:  # R1, FR-08, INV-03: nothing uploaded or published, either address
        assert run.step_status("save", "save-memory") == "failure", case.id
        assert publish.status == vercel.status == "skipped", case.id
        assert all(job not in ("publish", VERCEL_JOB) for job, _ in run.ran_steps()), case.id
        return
    ran = run.ran_steps()
    assert ran.index(("save", "save-memory")) < ran.index(("publish", "deploy")), case.id  # INV-03, FR-02
    assert ran.index(("save", "save-memory")) < ran.index((VERCEL_JOB, VERCEL_STEP)), case.id  # INV-03, FR-01
    assert run.step_status("save", "save-memory") == "success", case.id
    assert run.step_status("publish", "deploy") == ("success" if case.pages_succeeds else "failure"), (
        case.id
    )  # FR-02, FR-07
    vercel_ok = not case.key_stored or case.vercel_succeeds
    assert run.step_status(VERCEL_JOB, VERCEL_STEP) == ("success" if vercel_ok else "failure"), (
        case.id
    )  # FR-01, FR-05


def check_publish_side(case: Case, seen: Observed) -> None:
    if case.memory_saved is False:
        assert seen.publish is None, case.id
        return
    publish = seen.publish
    assert publish is not None, case.id
    assert VERCEL_KEY not in publish.stdout + publish.stderr, case.id  # INV-01: the key is never printed
    if not case.key_stored:  # FR-04: skipped with the exact warning, no tool, nothing changed, not failed
        assert case.message == NOT_STORED_WARNING, case.id
        assert (publish.returncode, publish.stdout, publish.stderr) == (
            0,
            f"::warning::{case.message}\n",
            "",
        ), case.id
        assert publish.calls == [], case.id
        assert seen.out_after == seen.out_before, case.id
        return
    assert case.message == "", case.id
    assert LIMIT_LINE in publish.stdout.splitlines(), case.id  # INV-05
    link, deploy = [TOOL, "link"], [TOOL, "deploy", "--prebuilt", "--prod"]
    if case.vercel_succeeds:  # FR-01, FR-03, INV-04
        assert (publish.returncode, publish.stderr) == (0, ""), case.id
        assert [call[1:3] for call in publish.calls] == [link, deploy[:2]], case.id
        assert publish.calls[0] == [
            "--yes", TOOL, "link", "--yes", "--project", VERCEL_PROJECT,
            "--scope", VERCEL_TEAM, "--token", VERCEL_KEY,
        ], case.id  # fmt: skip
        assert publish.calls[1] == [
            "--yes", TOOL, "deploy", "--prebuilt", "--prod", "--yes",
            "--scope", VERCEL_TEAM, "--token", VERCEL_KEY,
        ], case.id  # fmt: skip
    else:  # FR-05: refused, the refresh fails, no deployment went through
        assert (publish.returncode, publish.stderr) == (1, FAILED_LINE + "\n"), case.id
        assert all("deploy" not in call for call in publish.calls), case.id
        assert seen.out_after == seen.out_before, case.id


def check_site_side(case: Case, seen: Observed) -> None:
    if case.rule != "R4":
        return
    assert seen.prepared == seen.site and seen.site, case.id  # FR-09, INV-06: exactly the built site's files
    config = json.loads(HOSTING_CONFIG.read_text(encoding="utf-8"))
    cached = {
        route["src"]: route["headers"]["Cache-Control"] for route in config["routes"] if "headers" in route
    }
    assert cached == {r"^/sw\.js$": "no-cache", r"^/data/feed\.json$": "no-cache"}, case.id  # FR-10


@pytest.mark.parametrize("case", CASES, ids=[case.id for case in CASES])
def test_the_decision_matrix(case: Case, tmp_path: Path) -> None:
    """FR-01 to FR-10, INV-01 to INV-06: one case of rules R1 to R7, replayed."""
    seen = replay(case, tmp_path)
    check_workflow_side(case, seen)
    check_publish_side(case, seen)
    check_site_side(case, seen)
