from pathlib import Path

from explainer import cli

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def test_version(capsys):
    try:
        cli.main(["--version"])
    except SystemExit as exc:
        assert exc.code == 0
    out = capsys.readouterr().out
    assert "explainer" in out


def test_themes_lists(capsys):
    assert cli.main(["themes"]) == 0
    out = capsys.readouterr().out
    assert "light" in out and "dark" in out and "brand" in out


def test_themes_prints_one(capsys):
    assert cli.main(["themes", "light"]) == 0
    out = capsys.readouterr().out
    assert ":root" in out


def test_new_then_check_roundtrip(tmp_path, capsys):
    out = tmp_path / "page.html"
    assert cli.main(["new", "Round Trip", "-o", str(out), "--date", "2026-01-01"]) == 0
    capsys.readouterr()
    assert cli.main(["check", str(out)]) == 0


def test_check_passes_on_example():
    page = next(EXAMPLES.glob("*.html"))
    assert cli.main(["check", str(page)]) == 0


def test_check_fails_on_violation(tmp_path):
    bad = tmp_path / "bad.html"
    bad.write_text("<html><body><p>no structure here</p></body></html>", encoding="utf-8")
    assert cli.main(["check", str(bad)]) == 1


def test_check_missing_file_returns_2():
    assert cli.main(["check", "/no/such/file.html"]) == 2


def test_lint_is_advisory_exit_zero(tmp_path, capsys):
    bad = tmp_path / "bad.html"
    bad.write_text("<html><body><h1>x</h1><p>thin</p></body></html>", encoding="utf-8")
    assert cli.main(["lint", str(bad)]) == 0
