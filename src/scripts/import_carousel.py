#!/usr/bin/env python3
"""Import an approved LinkedIn carousel from research-posts-pipeline into a site post — unchanged.

The research repo's content-designer stage writes the final carousel to
    workspace/<post-id>/06_output/
        carousel_manifest.json          contract (schema 1.x): slides, pdf, caption, QA flags
        carousel.pdf                    the file published on LinkedIn
        carousel_slides/slide_NN.png    pages rendered from that PDF
        linkedin_post.txt               caption + "Alt-Text" lines ("- שקף N: …")

This script copies that carousel into the site as it is (no re-design, no re-crop):
    <slug>/slides/NN.jpg   each PNG resized to 1080 px wide, same aspect, JPEG q90
    <slug>/carousel.pdf    byte-for-byte copy of the approved PDF
    <slug>/share.png       1200x630 link preview: the first two slides side by side on the carousel paper
and updates the post's entry in content/posts.json (slides with Alt-Text, carousel_pdf,
carousel_source) and the report's og_image_alt in content/reports/<slug>/meta.json.

Usage:
    python3 src/scripts/import_carousel.py <research-repo>/workspace/<post-id> --slug <site-slug>
    python3 src/scripts/import_carousel.py <...> --slug 2026 --dry-run      # check only

It refuses to import when the manifest is not owner-approved, a slide or the PDF is missing,
or the slide count does not match.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
POSTS_JSON = ROOT / "content" / "posts.json"
REPORTS_DIR = ROOT / "content" / "reports"
SLIDE_W = 1080
SHARE = (1200, 630)


def die(msg: str) -> None:
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def load_package(src: Path) -> tuple[Path, dict]:
    out = src / "06_output" if (src / "06_output").is_dir() else src
    mf = out / "carousel_manifest.json"
    if not mf.exists():
        die(f"No carousel_manifest.json in {out}")
    m = json.loads(mf.read_text(encoding="utf-8"))
    if not str(m.get("schema_version", "")).startswith("1."):
        die(f"Unsupported manifest schema_version {m.get('schema_version')!r} (expected 1.x)")
    qa = m.get("qa_verification", {})
    if not qa.get("owner_approved"):
        die("Carousel is not owner-approved (qa_verification.owner_approved is not true)")
    d = m.get("deliverables", {})
    slides = d.get("slides", [])
    if not slides or len(slides) != d.get("slide_count", len(slides)):
        die("Manifest slide list is empty or does not match slide_count")
    for s in slides:
        if not (out / s["png"]).exists():
            die(f"Missing slide image {s['png']}")
    if not (out / d.get("pdf", "carousel.pdf")).exists():
        die("Missing carousel.pdf")
    return out, m


def alt_texts(out: Path, m: dict) -> dict[int, str]:
    cap = out / m["deliverables"].get("caption_txt", "linkedin_post.txt")
    alts: dict[int, str] = {}
    if cap.exists():
        for line in cap.read_text(encoding="utf-8").splitlines():
            mt = re.match(r"\s*[-•]\s*שקף\s+(\d+)\s*:\s*(.+)$", line)
            if mt:
                alts[int(mt.group(1))] = mt.group(2).strip()
    return alts


def repo_commit(path: Path) -> str:
    try:
        return subprocess.run(
            ["git", "-C", str(path), "log", "-1", "--format=%h"], capture_output=True, text=True, check=True
        ).stdout.strip()
    except Exception:
        return "?"


def write_slides(out: Path, m: dict, slug: str) -> list[tuple[int, int]]:
    dst = ROOT / slug / "slides"
    dst.mkdir(parents=True, exist_ok=True)
    for old in dst.glob("*.jpg"):
        old.unlink()
    sizes = []
    for s in m["deliverables"]["slides"]:
        im = Image.open(out / s["png"]).convert("RGB")
        h = round(im.height * SLIDE_W / im.width)
        im.resize((SLIDE_W, h), Image.LANCZOS).save(dst / f"{s['index']:02d}.jpg", quality=90, optimize=True, progressive=True)
        sizes.append((SLIDE_W, h))
    return sizes


def write_share(out: Path, m: dict, slug: str) -> None:
    slides = m["deliverables"]["slides"]
    first = Image.open(out / slides[0]["png"]).convert("RGB")
    bg = first.getpixel((8, first.height - 8))  # the carousel's own paper colour
    canvas = Image.new("RGB", SHARE, tuple(max(0, c - 10) for c in bg))
    pad = 34
    h = SHARE[1] - 2 * pad
    picks = [Image.open(out / s["png"]).convert("RGB") for s in slides[:2]]
    picks = [p.resize((round(p.width * h / p.height), h), Image.LANCZOS) for p in picks]
    gap = 28
    total = sum(p.width for p in picks) + gap * (len(picks) - 1)
    x = (SHARE[0] - total) // 2
    # RTL reading order: the cover sits on the right
    for p in reversed(picks):
        canvas.paste(p, (x, pad))
        x += p.width + gap
    canvas.save(ROOT / slug / "share.png", optimize=True)


def update_posts(slug: str, m: dict, sizes: list[tuple[int, int]], alts: dict[int, str], source: str) -> None:
    text = POSTS_JSON.read_text(encoding="utf-8")
    posts = json.loads(text)
    if not any(p.get("slug") == slug for p in posts):
        die(f"No post with slug {slug!r} in content/posts.json (add the post first; see publish-post)")
    n = len(m["deliverables"]["slides"])
    lines = []
    for (w, h), s in zip(sizes, m["deliverables"]["slides"]):
        i = s["index"]
        alt = alts.get(i) or f"שקף {i} מתוך {n}"
        entry = {"src": f"{slug}/slides/{i:02d}.jpg", "width": w, "height": h, "alt": alt}
        lines.append("      " + json.dumps(entry, ensure_ascii=False).replace('{"', '{ "').replace('"}', '" }'))
    slides_block = '"slides": [\n' + ",\n".join(lines) + "\n    ]"
    # edit only this post's block, keep the rest of the file byte-identical
    start = text.index(f'"slug": "{slug}"')
    end = text.find('\n  }', start)
    block = text[start:end]
    block, k = re.subn(r'"slides": \[.*?\n    \]', slides_block, block, count=1, flags=re.S)
    if not k:
        die("Could not find the slides array of this post in posts.json")
    pdf = f"{slug}/carousel.pdf"
    block = re.sub(r'"carousel_pdf": "[^"]*"', f'"carousel_pdf": "{pdf}"', block)
    if '"carousel_source"' in block:
        block = re.sub(r'"carousel_source": "[^"]*"', f'"carousel_source": "{source}"', block)
    else:
        block = block.replace(f'"carousel_pdf": "{pdf}"', f'"carousel_pdf": "{pdf}",\n    "carousel_source": "{source}"')
    text = text[:start] + block + text[end:]
    json.loads(text)  # still valid JSON
    POSTS_JSON.write_text(text, encoding="utf-8")


def update_meta(slug: str, alts: dict[int, str]) -> None:
    meta = REPORTS_DIR / slug / "meta.json"
    if not meta.exists() or 1 not in alts:
        return
    text = meta.read_text(encoding="utf-8")
    alt = alts[1].replace('"', "״")
    text2 = re.sub(r'"og_image_alt": "[^"]*"', f'"og_image_alt": "{alt}"', text)
    json.loads(text2)
    meta.write_text(text2, encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("workspace", type=Path, help="research workspace post folder (or its 06_output)")
    ap.add_argument("--slug", required=True, help="site post slug (folder name, e.g. 2026)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    out, m = load_package(a.workspace.resolve())
    alts = alt_texts(out, m)
    n = len(m["deliverables"]["slides"])
    repo = out
    while repo != repo.parent and not (repo / ".git").exists():
        repo = repo.parent
    rel = out.relative_to(repo) if (repo / ".git").exists() else out
    source = f"research-posts-pipeline@{repo_commit(repo)} · {rel}"
    print(f"Carousel {m.get('post_id')} · {n} slides · approved {m.get('approved_date')} · alt texts {len(alts)}/{n}")
    if a.dry_run:
        return
    (ROOT / a.slug).mkdir(exist_ok=True)
    sizes = write_slides(out, m, a.slug)
    shutil.copyfile(out / m["deliverables"].get("pdf", "carousel.pdf"), ROOT / a.slug / "carousel.pdf")
    write_share(out, m, a.slug)
    update_posts(a.slug, m, sizes, alts, source)
    update_meta(a.slug, alts)
    print(f"Wrote {a.slug}/slides/01–{n:02d}.jpg, {a.slug}/carousel.pdf, {a.slug}/share.png; updated posts.json and meta.json")
    print("Next: python3 src/scripts/build.py && python3 src/scripts/check_site.py")


if __name__ == "__main__":
    main()
