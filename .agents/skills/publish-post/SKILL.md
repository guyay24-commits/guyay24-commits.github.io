---
name: publish-post
description: >-
  Use this skill when the user wants to pull a finished LinkedIn post (carousel
  or single image) and its accompanying in-depth analysis report from the
  separate posts GitHub repository (or a local output folder) and publish it to
  guyay24-commits.github.io according to design-tokens.json.
---

# Publish Post ("ערך נקוב")

Use this skill to import a completed post package (carousel or single-image post
+ full analysis report) into the website, register it in `content/posts.json`,
rebuild the site, and verify the result before publishing.

## 1. Check the Package Contract
Read [manifest-schema.md](./references/manifest-schema.md) to verify the expected
folder layout and `manifest.json` fields.

If the user gives a GitHub repository name and folder path (e.g., `output/002-boi-rate`),
confirm that:
- `variant` is one of `summary`, `preview`, `number`, or `check` (from `design/design-tokens.json`).
- `format` is `carousel` or `image`.
- `question` and `finding` are concise Hebrew strings suitable for the landing page card.

## 2. Run the Importer Script
- **From another GitHub repository (via `gh`):**
  ```bash
  python3 src/scripts/import_post.py \
    --from-repo <owner>/<posts-repo> \
    --path <output-folder-path> \
    --ref main
  ```
- **From a local folder:**
  ```bash
  python3 src/scripts/import_post.py --from-dir <local-folder-path>
  ```

What `import_post.py` automates:
1. Validates `manifest.json` against the allowed variants and required fields.
2. Copies `share.png`, `carousel.pdf` (or `post.png`/`post.jpg` for single-image posts), and `slides/01.jpg..NN.jpg` into `<slug>/`. If `slides/` is missing on a carousel post, it renders `carousel.pdf` into JPG slides via `pdftoppm`.
3. Imports the report into `content/reports/<slug>/` (supports `report/body.html`, `report.json`, or normalizing a standalone `report.html` by stripping legacy styles so it inherits v4.0 `report.css`).
4. Upserts the post into `content/posts.json` (newest first), rebuilds `index.html` and `<slug>/index.html`, and runs `src/scripts/check_site.py`.

## 3. Design & Content Polish Review
After importing, inspect `content/reports/<slug>/body.html` and `content/posts.json`:
1. Confirm the opening block matches the post's `variant` (`design/design-tokens.json` → `report.variation`):
   - `summary` / `preview`: hero chart (`<svg id="c1">`) or comparison opening.
   - `number`: `.hero-number` with `.big-num`.
   - `check`: `.hero-check` splitting claim vs. data (`.data-side`).
2. Confirm every data chart follows `data_marks` (hollow circle = earlier/forecast, filled circle = current/actual) and uses one accent series per chart.
3. Confirm caveat boxes use `<p class="no"><b>מה זה לא מוכיח:</b> ...</p>` and signed numbers use `<bdi dir="ltr">`.
4. Confirm `design/design-tokens.json` matches the posts repo if any token version bumped.

## 4. Verify Before Publishing
1. Run `python3 src/scripts/build.py && python3 src/scripts/check_site.py`.
2. Run `site-visual-qa` to inspect the new card on the landing page, test the carousel viewer and `#rd` report modal, and check `<slug>/index.html` in both dark and light modes.
3. Present a concise summary to the user and commit/push (or open a PR) once approved.
