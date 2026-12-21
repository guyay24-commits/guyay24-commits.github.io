#!/usr/bin/env python3
"""Import a completed "ערך נקוב" post package into guyay24-commits.github.io.

Supports importing from:
  1. A local directory:
       python3 src/scripts/import_post.py --from-dir /path/to/output/002-boi-rate
  2. Another GitHub repository (via `gh`):
       python3 src/scripts/import_post.py --from-repo guyay24-commits/<posts-repo> --path output/002-boi-rate

Expected package files (see .agents/skills/publish-post/references/manifest-schema.md):
  - manifest.json            (required)
  - carousel.pdf             (for carousel posts; slides/ auto-rendered if missing)
  - slides/01.jpg .. NN.jpg  (optional for carousel posts if carousel.pdf is present)
  - post.png / post.jpg      (for single-image posts)
  - share.png                (recommended 1200x627 social preview)
  - report/body.html (+ optional report/charts.js) OR report.html OR report.json
"""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
POSTS_JSON = ROOT / "content" / "posts.json"
REPORTS_DIR = ROOT / "content" / "reports"
VALID_VARIANTS = {"summary", "preview", "number", "check"}


def fetch_from_github(repo: str, repo_path: str, ref: str, dest: Path) -> Path:
    """Clone only the requested subpath from another GitHub repo via gh/git."""
    clone_dir = dest / "repo"
    cmd = [
        "gh",
        "repo",
        "clone",
        repo,
        str(clone_dir),
        "--",
        "--depth",
        "1",
        "--filter=blob:none",
        "--sparse",
        "--branch",
        ref,
    ]
    subprocess.run(cmd, check=True)
    subprocess.run(["git", "-C", str(clone_dir), "sparse-checkout", "set", repo_path], check=True)
    target = clone_dir / repo_path
    if not target.exists():
        raise FileNotFoundError(f"Path '{repo_path}' not found in {repo}@{ref}")
    return target


def render_pdf_to_slides(pdf_path: Path, slides_dir: Path) -> list[Path]:
    """Render carousel.pdf pages to slides/01.jpg..NN.jpg using pdftoppm."""
    slides_dir.mkdir(parents=True, exist_ok=True)
    pdftoppm = shutil.which("pdftoppm")
    if not pdftoppm:
        raise RuntimeError(
            "slides/ directory was not provided and `pdftoppm` is not installed. "
            "Install poppler-utils (`sudo apt-get install -y poppler-utils`) or provide slides/."
        )
    prefix = slides_dir / "slide"
    subprocess.run([pdftoppm, "-jpeg", "-r", "150", str(pdf_path), str(prefix)], check=True)
    raw_slides = sorted(slides_dir.glob("slide-*.jpg"))
    final_slides: list[Path] = []
    for idx, src in enumerate(raw_slides, start=1):
        dst = slides_dir / f"{idx:02d}.jpg"
        src.rename(dst)
        final_slides.append(dst)
    return final_slides


def normalize_report_html(raw_html: str) -> tuple[str, str]:
    """Extract clean <header> + <main> + chart script from a standalone report.html."""
    hdr_match = re.search(r"<header[^>]*>.*?</header>", raw_html, flags=re.S)
    main_match = re.search(r"<main[^>]*>.*?</main>", raw_html, flags=re.S)
    if not main_match:
        raise ValueError("Incoming report.html must contain a <main>...</main> element.")

    header_html = ""
    if hdr_match:
        hdr = hdr_match.group(0)
        h1_idx = hdr.find("<h1")
        header_html = '<header class="top">\n' + hdr[h1_idx:] if h1_idx != -1 else hdr

    main_html = re.sub(r"<style[^>]*>.*?</style>", "", main_match.group(0), flags=re.S)
    body_html = f"{header_html}\n{main_html}\n"

    # Keep the largest non-theme/non-embed script as charts.js (if any)
    scripts = re.findall(r"<script[^>]*>(.*?)</script>", raw_html, flags=re.S)
    chart_candidates = [
        sc.strip()
        for sc in scripts
        if "localStorage.theme" not in sc and 'postMessage("close"' not in sc and len(sc.strip()) > 40
    ]
    charts_js = max(chart_candidates, key=len) + "\n" if chart_candidates else ""
    return body_html, charts_js


