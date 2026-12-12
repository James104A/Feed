"""Scenario AC-24 of SLICE-039, second part: the relay is in what Vercel is sent, as a function.

`vercel deploy --prebuilt` sends only `.vercel/output`, so the relay must be a function inside it, at
`functions/api/relay.func`, which Vercel serves at "/api/relay". The publishing script bundles it with one
pinned release of the bundler; here the bundler is a stand-in `npx` (`slice041_scaffolding.run_bundle`), so
nothing reaches a network (ADR-0004).
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from refresh_workflow import REPO_ROOT, load_workflow
from slice041_scaffolding import VERCEL_JOB, VERCEL_STEP, files_under, make_site, run_bundle, run_prepare
from test_slice004_scenarios import steps_of

HANDLER = ".github/vercel/relay-handler.cjs"
BUNDLE_STEP = "bundle-relay-vercel"
VALUE_FLAGS = ("--env", "-e", "--build-env", "-b", "--define", "--banner", "--footer")  # hand a value on


def test_ac24_fr20_the_deployment_holds_the_relay_as_a_function_at_api_relay(tmp_path: Path) -> None:
    """AC-24 (FR-20, INV-08): the prebuilt output holds `functions/api/relay.func` with the bundled relay and
    the settings of a Node function with a 20-second allowance, next to the site's static files.
    """
    site = make_site(tmp_path / "site")
    out = tmp_path / "vercel"
    assert run_prepare(site, out).returncode == 0

    bundled = run_bundle(out, tmp_path)

    assert (bundled.returncode, bundled.stderr) == (0, "")
    function = out / ".vercel" / "output" / "functions" / "api" / "relay.func"
    assert (function / "index.js").is_file(), "the deployment holds no relay function"  # FR-20
    settings = json.loads((function / ".vc-config.json").read_text(encoding="utf-8"))
    assert settings == {
        "runtime": "nodejs22.x",
        "handler": "index.js",
        "launcherType": "Nodejs",
        "shouldAddHelpers": False,
        "maxDuration": 20,
    }
    vercel_json = json.loads((REPO_ROOT / "vercel.json").read_text(encoding="utf-8"))
    assert settings["maxDuration"] == vercel_json["functions"]["api/relay.ts"]["maxDuration"]
    static = files_under(out / ".vercel" / "output" / "static")
    assert static == files_under(site)  # the site is still the whole of the static files


def test_ac24_inv08_the_bundler_is_one_pinned_release_and_the_relay_is_given_no_value(tmp_path: Path) -> None:
    """AC-24 (FR-20, INV-08): one bundler call, one exact release, from the handler to the function's file,
    with nothing handed in; the handler reads no stored value; the vercel job bundles before the key's step.
    """
    site = make_site(tmp_path / "site")
    out = tmp_path / "vercel"
    assert run_prepare(site, out).returncode == 0

    bundled = run_bundle(out, tmp_path)

    assert len(bundled.calls) == 1, bundled.calls
    call = bundled.calls[0]
    assert re.fullmatch(r"esbuild@\d+\.\d+\.\d+", call[1]), call  # one exact release, as for the Vercel tool
    outfile = out / ".vercel" / "output" / "functions" / "api" / "relay.func" / "index.js"
    assert HANDLER in call and "--bundle" in call and f"--outfile={outfile}" in call, call
    assert not set(call) & set(VALUE_FLAGS), call  # INV-08: no value goes into the function
    assert not [argument for argument in call if argument.startswith(("--define:", "--env="))], call

    handler = (REPO_ROOT / HANDLER).read_text(encoding="utf-8")
    assert "api/relay" in handler  # it serves the relay's own entry
    assert not re.search(r"process\.env|import\.meta\.env|Deno\.env", handler)  # INV-08

    steps = steps_of(load_workflow("refresh.yml"), VERCEL_JOB)
    order = list(steps)
    assert order.index("prepare-vercel") < order.index(BUNDLE_STEP) < order.index(VERCEL_STEP)  # FR-20
    assert "vercel-publish.sh bundle-relay" in str(steps[BUNDLE_STEP]["run"])
    assert "VERCEL_TOKEN" not in json.dumps(steps[BUNDLE_STEP])  # the key reaches the last step alone


def test_ac24_fr20_the_bundle_step_refuses_an_output_the_site_was_not_prepared_in(tmp_path: Path) -> None:
    """AC-24 (FR-20): with no prepared output the script says so, calls no tool and leaves nothing behind."""
    out = tmp_path / "vercel"

    bundled = run_bundle(out, tmp_path)

    assert bundled.returncode == 1
    assert bundled.stderr.startswith("vercel-publish.sh: ")
    assert bundled.calls == []
    assert not out.exists()
