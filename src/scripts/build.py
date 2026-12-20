#!/usr/bin/env python3
"""Build script for guyay24-commits.github.io ("ערך נקוב").

Reads:
  - design/design-tokens.json  (single source of truth for colors, fonts, layout)
  - content/site.json          (landing page content & hero CLI commands)
  - content/posts.json         (published posts manifest)
  - content/reports/<slug>/    (report metadata, body HTML, optional charts JS)
  - src/                       (templates, styles, scripts, SVG partials)

Outputs:
  - assets/css/tokens.css      (auto-generated from design-tokens.json)
  - assets/css/landing.css
  - assets/css/report.css
  - assets/js/landing.js
  - assets/js/report.js
  - index.html
  - <slug>/index.html          (for every report in content/reports/)
"""

from __future__ import annotations

import html
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DESIGN_TOKENS = ROOT / "design" / "design-tokens.json"
CONTENT_DIR = ROOT / "content"
SRC_DIR = ROOT / "src"
ASSETS_DIR = ROOT / "assets"


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def read_json(path: Path):
    return json.loads(read_text(path))


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def esc(value: str) -> str:
    return html.escape(str(value), quote=True)


def generate_tokens_css(tokens: dict) -> str:
    web = tokens["web"]
    css_map = web["css_variables"]
    dark = web["themes"]["dark"]
    light = web["themes"]["light"]
    layout = web["layout"]
    shape = web["shape"]

    def theme_lines(theme: dict, scheme: str) -> list[str]:
        lines = [f"  color-scheme: {scheme};"]
        for token_key, css_var in css_map.items():
            if token_key in theme:
                lines.append(f"  {css_var}: {theme[token_key]};")
        # Semantic aliases used across landing and report styles
        lines.append(f"  --text-faint: {'#7A8B9C' if scheme == 'dark' else theme['muted']};")
        lines.append(f"  --accent-solid: {theme['accent']};")
        lines.append(f"  --accent-deep: {theme['accent_hover']};")
        return lines

    font_faces = """/* Auto-generated from design/design-tokens.json — DO NOT EDIT DIRECTLY.
 * Run: python3 src/scripts/build.py
 */

@font-face {
  font-family: "JetBrains Mono";
  font-weight: 400;
  font-display: swap;
  src: url("../fonts/jetbrains-mono-400.woff2") format("woff2");
}

@font-face {
  font-family: "Space Grotesk";
  font-weight: 300;
  font-display: swap;
  unicode-range: U+0000-00FF, U+2010-2027, U+2212;
  src: url("../fonts/space-grotesk-300.woff2") format("woff2");
}

@font-face {
  font-family: "Space Grotesk";
  font-weight: 400;
  font-display: swap;
  unicode-range: U+0000-00FF, U+2010-2027, U+2212;
  src: url("../fonts/space-grotesk-400.woff2") format("woff2");
}

@font-face {
  font-family: "IBM Plex Mono";
  font-weight: 400;
  font-display: swap;
  unicode-range: U+0021-00FF, U+2010-2027, U+2212;
  src: url("../fonts/ibm-plex-mono-400.woff2") format("woff2");
}

@font-face {
  font-family: "Plex He";
  font-weight: 400;
  font-display: swap;
  unicode-range: U+0020;
  src: url("../fonts/plex-he-space-400.woff2") format("woff2");
}

@font-face {
  font-family: "Plex He";
  font-weight: 300;
  font-display: swap;
  unicode-range: U+0590-05FF, U+FB1D-FB4F, U+20AA;
  src: url("../fonts/plex-he-300.woff2") format("woff2");
}

@font-face {
  font-family: "Plex He";
  font-weight: 400;
  font-display: swap;
  unicode-range: U+0590-05FF, U+FB1D-FB4F, U+20AA;
  src: url("../fonts/plex-he-400.woff2") format("woff2");
}

@font-face {
  font-family: "Plex He";
  font-weight: 600;
  font-display: swap;
  unicode-range: U+0590-05FF, U+FB1D-FB4F, U+20AA;
  src: url("../fonts/plex-he-600.woff2") format("woff2");
}
"""

    dark_block = "\n".join(theme_lines(dark, "dark"))
    light_block = "\n".join(theme_lines(light, "light"))

    shared_vars = f"""
:root,
:root[data-theme="dark"] {{
{dark_block}
  --t0: #E8AD93;
  --t1: #C87A62;
  --t2: #A65D49;
  --t3: #7C4032;
}}

:root[data-theme="light"] {{
{light_block}
  --t0: #CF8A72;
  --t1: #B0634C;
  --t2: #8F4632;
  --t3: #672E20;
}}

:root {{
  --dis: "Space Grotesk", "Plex He", "IBM Plex Sans Hebrew", Arial, sans-serif;
  --tx: "IBM Plex Mono", "Plex He", "IBM Plex Sans Hebrew", Arial, monospace;
  --code: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  --max-width: {layout["max_width"]};
  --padding-side: {layout["padding_side"]};
  --section-padding: {layout["section_padding"]};
  --radius-card: {shape["radius_card"]};
  --radius-button: {shape["radius_button"]};
  --radius-nav-link: {shape["radius_nav_link"]};
  --radius-report-window: {shape["radius_report_window"]};
}}
"""
    return font_faces + shared_vars


