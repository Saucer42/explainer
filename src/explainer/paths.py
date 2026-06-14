"""Locate the bundled templates and themes, whether running from a source
checkout or an installed wheel."""

from __future__ import annotations

import os
from pathlib import Path


def _candidates() -> list[Path]:
    here = Path(__file__).resolve()
    cands: list[Path] = []
    env = os.environ.get("EXPLAINER_TEMPLATES")
    if env:
        cands.append(Path(env))
    # Installed inside the package (wheel includes a copy).
    cands.append(here.parent / "templates")
    # Source checkout: src/explainer/paths.py -> repo root / templates.
    cands.append(here.parents[2] / "templates")
    return cands


def templates_dir() -> Path:
    """Return the directory holding explainer-template.html and themes/."""
    for cand in _candidates():
        if (cand / "explainer-template.html").is_file():
            return cand
    tried = "\n  ".join(str(c) for c in _candidates())
    raise FileNotFoundError(
        "Could not locate the explainer templates. Looked in:\n  " + tried
    )


def template_path() -> Path:
    return templates_dir() / "explainer-template.html"


def themes_dir() -> Path:
    return templates_dir() / "themes"


def theme_path(name: str) -> Path:
    return themes_dir() / f"{name}.css"


def available_themes() -> list[str]:
    d = themes_dir()
    if not d.is_dir():
        return []
    return sorted(p.stem for p in d.glob("*.css"))