def render_report_json(data: dict, slug: str) -> str:
    """Render a structured report.json object into semantic v4.0 report body HTML."""
    e = lambda s: html.escape(str(s), quote=True)
    parts = ['<header class="top">', f'<h1>{e(data["title"])}</h1>']
    if data.get("lead_html"):
        parts.append(f'<p class="lead">{data["lead_html"]}</p>')
    elif data.get("lead"):
        parts.append(f'<p class="lead">{e(data["lead"])}</p>')

    variant = data.get("variant", "summary")
    if variant == "number" and data.get("hero_number"):
        hn = data["hero_number"]
        parts.append(
            f'<div class="hero-number"><span class="big-num">{e(hn["value"])}</span>'
            f'<p>{e(hn.get("caption", ""))}</p></div>'
        )
    elif variant == "check" and data.get("hero_check"):
        hc = data["hero_check"]
        parts.append(
            f'<div class="hero-check">'
            f'<div><span class="k">הטענה</span><p>{e(hc["claim"])}</p></div>'
            f'<div class="data-side"><span class="k">מה הנתונים אומרים</span><p>{e(hc["data"])}</p></div>'
            f'</div>'
        )

    if data.get("hero_chart_html"):
        parts.append(data["hero_chart_html"])

    sections = data.get("sections", [])
    if sections:
        nav = "".join(f'<a href="#{e(sec["id"])}">{e(sec["nav_label"])}</a>' for sec in sections if sec.get("nav_label"))
        if nav:
            parts.append(f"<nav>{nav}</nav>")
    parts.append("</header>\n<main>")

    for sec in sections:
        parts.append(f'<section id="{e(sec["id"])}">')
        if sec.get("slide_ref"):
            parts.append(f'<p class="sl">{e(sec["slide_ref"])}</p>')
        parts.append(f'<h2>{e(sec["heading"])}</h2>')
        for block in sec.get("paragraphs_html", []):
            parts.append(f"<p>{block}</p>")
        if sec.get("body_html"):
            parts.append(sec["body_html"])
        if sec.get("caveat"):
            parts.append(f'<p class="no"><b>מה זה לא מוכיח:</b> {sec["caveat"]}</p>')
        parts.append("</section>")

    parts.append("</main>\n")
    return "\n".join(parts)


