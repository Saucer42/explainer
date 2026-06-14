"""`explainer lint`: advisory pedagogy-checklist checks.

These are the *mechanically checkable* subset of the pedagogy rubric
(docs/pedagogy-checklist.md). Everything here is advisory: it reports nudges,
never blocks. Judgment still lives with the author.
"""

from __future__ import annotations

import re
from dataclasses import replace
from html.parser import HTMLParser

from .validate import Finding, find_banned_punctuation, find_external_refs

VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}

# Below this word count a page without a diagram is fine; above it, nudge.
SVG_WORD_THRESHOLD = 500

# Fixed structural landmarks whose headings are labels by design, so the
# bare-label nudge should not fire on them.
STRUCTURAL_HEADINGS = {
    "tl;dr", "tldr", "summary", "glossary", "provenance", "faq",
    "gotchas", "references", "sources", "contents",
}


class _Scan(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.tldr_open_at: int | None = None
        self.tldr_bullets = 0
        self.details_count = 0
        self.has_svg = False
        self.headings: list[tuple[int, str]] = []
        self.word_count = 0
        self._skip_text = 0  # depth inside script/style
        self._cap_level: int | None = None
        self._cap_buf: list[str] = []

    def handle_starttag(self, tag, attrs):  # noqa: D401
        classes = ""
        for name, value in attrs:
            if name == "class" and value:
                classes = value
        if tag in ("script", "style"):
            self._skip_text += 1
        if tag == "svg":
            self.has_svg = True
        if tag == "details":
            self.details_count += 1
        if tag == "li" and self.tldr_open_at is not None:
            self.tldr_bullets += 1
        if re.fullmatch(r"h[1-6]", tag):
            self._cap_level = int(tag[1])
            self._cap_buf = []
        if tag in VOID_TAGS:
            return
        self.stack.append(tag)
        if "tldr" in classes.split() and self.tldr_open_at is None:
            self.tldr_open_at = len(self.stack) - 1

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip_text > 0:
            self._skip_text -= 1
        if re.fullmatch(r"h[1-6]", tag) and self._cap_level is not None:
            text = "".join(self._cap_buf).strip()
            self.headings.append((self._cap_level, text))
            self._cap_level = None
            self._cap_buf = []
        if tag in VOID_TAGS:
            return
        # Lenient pop: unwind to the matching tag if present.
        if tag in self.stack:
            while self.stack and self.stack[-1] != tag:
                self.stack.pop()
            if self.stack:
                self.stack.pop()
        if self.tldr_open_at is not None and self.tldr_open_at >= len(self.stack):
            self.tldr_open_at = None

    def handle_data(self, data):
        if self._cap_level is not None:
            self._cap_buf.append(data)
        if self._skip_text == 0:
            self.word_count += len(data.split())


def _scan(text: str) -> _Scan:
    p = _Scan()
    p.feed(text)
    p.close()
    return p


# Matches an element carrying the code-block class and its content up to the
# matching close tag of the same kind.
_CODE_BLOCK_RE = re.compile(
    r"<(?P<tag>\w+)[^>]*\bclass=\"[^\"]*\bcode-block\b[^\"]*\"[^>]*>(?P<body>.*?)</(?P=tag)>",
    re.DOTALL | re.IGNORECASE,
)
_COPY_RE = re.compile(r"\bclass=\"[^\"]*\bcopy\b", re.IGNORECASE)
_PRE_RE = re.compile(r"<pre[\s>]", re.IGNORECASE)
_CALLOUT_AFTER_HEADING_RE = re.compile(
    r"</h[1-6]>\s*<[^>]*\bclass=\"[^\"]*\bcallout\b",
    re.IGNORECASE,
)


def _line_of(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def _check_code_blocks(text: str) -> list[Finding]:
    findings: list[Finding] = []
    covered: list[tuple[int, int]] = []
    for m in _CODE_BLOCK_RE.finditer(text):
        covered.append((m.start(), m.end()))
        if not _COPY_RE.search(m.group("body")):
            findings.append(
                Finding(
                    "warn",
                    "code-copy-button",
                    "code block has no copy button",
                    _line_of(text, m.start()),
                )
            )
    # A bare <pre> outside any code-block wrapper has no copy button at all.
    for m in _PRE_RE.finditer(text):
        if not any(a <= m.start() < b for a, b in covered):
            findings.append(
                Finding(
                    "warn",
                    "code-copy-button",
                    "<pre> code block is not wrapped for a copy button",
                    _line_of(text, m.start()),
                )
            )
    return findings


def _check_callout_after_heading(text: str) -> list[Finding]:
    findings: list[Finding] = []
    for m in _CALLOUT_AFTER_HEADING_RE.finditer(text):
        findings.append(
            Finding(
                "warn",
                "callout-after-heading",
                "callout directly follows a heading (callouts interrupt; "
                "let prose start the section)",
                _line_of(text, m.start()),
            )
        )
    return findings


def lint(text: str) -> list[Finding]:
    """Run advisory pedagogy checks and return findings (warn/info)."""
    findings: list[Finding] = []
    s = _scan(text)

    # 1. TL;DR present with 3-5 bullets.
    if s.tldr_bullets == 0:
        findings.append(Finding("warn", "tldr", "no TL;DR bullets found"))
    elif not (3 <= s.tldr_bullets <= 5):
        findings.append(
            Finding(
                "warn",
                "tldr",
                f"TL;DR has {s.tldr_bullets} bullets (aim for 3-5)",
            )
        )

    # 2. At least one <details> disclosure.
    if s.details_count == 0:
        findings.append(
            Finding("warn", "disclosure", "no <details> used (push depth into layers)")
        )

    # 3. Every code block has a copy button.
    findings += _check_code_blocks(text)

    # 4. No callout immediately under a heading.
    findings += _check_callout_after_heading(text)

    # 5. Banned punctuation (advisory mirror of `check`).
    findings += [replace(f, level="warn") for f in find_banned_punctuation(text)]

    # 6. External requests (advisory mirror of `check`).
    findings += [replace(f, level="warn") for f in find_external_refs(text)]

    # 7. Long page with no diagram: nudge toward dual coding.
    if not s.has_svg and s.word_count > SVG_WORD_THRESHOLD:
        findings.append(
            Finding(
                "info",
                "dual-coding",
                f"{s.word_count} words and no diagram; consider an inline SVG "
                "where something is spatial or relational",
            )
        )

    # 8. Bare-label section headings.
    for level, htext in s.headings:
        if level == 1:
            continue
        if htext.lower() in STRUCTURAL_HEADINGS:
            continue
        words = [w for w in re.split(r"\s+", htext) if w]
        if len(words) == 1 and htext:
            findings.append(
                Finding(
                    "info",
                    "descriptive-heading",
                    f"heading {htext!r} is a bare label; state the idea instead",
                )
            )

    findings.sort(key=lambda f: (f.line or 0))
    return findings
