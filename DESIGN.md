# State of Agents: design system

Direction: **Reconciliation**. Approved by James Smith on December 2, 2026.

State of Agents is a standing report on what AI agents actually pay for onchain, published by Enterprise Onchain. The readers are people on bank digital-asset and treasury teams, payments and AI founders, journalists, and the LLMs that will quote it. The report's argument is that headline agent-payment numbers are mostly noise, and that what is left after filtering is small and real. So the design does what an auditor's working paper does: it shows the working. Headline numbers are struck through, the adjustments are listed, and the number that survives is ticked.

Every page and every future edit follows this file. If a change needs something this file does not cover, extend this file first.

## 1. Principles

1. **Show the working.** A number never appears alone if it was derived. Wherever we contest a figure, the reconciliation (claimed, adjustments, verified) is on the page.
2. **One bold move.** The strike-through in correction red, with its ticked counterpart, is the only signature device. It is used only where we reduce our own count of one population, step by step, to a verified figure: the opening and finding 1. Never strike a figure someone else published to measure something different (a protocol's total volume, another firm's estimate). Those go in a measures table. Everywhere else the page is quiet.
3. **Numbers are set like accounts.** Tabular figures, right-aligned in columns, with a consistent number of decimals in any one column. Units are always stated.
4. **The chart title is the claim.** Each chart answers one question. The title (in HTML, never baked into the image) states the finding; the line under it states the measure and units; the source sits under the chart.
5. **Readable by machines.** Every chart has its data in a real HTML table on the page, and the page carries schema.org JSON-LD. Text is never rendered inside images unless it is also in the HTML.
6. **Restraint.** No cards, rounded containers, shadows, gradients, decorative icons, all-caps labels, eyebrows above headings, middle-dot meta strings, arrow-suffixed links or dark "feature" bands.

## 2. Color

| Token | Hex | Use |
|---|---|---|
| `--paper` | `#F7F7F4` | Page background. A cool, uncoated off-white. Never cream. |
| `--graphite` | `#2B2B2B` | Primary text, verified figures, axis baselines. |
| `--graphite-2` | `#5E5E58` | Secondary text: sources, notes, captions (6.1:1 on paper). |
| `--pencil` | `#9A9A94` | Non-focal chart data and hairlines only. Never used for text. |
| `--rule` | `#DCDCD5` | Table rules and section dividers. |
| `--ledger` | `#2F6B4F` | What is real: organic commerce, verified figures, ticks. |
| `--correction` | `#C8352B` | What was removed: struck figures, experimentation, noise. |

Rules:
- Green and red carry meaning (real vs removed). Do not use them for anything else, including links.
- Links are graphite with a 1px underline in `--pencil`; the underline turns graphite on hover.
- Charts use at most three colors: ledger, correction, pencil. A fourth series folds into pencil or into a table.
- Contrast: body text is graphite on paper (13:1). Red and green text pass 4.5:1 on paper.

## 3. Type

Two families, clearly distinct:

- **Schibsted Grotesk** (500, 600): headings, figures, tables, chart labels, the reconciliation, navigation. Always with `font-variant-numeric: tabular-nums lining-nums` where numbers align.
- **Source Serif 4** (400, 400 italic, 600): prose, notes and quotes. Old-style figures are allowed in running prose only (`font-variant-numeric: oldstyle-nums proportional-nums`).

Scale (desktop / mobile), set on a 4px baseline:

| Role | Family | Size / line-height | Weight | Notes |
|---|---|---|---|---|
| Report title | Grotesk | 38/44 · 30/36 | 600 | The largest type on the page. No heading is bigger. |
| Finding title (h2) | Grotesk | 28/34 · 23/30 | 600 | States the claim in a sentence, sentence case. |
| Reconciliation figure | Grotesk | 28/34 · 22/28 | 500 | Tabular. The verified figure is 600. |
| Sub-head (h3) | Grotesk | 19/26 | 600 | |
| Body | Serif | 19/31 · 17/28 | 400 | Measure 60 to 68 characters. |
| Quote | Serif italic | 24/34 · 20/30 | 400 | Attribution in grotesk 15/22. |
| Table, data | Grotesk | 16/24 | 500 | Tabular figures. |
| Note, source, caption | Grotesk | 14/20 | 500 | `--graphite-2`. |

No letter-spacing on running text. Headings get -0.01em. Nothing is set in all caps.

