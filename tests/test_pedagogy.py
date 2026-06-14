from pathlib import Path

from explainer import pedagogy

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"

# A page that satisfies every mechanical pedagogy check.
GOOD = """<!doctype html>
<html lang="en"><head><title>Good page</title></head>
<body>
<h1>Good page</h1>
<section class="tldr"><h2>TL;DR</h2><ul>
  <li>one</li><li>two</li><li>three</li>
</ul></section>
<section><h2>How the thing works in practice</h2>
  <p>Prose first, then the callout.</p>
  <div class="callout info"><span class="callout-label">Info</span><p>note</p></div>
  <figure class="diagram"><svg viewBox="0 0 10 10"></svg></figure>
  <figure class="code-block"><figcaption><button class="copy">Copy</button></figcaption><pre><code>x = 1</code></pre></figure>
  <details><summary>More</summary><p>depth</p></details>
</section>
<footer><p>Provenance</p></footer>
</body></html>
"""


def rules(findings):
    return [f.rule for f in findings]


def test_good_page_has_no_nudges():
    assert pedagogy.lint(GOOD) == []


def test_real_examples_have_no_nudges():
    for path in EXAMPLES.glob("*.html"):
        findings = pedagogy.lint(path.read_text(encoding="utf-8"))
        assert findings == [], f"{path.name}: {[f.format() for f in findings]}"


def test_too_few_tldr_bullets():
    bad = GOOD.replace("<li>two</li><li>three</li>", "")
    assert "tldr" in rules(pedagogy.lint(bad))


def test_too_many_tldr_bullets():
    bad = GOOD.replace("<li>three</li>", "<li>3</li><li>4</li><li>5</li><li>6</li>")
    assert "tldr" in rules(pedagogy.lint(bad))


def test_missing_details_nudge():
    bad = GOOD.replace("<details><summary>More</summary><p>depth</p></details>", "")
    assert "disclosure" in rules(pedagogy.lint(bad))


def test_code_block_without_copy_button():
    bad = GOOD.replace('<button class="copy">Copy</button>', "")
    assert "code-copy-button" in rules(pedagogy.lint(bad))


def test_callout_directly_after_heading():
    bad = GOOD.replace(
        "<p>Prose first, then the callout.</p>\n  ",
        "",
    )
    assert "callout-after-heading" in rules(pedagogy.lint(bad))


def test_bare_label_heading():
    bad = GOOD.replace("How the thing works in practice", "Overview")
    assert "descriptive-heading" in rules(pedagogy.lint(bad))


def test_structural_heading_not_flagged_as_bare_label():
    # TL;DR, Provenance etc. are one-word by design and must not be flagged.
    assert "descriptive-heading" not in rules(pedagogy.lint(GOOD))


def test_banned_punctuation_is_advisory_warn():
    bad = GOOD.replace("depth", "depth—more")
    findings = pedagogy.lint(bad)
    assert any(f.rule == "banned-punctuation" and f.level == "warn" for f in findings)


def test_long_page_without_svg_nudges_dual_coding():
    filler = "<p>" + (" word" * 600) + "</p>"
    bad = GOOD.replace('<figure class="diagram"><svg viewBox="0 0 10 10"></svg></figure>', filler)
    assert "dual-coding" in rules(pedagogy.lint(bad))
