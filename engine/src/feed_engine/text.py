"""Plain-text conversion for untrusted feed text (ADR-0006): no markup, no script, capped length."""

from __future__ import annotations

from html.parser import HTMLParser

MAX_TEASER_CHARS = 600

_DROPPED_TAGS = frozenset({"script", "style"})
_SEPARATOR_TAGS = _DROPPED_TAGS | {
    "address", "article", "aside", "blockquote", "br", "dd", "div", "dl", "dt", "figcaption", "figure",
    "footer", "h1", "h2", "h3", "h4", "h5", "h6", "header", "hr", "li", "main", "nav", "ol", "p", "pre",
    "section", "table", "td", "th", "tr", "ul",
}  # fmt: skip


def one_line(text: str) -> str:
    """Return `text` on a single line: every run of whitespace, line breaks included, becomes one space."""
    return " ".join(text.split())


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._parts: list[str] = []
        self._dropping: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self._dropping is None and tag in _DROPPED_TAGS:
            self._dropping = tag
        if tag in _SEPARATOR_TAGS:
            self._parts.append(" ")

    def handle_endtag(self, tag: str) -> None:
        if tag == self._dropping:
            self._dropping = None
        if tag in _SEPARATOR_TAGS:
            self._parts.append(" ")

    def handle_data(self, data: str) -> None:
        if self._dropping is None:
            self._parts.append(data)

    def text(self) -> str:
        return " ".join("".join(self._parts).split())


def to_plain_text(markup: str, max_chars: int = MAX_TEASER_CHARS) -> str:
    """Return `markup` as plain text: tags removed, script and style contents dropped, entities
    unescaped, whitespace collapsed, and cut to `max_chars` characters."""
    extractor = _TextExtractor()
    extractor.feed(markup)
    extractor.close()
    return extractor.text()[:max_chars].rstrip()