def render_post_card(post: dict, index: int) -> str:
    flip_cls = " f" if index % 2 == 1 else ""
    fmt = post.get("format", "carousel")

    if fmt == "carousel" and post.get("slides"):
        slides = post["slides"]
        total = len(slides)
        slides_html = "".join(
            f'<li><img src="{esc(sl["src"])}" width="{sl.get("width", 864)}" '
            f'height="{sl.get("height", 1080)}" alt="{esc(sl.get("alt", f"שקף {i + 1} מתוך {total}"))}" '
            f'loading="lazy"></li>'
            for i, sl in enumerate(slides)
        )
        visual_html = (
            f'<div class="vi cr">'
            f'<ul tabindex="0" aria-label="הקרוסלה, {total} שקפים">{slides_html}</ul>'
            f'<div class="cb">'
            f'<button type="button" class="cr-prev" aria-label="לשקף הקודם">‹</button>'
            f'<span class="cr-count" aria-live="polite">1 / {total}</span>'
            f'<button type="button" class="cr-next" aria-label="לשקף הבא">›</button>'
            f'</div></div>'
        )
    else:
        img = post.get("image") or (post["slides"][0] if post.get("slides") else {})
        visual_html = (
            f'<div class="vi single-img">'
            f'<img src="{esc(img.get("src", ""))}" width="{img.get("width", 1080)}" '
            f'height="{img.get("height", 1350)}" alt="{esc(img.get("alt", post["title"]))}" '
            f'loading="lazy"></div>'
        )

    tags_html = "".join(f"<li>{esc(tag)}</li>" for tag in post.get("tags", []))

    buttons = []
    if post.get("report_url"):
        modal_title = post.get("report_modal_title") or f'הדוח המלא · {post.get("short_title", post["title"])}'
        buttons.append(
            f'<button class="bt p js-open-report" type="button" '
            f'data-report-url="{esc(post["report_url"])}" '
            f'data-report-title="{esc(modal_title)}">לדוח המלא</button>'
        )
    if post.get("carousel_pdf"):
        buttons.append(f'<a class="bt" href="{esc(post["carousel_pdf"])}">הורדת הקרוסלה</a>')

    meta_text = post.get("meta") or f'ניתוח · {post.get("date_label", "")} · ערך נקוב'
    return (
        f'<article class="ca{flip_cls}" data-post="{esc(post["slug"])}">'
        f"{visual_html}"
        f"<div>"
        f'<p class="me">{esc(meta_text)}</p>'
        f'<h3>{esc(post["title"])}</h3>'
        f'<dl class="pr">'
        f'<dt>השאלה</dt><dd>{esc(post["question"])}</dd>'
        f'<dt>מה מצאתי</dt><dd>{esc(post["finding"])}</dd>'
        f"</dl>"
        f'<ul class="tg">{tags_html}</ul>'
        f'<div class="bs">{"".join(buttons)}</div>'
        f"</div></article>"
    )


