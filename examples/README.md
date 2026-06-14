# Example gallery

Complete, validated explainer pages. Each is a single self-contained HTML file:
open it directly in a browser, no build step, no network. Each one passes both
`explainer check` and `explainer lint` cleanly, so they double as a reference for
tone, density, and what a finished page looks like.

| File | Topic | Shows off |
| ---- | ----- | --------- |
| [`bloom-filter.html`](bloom-filter.html) | How a Bloom filter answers "is this in the set?" | a worked add/lookup example, an SVG bit-array diagram, a `warn` callout for the no-delete gotcha |
| [`write-ahead-log.html`](write-ahead-log.html) | How a write-ahead log lets a database survive a crash | an analogy (the surgeon's whiteboard), an SVG sequence diagram, the commit path annotated |

To open one:

```
# macOS
open bloom-filter.html
# Linux
xdg-open bloom-filter.html
```

To verify they are still self-contained after an edit:

```
explainer check bloom-filter.html
explainer lint  bloom-filter.html
```
