"""The settings check names each problem in plain English (SLICE-014, FR-01, FR-02).

The expected lines are the ones in `contracts/cli/feed-engine-check-config.schema.json` `x-problems`.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from feed_engine.config import ConfigError, load_config
from feed_engine.config_check import Unusable, config_problems, read_interests
from shared_scaffolding import CONTRACTS_DIR

BOUND = 100_000
INTERESTS = "I follow the Steelers and new AI tools.\n"
BASE = (
    "settings:\n"  # 1
    "  window_hours: 36\n"  # 2
    "  max_items: 60\n"  # 3
    "topics:\n"  # 4
    "  - id: ai\n"  # 5
    "    label: AI\n"  # 6
    "    sources:\n"  # 7
    "      - id: blog\n"  # 8
    "        url: https://example.com/feed.xml\n"  # 9
)
URL_LINE = "        url: https://example.com/feed.xml\n"
RANGE_WINDOW = "{feeds} line 2: window_hours must be a whole number from 1 to 168, not 0"
RANGE_ITEMS = "{feeds} line 3: max_items must be a whole number from 1 to 60, not 61"

# Each broken source list: its text and the exact lines the check reports (`{feeds}` is the path).
BROKEN_SOURCE_LISTS: dict[str, tuple[str, list[str]]] = {
    "a-source-with-no-url": (
        BASE.replace(URL_LINE, "        prior: 0.1\n"),
        ["{feeds} line 8: source blog is missing its link (url)"],
    ),
    "window-hours-0": (BASE.replace("window_hours: 36", "window_hours: 0"), [RANGE_WINDOW]),
    "max-items-61": (BASE.replace("max_items: 60", "max_items: 61"), [RANGE_ITEMS]),
    "both-out-of-range": (
        BASE.replace("window_hours: 36", "window_hours: 0").replace("max_items: 60", "max_items: 61"),
        [RANGE_WINDOW, RANGE_ITEMS],
    ),
    "max-items-abc": (
        BASE.replace("max_items: 60", "max_items: abc"),
        ["{feeds} line 3: max_items must be a whole number from 1 to 60, not abc"],
    ),
    "yaml-that-does-not-parse": (
        BASE.replace("  max_items: 60\n", "\tmax_items: 60\n"),
        ["{feeds} line 3: this is not valid YAML (found character '\\t' that cannot start any token)"],
    ),
    "a-topic-with-no-label": (
        BASE.replace("    label: AI\n", "    colour: blue\n"),
        ["{feeds} line 5: topics[0].label is missing"],
    ),
    "paywalled-maybe": (
        BASE + "        paywalled: maybe\n",
        ["{feeds} line 10: topics[0].sources[0].paywalled must be true or false"],
    ),
    "no-sources-at-all": (
        BASE.replace("    sources:\n      - id: blog\n" + URL_LINE, "    sources: []\n"),
        ["{feeds}: the source list names no sources to read"],
    ),
}

VALID_SOURCE_LISTS: dict[str, str] = {
    "a-plain-source": BASE,
    "a-reddit-source-with-a-subreddit-and-no-url": BASE.replace(
        "      - id: blog\n" + URL_LINE,
        "      - { id: reddit-steelers, kind: reddit, subreddit: steelers }\n",
    ),
}


def write_interests_missing(folder: Path) -> None:
    (folder / "interests.md").unlink(missing_ok=True)


def write_interests_blank(folder: Path) -> None:
    (folder / "interests.md").write_text(" \n\n  \n", encoding="utf-8")


def write_interests_not_utf8(folder: Path) -> None:
    (folder / "interests.md").write_bytes(b"I follow \xff\xfe the Steelers.\n")


def write_interests_too_large(folder: Path) -> None:
    (folder / "interests.md").write_bytes(b"a" * (BOUND + 1))


# Each broken interests file: how to make it, the exact line the check reports, and `read_interests`'s kind.
BROKEN_INTERESTS: dict[str, tuple[Callable[[Path], None], str, str]] = {
    "missing": (write_interests_missing, "{interests}: the interests file is missing", "missing"),
    "blank": (write_interests_blank, "{interests}: the interests file is blank", "blank"),
    "not-utf-8": (
        write_interests_not_utf8,
        "{interests}: the interests file cannot be read (it is not valid UTF-8)",
        "unreadable",
    ),
    "too-large": (
        write_interests_too_large,
        "{interests}: the interests file is larger than 100000 bytes",
        "too-large",
    ),
}


def settings_in(folder: Path, feeds: str = BASE) -> Path:
    """Write a source list and a valid interests file into `folder`; return the source list's path."""
    path = folder / "feeds.yaml"
    path.write_text(feeds, encoding="utf-8")
    (folder / "interests.md").write_text(INTERESTS, encoding="utf-8")
    return path


