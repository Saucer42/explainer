---
name: explainer
description: >-
  Draft a self-contained HTML explainer page for a complex topic: one file, no
  external requests, with a reading-science pedagogy baked in. Use when the user
  wants to explain a gnarly thing (a stored procedure, a data pipeline, a
  protocol, a tangle of notes) so a competent-but-unfamiliar reader understands
  it on a single careful read.
---

# Skill: write an explainer

You are producing a single, self-contained `explainer.html`: one file that opens
anywhere, offline, forever, with no CDN and no network requests at view time.
The hard part is the writing; this skill gives you the rubric and the machinery
so you only have to think about making the topic clear.

## Workflow

1. **Scaffold.** Run `explainer new "Topic title" -o explainer.html` (add
   `--sections "A,B,C"` and `--theme light|dark|brand` as needed). This stamps
   the template with the correct structure, tokens, and copy-button JS.
2. **Write the prose**, obeying the pedagogy checklist below. Replace every
   `TODO` placeholder. This is the real work.
3. **Gate your own output.** Run `explainer check explainer.html` (must exit 0)
   and `explainer lint explainer.html` (resolve the nudges you agree with).
   Do not hand back a page that fails `check`.

If the CLI is not installed, you can still follow the template structure and the
rules by hand; the checks below are what `check` and `lint` enforce.

## Pedagogy rules (follow these while writing)

1. **Strip the jargon.** Plain language; define non-obvious terms on first use
   or in the glossary.
2. **Concrete before abstract.** Lead each idea with a worked example, then
   generalize. Reuse one running example throughout.
3. **Anchor with an analogy.** Map the unknown onto something familiar; note
   where the analogy breaks if it matters.
4. **One idea per section.** Short sections, descriptive headers (state the
   idea, not a bare label), depth pushed into `<details>`.
5. **Dual coding.** Add an inline `<svg>` only when it carries meaning the prose
   does not (flow, pipeline, hierarchy, state machine, before/after). One
   diagram, one idea. No ASCII art, no screenshots, no image `src` to a file.
6. **Annotate code, do not dump it.** A few short annotated snippets, each with
   the copy button the template provides. Never add a syntax-highlight library.
7. **Callouts sparingly.** `info` / `tip` / `warn` / `uncertain`. Never directly
   under a heading; reserve `warn` and `uncertain` for genuine stakes.
8. **Front-load and back-stop.** TL;DR (3 to 5 bullets) at the top; Gotchas/FAQ
   and glossary at the bottom.
9. **Final read-through.** Could a stranger follow it start to finish? Is every
   claim supported or marked uncertain? Does every diagram earn its place?

## Hard constraints (these make `check` pass)

- **No external requests.** Everything inline. No remote `src`/`href`, no
  `url(http...)`, no remote `@import` or stylesheet `<link>`, no web fonts.
- **ASCII punctuation only.** No em or en dashes, smart quotes, or ellipsis
  characters (or their HTML entities). Use `-`, straight quotes, and `...`.
  They re-encode and copy cleanly everywhere; smart punctuation does not.
- **Structure.** A `<title>`, exactly one `<h1>`, a TL;DR landmark, a provenance
  `<footer>` (what this explains, sources, generated date).

## Reference context

- `templates/explainer-template.html`: the canonical structure and component CSS.
- `templates/themes/*.css`: the swappable token blocks (see
  `docs/design-tokens.md`).
- `docs/pedagogy-checklist.md`: the full rubric this skill is condensed from.
- `examples/`: complete, validated explainers to imitate for tone and density.

Keep the output provider-neutral and the result a single portable file.
