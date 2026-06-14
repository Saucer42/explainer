"""Command-line surface: new | check | lint | themes."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__, paths, pedagogy, scaffold, validate


def _split_sections(value: str | None) -> list[str] | None:
    if not value:
        return None
    parts = [p.strip() for p in value.split(",")]
    return [p for p in parts if p] or None


def _cmd_new(args: argparse.Namespace) -> int:
    try:
        out = scaffold.write_new(
            args.title,
            output=args.output,
            theme=args.theme,
            sections=_split_sections(args.sections),
            eyebrow=args.eyebrow,
            subtitle=args.subtitle,
            date=args.date,
            lang=args.lang,
        )
    except (ValueError, FileNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"Wrote {out}")
    print(f"Next: fill in the TODOs, then run `explainer check {out}`.")
    return 0


def _read(path: str) -> str | None:
    p = Path(path)
    if not p.is_file():
        print(f"error: no such file: {path}", file=sys.stderr)
        return None
    return p.read_text(encoding="utf-8")


def _cmd_check(args: argparse.Namespace) -> int:
    text = _read(args.file)
    if text is None:
        return 2
    findings = validate.check(text)
    if not findings:
        print(f"OK: {args.file} is self-contained and structurally complete.")
        return 0
    print(f"FAIL: {args.file} has {len(findings)} hard violation(s):")
    for f in findings:
        print(f.format())
    return 1


def _cmd_lint(args: argparse.Namespace) -> int:
    text = _read(args.file)
    if text is None:
        return 2
    findings = pedagogy.lint(text)
    if not findings:
        print(f"No pedagogy nudges for {args.file}.")
        return 0
    print(f"{len(findings)} pedagogy nudge(s) for {args.file} (advisory):")
    for f in findings:
        print(f.format())
    return 0


def _cmd_themes(args: argparse.Namespace) -> int:
    available = paths.available_themes()
    if args.name:
        if args.name not in available:
            print(f"error: unknown theme {args.name!r}", file=sys.stderr)
            return 2
        sys.stdout.write(paths.theme_path(args.name).read_text(encoding="utf-8"))
        return 0
    if not available:
        print("No themes found.")
        return 0
    print("Available themes:")
    for name in available:
        print(f"  {name}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="explainer",
        description="Generate and validate self-contained HTML explainer pages.",
    )
    parser.add_argument("--version", action="version", version=f"explainer {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_new = sub.add_parser("new", help="stamp a new page from the template")
    p_new.add_argument("title", help="the topic title (becomes the H1)")
    p_new.add_argument("-o", "--output", help="output path (default: <slug>.html)")
    p_new.add_argument(
        "--theme", default="light", help="theme name (default: light)"
    )
    p_new.add_argument(
        "--sections", help='comma-separated section headers, e.g. "A,B,C"'
    )
    p_new.add_argument("--eyebrow", default="Explainer", help="small label above the H1")
    p_new.add_argument("--subtitle", help="one-line subtitle under the H1")
    p_new.add_argument("--lang", default="en", help="html lang attribute (default: en)")
    p_new.add_argument(
        "--date", help="provenance date (default: today, ISO format)"
    )
    p_new.set_defaults(func=_cmd_new)

    p_check = sub.add_parser("check", help="hard self-containment + structure gate")
    p_check.add_argument("file", help="HTML file to validate")
    p_check.set_defaults(func=_cmd_check)

    p_lint = sub.add_parser("lint", help="advisory pedagogy-checklist nudges")
    p_lint.add_argument("file", help="HTML file to lint")
    p_lint.set_defaults(func=_cmd_lint)

    p_themes = sub.add_parser("themes", help="list themes, or print one's tokens")
    p_themes.add_argument("name", nargs="?", help="theme to print (omit to list)")
    p_themes.set_defaults(func=_cmd_themes)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
