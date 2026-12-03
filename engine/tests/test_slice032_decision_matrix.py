"""The decision matrix of SLICE-032: all 512 cases, replayed against the real workflow and scripts (ADR-0004).

The cases are made here by expanding the spec's ten rule rows, each "-" over Yes and No; the expected
outcome and side effects of a rule are copied from `decision_matrix.cases` in the slice spec. A "-" column
cannot change what a rule does, so each rule is observed once, in a module-scoped fixture, and every one of
its cases is checked against that observation. Nothing here needs GitHub, the network or a secret.
"""

from __future__ import annotations

import base64
import contextlib
import io
import itertools
import re
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import pytest

from feed_engine.cli import main
from git_host_stand_in import GitHostStandIn
from git_sandbox import Sandbox, make_sandbox
from refresh_workflow import RunResult, load_workflow
from test_slice032_check_state import LIMIT, STATE_SCHEMA
from test_slice032_scenarios import run_that_fails
from test_slice032_sign_in import EXISTING_SIGN_IN, SEEDED, TOKEN, write_state

ANY = "-"
BOTH = ("Yes", "No")
REFRESH = "Refresh"
SIGN_IN = "Sign in to the code host"

NOT_SINGLE_OUTCOME = (
    'Save refused with "The working memory to save must be the single file state/items.json; '
    'nothing was saved."; last published feed stays; nothing uploaded or published'
)
TOO_LARGE_OUTCOME = (
    'Save refused with "The working memory to save is larger than 5000000 bytes; nothing was saved."; '
    "last published feed stays; nothing uploaded or published"
)
MISMATCH_OUTCOME = (
    'Save refused with "The working memory to save does not match its contract; nothing was saved."; '
    "last published feed stays; nothing uploaded or published"
)
REFUSED_OUTCOME = f'Refused with "{EXISTING_SIGN_IN}"'

# Per rule: Step, Build succeeds, single state file, within 5,000,000 bytes, matches its contract, Save
# succeeds, Publish succeeds, Token given, Checkout already signed in; then the outcome and side effects.
RULES: dict[str, tuple[tuple[str, ...], str, str]] = {
    "R1": (
        (REFRESH, "No", ANY, ANY, ANY, ANY, ANY, ANY, ANY),
        "Last published feed stays; working memory not saved; nothing uploaded or published",
        "Refresh recorded as failed",
    ),
    "R2": (
        (REFRESH, "Yes", "No", ANY, ANY, ANY, ANY, ANY, ANY),
        NOT_SINGLE_OUTCOME,
        "Refresh recorded as failed",
    ),
    "R3": (
        (REFRESH, "Yes", "Yes", "No", ANY, ANY, ANY, ANY, ANY),
        TOO_LARGE_OUTCOME,
        "Refresh recorded as failed",
    ),
    "R4": (
        (REFRESH, "Yes", "Yes", "Yes", "No", ANY, ANY, ANY, ANY),
        MISMATCH_OUTCOME,
        "Refresh recorded as failed",
    ),
    "R5": (
        (REFRESH, "Yes", "Yes", "Yes", "Yes", "No", ANY, ANY, ANY),
        "Last published feed stays; nothing uploaded or published",
        "Refresh recorded as failed",
    ),
    "R6": (
        (REFRESH, "Yes", "Yes", "Yes", "Yes", "Yes", "No", ANY, ANY),
        "Last published feed stays",
        "Working memory saved to the data history; refresh recorded as failed",
    ),
    "R7": (
        (REFRESH, "Yes", "Yes", "Yes", "Yes", "Yes", "Yes", ANY, ANY),
        "New feed and page published",
        "Working memory saved to the data history before the site is uploaded",
    ),
    "R8": (
        (SIGN_IN, ANY, ANY, ANY, ANY, ANY, ANY, "No", ANY),
        "The fetch or push goes ahead with no sign-in of the script's own",
        "Whatever the command fetches or pushes",
    ),
    "R9": (
        (SIGN_IN, ANY, ANY, ANY, ANY, ANY, ANY, "Yes", "Yes"),
        REFUSED_OUTCOME,
        "None",
    ),
    "R10": (
        (SIGN_IN, ANY, ANY, ANY, ANY, ANY, ANY, "Yes", "No"),
        "The fetch or push goes ahead with exactly one sign-in, made with the given token",
        "Whatever the command fetches or pushes",
    ),
}
EXPECTED_TOTALS = {
    "R1": 128,
    "R2": 64,
    "R3": 32,
    "R4": 16,
    "R5": 8,
    "R6": 4,
    "R7": 4,
    "R8": 128,
    "R9": 64,
    "R10": 64,
}


