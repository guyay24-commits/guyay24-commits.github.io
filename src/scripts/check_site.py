#!/usr/bin/env python3
"""Automated QA and design-token compliance validator for guyay24-commits.github.io.

Checks:
  1. design/design-tokens.json sync with assets/css/tokens.css (including light muted #506A76).
  2. All local href/src links in index.html and every report page resolve to real files.
  3. Forbidden web/report rules (no Frank Ruhl Libre, no Google Fonts CDN, no 4px double borders, no #587380).
  4. Required RTL, viewport, canonical, and Open Graph metadata.
  5. content/posts.json integrity (all slides, PDFs, reports exist).
  6. Repo hygiene (no stray "(1)"/"(2)" duplicates or 0-byte files in root).
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def fail(errors: list[str], msg: str) -> None:
    errors.append(msg)


def check_tokens_sync(errors: list[str]) -> None:
    tokens = json.loads((ROOT / "design" / "design-tokens.json").read_text(encoding="utf-8"))
    css_path = ROOT / "assets" / "css" / "tokens.css"
    if not css_path.exists():
        fail(errors, "Missing generated assets/css/tokens.css — run build.py first.")
        return

    css = css_path.read_text(encoding="utf-8")
    css_map = tokens["web"]["css_variables"]
    for mode in ("dark", "light"):
        theme = tokens["web"]["themes"][mode]
        for key, var_name in css_map.items():
            expected = f"{var_name}: {theme[key]};"
            if expected.lower() not in css.lower():
                fail(errors, f"tokens.css missing {mode} token: {expected}")


def check_local_refs(html_path: Path, errors: list[str]) -> None:
    text = html_path.read_text(encoding="utf-8")
    base_dir = html_path.parent
    rel_name = html_path.relative_to(ROOT)

    for attr, url in re.findall(r'\b(href|src)="([^"]+)"', text):
        if not url or url.startswith(("http://", "https://", "mailto:", "tel:", "#", "data:", "javascript:")):
            continue
        clean_url = url.split("#")[0].split("?")[0]
        if not clean_url:
            continue
        target = (base_dir / clean_url).resolve()
        if clean_url.endswith("/"):
            target = target / "index.html"
        if not target.exists():
            fail(errors, f"[{rel_name}] Broken local {attr}=\"{url}\" (expected {target.relative_to(ROOT) if target.is_relative_to(ROOT) else target})")


def check_html_rules(html_path: Path, errors: list[str]) -> None:
    text = html_path.read_text(encoding="utf-8")
    rel_name = html_path.relative_to(ROOT)

    if 'lang="he"' not in text or 'dir="rtl"' not in text:
        fail(errors, f"[{rel_name}] Missing lang=\"he\" dir=\"rtl\" on <html>")

    for required in ("<title>", 'name="description"', 'rel="canonical"', 'property="og:image"', 'name="viewport"'):
        if required not in text:
            fail(errors, f"[{rel_name}] Missing required metadata: {required}")

    forbidden = [
        ("Frank Ruhl Libre", "Frank Ruhl Libre is forbidden on web & report pages (carousel only)"),
        ("fonts.googleapis.com", "External Google Fonts CDN is forbidden; use local assets/fonts/"),
        ("4px double", "Double borders are forbidden on web & report pages"),
        ("#587380", "Old light-mode muted #587380 fails WCAG 4.5:1; must match design-tokens.json (#4F5E6E)"),
    ]
    for needle, reason in forbidden:
        if needle.lower() in text.lower():
            fail(errors, f"[{rel_name}] Forbidden pattern '{needle}': {reason}")


def check_css_rules(errors: list[str]) -> None:
    for css_path in sorted((ROOT / "assets" / "css").glob("*.css")):
        raw_text = css_path.read_text(encoding="utf-8")
        text = re.sub(r"/\*.*?\*/", "", raw_text, flags=re.S)
        rel_name = css_path.relative_to(ROOT)
        for needle, reason in [
            ("Frank Ruhl Libre", "Frank Ruhl Libre is forbidden in web/report CSS"),
            ("4px double", "Double borders are forbidden in web/report CSS"),
            ("#587380", "Old #587380 fails WCAG 4.5:1; must match design-tokens.json (#4F5E6E)"),
        ]:
            if needle.lower() in text.lower():
                fail(errors, f"[{rel_name}] Forbidden pattern '{needle}': {reason}")

        for url in re.findall(r'url\("([^"]+)"\)', text):
            if url.startswith(("http://", "https://", "data:")):
                continue
            target = (css_path.parent / url).resolve()
            if not target.exists():
                fail(errors, f"[{rel_name}] Broken CSS asset url(\"{url}\")")


def check_posts_manifest(errors: list[str]) -> list[Path]:
    posts = json.loads((ROOT / "content" / "posts.json").read_text(encoding="utf-8"))
    report_pages: list[Path] = []
    valid_variants = {"summary", "preview", "number", "check"}

    for post in posts:
        slug = post.get("slug", "<missing>")
        if post.get("variant") not in valid_variants:
            fail(errors, f"[posts.json:{slug}] Invalid variant '{post.get('variant')}'")
        if post.get("format") == "carousel":
            for sl in post.get("slides", []):
                p = ROOT / sl["src"]
                if not p.exists():
                    fail(errors, f"[posts.json:{slug}] Missing slide image: {sl['src']}")
        elif post.get("format") == "image":
            img = post.get("image", {})
            if not img.get("src") or not (ROOT / img["src"]).exists():
                fail(errors, f"[posts.json:{slug}] Missing single post image: {img.get('src')}")
        if post.get("carousel_pdf") and not (ROOT / post["carousel_pdf"]).exists():
            fail(errors, f"[posts.json:{slug}] Missing carousel PDF: {post['carousel_pdf']}")
        if post.get("report_url"):
            rp = ROOT / post["report_url"].rstrip("/") / "index.html"
            if not rp.exists():
                fail(errors, f"[posts.json:{slug}] Missing built report page: {rp.relative_to(ROOT)}")
            else:
                report_pages.append(rp)
    return report_pages


def check_repo_hygiene(errors: list[str]) -> None:
    for item in ROOT.iterdir():
        if item.name.startswith("."):
            continue
        if item.is_file():
            if re.search(r" \(\d+\)\.", item.name):
                fail(errors, f"[hygiene] Duplicate upload file in root: {item.name}")
            if item.stat().st_size == 0:
                fail(errors, f"[hygiene] Empty 0-byte file in root: {item.name}")


def check_live_charts(errors: list[str]) -> None:
    """Every report that draws charts must use the shared live-chart runtime (assets/js/report-live.js)."""
    rt = ROOT / "assets" / "js" / "report-live.js"
    if not rt.exists():
        fail(errors, "[live] Missing assets/js/report-live.js (run build.py)")
    for charts in sorted((ROOT / "content" / "reports").glob("*/charts.js")):
        code = charts.read_text(encoding="utf-8")
        rel = charts.relative_to(ROOT)
        if "=RL" not in code.replace(" ", "") and "RL." not in code:
            fail(errors, f"[live] {rel} does not use the live-chart runtime (window.RL)")
        if "<svg" in (charts.parent / "body.html").read_text(encoding="utf-8") and not any(
            k in code for k in ("rv(", "timeline(")
        ):
            fail(errors, f"[live] {rel}: charts never call rv() or timeline(), so nothing animates")


def main() -> int:
    errors: list[str] = []

    check_tokens_sync(errors)
    check_css_rules(errors)
    check_repo_hygiene(errors)
    check_live_charts(errors)

    pages = [ROOT / "index.html"] + check_posts_manifest(errors)
    for page in pages:
        if not page.exists():
            fail(errors, f"Missing built HTML page: {page.relative_to(ROOT)}")
            continue
        check_local_refs(page, errors)
        check_html_rules(page, errors)

    if errors:
        print(f"QA FAILED ({len(errors)} issue{'s' if len(errors) != 1 else ''}):")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(f"QA PASSED: {len(pages)} page(s), tokens synced, zero broken links, zero rule violations.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
