"""`explainer check`: the hard self-containment + structure gate.

Every check here is a *hard* rule: a violation means the page is not safe to
ship (it would reach out to the network, render broken in a legacy encoding, or
is missing a structural landmark). The CLI exits non-zero on any violation so
this can gate CI.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# --- Shared scanning vocabulary (also imported by pedagogy.py) --------------

# Punctuation that breaks in some legacy encodings and copies badly. Default to
# ASCII. Maps the offending substring to a human-readable name + suggested fix.
BANNED_PUNCTUATION: dict[str, tuple[str, str]] = {
    "—": ("em dash", "use ' - ' or rewrite"),
    "–": ("en dash", "use '-' or 'to'"),
    "‘": ("left single quote", "use a straight '"),
    "’": ("right single quote / apostrophe", "use a straight '"),
    "“": ("left double quote", 'use a straight "'),
    "”": ("right double quote", 'use a straight "'),
    "…": ("ellipsis character", "use three dots ..."),
    "&mdash;": ("em dash entity", "use ' - '"),
    "&ndash;": ("en dash entity", "use '-'"),
    "&hellip;": ("ellipsis entity", "use ..."),
    "&lsquo;": ("left single quote entity", "use a straight '"),
    "&rsquo;": ("right single quote entity", "use a straight '"),
    "&ldquo;": ("left double quote entity", 'use a straight "'),
    "&rdquo;": ("right double quote entity", 'use a straight "'),
    "&#8212;": ("em dash entity", "use ' - '"),
    "&#x2014;": ("em dash entity", "use ' - '"),
    "&#8213;": ("horizontal bar entity", "use ' - '"),
    "&#8211;": ("en dash entity", "use '-'"),
    "&#x2013;": ("en dash entity", "use '-'"),
    "&#8230;": ("ellipsis entity", "use ..."),
    "&#x2026;": ("ellipsis entity", "use ..."),
    "&#8216;": ("left single quote entity", "use a straight '"),
    "&#8217;": ("right single quote entity", "use a straight '"),
    "&#8220;": ("left double quote entity", 'use a straight "'),
    "&#8221;": ("right double quote entity", 'use a straight "'),
}

# References that would trigger a network request at view time.
EXTERNAL_REF_RES: list[tuple[re.Pattern[str], str]] = [
    (
        re.compile(r"""(?:src|href)\s*=\s*['"]?\s*(?:https?:)?//""", re.IGNORECASE),
        "remote src/href (loads over the network)",
    ),
    (
        re.compile(r"""url\(\s*['"]?\s*(?:https?:)?//""", re.IGNORECASE),
        "CSS url() pointing at a remote asset",
    ),
    (
        re.compile(r"""@import\s+(?:url\()?\s*['"]?\s*(?:https?:)?//""", re.IGNORECASE),
        "@import of a remote stylesheet",
    ),
]


@dataclass(frozen=True)
class Finding:
    level: str  # "error" (check) or "warn"/"info" (lint)
    rule: str
    message: str
    line: int | None = None

    def format(self) -> str:
        loc = f":{self.line}" if self.line else ""
        return f"  [{self.level}] {self.rule}{loc}: {self.message}"


def _line_of(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def _iter_matches(text: str, needle: str):
    start = 0
    while True:
        i = text.find(needle, start)
        if i == -1:
            return
        yield i
        start = i + len(needle)


def find_banned_punctuation(text: str) -> list[Finding]:
    findings: list[Finding] = []
    for needle, (name, fix) in BANNED_PUNCTUATION.items():
        for i in _iter_matches(text, needle):
            findings.append(
                Finding(
                    "error",
                    "banned-punctuation",
                    f"{name} found ({fix})",
                    _line_of(text, i),
                )
            )
    findings.sort(key=lambda f: (f.line or 0))
    return findings


def find_external_refs(text: str) -> list[Finding]:
    findings: list[Finding] = []
    for pat, desc in EXTERNAL_REF_RES:
        for m in pat.finditer(text):
            findings.append(
                Finding("error", "external-request", desc, _line_of(text, m.start()))
            )
    findings.sort(key=lambda f: (f.line or 0))
    return findings


def find_structure_problems(text: str) -> list[Finding]:
    findings: list[Finding] = []
    lowered = text.lower()

    if "<title" not in lowered:
        findings.append(Finding("error", "structure", "missing <title>"))

    h1_count = len(re.findall(r"<h1[\s>]", lowered))
    if h1_count == 0:
        findings.append(Finding("error", "structure", "no <h1> heading"))
    elif h1_count > 1:
        findings.append(
            Finding("error", "structure", f"expected exactly one <h1>, found {h1_count}")
        )

    has_tldr = ("tldr" in lowered) or ("tl;dr" in lowered) or ("tl&#59;dr" in lowered)
    if not has_tldr:
        findings.append(Finding("error", "structure", "no TL;DR landmark found"))

    if "<footer" not in lowered:
        findings.append(Finding("error", "structure", "missing <footer> (provenance)"))

    return findings


def check(text: str) -> list[Finding]:
    """Run every hard gate and return the violations (empty means it passed)."""
    findings: list[Finding] = []
    findings += find_external_refs(text)
    findings += find_banned_punctuation(text)
    findings += find_structure_problems(text)
    return findings
