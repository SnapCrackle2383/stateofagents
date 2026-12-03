# State of Agents: design system

Direction: **Reconciliation**. Approved by James Smith on December 2, 2026.

State of Agents is a standing report on what AI agents actually pay for onchain, published by Enterprise Onchain. The readers are people on bank digital-asset and treasury teams, payments and AI founders, journalists, and the LLMs that will quote it. The report's argument is that headline agent-payment numbers are mostly noise, and that what is left after filtering is small and real. So the design does what an auditor's working paper does: it shows the working. A total is listed, each adjustment is listed under it with a plain explanation, and the number that is left sits under a double rule in ledger green. Nothing is struck through: readers found strikes confusing, and a strike reads as calling someone's number false.

Every page and every future edit follows this file. If a change needs something this file does not cover, extend this file first.

## 1. Principles

1. **Show the working.** A number never appears alone if it was derived. Wherever we filter a figure, the reconciliation (total, adjustments, what is left) is on the page.
2. **One bold move.** The reconciliation itself, set like accounts: total, indented adjustments, and a ledger-green result under a double rule. It is used only where we take our own count of one population down, step by step: the opening. Figures from other counters or windows go in a measures table. No strike-throughs and no ticks anywhere. Everywhere else the page is quiet.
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
| `--ledger` | `#2F6B4F` | What is real: organic commerce, the result line of a reconciliation. |
| `--correction` | `#C8352B` | What was removed in charts: experimentation, noise. |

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
| Wordmark | Grotesk 600, "of" in Serif italic 400 | 132/120 · 60/58 | 600 | Once, at the very top: "State of Agents" with the year on a second line in `--graphite-2`, -0.045em. The page's h1. The only text bigger than the hero figure. |
| Hero figure | Grotesk | 144/136 · 88/84 | 600 | Retired on State of Agents in favor of the split bar (section 7). |
| Hero line | Grotesk | 28/36 · 21/28 | 500 | One sentence under the hero figure saying what it means. |
| Report title | Grotesk | 38/44 · 30/36 | 600 | Used only where a page has no wordmark. |
| Key figure | Grotesk | 64/64 · 48/48 | 600 | One per finding, in `--ledger`, under the h2, with a one-line label in Grotesk 500 19/26 beside or under it. |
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
- **Notes margin:** quotes only. Margin notes (caveats, definitions, asides) were removed on December 3, 2026 because they cluttered the page: a caveat that matters goes in the bullets, a source goes in the source line under the chart or table. On screens under 960px the notes fall below the main column, indented 24px with a 1px `--rule` left border.
- Sections are separated by a 1px `--rule` line across the content width and 96px of space (64px mobile). No background bands.
- Charts span the main column and may extend into the notes margin (7 + 3) when the chart is wide; never wider.

## 5. The reconciliation (signature component)

```
Paid through x402 and MPP      $2,276K
  less: in a loop   −524
  less: …                         …
Looks like real buying          $159K    (ledger green, 600, double rule above and below)
```

- A real `<table>` with a `<caption>`. Label column left, amount column right-aligned, tabular figures.
- The total and adjustments are graphite (adjustments graphite-2, indented). The result: label graphite 600, amount `--ledger` 600, with a 1px graphite rule above and a 3px double rule below.
- No strike-through, no tick and no animation. The page has no motion.
- Used only where our own count is reduced, step by step, to what is left.
- Every row carries a plain-language explanation under its label (Grotesk 15/22 or 14/20, graphite-2): what the line counts and why it is removed. A reader who has never heard of x402 should be able to follow the table without scrolling. Keep each to one or two short sentences.

## 6. Charts

- Inline SVG, generated from data in the build. Width 100% of the main column, height set by aspect.
- No chart titles inside the SVG. No legends when direct labels fit; label lines at their end, bars at their end.
- Axes: a graphite baseline only; value gridlines in `--rule` at most 4; tick labels grotesk 13px `--graphite-2`.
- Bars: square ends, 2px paper gap between stacked segments. Lines: 2px.
- Color by meaning: ledger for what looks like real buying, correction for money that went round in a loop or what was removed, pencil for everything else.
- Every chart is followed by its source line and a `<details>` table with the same numbers.

