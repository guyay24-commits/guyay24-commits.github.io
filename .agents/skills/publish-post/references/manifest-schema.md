# Post Package Contract (`manifest.json` & Folder Layout)

This is the shared contract between the **Posts Creation Repository** and
`guyay24-commits.github.io`. Each finished post lives in its own folder (for
example `output/002-boi-rate/`):

```text
output/<slug>/
├── manifest.json            # Required metadata for landing card + report page
├── carousel.pdf             # Required for format="carousel" (LinkedIn PDF)
├── slides/                  # Optional for carousel; auto-rendered from carousel.pdf if absent
│   ├── 01.jpg
│   └── ...
├── post.png                 # Required for format="image" (also accepts post.jpg / post.webp)
├── share.png                # 1200x627 social preview image (Open Graph)
└── report/                  # Report content — provide ONE of:
    ├── body.html            # Option A (recommended): semantic <header class="top"> + <main>
    └── charts.js            # Optional inline SVG chart renderer
    # Option B: report.json  (structured JSON sections rendered by import_post.py)
    # Option C: report.html  (standalone HTML; legacy <style> blocks are stripped automatically)
```

## `manifest.json` Schema

```json
{
  "slug": "2027-01-boi-rate",
  "post_number": 2,
  "date": "2027-01-05",
  "date_label": "ינואר 2027",
  "variant": "preview",
  "format": "carousel",
  "title": "לפני החלטת הריבית: מה השוק מתמחר",
  "short_title": "ריבית ינואר 2027",
  "question": "השוק מתמחר הורדה, אבל האינפלציה עדיין מעל אמצע היעד. מה משכנע יותר?",
  "finding": "ציפיות האינפלציה ירדו ל־2.4%, אבל התשואה הריאלית ל־10 שנים נותרה גבוהה.",
  "tags": ["ריבית", "אינפלציה", "בנק ישראל", "אג״ח"],
  "description": "ניתוח נתוני בנק ישראל והתשואות לפני החלטת הריבית של ינואר 2027.",
  "og_image_alt": "גרף ריבית בנק ישראל מול תשואת אג״ח ל-10 שנים",
  "featured": true
}
```

### Field Notes
- **`variant`** (required): must match one of the 4 variants in `design/design-tokens.json`:
  - `summary` — סיכום שבוע/חודש/שנה (hero chart opening)
  - `preview` — לפני החלטת ריבית/מדד/נתון (hero chart or expectation opening)
  - `number` — ממצא אחד חזק (`.hero-number` opening)
  - `check` — טענה מול נתונים (`.hero-check` split opening)
- **`format`** (required): `"carousel"` or `"image"`.
- **`post_number`** (required): sequential series integer (also drives deterministic guilloché parameters in the carousel generator and descending sort order on the site).
- **`featured`** (optional, default `true`): controls whether the post renders as a full card on the landing page.
