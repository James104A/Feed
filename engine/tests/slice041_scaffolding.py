"""Shared test scaffolding of SLICE-041 (the Vercel publish), written by the decision-matrix task.

Everything here is offline (ADR-0004): the Vercel publishing tool is a stand-in `npx` placed first on `PATH`
that records its arguments and succeeds, refuses or never finishes. It never reaches Vercel.
"""

from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from refresh_workflow import REPO_ROOT

VERCEL_KEY = "test-vercel-key"
NOT_STORED_WARNING = "VERCEL_TOKEN is not stored, so Feed was not published to Vercel."
VERCEL_JOB = "vercel"
VERCEL_STEP = "vercel-deploy"
VERCEL_TEAM = "team_IiHPx8FWi4wy400UqhHiVJaI"
VERCEL_PROJECT = "feed"
TOOL = "vercel@66.6.0"  # INV-04: one exact release
FAILED_LINE = "vercel-publish.sh: the Vercel publish failed; the last Vercel deployment stays in place"
SCRIPT = REPO_ROOT / ".github" / "scripts" / "vercel-publish.sh"
HOSTING_CONFIG = REPO_ROOT / ".github" / "vercel" / "config.json"

_END_OF_CALL = "--end-of-call--"
_STAND_IN = f"""#!/usr/bin/env bash
{{ printf '%s\\n' "$@"; echo '{_END_OF_CALL}'; }} >> "$STAND_IN_CALLS"
for argument in "$@"; do  # a bundler writes the file named by --outfile=
  case "$argument" in
    --outfile=*)
      mkdir -p "$(dirname "${{argument#--outfile=}}")"
      echo "// stand-in bundle" > "${{argument#--outfile=}}" ;;
  esac
done
case "$STAND_IN_MODE" in
  succeeds) exit 0 ;;
  refuses) echo "Error: the token is not valid" >&2; exit 1 ;;
  never-finishes) exec sleep 3600 ;;
esac
exit 2
"""

SITE_FILES: dict[str, bytes] = {
    "index.html": b"<!doctype html><title>Feed</title>",
    "manifest.webmanifest": b'{"start_url": "./", "scope": "./", "display": "standalone"}',
    "icons/icon-192.png": b"\x89PNG icon 192",
    "sw.js": b"// service worker",
    "assets/index-abc123.js": b"console.log('feed');",
    "data/feed.json": b'{"items": []}',
}


@dataclass
class PublishRun:
    returncode: int
    stdout: str
    stderr: str
    calls: list[list[str]]  # the arguments the stand-in `npx` received, one list per call


def make_site(root: Path) -> Path:
    """A built site: index.html, manifest, an icon, sw.js, a hashed asset and data/feed.json."""
    for relative, content in SITE_FILES.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    return root


def files_under(root: Path) -> dict[str, bytes]:
    """Relative POSIX path -> content, for every file under `root`."""
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


def run_prepare(site: Path, out: Path) -> subprocess.CompletedProcess[str]:
    """Run `vercel-publish.sh prepare SITE OUT` from the root of the checkout."""
    return subprocess.run(  # noqa: S603
        ["bash", str(SCRIPT), "prepare", str(site), str(out)],  # noqa: S607
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )


def run_deploy(
    out: Path,
    tmp_path: Path,
    *,
    token: str | None,
    tool: Literal["succeeds", "refuses", "never-finishes"],
    limit_seconds: str | None = None,
) -> PublishRun:
    """Run `vercel-publish.sh deploy OUT` with a stand-in `npx` first on PATH; never the network."""
    out.mkdir(parents=True, exist_ok=True)
    env, calls_file = _stand_in_env(tmp_path, tool)
    if token is not None:
        env["VERCEL_TOKEN"] = token
    if limit_seconds is not None:
        env["VERCEL_PUBLISH_LIMIT_SECONDS"] = limit_seconds
    return _run_with_stand_in("deploy", out, env, calls_file)


def run_bundle(out: Path, tmp_path: Path, function: str = "relay") -> PublishRun:
    """Run `vercel-publish.sh bundle-FUNCTION OUT` with a stand-in `npx` that writes the bundle; no key."""
    env, calls_file = _stand_in_env(tmp_path, "succeeds")
    return _run_with_stand_in(f"bundle-{function}", out, env, calls_file)


def _stand_in_env(tmp_path: Path, tool: str) -> tuple[dict[str, str], Path]:
    """The environment of a script run with the stand-in `npx` first on PATH, and the file its calls go to."""
    bin_dir = tmp_path / "stand-in-bin"
    bin_dir.mkdir(exist_ok=True)
    npx = bin_dir / "npx"
    npx.write_text(_STAND_IN, encoding="utf-8")
    npx.chmod(0o755)
    calls_file = tmp_path / "stand-in-calls.txt"
    calls_file.write_text("", encoding="utf-8")
    env = {name: value for name, value in os.environ.items() if not name.startswith("VERCEL_")}
    env.update(
        PATH=f"{bin_dir}{os.pathsep}{env.get('PATH', '')}",
        STAND_IN_CALLS=str(calls_file),
        STAND_IN_MODE=tool,
        VERCEL_TEAM=VERCEL_TEAM,
        VERCEL_PROJECT=VERCEL_PROJECT,
    )
    return env, calls_file


def _run_with_stand_in(subcommand: str, out: Path, env: dict[str, str], calls_file: Path) -> PublishRun:
    """Run `vercel-publish.sh SUBCOMMAND OUT` from the root of the checkout and read the stand-in's calls."""
    done = subprocess.run(  # noqa: S603
        ["bash", str(SCRIPT), subcommand, str(out)],  # noqa: S607
        cwd=REPO_ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    calls: list[list[str]] = []
    current: list[str] = []
    for line in calls_file.read_text(encoding="utf-8").splitlines():
        if line == _END_OF_CALL:
            calls.append(current)
            current = []
        else:
            current.append(line)
    return PublishRun(done.returncode, done.stdout, done.stderr, calls)
