# Design tokens and theming

Every explainer page is styled entirely from a small block of CSS custom
properties (the design tokens) declared in `:root`. The component CSS never
hard-codes a color, font, or size; it only reads from these tokens. That is what
makes a theme swap a one-block change: **replace the `:root` block and the whole
page reskins**, with zero changes to the markup or the component styles.

In the template, the token block is delimited so tooling can find and replace it:

```css
/* THEME:START */
:root { /* ...tokens... */ }
/* THEME:END */
```

`explainer new --theme <name>` swaps everything between those markers for the
chosen theme file. `explainer themes` lists the themes; `explainer themes <name>`
prints one to stdout.

## The token reference

### Color roles

| Token            | Controls                                              |
| ---------------- | ----------------------------------------------------- |
| `--bg`           | page background                                       |
| `--surface`      | raised surfaces: TL;DR box, code captions, `details`  |
| `--text`         | body text                                             |
| `--muted`        | secondary text: subtitle, captions, footer            |
| `--border`       | hairlines and component borders                       |
| `--accent`       | primary accent: eyebrow, links-on-accent, focus ring  |
| `--accent-fg`    | text/!icon on top of `--accent`                       |
| `--link`         | inline link color                                     |

### Callout accents

Each callout has a line color and a soft fill. The callout also carries a text
label, so meaning never depends on color alone.

| Token / fill                       | Callout meaning                        |
| ---------------------------------- | -------------------------------------- |
| `--info` / `--info-bg`             | orientation, neutral notes             |
| `--tip` / `--tip-bg`               | practical advice                       |
| `--warn` / `--warn-bg`             | genuine hazards and guardrails         |
| `--uncertain` / `--uncertain-bg`   | interpretation you are not sure of     |

### Code surface

| Token        | Controls                  |
| ------------ | ------------------------- |
| `--code-bg`  | code block background     |
| `--code-fg`  | code block foreground     |

### Typography and layout

| Token         | Controls                                            |
| ------------- | --------------------------------------------------- |
| `--font-sans` | body font stack (system fonts only, no web fetch)   |
| `--font-mono` | monospace stack for code                            |
| `--fs-*`      | the type scale: eyebrow, small, body, h3, h2, h1    |
| `--lh-body`   | body line height                                    |
| `--maxw`      | max content width (measure)                         |
| `--space`     | base spacing unit                                   |
| `--radius`    | corner radius                                       |

## The bundled themes

- **light** (default): a neutral light palette that honors
  `prefers-color-scheme`. A reader on a dark OS automatically gets a comfortable
  dark variant, with no JavaScript and no flash of the wrong theme.
- **dark**: a single, deliberate dark palette that ignores the OS preference.
- **brand**: a customization *example*, not a brand. It shows how to carry a
  house palette (here a warm teal on paper, with a serif body font) through the
  same token names. Copy it and change the values to make it yours.

## Writing your own theme

1. Copy a bundled theme, for example `explainer themes light > my-theme.css`.
2. Change the token values. Keep every token name; the component CSS depends on
   all of them being defined.
3. Check contrast. Body text on `--bg` and on `--surface` should clear WCAG AA
   (about 4.5:1). Each callout line color should be legible on its own fill.
4. Drop the new `:root` block between the `/* THEME:START */` and
   `/* THEME:END */` markers of a page, or place the file in the package's
   `templates/themes/` directory so `--theme my-theme` finds it.

## Accessibility baseline (built into the template)

- Semantic landmarks: `header`, `main`, `footer`, labeled sections.
- A skip link to the main content.
- Visible focus rings via `:focus-visible`.
- `prefers-color-scheme` honored by the default theme.
- `prefers-reduced-motion` respected: all animation and smooth scrolling is
  disabled when the reader asks for it.
- Color is always paired with a text label (callouts, code captions).
