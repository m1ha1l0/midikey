# letbe-ds findings (midikey)

> **Frozen on 2026-12-15.** This log is kept as history. New letbe-ds findings for this project are tracked outside this repo.

Gaps found while consuming letbe-ds v1.24.0. For handover to a letbe-ds session.

## card-clips-dropdown — 2026-11-18
- **What:** a `data-lb-select` inside `.lb-card` opens its list inside the card, and `.lb-card { overflow: hidden }` cuts the list off at the card edge.
- **Where:** `components.css` `.lb-card`, `lb.js` `Select` (list is appended to `.lb-select-wrap`, not portalled).
- **Workaround here:** the instrument field sits on the page, outside any card. Marker `DS-WORKAROUND(card-clips-dropdown)` in `midikey/ui/index.html`.
- **Ask:** let dropdown lists escape cards (portal/fixed positioning or popover API), or document that form fields with popups must not sit in a card.

## no-fallback-for-older-chromium — 2026-11-18
- **What:** the shadow and focus-ring tokens (`--lb-shadow-1..4`, `--lb-shadow-ring` in `theme.css`) are built with `color-mix()`. Components also use `color-mix()` (59×), `:has()` (40×) and `@container` (3×). There are no `@supports` fallbacks.
- **Where it bites:** Qt WebEngine 6.4, which ships with stock Ubuntu 24.04 (Chromium 102). `color-mix()` needs Chromium 111 and `:has()` needs 105, so there shadows and focus rings don't draw. In midikey this affects only the dropdown list shadow and the keyboard-focus ring. Layout, colours and every control still work.
- **Workaround here:** none. midikey accepts the missing shadows on stock 24.04, and TUXEDO OS (Qt 6.10) renders everything.
- **Ask:** either plain rgba fallbacks for the shadow and ring tokens (e.g. `0 1px 2px 0 rgb(… / 8%)`), or a documented minimum browser engine (Chromium 111+ / Safari 16.2+ / Firefox 113+).
