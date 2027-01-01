"""Refresh on demand: each publish to Vercel carries the function behind pull down to refresh (ADR-0013)."""

from __future__ import annotations

import json
from pathlib import Path

from refresh_workflow import REPO_ROOT, load_workflow
from slice041_scaffolding import VERCEL_JOB, VERCEL_STEP, make_site, run_bundle, run_prepare
from test_slice004_scenarios import steps_of

HANDLER = ".github/vercel/refresh-handler.cjs"
STORED_VALUES = ("FEED_PASSCODE_HASH", "FEED_GITHUB_TOKEN")


def test_the_deployment_holds_the_refresh_function_beside_the_relay(tmp_path: Path) -> None:
    out = tmp_path / "vercel"
    assert run_prepare(make_site(tmp_path / "site"), out).returncode == 0
    assert run_bundle(out, tmp_path).returncode == 0

    bundled = run_bundle(out, tmp_path, "refresh")

    assert (bundled.returncode, bundled.stderr) == (0, "")
    functions = out / ".vercel" / "output" / "functions" / "api"
    assert sorted(path.name for path in functions.iterdir()) == ["refresh.func", "relay.func"]
    assert (functions / "refresh.func" / ".vc-config.json").is_file()
    assert HANDLER in bundled.calls[0]


def test_the_stored_values_are_read_only_when_the_function_runs() -> None:
    """The workflow and the publishing script never see the two values; only the handler names them."""
    handler = (REPO_ROOT / HANDLER).read_text(encoding="utf-8")
    script = (REPO_ROOT / ".github/scripts/vercel-publish.sh").read_text(encoding="utf-8")
    workflow = load_workflow("refresh.yml")
    for value in STORED_VALUES:
        assert f"process.env.{value}" in handler
        assert value not in script
        assert value not in json.dumps(workflow)

    steps = steps_of(workflow, VERCEL_JOB)
    order = list(steps)
    assert order.index("prepare-vercel") < order.index("bundle-refresh-vercel") < order.index(VERCEL_STEP)
    assert "VERCEL_TOKEN" not in json.dumps(steps["bundle-refresh-vercel"])