def import_package(pkg_dir: Path, source_repo: str | None = None, run_build: bool = True) -> None:
    manifest_path = pkg_dir / "manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Missing required manifest.json in {pkg_dir}")

    m = json.loads(manifest_path.read_text(encoding="utf-8"))
    for req in ("slug", "post_number", "date", "variant", "format", "title", "question", "finding"):
        if req not in m:
            raise ValueError(f"manifest.json missing required field: {req}")
    if m["variant"] not in VALID_VARIANTS:
        raise ValueError(f"Invalid variant '{m['variant']}'; expected one of {sorted(VALID_VARIANTS)}")

    slug = str(m["slug"]).strip("/")
    pub_dir = ROOT / slug
    pub_dir.mkdir(parents=True, exist_ok=True)

    # 1. Copy share.png if provided
    if (pkg_dir / "share.png").exists():
        shutil.copyfile(pkg_dir / "share.png", pub_dir / "share.png")

    # 2. Copy carousel PDF / slides or single post image
    slides_entries = []
    image_entry = None
    carousel_pdf_rel = None

    if m["format"] == "carousel":
        pdf_src = pkg_dir / "carousel.pdf"
        if pdf_src.exists():
            shutil.copyfile(pdf_src, pub_dir / "carousel.pdf")
            carousel_pdf_rel = f"{slug}/carousel.pdf"

        slides_dst = pub_dir / "slides"
        slides_src = pkg_dir / "slides"
        if slides_src.exists() and any(slides_src.glob("*.jpg")):
            if slides_dst.exists():
                shutil.rmtree(slides_dst)
            shutil.copytree(slides_src, slides_dst)
            slide_files = sorted(slides_dst.glob("*.jpg"))
        elif pdf_src.exists():
            slide_files = render_pdf_to_slides(pub_dir / "carousel.pdf", slides_dst)
        else:
            raise FileNotFoundError("Carousel post requires slides/*.jpg or carousel.pdf")

        total = len(slide_files)
        slides_entries = [
            {
                "src": f"{slug}/slides/{sf.name}",
                "width": m.get("slide_width", 864),
                "height": m.get("slide_height", 1080),
                "alt": f"שקף {i} מתוך {total}",
            }
            for i, sf in enumerate(slide_files, start=1)
        ]
    elif m["format"] == "image":
        img_src = next(
            (pkg_dir / cand for cand in ("post.jpg", "post.png", "post.webp") if (pkg_dir / cand).exists()),
            None,
        )
        if not img_src:
            raise FileNotFoundError("Single-image post requires post.jpg, post.png, or post.webp")
        shutil.copyfile(img_src, pub_dir / img_src.name)
        image_entry = {
            "src": f"{slug}/{img_src.name}",
            "width": m.get("image_width", 1080),
            "height": m.get("image_height", 1350),
            "alt": m.get("image_alt", m["title"]),
        }
    else:
        raise ValueError(f"Unsupported format '{m['format']}'; expected 'carousel' or 'image'")

    # 3. Import report source into content/reports/<slug>/
    report_src_dir = REPORTS_DIR / slug
    report_src_dir.mkdir(parents=True, exist_ok=True)
    has_report = False

    if (pkg_dir / "report" / "body.html").exists():
        shutil.copyfile(pkg_dir / "report" / "body.html", report_src_dir / "body.html")
        if (pkg_dir / "report" / "charts.js").exists():
            shutil.copyfile(pkg_dir / "report" / "charts.js", report_src_dir / "charts.js")
        has_report = True
    elif (pkg_dir / "report.json").exists():
        rdata = json.loads((pkg_dir / "report.json").read_text(encoding="utf-8"))
        body_html = render_report_json(rdata, slug)
        (report_src_dir / "body.html").write_text(body_html, encoding="utf-8")
        if (pkg_dir / "charts.js").exists():
            shutil.copyfile(pkg_dir / "charts.js", report_src_dir / "charts.js")
        has_report = True
    elif (pkg_dir / "report.html").exists():
        body_html, charts_js = normalize_report_html((pkg_dir / "report.html").read_text(encoding="utf-8"))
        (report_src_dir / "body.html").write_text(body_html, encoding="utf-8")
        if charts_js:
            (report_src_dir / "charts.js").write_text(charts_js, encoding="utf-8")
        has_report = True

    if has_report:
        short_title = m.get("short_title") or m["title"]
        report_meta = {
            "slug": slug,
            "post_number": m["post_number"],
            "variant": m["variant"],
            "title": m.get("report_title") or f"ערך נקוב: {short_title}",
            "short_title": short_title,
            "bar_label": f"ערך נקוב · {short_title}",
            "description": m.get("description") or m["finding"],
            "og_title": m.get("og_title") or f"{m['title']} | ערך נקוב",
            "og_image_alt": m.get("og_image_alt") or m["title"],
        }
        (report_src_dir / "meta.json").write_text(
            json.dumps(report_meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    # 4. Upsert into content/posts.json
    posts = json.loads(POSTS_JSON.read_text(encoding="utf-8")) if POSTS_JSON.exists() else []
    short_title = m.get("short_title") or m["title"]
    entry = {
        "slug": slug,
        "post_number": m["post_number"],
        "date": m["date"],
        "date_label": m.get("date_label", m["date"]),
        "variant": m["variant"],
        "format": m["format"],
        "meta": m.get("meta") or f"ניתוח · {m.get('date_label', m['date'])} · ערך נקוב",
        "title": m["title"],
        "short_title": short_title,
        "question": m["question"],
        "finding": m["finding"],
        "tags": m.get("tags", []),
        "featured": m.get("featured", True),
    }
    if m.get("project_id"):
        entry["project_id"] = m["project_id"]
    if slides_entries:
        entry["slides"] = slides_entries
    if image_entry:
        entry["image"] = image_entry
    if carousel_pdf_rel:
        entry["carousel_pdf"] = carousel_pdf_rel
    if has_report:
        entry["report_url"] = f"{slug}/"
        entry["report_modal_title"] = f"הדוח המלא · {short_title}"
    if source_repo:
        entry["source_repo"] = source_repo

    posts = [p for p in posts if p.get("slug") != slug]
    posts.append(entry)
    posts.sort(key=lambda p: (p.get("post_number", 0), p.get("date", "")), reverse=True)
    POSTS_JSON.write_text(json.dumps(posts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Registered post '{slug}' in content/posts.json")

    if run_build:
        subprocess.run([sys.executable, str(ROOT / "src" / "scripts" / "build.py")], check=True)
        subprocess.run([sys.executable, str(ROOT / "src" / "scripts" / "check_site.py")], check=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Import an Erach Nakuv post package into the website.")
    src_group = parser.add_mutually_exclusive_group(required=True)
    src_group.add_argument("--from-dir", type=Path, help="Local directory containing manifest.json and post assets")
    src_group.add_argument("--from-repo", help="GitHub repo in owner/repo format")
    parser.add_argument("--path", help="Folder path inside --from-repo (e.g. output/002-boi-rate)")
    parser.add_argument("--ref", default="main", help="Git branch/tag in --from-repo (default: main)")
    parser.add_argument("--no-build", action="store_true", help="Skip running build.py and check_site.py")
    args = parser.parse_args()

    if args.from_dir:
        import_package(args.from_dir.resolve(), run_build=not args.no_build)
    else:
        if not args.path:
            parser.error("--path is required when using --from-repo")
        with tempfile.TemporaryDirectory() as tmp:
            pkg_dir = fetch_from_github(args.from_repo, args.path, args.ref, Path(tmp))
            import_package(pkg_dir, source_repo=f"{args.from_repo}:{args.path}", run_build=not args.no_build)
    return 0


if __name__ == "__main__":
    sys.exit(main())
