"""Scenario AC-09 of SLICE-041: the installed app works at the Vercel address.

`vercel-publish.sh prepare` turns the built site into Vercel's prebuilt output folder: the site's files
at the same paths under `.vercel/output/static` (FR-09, INV-06) and the hosting settings beside them
(FR-10). Nothing here reaches the network (ADR-0004).
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from slice041_scaffolding import HOSTING_CONFIG, files_under, make_site, run_prepare

NO_CACHE_PATHS = ["/sw.js", "/data/feed.json"]
OTHER_PATHS = [
    "/",
    "/index.html",
    "/manifest.webmanifest",
    "/icons/icon-192.png",
    "/assets/index-abc123.js",
    "/assets/sw.js",
    "/sw.js.map",
    "/data/feed.json.bak",
    "/data/other.json",
    "/sw.json",
]


def _prepared(tmp_path: Path) -> tuple[Path, Path, Path]:
    site = make_site(tmp_path / "site")
    out = tmp_path / "out"
    result = run_prepare(site, out)
    assert result.returncode == 0, result.stderr
    return site, out, out / ".vercel" / "output"


def _routes(config: dict[str, Any]) -> list[dict[str, Any]]:
    routes = config["routes"]
    assert isinstance(routes, list)
    return routes


def test_ac09_fr09_inv06_static_folder_is_exactly_the_site(tmp_path: Path) -> None:
    """AC-09, FR-09, INV-06: the files handed to Vercel are exactly the built site's, at the same paths."""
    site, out, output = _prepared(tmp_path)
    before = files_under(site)
    assert files_under(output / "static") == before
    # the page, the manifest, the icons and sw.js at the root of the address
    for path in ("index.html", "manifest.webmanifest", "icons/icon-192.png", "sw.js", "data/feed.json"):
        assert (output / "static" / path).read_bytes() == before[path]
    # nothing but the static folder and the hosting settings was added next to the site
    assert sorted(p.name for p in output.iterdir()) == ["config.json", "static"]
    assert sorted(p.name for p in out.iterdir()) == [".vercel", "api", "vercel.json", "web"]  # and the relay
    assert sorted(p.name for p in (out / ".vercel").iterdir()) == ["output"]


def test_ac09_inv06_site_is_not_changed_and_nested_and_hidden_files_are_kept(tmp_path: Path) -> None:
    """AC-09, INV-06: every file of the site is copied, hidden and deep ones too; the site is untouched."""
    site = make_site(tmp_path / "site")
    (site / "assets" / "deep" / "er").mkdir(parents=True)
    (site / "assets" / "deep" / "er" / "chunk-9f8e7d.js").write_bytes(b"export {};\n")
    (site / ".nojekyll").write_bytes(b"")
    before = files_under(site)
    out = tmp_path / "out"
    result = run_prepare(site, out)
    assert result.returncode == 0, result.stderr
    assert files_under(out / ".vercel" / "output" / "static") == before
    assert files_under(site) == before
    assert "assets/deep/er/chunk-9f8e7d.js" in before
    assert ".nojekyll" in before


def test_ac09_fr09_manifest_keeps_start_url_and_scope(tmp_path: Path) -> None:
    """AC-09, FR-09: the manifest's start_url and scope are still "./" at the Vercel address."""
    site, _out, output = _prepared(tmp_path)
    original = json.loads((site / "manifest.webmanifest").read_text(encoding="utf-8"))
    served = json.loads((output / "static" / "manifest.webmanifest").read_text(encoding="utf-8"))
    assert served["start_url"] == "./"
    assert served["scope"] == "./"
    assert served == original


def test_ac09_fr10_config_gives_no_cache_to_service_worker_and_feed_only(tmp_path: Path) -> None:
    """AC-09, FR-10: Cache-Control: no-cache for /sw.js and /data/feed.json, and for no other path."""
    _site, _out, output = _prepared(tmp_path)
    config = json.loads((output / "config.json").read_text(encoding="utf-8"))
    assert config["version"] == 3

    header_routes = [r for r in _routes(config) if "headers" in r]
    assert header_routes, "no route sets headers"
    for route in header_routes:
        assert route["headers"] == {"Cache-Control": "no-cache"}

    def no_cache(path: str) -> bool:
        return any(re.search(route["src"], path) for route in header_routes)

    for path in NO_CACHE_PATHS:
        assert no_cache(path), path
    for path in OTHER_PATHS:
        assert not no_cache(path), path
    # every file of the built site except those two is served without the instruction
    _site_files = files_under(_site)
    for rel in _site_files:
        assert no_cache("/" + rel) == (("/" + rel) in NO_CACHE_PATHS), rel


def test_ac09_fr10_config_has_no_rewrite_or_redirect_and_serves_files_as_they_are(tmp_path: Path) -> None:
    """AC-09, FR-10: no rewrite, no redirect; every other path is the file at that path."""
    _site, _out, output = _prepared(tmp_path)
    config = json.loads((output / "config.json").read_text(encoding="utf-8"))
    assert set(config) <= {"version", "routes"}
    for route in _routes(config):
        assert not ({"dest", "status", "redirect", "rewrite", "rewrites", "redirects"} & set(route)), route
        assert set(route) <= {"src", "headers", "continue", "handle"}, route
        if "headers" in route:
            assert route.get("continue") is True, route
        else:
            assert route == {"handle": "filesystem"}, route
    assert "redirects" not in config
    assert "rewrites" not in config
    # the file system is served last, after the header rules
    assert _routes(config)[-1] == {"handle": "filesystem"}


def test_ac09_fr10_inv06_config_beside_the_site_is_the_project_hosting_config(tmp_path: Path) -> None:
    """AC-09, FR-10: .vercel/output/config.json is a copy of .github/vercel/config.json."""
    _site, _out, output = _prepared(tmp_path)
    assert (output / "config.json").read_bytes() == HOSTING_CONFIG.read_bytes()


def test_ac09_inv06_prepare_refuses_a_missing_site_and_changes_nothing(tmp_path: Path) -> None:
    """AC-09, INV-06: a missing site is refused with one line on stderr and nothing is written."""
    out = tmp_path / "out"
    result = run_prepare(tmp_path / "no-such-site", out)
    assert result.returncode == 1
    lines = result.stderr.splitlines()
    assert len(lines) == 1, result.stderr
    assert lines[0].startswith("vercel-publish.sh: ")
    assert not out.exists()


def test_ac09_inv06_prepare_refuses_a_site_without_index_and_changes_nothing(tmp_path: Path) -> None:
    """AC-09, INV-06: a site with no index.html is refused with one line on stderr; nothing changes."""
    site = make_site(tmp_path / "site")
    (site / "index.html").unlink()
    before = files_under(site)
    out = tmp_path / "out"
    result = run_prepare(site, out)
    assert result.returncode == 1
    lines = result.stderr.splitlines()
    assert len(lines) == 1, result.stderr
    assert lines[0].startswith("vercel-publish.sh: ")
    assert not out.exists()
    assert files_under(site) == before
