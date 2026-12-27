---
name: publish-carousel
description: >-
  Use this skill when the user says a LinkedIn carousel is ready in the research-posts-pipeline
  repo (its workspace/<post-id>/06_output) and wants it on guyayash.com: import the approved
  carousel exactly as it is (slides, PDF, Alt-Text) into the matching site post, replacing the
  old one, with a link-preview image, then check, show and ask before merging.
---

# Publish Carousel (Macro Lab 06_output → האתר)

The research repo's `content-designer` stage produces the final, owner-approved carousel. The site
shows it **unchanged**: no re-design, no re-crop, no new text. The research repo is read-only from
here (never edit its files).

## What the research repo hands over
`workspace/<post-id>/06_output/`:
| File | Use on the site |
|---|---|
| `carousel_manifest.json` | the contract: `schema_version` 1.x, `post_id`, `deliverables.slides[]` (index, png), `pdf`, `caption_txt`, `qa_verification.owner_approved` |
| `carousel_slides/slide_NN.png` | the slides shown in the card and the report modal |
| `carousel.pdf` | the "הורדת PDF" file, byte-for-byte |
| `linkedin_post.txt` | Alt-Text lines `- שקף N: …` → `alt` of each slide |
| `carousel_contact_sheet.png`, `slide_NN.html`, `shared_system.css` | reference only, not copied |

## Steps
1. `git pull` both repos. Open `06_output/README.md` and the manifest; confirm `owner_approved: true`.
2. Find the site post the carousel belongs to: the post whose report came from the same research
   (`content/reports/<slug>/source/viz.json` `_source`, or the `carousel_source` line in
   `content/posts.json`). New research with no site post yet → create the post first (`publish-post`),
   then import.
3. Import:
   ```bash
   python3 src/scripts/import_carousel.py <research-repo>/workspace/<post-id> --slug <slug> --dry-run
   python3 src/scripts/import_carousel.py <research-repo>/workspace/<post-id> --slug <slug>
   python3 src/scripts/build.py && python3 src/scripts/check_site.py
   ```
   The script refuses unapproved carousels or missing files. It writes `<slug>/slides/NN.jpg`
   (1080 px wide, same aspect), copies `<slug>/carousel.pdf`, makes `<slug>/share.png`
   (first two slides on the carousel's paper, 1200×630, cover on the right), replaces the post's
   `slides` (with Alt-Text), sets `carousel_pdf` and `carousel_source` in `content/posts.json`
   (editing only that post's block) and the report's `og_image_alt`.
4. Do not touch the card text (title, summary, question, finding) unless the user asks: the card
   describes the full report; the carousel is its Spoke.
5. Check and show:
   - Before/after screenshots (desktop 1440, mobile 390) of the outputs card and of the report modal
     (`/?post=<slug>`): slide count `1 / N`, first slide = cover, arrows reach the last slide.
   - Look at `<slug>/share.png`.
   - Branch → commit → PR → send screenshots → ask explicitly for merge approval.
