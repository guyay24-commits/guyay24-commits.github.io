---
name: publish-research
description: >-
  Use this skill when the user points to a research by its workspace name in the
  research-posts-pipeline repo (e.g. "workspace/2026-12-market-pricing-2027") and
  wants its full research report shown on guyay24-commits.github.io: pull the locked
  04_draft report, build every chart, diagram and decision card it asks for from
  02_data in the site's style, and publish it as a site report (opened in the landing-page modal, with live charts).
---

# Publish Research (Macro Lab → האתר)

The research repo (`guyay24-commits/research-posts-pipeline`) produces the words and the
data; this site draws the charts and shows the report. The research repo is **read-only**
from here: never write into its `05_charts/` or `06_output/` (those stages belong to its
own chart-builder and content-designer skills), and never edit its files.

## 1. Pull and find the locked files
1. `git pull` both repos. Note the research repo commit (`git log -1 --format=%h`).
2. Open `workspace/<name>/post.md` (question, status) and the newest `04_draft/README_vN.md`.
   It names the locked files. Use only those, for example:
   - `full_report_vN.md` — the full report (Hub), with `[VISUAL: viz_NN]` anchors and a
     `**מה רואים כאן:**` line after each one.
   - `visual_requests_vN.md` — per visual: family (`data_chart` / `mechanism_diagram` /
     `decision_card`), claim, source CSVs and fields in `02_data/`, key facts, mandatory
     caveat, source-and-date line.
   - `linkedin_carousel_vN.md` — the carousel copy. The finished carousel itself is not built here:
     when `06_output/carousel_manifest.json` exists and is owner-approved, import it unchanged with the
     `publish-carousel` skill (`src/scripts/import_carousel.py`); otherwise keep the existing one.
3. List `02_data/tables/` and open every CSV a visual request names. If a needed number is
   not in a CSV, take it only from the `02_data/analysis/` file and § that the request cites,
   and mark it `ANALYSIS` in `make_data.py`. If it is in neither: stop and tell the user.

## 2. Folder layout on the site
```
content/reports/<slug>/
  meta.json, body.html, charts.js     ← generated / read by build.py
  source/report.md                    ← exact copy of the locked full report
  source/header.html                  ← <header class="top">: kicker, h1, lead, hero svg #c1, legend, cap, nav
  source/viz.json                     ← per viz_NN: html (chart element), cap (source line), note (caveat)
  source/make_data.py                 ← reads the research CSVs → prints D (data.json)
  source/data.json                    ← output of make_data.py (commit it)
  source/charts.tpl.js                ← drawing code with `const D=__DATA__;`
```
Use slug of an existing post when replacing its report (keeps its carousel), or a new slug for a new post
(then add a `content/posts.json` entry; see `publish-post`).

## 3. Build the visuals (site style, not carousel style)
Read `design/design-tokens.json` (`report`, `roles`, `data_marks`) first.
- One accent series per chart: the series the claim is about. Everything else `--text` / `--text-muted` / `--text-faint`.
- Hollow circle = forecast or earlier value; filled circle = market / actual / current.
- Colors only through CSS variables (`var(--accent)` …) so dark/light switch without redraw.
- Charts are inline SVG drawn by JS from `clientWidth`, redrawn by a `ResizeObserver` on `#c1`;
  set `height` per layout. Below 560px: labels move above tracks, fewer ticks, no overlaps.
- SVG text has no CSS bidi isolation: run every label through the `bd()` helper in
  `charts.tpl.js` (RTL embedding for Hebrew, LTR for numbers inside it).
- `mechanism_diagram` and `decision_card` are HTML + CSS (`.mech`, `.dec` in `report.css`), not SVG.
- **Every chart is live** (builds on view, hover/tap tooltips, hint line) through the shared runtime
  `assets/js/report-live.js` (`window.RL`). Read `live-charts.md` in this folder before writing
  `charts.tpl.js`: start from its header, use `rv()` + `live()` + `tip()` for every SVG chart,
  `timeline()` for long time series, and end `draw()` with `stage()`. Never copy the runtime into
  a report; `check_site.py` fails a report whose charts ignore `RL`.
- Each figure gets: the `מה רואים כאן` line (from the report), the chart, a source line with dates
  (from the request), and the mandatory caveat (`שימו לב:`). Never mix log and simple returns on one scale.
- Never type a number into `charts.tpl.js` or `viz.json` that did not come from `02_data/`.

## 4. Generate and build
```bash
python3 content/reports/<slug>/source/make_data.py <research-repo>/workspace/<name> > content/reports/<slug>/source/data.json
python3 src/scripts/research_to_report.py <slug>     # body.html + charts.js; fails if an anchor has no viz.json entry
python3 src/scripts/build.py && python3 src/scripts/check_site.py
```
`research_to_report.py` keeps the report text as written: chapters become sticky sections,
`[VISUAL]` anchors become figures, `צלילה לאנליסטים` boxes become collapsed `<details>`,
signed numbers get `<bdi dir="ltr">`, `ב-2026` → `ב־2026`, `ת"א` → `ת״א`, `<!-- cov -->` is dropped.
Update `meta.json` (title, short_title, bar_label, description, og_title) and, when the post card
should describe the new research, the card fields in `content/posts.json` (edit the text in place;
do not reserialize the file).

## 5. Check, show, ask
1. The report opens only inside the landing modal (`/<slug>/` redirects to `/?post=<slug>`).
   Screenshots with Playwright (Chrome at `/usr/bin/google-chrome --no-sandbox`) of `/?post=<slug>`
   at 1440 and 390 wide, dark and light: every figure, no horizontal overflow, no console errors,
   no clipped or overlapping labels. Run the live-chart checks in `live-charts.md` and record a
   short screen video of the chart tour.
2. Before/after of the landing page from a `git worktree` of `main`.
3. Branch → commit → PR. Send the screenshots, then ask the user explicitly for merge approval.
