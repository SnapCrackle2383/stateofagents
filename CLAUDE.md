# State of Agents

Standing report on AI agent payments onchain, by Enterprise Onchain (James Smith). Published at enterpriseonchain.com/state-of-agents.

## Design

**All design and front-end work must follow [DESIGN.md](DESIGN.md).** Read it before changing any markup, CSS, chart or copy. It defines the approved "Reconciliation" direction: color tokens, type scale, the working-paper grid, the reconciliation component, chart rules and what is not allowed (cards, rounded containers, gradients, decorative icons, all-caps labels, oversized headings). If a change needs something DESIGN.md does not cover, update DESIGN.md first and say so.

## Building

- Source lives in `site/`: `data.py` (every number on the page), `build.py` (renders charts as inline SVG and writes the HTML), `soa.css` (all styles, scoped under `.soa`).
- `python3 site/build.py` writes `dist/embed.html` (the full page fragment) and `dist/preview.html` (a standalone page for review).
- The Beehiiv page at enterpriseonchain.com/state-of-agents holds two sections: a custom HTML block containing `dist/loader.html`, which fetches `dist/embed.html` from raw.githubusercontent.com at a pinned commit (jsDelivr refuses this repo: over its 50 MB package limit), and a native plain-text section of the twelve findings for search and AI readers.
- To update the page: rebuild, commit and push, then change the commit hash in the loader on the Beehiiv block, update the plain-text section if any finding changed, and publish in Beehiiv.
- Review with Playwright: `python3 site/shoot.py` renders `dist/preview.html` at 1440px and 390px into `dist/shots/`. Look at the screenshots before shipping.

## Content rules

- US English, sentence case, no em dashes.
- Every figure has a unit, a period and a source. Numbers on the page come only from `site/data.py`.
- Charts never carry text that is not also in the HTML; every chart has a data table.
- The legacy February site (`index.html`, `report.html`, `style.css`, `script.js`, `slides/`) is kept for the record and is not part of the new design.
