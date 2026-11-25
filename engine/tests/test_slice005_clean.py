"""The cleaning stage: duplicates are merged and junk is left out (FR-01 to FR-05, INV-01, INV-02)."""

from __future__ import annotations

import pytest

from feed_engine.clean import canonical_link


@pytest.mark.parametrize(
    ("first", "second"),
    [
        ("https://www.example.com/trade?utm_source=x", "https://example.com/trade/"),
        ("https://WWW.Example.com/trade", "https://example.com/trade"),
        ("https://example.com/trade?fbclid=abc", "https://example.com/trade"),
        ("https://example.com/trade?gclid=abc", "https://example.com/trade"),
        ("https://example.com/trade?mc_cid=a&mc_eid=b", "https://example.com/trade"),
        ("https://example.com/trade?igshid=a&ref=b&ref_src=c", "https://example.com/trade"),
        ("https://example.com/trade?utm_medium=a&utm_campaign=b", "https://example.com/trade"),
        ("https://example.com/trade?id=7&utm_source=x", "https://example.com/trade?id=7"),
        ("https://example.com/", "https://example.com"),
    ],
    ids=[
        "www-tracking-and-trailing-slash",
        "www-and-host-case",
        "fbclid",
        "gclid",
        "mailchimp",
        "igshid-ref-ref-src",
        "utm-any",
        "other-parameter-kept-tracking-dropped",
        "root-path-and-empty-path",
    ],
)
def test_fr01_links_that_differ_only_in_tracking_www_or_trailing_slash_share_a_key(
    first: str, second: str
) -> None:
    """FR-01, INV-01: tracking parameters, "www", host case and a trailing slash do not change the key."""
    assert canonical_link(first) == canonical_link(second)


@pytest.mark.parametrize(
    ("first", "second"),
    [
        ("https://example.com/trade?id=7", "https://example.com/trade?id=8"),
        ("https://example.com/trade", "https://example.com/other"),
        ("https://example.com/trade?a=1&b=2", "https://example.com/trade?b=2&a=1"),
        ("https://example.com/trade", "https://other.example.com/trade"),
    ],
    ids=["other-parameter-value", "other-path", "parameter-order", "other-host"],
)
def test_fr01_links_that_differ_in_path_or_other_parameters_have_different_keys(
    first: str, second: str
) -> None:
    """FR-01, INV-01: other query parameters (kept in order), the path and the host still tell links apart."""
    assert canonical_link(first) != canonical_link(second)
