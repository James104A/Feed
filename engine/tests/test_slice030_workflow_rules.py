"""The workflow checks refuse an outside action that is not fixed to a commit (SLICE-030: FR-06, AC-06)."""

from __future__ import annotations

import re

from refresh_workflow import WORKFLOWS_DIR, check_workflow

SHA = "d4b2f3b6ecc6e67c4457f6d3e41ec42d3d0fcb86"
UV_REFERENCE = re.compile(r"astral-sh/setup-uv@\S+(?:[ \t]+#[^\n]*)?")


def inline_workflow(uses: str, *, run: str = "echo hello") -> str:
    """A one-job workflow whose first step is named "Set up uv" and uses `uses`."""
    return (
        "name: sample\n"
        "on: workflow_dispatch\n"
        "jobs:\n"
        "  only:\n"
        "    runs-on: ubuntu-latest\n"
        "    steps:\n"
        "      - name: Set up uv\n"
        f"        uses: {uses}\n"
        "      - name: Say hello\n"
        f"        run: {run}\n"
    )


def test_ac06_fr06_an_action_named_by_tag_only_is_caught_in_the_real_refresh_workflow() -> None:
    """AC-06, FR-06: a copy of refresh.yml whose "Set up uv" names astral-sh/setup-uv@v5 fails the checks."""
    real = (WORKFLOWS_DIR / "refresh.yml").read_text(encoding="utf-8")
    text = UV_REFERENCE.sub("astral-sh/setup-uv@v5", real)

    messages = check_workflow("refresh.yml", text)

    assert (
        "refresh.yml: step Set up uv uses astral-sh/setup-uv@v5 without a full commit identifier and its tag"
        in messages
    )


def test_fr06_a_full_identifier_with_no_tag_comment_is_caught() -> None:
    """FR-06: 40 hex characters on the `uses` line, but no `# <tag>` comment after them."""
    reference = f"astral-sh/setup-uv@{SHA}"

    messages = check_workflow("sample.yml", inline_workflow(reference))

    assert messages == [
        f"sample.yml: step Set up uv uses {reference} without a full commit identifier and its tag"
    ]


def test_fr06_a_seven_character_identifier_is_caught() -> None:
    """FR-06: a short commit identifier is not a full one, even with a tag comment."""
    reference = "astral-sh/setup-uv@d4b2f3b"

    messages = check_workflow("sample.yml", inline_workflow(f"{reference} # v5"))

    assert messages == [
        f"sample.yml: step Set up uv uses {reference} without a full commit identifier and its tag"
    ]


def test_fr06_an_action_inside_the_project_is_not_reported() -> None:
    """FR-06: a `uses` that starts with ./ is a path in the project, so it needs no commit identifier."""
    assert check_workflow("sample.yml", inline_workflow("./.github/actions/local")) == []


def test_fr06_a_fixed_action_with_its_tag_comment_is_not_reported() -> None:
    """FR-06: `<action>@<40 hex> # <tag>` passes."""
    assert check_workflow("sample.yml", inline_workflow(f"astral-sh/setup-uv@{SHA} # v5")) == []


def test_fr06_unfixed_action_messages_come_before_shell_value_messages() -> None:
    """FR-06: with both problems in one file, unfixed-action messages come before shell-value ones."""
    text = (
        "name: sample\n"
        "on: workflow_dispatch\n"
        "jobs:\n"
        "  only:\n"
        "    runs-on: ubuntu-latest\n"
        "    steps:\n"
        "      - name: Say first\n"
        '        run: echo "${{ github.event_name }}"\n'
        "      - name: Set up uv\n"
        "        uses: astral-sh/setup-uv@v5\n"
        "      - name: Check out\n"
        "        uses: actions/checkout@v4\n"
    )

    messages = check_workflow("sample.yml", text)

    kinds = ["unfixed" if "without a full commit identifier" in message else "shell" for message in messages]
    assert kinds == ["unfixed", "unfixed", "shell"]
