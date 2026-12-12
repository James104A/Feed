"""Scenario AC-24 of SLICE-039: each publish of the site carries the relay.

A workflow test in the style of the SLICE-030 and SLICE-041 ones: the refresh workflow is read with
`refresh_workflow.py`, the deployment is put together by the publishing script from a built site, and the
Vercel tool is a stand-in `npx` (`slice041_scaffolding.run_deploy`); nothing reaches Vercel or a network
(ADR-0004).
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from refresh_workflow import REPO_ROOT, load_workflow
from slice041_scaffolding import (
    VERCEL_JOB,
    VERCEL_KEY,
    VERCEL_PROJECT,
    VERCEL_STEP,
    VERCEL_TEAM,
    files_under,
    make_site,
    run_bundle,
    run_deploy,
    run_prepare,
)
from test_slice004_scenarios import steps_of

RELAY_FILES = ("api/relay.ts", "web/src/relay/relay.ts", "web/src/relay/relay-feeds.json")
VALUE_FLAGS = ("--env", "-e", "--build-env", "-b", "--meta", "-m")  # how the Vercel tool is given a value


def test_ac24_the_deployment_holds_the_site_and_the_relay_in_the_feed_project_with_no_stored_value(
    tmp_path: Path,
) -> None:
    """AC-24 (FR-20, INV-08): put together from a built site, the deployment holds the site's files and the
    relay as the function `functions/api/relay.func`, and nothing but `.vercel`; the publish
    goes to the one Vercel project "feed"; `vercel.json` gives `api/relay.ts` a 20-second time allowance; the
    relay reads no stored value and the publish hands it none.
    """
    site = make_site(tmp_path / "site")
    out = tmp_path / "vercel"

    prepared = run_prepare(site, out)  # FR-20

    assert (prepared.returncode, prepared.stderr) == (0, "")
    deployed = files_under(out)
    for relative, content in files_under(site).items():  # the site is still published
        assert content in [kept for path, kept in deployed.items() if path.endswith(f"/{relative}")], relative
    bundled = run_bundle(out, tmp_path)  # FR-20: the relay is published with it, at /api/relay
    assert (bundled.returncode, bundled.stderr) == (0, "")
    function = out / ".vercel" / "output" / "functions" / "api" / "relay.func"
    assert (function / "index.js").is_file(), "the deployment holds no relay function"
    assert (function / ".vc-config.json").is_file()
    assert sorted(path.name for path in out.iterdir()) == [".vercel"]  # nothing else is carried beside it
    assert json.loads((REPO_ROOT / "vercel.json").read_text(encoding="utf-8"))["functions"] == {
        "api/relay.ts": {"maxDuration": 20}
    }

    workflow = load_workflow("refresh.yml")  # FR-20: the one Vercel project "feed"
    step = steps_of(workflow, VERCEL_JOB)[VERCEL_STEP]
    assert (step["env"]["VERCEL_TEAM"], step["env"]["VERCEL_PROJECT"]) == (VERCEL_TEAM, VERCEL_PROJECT)
    published = run_deploy(out, tmp_path, token=VERCEL_KEY, tool="succeeds")
    assert (published.returncode, published.stderr) == (0, "")
    assert published.calls[0][:8] == [
        "--yes",
        published.calls[0][1],
        "link",
        "--yes",
        "--project",
        "feed",
        "--scope",
        VERCEL_TEAM,
    ]

    # INV-08: the relay is given no key, password or stored value of any kind.
    for call in published.calls:  # no value goes to the deployment through the tool's arguments
        assert not set(call) & set(VALUE_FLAGS), call
        assert not [argument for argument in call if argument.startswith(("--env=", "--build-env="))], call
    for relative in RELAY_FILES:
        text = (REPO_ROOT / relative).read_text(encoding="utf-8")
        assert not re.search(r"process\.env|import\.meta\.env|Deno\.env", text), relative
    holders = [
        (job_name, key)
        for job_name, job in workflow["jobs"].items()
        for key, each in steps_of(workflow, job_name).items()
        if "VERCEL_TOKEN" in json.dumps(each)
    ]
    assert holders == [(VERCEL_JOB, VERCEL_STEP)]  # the tool's own key still reaches only the last step
    assert VERCEL_KEY not in b"".join(deployed.values()).decode("utf-8", errors="replace")
