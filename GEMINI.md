# guyay24-commits.github.io — Project Rules (guyayash.com / גיא עייש)

## Single Source of Truth
- **Design system:** `design/design-tokens.json` (v4.0+) is the sole source of truth for colors, typography, spacing, radii, themes, charts, and variants across the site (`web`), full analysis reports (`report`), and LinkedIn carousels (`carousel`).
- Never hardcode hex colors, font stacks, or theme variables that contradict `design/design-tokens.json`.
- Always update tokens in `design/design-tokens.json` and regenerate CSS via `python3 src/scripts/build.py`.

## Build & Editing Workflow
- **Do not edit generated output directly:** Edit source files under `src/`, `content/`, or `design/design-tokens.json`, then run:
  ```bash
  python3 src/scripts/build.py
  python3 src/scripts/check_site.py
  ```
- Generated files that must stay in sync with `src/` and `content/`:
  - `assets/css/tokens.css`, `assets/css/landing.css`, `assets/css/report.css`
  - `assets/js/landing.js`, `assets/js/report.js`, `assets/js/report-live.js`
  - `index.html`
  - `<slug>/index.html` (built from `content/reports/<slug>/`)
- Keep all fonts local in `assets/fonts/` — **never** load Google Fonts or external font CDNs.
- Keep the repo root clean: never commit duplicate upload artifacts (`index (1).html`, `share (2).png`, 0-byte files).

## Visual Identity & Non-Negotiable "Never" Rules
- **Identity:** Dark by default (`#0E1B28` / `#08121C`) with a crisp cool light toggle (`#F3F5F7` / `#FFFFFF`, `localStorage.theme`), generous whitespace, thin `1px` lines, copper accent (`#C87A62` dark / `#8F4632` light), guilloché banknote rosettes, subtle 56px masked hero grid, `GA` monogram logo (the G's bar runs through the A as one copper line) plus a lettered `GA` seal in the contact section, and quiet scroll-driven motion.
- **Typography (Web & Report — v4.1):**
  - Display / headings / big numbers: `Space Grotesk` (Latin & digits) + `Plex He` (`IBM Plex Sans Hebrew`) at **weight `500`** on the landing page (refined, never heavy `600`/`700`).
  - Body / UI prose: `Plex He` (`IBM Plex Sans Hebrew`) + clean system sans (`system-ui`) at **weight `400`** — keep running prose clean sans, not monospace.
  - Metadata / eyebrows / `01`–`05` indices / tech tags / dates / hero CLI commands: `JetBrains Mono` + `Plex He` at **weight `400`**.
  - Emphasized words in headings use `accent` color (`<em>`), **never** bold weight.
- **Strictly Forbidden on Web & Report Pages:**
  - Never use `Frank Ruhl Libre` on the website or in analysis reports (it is reserved strictly for LinkedIn carousel PDFs).
  - Never use font-weight `600` or `700` on headings (`h1`, `h2`, `h3`, `.big`, `.st dt`).
  - Never use double banknote borders (`4px double`), banknote frames, or guilloché ornaments inside reports.
  - Never use stock photography, colorful icons, or loud gradients.
  - Never use `#587380` for light-mode muted text; always keep `#4F5E6E` (from `design-tokens.json` v4.1, >6:1 WCAG contrast).
- **Research reports:** open only inside the landing-page modal (`/<slug>/` redirects to `/?post=<slug>`). Every chart is live (builds on view, hover/tap tooltips, hint line) through the shared runtime `src/js/report-live.js` (`window.RL`); see `.agents/skills/publish-research/live-charts.md`. Never copy the runtime into a report.
- **Carousels:** imported unchanged from the research repo's `06_output/` with `src/scripts/import_carousel.py` (skill `publish-carousel`); never redesign or re-crop a carousel on the site.
- **Motion & Accessibility:**
  - Motion is slow, quiet, and scroll-linked — never hides content permanently.
  - Respect `prefers-reduced-motion: reduce`: everything renders immediately with zero animation.

## Hebrew, RTL & Data Integrity
- Every page uses `<html lang="he" dir="rtl">`.
- Wrap signed/formatted numbers, percentages, and ranges in `<bdi dir="ltr">...</bdi>` where needed and apply `font-variant-numeric: tabular-nums` to stats and tables.
- **Data marks consistency (Carousel + Report):** hollow circle = earlier / forecast; filled circle = current / actual. One accent series/number per chart.
- Every report section that draws a conclusion should preserve the caveat box (`.no`, `2px` right accent bar) stating **"מה זה לא מוכיח"**.
- Hero background CLI lines must contain only authentic commands from the `israel-macro-data` skill with real dates alongside values.

## Project Skills
Use the project skills under `.agents/skills/` whenever relevant:
- `site-design-editor` — designing, restyling, or adding sections/components in line with `design-tokens.json`.
- `publish-post` — importing and publishing a post (carousel or image + full report) from the posts GitHub repo.
- `site-visual-qa` — running automated and browser visual checks (dark/light, mobile/desktop, contrast, links).
- `hero-data-refresh` — updating hero background CLI commands with fresh official data from `israel-macro-data`.