def render_macro_skill_card(skill: dict, flip: bool) -> str:
    flip_cls = " f" if flip else ""
    term_parts = []
    for blk in skill["terminal_blocks"]:
        rows = "".join(
            f"<tr><td>{esc(r[0])}</td><td>{esc(r[1])}</td></tr>" for r in blk["rows"]
        )
        term_parts.append(f"$ <b>{esc(blk['cmd'])}</b><table>{rows}</table>")
    term_parts.append(f"<i>{esc(skill['terminal_source'])}</i>")

    details_html = "".join(
        f"<dt>{esc(d['term'])}</dt><dd>{d['detail_html']}</dd>" for d in skill["details"]
    )
    tags_html = "".join(f"<li>{esc(t)}</li>" for t in skill["tags"])

    return (
        f'<article class="ca{flip_cls}" id="{esc(skill["id"])}">'
        f'<div class="vi"><div class="te">{"".join(term_parts)}</div></div>'
        f"<div>"
        f'<p class="me">{skill["meta_html"]}</p>'
        f'<h3>{esc(skill["title"])}</h3>'
        f'<p>{skill["intro_html"]}</p>'
        f'<dl class="pr">{details_html}</dl>'
        f'<ul class="tg">{tags_html}</ul>'
        f"</div></article>"
    )