def lines_for(templates: list[str], feeds: Path) -> list[str]:
    return [line.format(feeds=feeds, interests=feeds.parent / "interests.md") for line in templates]


@pytest.mark.parametrize("name", sorted(BROKEN_SOURCE_LISTS))
def test_fr01_each_source_list_problem_is_named_with_its_line(tmp_path: Path, name: str) -> None:
    """FR-01: a broken source list gives the exact plain-English line from the contract."""
    text, templates = BROKEN_SOURCE_LISTS[name]
    feeds = settings_in(tmp_path, text)

    assert config_problems(feeds) == lines_for(templates, feeds)


@pytest.mark.parametrize("name", sorted(BROKEN_SOURCE_LISTS))
def test_fr02_the_refresh_loader_refuses_every_source_list_the_check_reports(
    tmp_path: Path, name: str
) -> None:
    """FR-02: the check never passes a source list the refresh's loader would accept."""
    feeds = settings_in(tmp_path, BROKEN_SOURCE_LISTS[name][0])

    with pytest.raises(ConfigError):
        load_config(feeds)


@pytest.mark.parametrize("name", sorted(VALID_SOURCE_LISTS))
def test_fr01_a_valid_pair_gives_no_problems_and_loads(tmp_path: Path, name: str) -> None:
    """FR-01, FR-02: a source list the loader accepts, with usable interests, gives no problem."""
    feeds = settings_in(tmp_path, VALID_SOURCE_LISTS[name])

    assert config_problems(feeds) == []
    assert load_config(feeds).sources
    assert read_interests(feeds.parent / "interests.md") == INTERESTS


def test_fr01_the_projects_own_settings_give_no_problems() -> None:
    """FR-01: the repository's own feeds.yaml and interests.md pass the check and load."""
    root = CONTRACTS_DIR.parent

    assert config_problems(root / "feeds.yaml") == []
    assert load_config(root / "feeds.yaml").sources
    assert isinstance(read_interests(root / "interests.md"), str)


def test_fr01_a_source_list_that_cannot_be_read_gives_its_line(tmp_path: Path) -> None:
    """FR-01: a source list that is a folder is reported, and the loader refuses it too."""
    feeds = tmp_path / "feeds.yaml"
    feeds.mkdir()
    (tmp_path / "interests.md").write_text(INTERESTS, encoding="utf-8")

    assert config_problems(feeds) == [f"{feeds}: the source list cannot be read (Is a directory)"]
    with pytest.raises(ConfigError):
        load_config(feeds)


def test_fr01_a_source_list_over_the_bound_is_reported_and_not_parsed(tmp_path: Path) -> None:
    """FR-01: a source list of 100,001 bytes gives its one line, however valid its text would be."""
    feeds = settings_in(tmp_path, BASE + "#" * (BOUND + 1 - len(BASE.encode())))
    assert feeds.stat().st_size == BOUND + 1

    assert config_problems(feeds) == [f"{feeds}: the source list is larger than 100000 bytes"]