@dataclass(frozen=True)
class Case:
    id: str
    rule: str
    conditions: tuple[str, ...]
    outcome: str
    effects: str


def expand(rule: str, row: tuple[str, ...], outcome: str, effects: str) -> list[Case]:
    """Every case of a rule row: each "-" column takes both Yes and No."""
    choices = [BOTH if value == ANY else (value,) for value in row]
    return [
        Case(f"{rule}-{number}", rule, conditions, outcome, effects)
        for number, conditions in enumerate(itertools.product(*choices), start=1)
    ]


CASES = [
    case for rule, (row, outcome, effects) in RULES.items() for case in expand(rule, row, outcome, effects)
]


def test_the_ten_rules_expand_to_512_distinct_cases() -> None:
    """FR-01 to FR-13, INV-01 to INV-05: 128, 64, 32, 16, 8, 4, 4, 128, 64 and 64 cases, none repeated."""
    assert Counter(case.rule for case in CASES) == EXPECTED_TOTALS
    assert len(CASES) == 512
    assert len({case.conditions for case in CASES}) == 512


@dataclass(frozen=True)
class Refusal:
    code: int
    stdout: str
    stderr: str
    out_written: bool


@dataclass(frozen=True)
class GitRun:
    returncode: int
    stderr: str
    requests: list[list[str]]
    refs_unchanged: bool


@dataclass(frozen=True)
class Observed:
    runs: list[RunResult]
    refusal: Refusal | None = None
    git: GitRun | None = None


def check_memory(folder: Path, out: Path) -> Refusal:
    """Run the real `feed-engine check-state` on `folder`, keeping its output."""
    stdout, stderr = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        code = main(
            ["check-state", "--artifact", str(folder), "--schema", str(STATE_SCHEMA), "--out", str(out)]
        )
    return Refusal(code, stdout.getvalue(), stderr.getvalue(), out.exists())


def single_file(folder: Path, content: bytes) -> Path:
    folder.mkdir()
    (folder / "items.json").write_bytes(content)
    return folder


def not_single_artifact(folder: Path) -> Path:
    """The artifact of AC-05: the state file and a second file, `hooks/pre-push`."""
    single_file(folder, b"{}")
    (folder / "hooks").mkdir()
    (folder / "hooks" / "pre-push").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    return folder


def git_run(sandbox: Sandbox, host: GitHostStandIn, env: dict[str, str], refs_before: str) -> GitRun:
    """Run `save-state` in the sandbox with `env` and keep what the stand-in host saw."""
    result = sandbox.run_script("save-state", env=env)
    return GitRun(
        result.returncode,
        result.stderr,
        [request.authorization for request in host.requests],
        sandbox.origin_refs() == refs_before,
    )


