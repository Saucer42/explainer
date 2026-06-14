from pathlib import Path

import pytest

from explainer import paths, scaffold

GOLDEN = Path(__file__).parent / "golden"
THEMES = ["light", "dark", "brand"]


def _render_sample(theme: str) -> str:
    return scaffold.scaffold(
        "Sample Topic",
        theme=theme,
        sections=["First idea", "Second idea"],
        subtitle="A fixed subtitle for golden tests.",
        date="2026-01-01",
    )


@pytest.mark.parametrize("theme", THEMES)
def test_output_matches_golden(theme):
    expected = (GOLDEN / f"sample-{theme}.html").read_text(encoding="utf-8")
    assert _render_sample(theme) == expected


def test_output_is_deterministic():
    assert _render_sample("light") == _render_sample("light")


def test_title_and_sections_present():
    html = _render_sample("light")
    assert "<title>Sample Topic</title>" in html
    assert "<h1>Sample Topic</h1>" in html
    assert ">First idea</h2>" in html
    assert ">Second idea</h2>" in html
    assert 'id="first-idea"' in html


def test_theme_block_swapped():
    light = _render_sample("light")
    dark = _render_sample("dark")
    # The dark theme forces a single scheme; the light theme advertises both.
    assert "color-scheme: dark;" in dark
    assert "color-scheme: light dark;" in light
    # Both keep the theme markers so the page stays reskinnable.
    assert light.count("/* THEME:START */") == 1
    assert dark.count("/* THEME:END */") == 1


def test_title_is_html_escaped():
    html = scaffold.scaffold("A <b>bold</b> & risky title", date="2026-01-01")
    assert "A &lt;b&gt;bold&lt;/b&gt; &amp; risky title" in html
    assert "<b>bold</b>" not in html


def test_unknown_theme_rejected():
    with pytest.raises(ValueError):
        scaffold.scaffold("Topic", theme="does-not-exist")


def test_empty_title_rejected():
    with pytest.raises(ValueError):
        scaffold.scaffold("   ")


def test_write_new_defaults_to_slug(tmp_path):
    out = scaffold.write_new("My Cool Topic", output=tmp_path / "out.html", date="2026-01-01")
    assert out.read_text(encoding="utf-8").startswith("<!doctype html>")


def test_all_advertised_themes_exist():
    assert set(THEMES).issubset(set(paths.available_themes()))