def build_landing(site: dict, posts: list[dict]) -> None:
    tpl = read_text(SRC_DIR / "templates" / "landing.html")
    svg_dir = SRC_DIR / "partials" / "svg"

    nav_links = "".join(
        f'<a href="{esc(l["href"])}">{esc(l["label"])}</a>' for l in site["nav"]["links"]
    )
    hero_code_divs = "".join(
        f'<div style="left:{esc(line["left"])};top:{esc(line["top"])}">'
        f'<i>{esc(line["num"])}</i><span></span></div>'
        for line in site["hero"]["code_lines"]
    )
    hero_code_json = json.dumps(
        [line["commands"] for line in site["hero"]["code_lines"]], ensure_ascii=False
    )
    hero_stats_parts = []
    for s in site["hero"]["stats"]:
        val = f'<bdi dir="ltr">{esc(s["value"])}</bdi>' if s.get("ltr") else esc(s["value"])
        hero_stats_parts.append(f'<div><dt>{val}</dt><dd>{esc(s["label"])}</dd></div>')
    hero_stats = "".join(hero_stats_parts)

    about_paragraphs = "\n".join(
        f"<p>{esc(p)}</p>" for p in site["about"]["paragraphs"]
    )
    about_facts = "".join(
        f"<div><dt>{esc(f['term'])}</dt><dd>{esc(f['detail'])}</dd></div>"
        for f in site["about"]["facts"]
    )
    looking_for_items = "".join(
        f"<li>{esc(item)}</li>" for item in site["about"]["looking_for"]["items"]
    )

    featured_posts = [p for p in posts if p.get("featured", True)]
    post_cards = "\n".join(
        render_post_card(post, idx) for idx, post in enumerate(featured_posts)
    )
    macro_skill_card = render_macro_skill_card(
        site["work"]["macro_skill"], flip=(len(featured_posts) % 2 == 1)
    )

    more_work_items = "".join(
        f'<li><h3>{esc(item["title"])}</h3><p>{esc(item["description"])}</p>'
        f'<span>{esc(item["status"])}</span></li>'
        for item in site["work"]["more_work"]["items"]
    )

    latest = featured_posts[0] if featured_posts else (posts[0] if posts else None)
    latest_url = latest["report_url"] if latest else "2026/"
    default_modal_title = (
        latest.get("report_modal_title") or f'הדוח המלא · {latest.get("short_title", "")}'
        if latest
        else "הדוח המלא"
    )

    replacements = {
        "{{TITLE}}": esc(site["title"]),
        "{{CANONICAL}}": esc(site["site_url"].rstrip("/") + "/"),
        "{{AUTHOR}}": esc(site["author"]),
        "{{SERIES}}": esc(site["series"]),
        "{{DESCRIPTION}}": esc(site["description"]),
        "{{OG_IMAGE}}": esc(site["og_image"]),
        "{{OG_IMAGE_ALT}}": esc(site["og_image_alt"]),
        "{{LINKEDIN_URL}}": esc(site["linkedin_url"]),
        "{{SVG_LOGO}}": read_text(svg_dir / "logo-ga.svg"),
        "{{SVG_SUN}}": read_text(svg_dir / "icon-sun.svg"),
        "{{SVG_MOON}}": read_text(svg_dir / "icon-moon.svg"),
        "{{SVG_ROSETTE_1}}": read_text(svg_dir / "rosette-1.svg"),
        "{{SVG_ROSETTE_2}}": read_text(svg_dir / "rosette-2.svg"),
        "{{SVG_GEM}}": read_text(svg_dir / "gem-ga.svg"),
        "{{NAV_LINKS}}": nav_links,
        "{{HERO_CODE_DIVS}}": hero_code_divs,
        "{{HERO_CODE_JSON}}": hero_code_json,
        "{{HERO_EYEBROW}}": esc(site["hero"]["eyebrow"]),
        "{{HERO_H1_LINE1}}": esc(site["hero"]["headline_line_1"]),
        "{{HERO_H1_LINE2_EM}}": esc(site["hero"]["headline_line_2_em"]),
        "{{HERO_LEAD}}": esc(site["hero"]["lead"]),
        "{{HERO_PRIMARY_HREF}}": esc(site["hero"]["primary_cta"]["href"]),
        "{{HERO_PRIMARY_LABEL}}": esc(site["hero"]["primary_cta"]["label"]),
        "{{LATEST_REPORT_URL}}": esc(latest_url),
        "{{HERO_SECONDARY_LABEL}}": esc(site["hero"]["secondary_cta_label"]),
        "{{HERO_STATS}}": hero_stats,
        "{{SKILL_NOTE_DESKTOP}}": esc(site["hero"]["skill_note"]["desktop_lead"]),
        "{{SKILL_NOTE_MOBILE}}": esc(site["hero"]["skill_note"]["mobile_lead"]),
        "{{SKILL_NOTE_BODY}}": esc(site["hero"]["skill_note"]["body"]),
        "{{SKILL_NOTE_HREF}}": esc(site["hero"]["skill_note"]["link_href"]),
        "{{SKILL_NOTE_LINK}}": esc(site["hero"]["skill_note"]["link_label"]),
        "{{ABOUT_EYEBROW}}": esc(site["about"]["eyebrow"]),
        "{{ABOUT_BIG}}": esc(site["about"]["big_sentence"]),
        "{{ABOUT_PARAGRAPHS}}": about_paragraphs,
        "{{ABOUT_FACTS}}": about_facts,
        "{{ABOUT_PHOTO_SRC}}": esc(site["about"]["photo"]["src"]),
        "{{ABOUT_PHOTO_ALT}}": esc(site["about"]["photo"]["alt"]),
        "{{ABOUT_PHOTO_NAME}}": esc(site["about"]["photo"]["name"]),
        "{{ABOUT_PHOTO_ROLE}}": esc(site["about"]["photo"]["role"]),
        "{{LOOKING_FOR_TITLE}}": esc(site["about"]["looking_for"]["title"]),
        "{{LOOKING_FOR_ITEMS}}": looking_for_items,
        "{{WORK_H2_LINE1}}": esc(site["work"]["heading_line_1"]),
        "{{WORK_H2_LINE2_EM}}": esc(site["work"]["heading_line_2_em"]),
        "{{POST_CARDS}}": post_cards,
        "{{MACRO_SKILL_CARD}}": macro_skill_card,
        "{{MORE_WORK_TITLE}}": esc(site["work"]["more_work"]["title"]),
        "{{MORE_WORK_ITEMS}}": more_work_items,
        "{{CONTACT_H2_LINE1}}": esc(site["contact"]["heading_line_1"]),
        "{{CONTACT_H2_LINE2_EM}}": esc(site["contact"]["heading_line_2_em"]),
        "{{CONTACT_LEAD}}": esc(site["contact"]["lead"]),
        "{{FOOTER_TEXT}}": esc(site["footer"]),
        "{{DEFAULT_MODAL_TITLE}}": esc(default_modal_title),
    }

    output = tpl
    for k, v in replacements.items():
        output = output.replace(k, v)
    write_text(ROOT / "index.html", output)
    print(f"Built index.html ({len(output):,} chars)")


