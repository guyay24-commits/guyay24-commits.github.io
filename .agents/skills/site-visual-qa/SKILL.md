---
name: site-visual-qa
description: >-
  Use this skill after any design edit, token update, or newly published post
  to run automated link/token/RTL checks and verify the rendered landing page
  and reports across dark/light themes and desktop/mobile viewports.
---

# Site Visual & Compliance QA

Run this verification checklist before committing or deploying changes to
`guyay24-commits.github.io`.

## 1. Automated Static & Token Checks
Run the build and validator scripts:
```bash
python3 src/scripts/build.py
python3 src/scripts/check_site.py
```
Verify exit code `0`. The script checks:
- Exact sync between `design/design-tokens.json` and `assets/css/tokens.css` (including light-mode `--text-muted: #4F5E6E`).
- Zero broken local `href`/`src` links, images, slides, PDFs, CSS, JS, or fonts.
- Zero forbidden patterns (`Frank Ruhl Libre`, `fonts.googleapis.com`, `4px double`, `#587380`).
- Required RTL (`lang="he" dir="rtl"`), viewport, canonical, and Open Graph metadata.
- Clean repo root (no `(1)`/`(2)` upload duplicates or 0-byte files).

## 2. Live Browser Visual Verification
Start a temporary local static server (remember to stop it once verification finishes):
```bash
python3 -m http.server 8765
```
Delegate a visual check to the `browser` subagent covering:
1. **Landing page (`http://localhost:8765/`) — Desktop (~1280px) & Mobile (~390px):**
   - Dark theme (default) and Light theme (after clicking `#th`, confirm `localStorage.theme` persists and contrast is crisp).
   - Hero rosettes, masked 56px grid, typed CLI lines (visible ≥900px, hidden <900px), and 4 stats.
   - Carousel viewer (`.cr`): slide images load, prev/next arrows update `1 / N`, no broken images.
   - Report modal (`#rd`): clicking `.js-open-report` opens the report in the dialog, hides the report's `.bar`, syncs dark/light theme, and closes cleanly with `×` or `Escape`.
   - Zero console errors, zero failed network requests (especially local `.woff2` fonts), and zero horizontal overflow on mobile.
2. **Standalone Report (`http://localhost:8765/<slug>/`):**
   - Top `.bar` is visible when opened standalone, theme toggle `#tm` works.
   - Two-column sticky chapter layout (`1:2.35`) works at ≥900px and collapses cleanly to 1 column below 900px.
   - All inline SVG charts render cleanly with readable labels in both dark and light themes.
   - Caveat boxes (`.no`) show the `2px` right accent bar and tables display aligned `tabular-nums`.

## 3. Report Results Clearly
Summarize pass/fail status, list any visual or contrast adjustments made, and ensure the temporary HTTP server is stopped before finishing.
