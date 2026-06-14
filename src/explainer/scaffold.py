"""`explainer new`: stamp a fresh page from the template.

Copies the canonical template, swaps in the chosen theme's token block, and
fills the placeholders with a section skeleton. Output is deterministic given
the same inputs (date included), so it can be golden-file tested.
"""

from __future__ import annotations

import html
import re
from datetime import date as _date
from pathlib import Path

from . import paths

THEME_RE = re.compile(r"/\* THEME:START \*/.*?/\* THEME:END \*/", re.DOTALL)

DEFAULT_SECTIONS = ["The core idea", "How it works in practice", "Why it matters"]


def _slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "section"


def _inject_theme(template: str, theme_css: str) -> str:
    body = theme_css.strip()
    replacement = "/* THEME:START */\n" + body + "\n/* THEME:END */"
    if not THEME_RE.search(template):
        raise ValueError("Template is missing the /* THEME:START/END */ markers.")
    # re.sub treats backslashes in the replacement specially; pass a function.
    return THEME_RE.sub(lambda _m: replacement, template, count=1)


def _render_tldr() -> str:
    bullets = [
        "TODO: the one-sentence answer to the core question.",
        "TODO: the single most important thing to know.",
        "TODO: what a reader can do or decide after this.",
    ]
    return "\n".join(f"      <li>{html.escape(b)}</li>" for b in bullets)


def _render_sections(names: list[str]) -> str:
    blocks: list[str] = []
    for i, name in enumerate(names):
        slug = _slug(name)
        title = html.escape(name)
        parts = [
            f'  <section id="{slug}">',
            f"    <h2>{title}</h2>",
            "    <p>TODO: lead with a concrete, worked example, then generalize. "
            "Reuse one running example across sections.</p>",
        ]
        if i == 0:
            # Model the components once in the first section.
            parts += [
                "",
                "    <!-- Diagram slot: add an inline <svg> only when it carries",
                "         meaning the prose does not (flow, pipeline, hierarchy,",
                "         state machine, before/after). One diagram = one idea. -->",
                "",
                '    <figure class="code-block">',
                '      <figcaption><span class="code-lang">text</span>'
                '<button class="copy" type="button">Copy</button></figcaption>',
                "      <pre><code>TODO: 3-4 short annotated snippets beat one "
                "wall of code.</code></pre>",
                "    </figure>",
            ]
        parts += [
            "    <details>",
            f"      <summary>Going deeper: {title}</summary>",
            "      <p>TODO: push depth here. Derivations, edge cases, full "
            "parameter lists.</p>",
            "    </details>",
            "  </section>",
        ]
        blocks.append("\n".join(parts))
    return "\n\n".join(blocks)


def _render_gotchas() -> str:
    return "\n".join(
        [
            "    <details>",
            "      <summary>TODO: a common mistake or surprising behavior</summary>",
            "      <p>TODO: name the gotcha, then give the fix.</p>",
            "    </details>",
        ]
    )


def _render_glossary() -> str:
    return "\n".join(
        [
            "      <dt>TODO term</dt>",
            "      <dd>TODO: a plain-language definition, no jargon.</dd>",
        ]
    )


def scaffold(
    title: str,
    *,
    theme: str = "light",
    sections: list[str] | None = None,
    eyebrow: str = "Explainer",
    subtitle: str | None = None,
    what: str | None = None,
    sources: str = "TODO: where this comes from.",
    date: str | None = None,
    lang: str = "en",
) -> str:
    """Return the rendered HTML for a new explainer page."""
    if not title or not title.strip():
        raise ValueError("A non-empty title is required.")

    theme_file = paths.theme_path(theme)
    if not theme_file.is_file():
        avail = ", ".join(paths.available_themes()) or "(none found)"
        raise ValueError(f"Unknown theme {theme!r}. Available: {avail}")

    template = paths.template_path().read_text(encoding="utf-8")
    theme_css = theme_file.read_text(encoding="utf-8")
    page = _inject_theme(template, theme_css)

    names = sections if sections else list(DEFAULT_SECTIONS)
    subtitle = subtitle if subtitle is not None else "TODO: one line that frames the topic."
    what = what if what is not None else title
    date = date if date is not None else _date.today().isoformat()

    replacements = {
        "{{LANG}}": html.escape(lang, quote=True),
        "{{TITLE}}": html.escape(title),
        "{{EYEBROW}}": html.escape(eyebrow),
        "{{SUBTITLE}}": html.escape(subtitle),
        "{{TLDR}}": _render_tldr(),
        "{{SECTIONS}}": _render_sections(names),
        "{{GOTCHAS}}": _render_gotchas(),
        "{{GLOSSARY}}": _render_glossary(),
        "{{WHAT}}": html.escape(what),
        "{{SOURCES}}": html.escape(sources),
        "{{DATE}}": html.escape(date),
    }
    for key, value in replacements.items():
        page = page.replace(key, value)
    return page


def write_new(
    title: str,
    output: str | Path | None = None,
    **kwargs: object,
) -> Path:
    """Render and write a new page; return the output path."""
    html_text = scaffold(title, **kwargs)  # type: ignore[arg-type]
    if output is None:
        output = f"{_slug(title)}.html"
    out = Path(output)
    out.write_text(html_text, encoding="utf-8")
    return out