## 7. Components

- **Index (the short version):** a two-column ledger: finding (grotesk 17px, linked to its section) and its key figure right-aligned. Rules between rows. Not a bulleted list, not cards.
- **Quote:** serif italic 24px in the notes margin or the main column, preceded by a 2px `--graphite` rule 32px long; attribution below in grotesk 15px with a link to the timestamped source.
- **Measures table:** for figures from different counters or windows that must not be read as deductions. Columns: measure (with who counted and what it covers as a sublabel), value right-aligned. No double rule and no green. Our own figures sit in their own group under a thin graphite rule, labeled "Enterprise Onchain". The caption says plainly that the lines are not deductions.
- **Predictions:** a table with columns Prediction, Confidence, Test (how we will know). Confidence is a word (High, Medium, Lower), never a color badge.
- **Source list (Enterprise Onchain on Dune):** the last section. A numbered list of every public Dune query behind the page, grotesk 16/24, two columns on desktop and one on mobile, each a linked plain-language name followed by its query number in `--pencil` 13px. No icons, no cards.
- **Split bar (the opening):** directly under the cover, the total in one line ("Paid through x402 and MPP, January to November 2026" left, the total right in Grotesk 600 44px), what it is made of below in graphite-2, then one horizontal bar split in proportion: ledger for what looks like real buying, correction for loops, pencil for too few buyers, 3px paper gaps, square ends. Under each segment its dollar figure (Grotesk 600 32px in the segment's color; graphite-2 for pencil) and its share and label. On mobile the key stacks into rows. It replaces the single hero figure: readers must see where the total goes, not one percentage alone.
- **Cover wordmark:** the report's one logo, in the spirit of a16z's State of Crypto lockup, done in type only. "State *of* Agents" across the full content width, "of" in Source Serif italic, year below in `--graphite-2`. Then one standalone tagline that states the finding in a few words (Grotesk 600, 48/56 · 30/36, no period), as a16z does. Under it a 1px graphite rule and one line: "Enterprise Onchain" (graphite 600) left, the scope and period (graphite-2) right. No color band, no image, no green. The hero figure and takeaways then start at the left edge under it, spanning ref + main.
- **Case study box:** at most one per finding, for a real-world example readers are unlikely to know. A square box with a 1px graphite border (no fill, no radius, no shadow), a "Case study" label in grotesk 14px graphite-2, an h3 that states what happened, a two-line lede with date and whether real money moved, numbered steps (the steps are a real sequence; numbers in ledger), a "Why it matters" line, an optional quote and a source line.
- **Buttons:** only one, the subscribe action, as a graphite text link with underline or the host platform's own signup form. No pill buttons.

## 8. Writing

- **Skimmable first.** Readers skim and screenshot. Lead with the takeaway, then short bullets that each start with a bold number. One idea per line, no throat-clearing, no hedging words. Detail goes lower down or in notes.
- **Findings:** each finding is h2 claim, key figure with a one-line label, three bullets, one chart, its data table. No prose paragraphs.
- **Takeaway list:** up to five bullets under the hero, each a figure in Grotesk 600 followed by one plain sentence in Grotesk 500 19/28. Rules between rows, no bullet glyphs.

- US English, sentence case, no em dashes. Dates as December 2, 2026.
- Headings state findings ("A few dozen sellers take most of the money"), not topics.
- Every figure carries its unit and period. Every claim from outside carries its source and date.

## 9. Delivery

- The page lives on enterpriseonchain.com/state-of-agents as a Beehiiv page whose body is a custom HTML embed built from `site/` (`python3 site/build.py` writes `dist/embed.html` and a standalone `dist/preview.html`).
- All CSS is scoped under `.soa` so it does not collide with the Beehiiv theme. Fonts load from Google Fonts.
- Before shipping any change: render `dist/preview.html` with Playwright at 1440px and 390px, review the screenshots against this file, and fix what does not match.