@pytest.fixture(scope="module")
def observed(tmp_path_factory: pytest.TempPathFactory) -> Iterator[dict[str, Observed]]:
    """Observe each rule once: the simulated runs, the real memory check and the real git work."""
    workflow = load_workflow("refresh.yml")
    root = tmp_path_factory.mktemp("matrix")
    with contextlib.ExitStack() as stack:

        def open_host(name: str, *, require_sign_in: bool) -> tuple[Sandbox, GitHostStandIn]:
            folder = root / name
            folder.mkdir()
            sandbox = make_sandbox(folder)
            write_state(sandbox.work, SEEDED)
            host = GitHostStandIn(sandbox, require_sign_in=require_sign_in)
            host.start()
            stack.callback(host.stop)
            sandbox.git("remote", "set-url", "origin", host.url)
            return sandbox, host

        refusing = run_that_fails(workflow, "check-memory")
        results = {
            "R1": Observed([run_that_fails(workflow, "build-feed"), run_that_fails(workflow, "build-page")]),
            "R2": Observed(
                [refusing], check_memory(not_single_artifact(root / "r2"), root / "r2-out" / "items.json")
            ),
            "R3": Observed(
                [refusing],
                check_memory(single_file(root / "r3", b" " * (LIMIT + 1)), root / "r3-out" / "items.json"),
            ),
            "R4": Observed(
                [refusing],
                check_memory(
                    single_file(root / "r4", b'{"version": 1, "items": {}}'), root / "r4-out" / "items.json"
                ),
            ),
            "R5": Observed([run_that_fails(workflow, "save-memory")]),
            "R6": Observed([run_that_fails(workflow, "upload"), run_that_fails(workflow, "deploy")]),
            "R7": Observed([run_that_fails(workflow)]),
        }

        sandbox, host = open_host("r8", require_sign_in=False)
        results["R8"] = Observed([], git=git_run(sandbox, host, {}, sandbox.origin_refs()))

        sandbox, host = open_host("r9", require_sign_in=False)
        sandbox.git(
            "config", f"http.{host.url.removesuffix('origin.git')}.extraheader", "AUTHORIZATION: basic abc"
        )
        results["R9"] = Observed(
            [], git=git_run(sandbox, host, {"REFRESH_GIT_TOKEN": TOKEN}, sandbox.origin_refs())
        )

        sandbox, host = open_host("r10", require_sign_in=True)
        results["R10"] = Observed(
            [], git=git_run(sandbox, host, {"REFRESH_GIT_TOKEN": TOKEN}, sandbox.origin_refs())
        )
        yield results


def check_refresh_case(case: Case, seen: Observed) -> None:
    said = f"{case.outcome}; {case.effects}".lower()
    for run in seen.runs:
        if "last published feed stays" in said:
            assert run.step_status("publish", "deploy") != "success", case.id
        if "nothing uploaded or published" in said:
            assert run.jobs["publish"].status == "skipped", case.id
        if "working memory not saved" in said:
            assert run.step_status("save", "save-memory") == "skipped", case.id
        if "working memory saved to the data history" in said:
            assert run.step_status("save", "save-memory") == "success", case.id
        if "refresh recorded as failed" in said:
            assert run.conclusion == "failure", case.id
        if "before the site is uploaded" in said:
            ran = run.ran_steps()
            assert ran.index(("save", "save-memory")) < ran.index(("publish", "upload")), case.id
        if case.outcome == "New feed and page published":
            assert run.conclusion == "success", case.id
            assert run.step_status("publish", "deploy") == "success", case.id
    quoted = re.findall(r'"([^"]+)"', case.outcome)
    if seen.refusal is not None:
        assert quoted, case.id
        assert (seen.refusal.code, seen.refusal.stdout) == (1, ""), case.id
        assert seen.refusal.stderr == quoted[0] + "\n", case.id
        assert not seen.refusal.out_written, case.id


def check_sign_in_case(case: Case, seen: Observed) -> None:
    assert seen.git is not None
    expected = "Basic " + base64.b64encode(f"x-access-token:{TOKEN}".encode()).decode()
    if case.outcome.startswith("Refused"):
        assert seen.git.returncode != 0, case.id
        assert seen.git.stderr == re.findall(r'"([^"]+)"', case.outcome)[0] + "\n", case.id
        assert seen.git.requests == [], case.id
        assert seen.git.refs_unchanged, case.id
        return
    assert seen.git.returncode == 0, case.id
    assert seen.git.requests, case.id
    if "no sign-in of the script's own" in case.outcome:
        assert all(sign_ins == [] for sign_ins in seen.git.requests), case.id
    if "exactly one sign-in" in case.outcome:
        assert all(sign_ins == [expected] for sign_ins in seen.git.requests), case.id


@pytest.mark.parametrize("case", CASES, ids=[case.id for case in CASES])
def test_the_decision_matrix(case: Case, observed: dict[str, Observed]) -> None:
    """FR-01 to FR-13, INV-01 to INV-05: one case of the matrix, against the observation of its rule."""
    seen = observed[case.rule]
    if case.conditions[0] == REFRESH:
        check_refresh_case(case, seen)
    else:
        check_sign_in_case(case, seen)
