# letbe-ds findings (midikey)

Gaps found while consuming letbe-ds v1.24.0. For handover to a letbe-ds session.

## card-clips-dropdown — 2026-11-18
- **What:** a `data-lb-select` inside `.lb-card` opens its list inside the card, and `.lb-card { overflow: hidden }` cuts the list off at the card edge.
- **Where:** `components.css` `.lb-card`, `lb.js` `Select` (list is appended to `.lb-select-wrap`, not portalled).
- **Workaround here:** the instrument field sits on the page, outside any card. Marker `DS-WORKAROUND(card-clips-dropdown)` in `midikey/ui/index.html`.
- **Ask:** let dropdown lists escape cards (portal/fixed positioning or popover API), or document that form fields with popups must not sit in a card.
