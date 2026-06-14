# The explainer pedagogy checklist

This is the intellectual core of the project: a short, opinionated rubric for
making a complex thing clear on a single careful read. It encodes a few durable
findings about how people learn (concrete before abstract, dual coding,
progressive disclosure) into something you can actually check against.

The full rubric is below. The **mechanically checkable** subset is enforced by
`explainer lint` (advisory) and `explainer check` (hard gate); each item notes
whether a tool can see it.

---

## 1. Strip the jargon

Use plain language. Define any non-obvious term on first use, or link it to the
glossary. A reader should never have to already know the thing you are
explaining in order to follow the explanation.

> Tool: partial. `lint` cannot judge prose, but the glossary section gives every
> introduced term a home.

## 2. Concrete before abstract

Lead each concept with a worked example, then generalize from it. Pick **one
running example** and reuse it across sections so the reader builds on a single
mental model instead of juggling several. The abstraction lands once the
concrete case has made it inevitable.

## 3. Anchor with an analogy

Map the unknown onto something the reader already knows (a coat-check room, a
surgeon's whiteboard). If the analogy breaks down somewhere that matters, say
where. A good analogy is a ladder, not a cage.

## 4. One idea per section, revealed in layers

Keep sections short. Give each a **descriptive header that states the idea**,
not a bare label: "Why no is certain but yes is only probable" beats
"Details". Push depth (derivations, edge cases, full parameter lists) into
`<details>` blocks so the main thread stays readable and the curious can still
dig in.

> Tool: `lint` warns on bare one-word section headings and nudges if no
> `<details>` disclosure is used.

## 5. Dual coding: a diagram only when it carries meaning the prose does not

Pair prose with a diagram when, and only when, the diagram shows something words
struggle with. One diagram should carry one idea. Use **inline SVG**, never ASCII
art and never a screenshot (a screenshot is an external dependency in spirit and
often in fact).

Decision rule for what gets a diagram:

| The content is...                                  | Use      |
| -------------------------------------------------- | -------- |
| a definition, a rule, a sequence of steps in words | text     |
| spatial or relational: flow, pipeline, hierarchy, state machine, before/after | inline SVG |
| something you only understand by manipulating it   | a rare, gated interactive widget |

> Tool: `lint` nudges toward a diagram on long pages that have no SVG at all.

## 6. Annotate code, do not dump it

Three or four short, annotated snippets beat one wall of code. Say what each
piece does and why, before or beside it. Every code block gets a copy button.
Never pull in a syntax-highlighting library; that is an external dependency and
breaks the one-file promise.

> Tool: `lint` flags any code block without a copy button.

## 7. Callouts sparingly

Callouts (`info` / `tip` / `warn` / `uncertain`) interrupt the read, so spend
them carefully. Never place one directly under a heading; let the prose open the
section first. Reserve `warn` and `uncertain` for genuine stakes, so they keep
their weight. Each callout pairs a color with a text label, so its meaning
survives grayscale printing and color blindness.

> Tool: `lint` flags a callout that immediately follows a heading.

## 8. Front-load and back-stop

Put a TL;DR (3 to 5 bullets) at the very top for the reader who reads nothing
else, and put the Gotchas/FAQ and glossary at the bottom for the reader who
needs to go further. The middle is the careful single read.

> Tool: `lint` checks the TL;DR exists with 3 to 5 bullets. `check` requires a
> TL;DR landmark and a provenance footer.

## 9. The final read-through

Read it once as a stranger would. Could they follow it start to finish? Is every
claim either supported or explicitly marked uncertain? Does every diagram earn
its place, or is it decoration? Cut anything that does not pull its weight.

---

## A note on the convention for stakes and provenance

The original house style this grew from mapped specific section kinds
(Ownership, Interpretation, Caveats, Guardrails, Validation) onto callouts and a
provenance footer. That mapping is a useful *convention*, not a requirement:

- **uncertain** callout: interpretation you are not fully sure of; mark it so a
  reader does not take it as settled.
- **warn** callout: a guardrail or genuine hazard ("this can lose an
  acknowledged commit").
- **info** / **tip** callouts: orientation and practical advice.
- **provenance footer**: ownership and validation; what this explains, where it
  comes from, and when it was generated.

Adopt it, adapt it, or ignore it. Nothing in the pedagogy or the rendering
depends on it.

---

## The mechanical subset (what the tools enforce)

`explainer check` (hard, exits non-zero on failure):

- No external requests: no remote `src`/`href`, no `url(http...)`, no remote
  `@import` or stylesheet `<link>`.
- No banned punctuation anywhere (including inside `<script>`): em and en dashes,
  smart quotes, the ellipsis character, and their HTML entities. Default to
  ASCII, which copies and re-encodes cleanly everywhere.
- Structure present: a `<title>`, exactly one `<h1>`, a TL;DR landmark, a
  `<footer>`.

`explainer lint` (advisory, always exits zero):

- TL;DR present with 3 to 5 bullets.
- At least one `<details>` disclosure.
- Every code block has a copy button.
- No callout immediately follows a heading.
- Banned punctuation and external requests (mirrored as warnings).
- A long page with no SVG (nudge toward a diagram).
- Bare one-word section headings (nudge toward descriptive headers).
