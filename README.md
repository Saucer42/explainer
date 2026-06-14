# explainer

**A toolkit for self-contained HTML explainer pages.** One HTML file. No
external requests, no CDN, no build step at view time. It pairs a
reading-science pedagogy with a themeable design-token system and a small
scaffolding CLI, so the output is a single portable `explainer.html` you can
email, commit, or open offline forever.

Most docs either dump a wall of reference text or hide behind a heavyweight site
generator. Neither helps a competent-but-unfamiliar reader actually *understand*
a gnarly thing (a stored procedure, a data pipeline, a protocol, a tangle of
notes) on one careful read. `explainer` encodes what is known about how people
learn (concrete before abstract, dual coding, progressive disclosure) into a
template plus a checklist plus a scaffolder.

The differentiator versus a generic static-site generator: **one self-contained
file, zero dependencies at view time, and an opinionated pedagogy baked in.**

---

## See it first

The example gallery is the fastest way to get the idea. Each is a single file
that opens anywhere:

- [`examples/bloom-filter.html`](examples/bloom-filter.html) - how a Bloom
  filter answers set membership, with an SVG diagram and annotated code.
- [`examples/write-ahead-log.html`](examples/write-ahead-log.html) - how a
  write-ahead log survives a crash, with a sequence diagram.

More in [`examples/`](examples/README.md).

---

## Quickstart

```
pip install explainer        # or: pip install -e .  from a checkout

explainer new "How our billing retry loop works" -o explainer.html
#   ... fill in the TODO placeholders with your prose ...
explainer check explainer.html   # hard gate: self-contained + structurally complete
explainer lint  explainer.html   # advisory: pedagogy nudges
```

`explainer new` stamps a fresh page from the template with the right structure
(TL;DR, body sections, gotchas/FAQ, glossary, provenance footer), the chosen
theme's tokens, and the inline copy-button JavaScript already wired up. You write
the prose; the machinery keeps it self-contained.

### CLI

```
explainer new "Topic title" [-o out.html] [--theme light|dark|brand]
                            [--sections "A,B,C"] [--subtitle ...] [--eyebrow ...]
explainer check FILE.html      # self-containment + structure gate (exits non-zero on failure; good for CI)
explainer lint  FILE.html      # advisory pedagogy-checklist hits (always exits 0)
explainer themes [NAME]        # list themes, or print one theme's tokens
explainer --version
```

You can also run it as `python -m explainer ...`.

---

## The pedagogy rubric

This is the real differentiator, and the project's intellectual core. The short
version:

1. **Strip the jargon** - plain language; define terms on first use.
2. **Concrete before abstract** - lead with a worked example, reuse one running
   example.
3. **Anchor with an analogy** - map the unknown onto the familiar.
4. **One idea per section, revealed in layers** - descriptive headers, depth in
   `<details>`.
5. **Dual coding** - an inline SVG only when it carries meaning the prose does
   not.
6. **Annotate code, do not dump it** - short annotated snippets with copy
   buttons, no highlight library.
7. **Callouts sparingly** - never under a heading; reserve `warn`/`uncertain`
   for real stakes.
8. **Front-load and back-stop** - TL;DR at top; gotchas/FAQ and glossary at
   bottom.
9. **Final read-through** - could a stranger follow it, end to end?

The full rubric, including which parts the tools enforce, is in
[`docs/pedagogy-checklist.md`](docs/pedagogy-checklist.md). The mechanically
checkable subset is what `explainer lint` and `explainer check` automate.

---

## Theming and design tokens

Every page is styled from one small block of CSS custom properties in `:root`.
Swap that block and the whole page reskins, with no markup changes. Three themes
ship in the box:

- **light** (default) - neutral, and honors `prefers-color-scheme` (dark OS
  readers get a comfortable dark variant automatically, no JS, no flash).
- **dark** - a single forced dark palette.
- **brand** - a customization *example* showing how to carry a house palette
  through the same tokens.

```
explainer themes              # list them
explainer themes brand        # print the brand token block
```

The token reference and a guide to writing your own theme are in
[`docs/design-tokens.md`](docs/design-tokens.md).

---

## Using it with an AI coding agent

The hard part of a good explainer is the *writing*, and LLMs are good at that
*when given the rubric and the template*. This repo ships
[`SKILL.md`](SKILL.md): a provider-neutral skill that instructs a coding agent
(Claude Code or any other) to draft an explainer that obeys the pedagogy
checklist, emit the template, and then run `explainer check` / `explainer lint`
on its own output as a self-gate.

That turns the repo from "a template" into "a repeatable way to produce good
explainers."

---

## What `check` guarantees

`explainer check` exits non-zero (so it can gate CI) if a page would not be
truly self-contained or is structurally incomplete:

- **No external requests:** no remote `src`/`href`, no `url(http...)`, no remote
  `@import` or stylesheet `<link>`, no web fonts.
- **No banned punctuation:** em and en dashes, smart quotes, and ellipsis
  characters (and their HTML entities) anywhere, including inside `<script>`.
  Default to ASCII; it re-encodes and copies cleanly everywhere.
- **Structure present:** a `<title>`, exactly one `<h1>`, a TL;DR landmark, and a
  provenance `<footer>`.

---

## Development

```
pip install -e .[ ] ; pip install pytest
python -m pytest          # 44 tests: golden scaffolds, check + lint fixtures
```

Project layout:

```
src/explainer/
  templates/explainer-template.html   # the canonical single-file template
  templates/themes/{light,dark,brand}.css
  scaffold.py   validate.py   pedagogy.py   cli.py
docs/           # pedagogy-checklist.md, design-tokens.md
examples/       # the validated gallery
tests/          # golden files + check/lint fixtures
```

---

## License

MIT. See [LICENSE](LICENSE).