## 4. Layout

A working-paper grid: a narrow reference margin, a main column and a notes margin.

```
| ref |        main (claim, reconciliation,       |  notes   |
| 2/12|        prose, chart, table)  7/12          |  3/12    |
```

- Content width 1200px max; columns 2 / 7 / 3 with 32px gutters. Everything is left-aligned. Nothing is centered.
- **Ref margin:** the finding number and a one- or two-word topic in grotesk 14px, sentence case ("3 Concentration"). Findings are a real sequence (they are cited as "chart 11" in the text), so numbering is meaningful.
- **Main column:** claim (h2), reconciliation or key figure line, prose, chart, source, data table (in a `<details>` element).
- **Notes margin:** caveats and quotes, set like auditor's notes. On screens under 960px the notes fall below the main column, indented 24px with a 1px `--rule` left border.
- Sections are separated by a 1px `--rule` line across the content width and 96px of space (64px mobile). No background bands.
- Charts span the main column and may extend into the notes margin (7 + 3) when the chart is wide; never wider.

## 5. The reconciliation (signature component)

```
Claimed lifetime volume        $250.0M   (struck, correction red)
  less: self-payments and bulk  −197.3
  less: …                        …
Commerce (TRM Labs)             $25.6M  ✓ (ledger green tick)
```

- A real `<table>` with a `<caption>`. Label column left, amount column right-aligned, tabular figures.
- Struck amounts: `text-decoration: line-through 2px var(--correction)`, color graphite-2. The verified amount: graphite 600, followed by a hand-drawn tick SVG (14px, `--ledger`, stroke 2px), with `aria-label="verified"`.
- The strike line may draw once on page load (420ms, ease-out). This is the only animation on the page, and it is removed under `prefers-reduced-motion`.
- Used only where a claimed figure is reduced to a verified one.
- Every row carries a plain-language explanation under its label (Grotesk 15/22 or 14/20, graphite-2): what the line counts and why it is removed. A reader who has never heard of x402 should be able to follow the table without scrolling. Keep each to one or two short sentences.

## 6. Charts

- Inline SVG, generated from data in the build. Width 100% of the main column, height set by aspect.
- No chart titles inside the SVG. No legends when direct labels fit; label lines at their end, bars at their end.
- Axes: a graphite baseline only; value gridlines in `--rule` at most 4; tick labels grotesk 13px `--graphite-2`.
- Bars: square ends, 2px paper gap between stacked segments. Lines: 2px.
- Color by meaning: ledger for organic commerce or what is real, correction for experimentation or what was removed, pencil for everything else.
- Every chart is followed by its source line and a `<details>` table with the same numbers.

## 7. Components

- **Index (the short version):** a two-column ledger: finding (grotesk 17px, linked to its section) and its key figure right-aligned. Rules between rows. Not a bulleted list, not cards.
- **Quote:** serif italic 24px in the notes margin or the main column, preceded by a 2px `--graphite` rule 32px long; attribution below in grotesk 15px with a link to the timestamped source.
- **Measures table:** for figures from different counters or windows that must not be read as deductions. Columns: measure (with who counted and what it covers as a sublabel), value right-aligned. No strike, no tick, no double rule. Our own figures sit in their own group under a thin graphite rule, labeled "Enterprise Onchain". The caption says plainly that the lines are not deductions.
- **Predictions:** a table with columns Prediction, Confidence, Test (how we will know). Confidence is a word (High, Medium, Lower), never a color badge.
- **Buttons:** only one, the subscribe action, as a graphite text link with underline or the host platform's own signup form. No pill buttons.

## 8. Writing

- US English, sentence case, no em dashes. Dates as December 2, 2026.
- Headings state findings ("A few dozen sellers take most of the money"), not topics.
- Every figure carries its unit and period. Every claim from outside carries its source and date.

## 9. Delivery

- The page lives on enterpriseonchain.com/state-of-agents as a Beehiiv page whose body is a custom HTML embed built from `site/` (`python3 site/build.py` writes `dist/embed.html` and a standalone `dist/preview.html`).
- All CSS is scoped under `.soa` so it does not collide with the Beehiiv theme. Fonts load from Google Fonts.
- Before shipping any change: render `dist/preview.html` with Playwright at 1440px and 390px, review the screenshots against this file, and fix what does not match.
