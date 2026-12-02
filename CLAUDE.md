# State of Agents

Standing report on AI agent payments onchain, by Enterprise Onchain (James Smith). Published at enterpriseonchain.com/state-of-agents and updated monthly.

## Design

**All design and front-end work must follow [DESIGN.md](DESIGN.md).** Read it before changing any markup, CSS, chart or copy. It defines the approved "Reconciliation" direction: color tokens, type scale, the working-paper grid, the reconciliation component, chart rules and what is not allowed (cards, rounded containers, gradients, decorative icons, all-caps labels, oversized headings). If a change needs something DESIGN.md does not cover, update DESIGN.md first and say so.

## Building

- Source lives in `site/`: `data.py` (every number on the page), `build.py` (renders charts as inline SVG and writes the HTML), `soa.css` (all styles, scoped under `.soa`).
- `python3 site/build.py` writes `dist/embed.html` (the fragment pasted into the Beehiiv page's custom HTML embed) and `dist/preview.html` (a standalone page for review).
- Review with Playwright: `python3 site/shoot.py` renders `dist/preview.html` at 1440px and 390px into `dist/shots/`. Look at the screenshots before shipping.

## Content rules

- US English, sentence case, no em dashes.
- Every figure has a unit, a period and a source. Numbers on the page come only from `site/data.py`.
- Charts never carry text that is not also in the HTML; every chart has a data table.
- The legacy February site (`index.html`, `report.html`, `style.css`, `script.js`, `slides/`) is kept for the record and is not part of the new design.
