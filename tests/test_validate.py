from pathlib import Path

from explainer import validate

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"

CLEAN = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>A clean page</title></head>
<body>
<h1>A clean page</h1>
<section class="tldr"><h2>TL;DR</h2><ul><li>one</li></ul></section>
<p>Body text with only ASCII punctuation - like this.</p>
<footer><p>Provenance</p></footer>
</body></html>
"""


def rules(findings):
    return {f.rule for f in findings}


def test_clean_page_passes():
    assert validate.check(CLEAN) == []


def test_real_examples_pass():
    for path in EXAMPLES.glob("*.html"):
        findings = validate.check(path.read_text(encoding="utf-8"))
        assert findings == [], f"{path.name}: {[f.format() for f in findings]}"


def test_external_image_flagged():
    bad = CLEAN.replace("<p>Body", '<p><img src="https://cdn.example.com/x.png">Body')
    assert "external-request" in rules(validate.check(bad))


def test_protocol_relative_url_flagged():
    bad = CLEAN.replace("<p>Body", '<p><img src="//cdn.example.com/x.png">Body')
    assert "external-request" in rules(validate.check(bad))


def test_remote_stylesheet_flagged():
    bad = CLEAN.replace("</head>", '<link rel="stylesheet" href="https://x.test/a.css"></head>')
    assert "external-request" in rules(validate.check(bad))


def test_css_import_flagged():
    bad = CLEAN.replace("</head>", "<style>@import url(https://x.test/a.css);</style></head>")
    assert "external-request" in rules(validate.check(bad))


def test_em_dash_flagged():
    bad = CLEAN.replace("- like this", "— like this")
    findings = validate.check(bad)
    assert "banned-punctuation" in rules(findings)
    assert findings[0].line is not None


def test_smart_quote_flagged():
    bad = CLEAN.replace("clean page</h1>", "“clean” page</h1>")
    assert "banned-punctuation" in rules(validate.check(bad))


def test_mdash_entity_flagged():
    bad = CLEAN.replace("- like this", "&mdash; like this")
    assert "banned-punctuation" in rules(validate.check(bad))


def test_numeric_entity_flagged():
    bad = CLEAN.replace("- like this", "&#8212; like this")
    assert "banned-punctuation" in rules(validate.check(bad))


def test_missing_tldr_flagged():
    bad = CLEAN.replace('<section class="tldr"><h2>TL;DR</h2><ul><li>one</li></ul></section>', "")
    assert "structure" in rules(validate.check(bad))


def test_missing_title_flagged():
    bad = CLEAN.replace("<title>A clean page</title>", "")
    assert "structure" in rules(validate.check(bad))


def test_two_h1_flagged():
    bad = CLEAN.replace("<footer>", "<h1>second</h1><footer>")
    findings = validate.check(bad)
    assert any("exactly one" in f.message for f in findings)


def test_missing_footer_flagged():
    bad = CLEAN.replace("<footer><p>Provenance</p></footer>", "")
    assert "structure" in rules(validate.check(bad))
