---
name: site-design-editor
description: >-
  Use this skill whenever the user asks to improve, redesign, restyle, critique,
  or add new sections or components to guyay24-commits.github.io (landing page
  or analysis reports) while staying faithful to the "ערך נקוב" design system.
---

# Site Design Editor ("ערך נקוב")

Follow this procedure whenever modifying or critiquing the visual design, layout,
typography, motion, or components of the website or its analysis reports.

## 1. Ground Every Decision in the Design System
1. Read `design/design-tokens.json` before proposing or making any CSS/HTML edit.
2. Identify which surface is being edited:
   - **`web`** (landing page): `src/templates/landing.html`, `src/styles/landing.css`, `src/js/landing.js`, `content/site.json`.
   - **`report`** (in-depth analysis): `src/templates/report.html`, `src/styles/report.css`, `src/js/report.js`, `content/reports/<slug>/`.
   - **`carousel`**: tokens live in `design/design-tokens.json` (`carousel` block), but carousel rendering belongs to the separate posts repo; the website only displays carousel slides in `.cr` and links `carousel.pdf`.
3. Note that generic web design defaults (such as forbidding subtle grids or requiring bold display headings) do **not** override `design/design-tokens.json`. Preserve the site's exact signature:
   - Dark default (`#0E1B28` / `#08121C`) + crisp cool light toggle (`#F3F5F7` / `#FFFFFF`), synced via `localStorage.theme`.
   - Copper accent (`#C87A62` dark / `#8F4632` light); emphasis in headings uses `<em>` color, never bold weight.
   - Weight `400` display typography (`Space Grotesk` + `Plex He`), clean sans body (`Plex He` + `system-ui`), `JetBrains Mono` strictly for labels/indices/tags/code, local `.woff2` fonts in `assets/fonts/`.
   - Thin `1px` lines, generous whitespace, guilloché rosettes + masked `56px` hero grid, quiet scroll-driven motion, `prefers-reduced-motion: reduce`.

## 2. Design Critique Checklist (When Advising the User)
When the user asks *"how can we improve the site?"*, inspect the current live source and evaluate across five lenses without violating the minimalist identity:
1. **Hierarchy & Rhythm:** Are section vertical padding (`clamp(64px, 9vw, 120px)`), line lengths (`46ch` lead, `60–66ch` body), and typographic scale clear on both desktop and mobile?
2. **Breakpoints:** Check behavior across the 6 defined breakpoints (`430`, `620`, `720`, `820`, `900`, `1060` px).
3. **Interactive Clarity:** Are CTAs, carousel controls (`1 / N`), report modal (`#rd`), and theme transitions effortless and keyboard-accessible?
4. **Scalability for Multi-Post Growth:** As more "ערך נקוב" posts accumulate in `content/posts.json`, ensure featured posts vs. archive list stay uncluttered and fast.
5. **Contrast & RTL Hygiene:** Confirm WCAG AA 4.5:1 in both themes (especially light mode `--text-muted: #506A76`) and `<bdi dir="ltr">` + `tabular-nums` for numbers.

## 3. Apply Changes Cleanly
1. If changing colors, spacing, radii, or font roles, update `design/design-tokens.json` first.
2. Edit source files in `src/` and `content/` — never patch generated `index.html`, `<slug>/index.html`, or `assets/css/tokens.css` directly.
3. Rebuild and validate:
   ```bash
   python3 src/scripts/build.py
   python3 src/scripts/check_site.py
   ```
4. Hand off to `site-visual-qa` for dark/light and responsive browser verification before committing.