def build_reports(site: dict) -> None:
    reports_root = CONTENT_DIR / "reports"
    if not reports_root.exists():
        return
    tpl = read_text(SRC_DIR / "templates" / "report.html")

    for report_dir in sorted(reports_root.iterdir()):
        if not report_dir.is_dir():
            continue
        meta_path = report_dir / "meta.json"
        body_path = report_dir / "body.html"
        if not meta_path.exists() or not body_path.exists():
            continue

        meta = read_json(meta_path)
        slug = meta["slug"]
        body_html = read_text(body_path)
        charts_path = report_dir / "charts.js"
        report_script = (
            f"<script>\n{read_text(charts_path)}\n</script>" if charts_path.exists() else ""
        )

        canonical = meta.get("canonical") or f'{site["site_url"].rstrip("/")}/{slug}/'
        og_image = meta.get("og_image") or f'{site["site_url"].rstrip("/")}/{slug}/share.png'
        bar_label = meta.get("bar_label") or f'{site["series"]} · {meta.get("short_title", meta["title"])}'

        replacements = {
            "{{VARIANT}}": esc(meta.get("variant", "summary")),
            "{{TITLE}}": esc(meta["title"]),
            "{{DESCRIPTION}}": esc(meta.get("description", "")),
            "{{CANONICAL}}": esc(canonical),
            "{{AUTHOR}}": esc(site["author"]),
            "{{OG_TITLE}}": esc(meta.get("og_title", meta["title"])),
            "{{OG_IMAGE}}": esc(og_image),
            "{{OG_IMAGE_ALT}}": esc(meta.get("og_image_alt", meta["title"])),
            "{{BAR_LABEL}}": esc(bar_label),
            "{{REPORT_BODY}}": body_html,
            "{{REPORT_SCRIPT}}": report_script,
        }

        output = tpl
        for k, v in replacements.items():
            output = output.replace(k, v)

        out_path = ROOT / slug / "index.html"
        write_text(out_path, output)
        print(f"Built {slug}/index.html ({len(output):,} chars)")


def copy_static_assets() -> None:
    for subdir, target in [("styles", "css"), ("js", "js")]:
        src = SRC_DIR / subdir
        dst = ASSETS_DIR / target
        dst.mkdir(parents=True, exist_ok=True)
        for item in sorted(src.iterdir()):
            if item.is_file():
                shutil.copyfile(item, dst / item.name)
                print(f"Copied {item.relative_to(ROOT)} -> {(dst / item.name).relative_to(ROOT)}")


def main() -> None:
    tokens = read_json(DESIGN_TOKENS)
    site = read_json(CONTENT_DIR / "site.json")
    posts = read_json(CONTENT_DIR / "posts.json")

    tokens_css = generate_tokens_css(tokens)
    write_text(ASSETS_DIR / "css" / "tokens.css", tokens_css)
    print(f"Generated assets/css/tokens.css from design/design-tokens.json (v{tokens.get('version')})")

    copy_static_assets()
    build_landing(site, posts)
    build_reports(site)
    print("Build complete.")


if __name__ == "__main__":
    main()