@pytest.mark.parametrize("name", sorted(BROKEN_INTERESTS))
def test_fr01_each_interests_problem_gets_its_line_after_the_source_list_problems(
    tmp_path: Path, name: str
) -> None:
    """FR-01, FR-02: a broken interests file is reported with the exact contract line, last."""
    write, template, _kind = BROKEN_INTERESTS[name]
    feeds = settings_in(tmp_path)
    write(tmp_path)
    interests_line = lines_for([template], feeds)

    assert config_problems(feeds) == interests_line

    broken = settings_in(tmp_path, BROKEN_SOURCE_LISTS["max-items-61"][0])
    write(tmp_path)
    assert config_problems(broken) == lines_for([RANGE_ITEMS], broken) + interests_line


@pytest.mark.parametrize("name", sorted(BROKEN_INTERESTS))
def test_fr02_the_refresh_reader_reports_every_interests_file_the_check_reports(
    tmp_path: Path, name: str
) -> None:
    """FR-02: `read_interests`, the reader the refresh uses, finds the same files unusable."""
    write, _template, kind = BROKEN_INTERESTS[name]
    write(tmp_path)

    result = read_interests(tmp_path / "interests.md")

    assert isinstance(result, Unusable)
    assert result.kind == kind


def test_fr02_read_interests_returns_the_text_of_a_usable_file(tmp_path: Path) -> None:
    """FR-02: a usable file's text comes back as it is, up to exactly 100,000 bytes."""
    path = tmp_path / "interests.md"
    path.write_text(INTERESTS, encoding="utf-8")
    assert read_interests(path) == INTERESTS

    path.write_bytes(b"a" * BOUND)
    assert read_interests(path) == "a" * BOUND


def test_fr02_read_interests_says_why_a_folder_is_unreadable(tmp_path: Path) -> None:
    """FR-02: an interests file that cannot be opened is unreadable, with the system's reason."""
    folder = tmp_path / "interests.md"
    folder.mkdir()

    result = read_interests(folder)

    assert result == Unusable(kind="unreadable", reason="Is a directory")


def test_fr02_read_interests_reads_at_most_100001_bytes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """FR-02: the read is bounded: a file of 5 MB is never read past one byte over the limit."""
    path = tmp_path / "interests.md"
    path.write_bytes(b"a" * 5_000_000)
    asked: list[int] = []
    real_open = Path.open

    class Spy:
        def __init__(self, inner: Any) -> None:
            self.inner = inner

        def __enter__(self) -> Spy:
            return self

        def __exit__(self, *_: object) -> None:
            self.inner.close()

        def read(self, size: int = -1) -> bytes:
            asked.append(size)
            data: bytes = self.inner.read(size)
            return data

    monkeypatch.setattr(Path, "open", lambda self, *args, **kwargs: Spy(real_open(self, *args, **kwargs)))

    result = read_interests(path)

    assert isinstance(result, Unusable)
    assert result.kind == "too-large"
    assert asked
    assert all(0 < size <= BOUND + 1 for size in asked)


def test_fr01_at_most_20_problems_are_printed_then_a_count_of_the_rest(tmp_path: Path) -> None:
    """FR-01: 25 sources with no link give 20 lines and `... and 5 more problems`."""
    sources = "".join(f"      - id: s{number}\n" for number in range(25))
    feeds = settings_in(tmp_path, BASE.split("    sources:\n")[0] + "    sources:\n" + sources)

    problems = config_problems(feeds)

    assert problems == [
        f"{feeds} line {8 + number}: source s{number} is missing its link (url)" for number in range(20)
    ] + ["... and 5 more problems"]


def test_fr01_every_problem_line_is_one_line_of_at_most_300_characters(tmp_path: Path) -> None:
    """FR-01: a source id of 400 characters cannot make a long line, and a line break cannot split one."""
    long_id = "x" * 400
    feeds = settings_in(tmp_path, BASE.replace("id: blog", f"id: {long_id}").replace(URL_LINE, ""))

    problems = config_problems(feeds)

    assert len(problems) == 1
    assert 0 < len(problems[0]) <= 300
    assert "\n" not in problems[0]
