#!/usr/bin/env python3
"""Build script for guyay24-commits.github.io ("ערך נקוב").

Reads:
  - design/design-tokens.json  (single source of truth for colors, fonts, layout)
  - content/site.json          (landing page content, AI section, certifications, contact)
  - content/projects.json      (featured & secondary projects with Case Study details)
  - content/posts.json         (published outputs manifest linked to project_id)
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
        lines.append(f"  --text-faint: {'#7A8B9C' if scheme == 'dark' else theme['muted']};")
        lines.append(f"  --accent-solid: {theme['accent']};")
        lines.append(f"  --accent-deep: {theme['accent_hover']};")
        if scheme == "dark":
            lines.append(f"  --btn-primary-bg: {theme['accent']};")
            lines.append(f"  --btn-primary-fg: {theme['on_accent']};")
            lines.append(f"  --btn-primary-hover: {theme['accent_hover']};")
            lines.append(f"  --btn-primary-hover-fg: {theme['on_accent']};")
        else:
            # High-contrast dark ink primary CTA in light mode, transitioning to copper on hover
            lines.append(f"  --btn-primary-bg: {theme['text']};")
            lines.append(f"  --btn-primary-fg: {theme['surface']};")
            lines.append(f"  --btn-primary-hover: {theme['accent']};")
            lines.append("  --btn-primary-hover-fg: #FFFFFF;")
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
  --dis: "Space Grotesk", "Plex He", system-ui, -apple-system, sans-serif;
  --tx: "Plex He", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  --code: "JetBrains Mono", "Plex He", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
  --ease-clip: cubic-bezier(0.77, 0, 0.175, 1);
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


def render_project_media(proj: dict) -> str:
    media = proj.get("media", {})
    mtype = media.get("type", "terminal")

    if mtype == "video" and media.get("src"):
        poster = f' poster="{esc(media["poster"])}"' if media.get("poster") else ""
        return (
            f'<div class="vi"><video controls playsinline preload="metadata"{poster}>'
            f'<source src="{esc(media["src"])}" type="video/mp4"></video></div>'
        )

    if mtype == "image" and media.get("src"):
        return (
            f'<div class="vi zoomable"><img src="{esc(media["src"])}" '
            f'alt="{esc(media.get("alt", proj["title"]))}" loading="lazy"></div>'
        )

    if mtype == "ops_mockup":
        br = media.get("briefing", {})
        sc = media.get("scoring", {})
        win_label = media.get("window_label", "shift-ops · DEMO")

        points_html = "".join(
            f'<div class="app-note{" accent" if pt.get("tone") == "accent" else ""}">'
            f'<div class="app-note-k">{esc(pt["area"])}</div>'
            f'<div class="app-note-h">{esc(pt["headline"])}</div>'
            f'<div class="app-note-d">{esc(pt["detail"])}</div>'
            f"</div>"
            for pt in br.get("points", [])
        )

        domains_html = "".join(
            f'<div class="app-dom-row{" is-focus" if d.get("accent") else ""}">'
            f'<div class="app-dom-top"><span>{esc(d["name"])}</span><span class="app-dom-val"><bdi dir="ltr">{esc(d["score"])}</bdi></span></div>'
            f'<div class="app-bar-track"><span class="app-bar-fill" style="width:{int(d["score"])}%"></span></div>'
            f"</div>"
            for d in sc.get("domains", [])
        )

        formulas_html = "".join(
            f'<span class="app-formula-pill">{esc(item)}</span>'
            for item in sc.get("formulas", [])
        )

        return (
            f'<div class="vi"><div class="app-win">'
            f'<div class="app-bar">'
            f'<div class="app-tabs" role="tablist" aria-label="תצוגת הדגמה של המערכת">'
            f'<button type="button" class="app-tab active" role="tab" aria-selected="true" data-app-tab="briefing">תדריך משמרת</button>'
            f'<button type="button" class="app-tab" role="tab" aria-selected="false" data-app-tab="scoring">מנוע הציון</button>'
            f"</div>"
            f'<span class="app-win-meta" aria-hidden="true"><bdi dir="ltr">{esc(win_label)}</bdi></span>'
            f"</div>"
            f'<div class="app-panel active" role="tabpanel" data-app-panel="briefing">'
            f'<div class="app-guard-head">'
            f"<div>"
            f'<div class="app-guard-name">{esc(br.get("guard_name", "מאבטח א׳"))}</div>'
            f'<div class="app-guard-sub">{esc(br.get("shift_meta", ""))} · {esc(br.get("shifts_note", ""))}</div>'
            f"</div>"
            f'<div class="app-score-box">'
            f'<span class="app-score-num"><bdi dir="ltr">{esc(br.get("score", "84"))}</bdi></span>'
            f'<span class="app-score-meta">↗ {esc(br.get("trend", "משתפר"))}</span>'
            f"</div>"
            f"</div>"
            f'<div class="app-notes">{points_html}</div>'
            f'<div class="app-hint">'
            f'<span class="app-hint-k">{esc(br.get("hint_label", ""))}</span>'
            f'<span class="app-hint-v">{esc(br.get("hint_text", ""))}</span>'
            f"</div>"
            f"</div>"
            f'<div class="app-panel" role="tabpanel" data-app-panel="scoring" hidden>'
            f'<div class="app-sc-sub">{esc(sc.get("subtitle", ""))}</div>'
            f'<div class="app-domains">{domains_html}</div>'
            f'<div class="app-foot">{formulas_html}</div>'
            f"</div>"
            f"</div></div>"
        )

    if mtype == "blueprint":
        rows = "".join(
            f'<div class="bp-row"><span>{esc(r["k"])}</span><strong>{esc(r["v"])}</strong></div>'
            for r in media.get("lines", [])
        )
        return (
            f'<div class="vi"><div class="bp">'
            f'<div class="bp-eyebrow">{esc(media.get("eyebrow", "בפיתוח"))}</div>'
            f"{rows}</div></div>"
        )

    # Default: sleek terminal showcase with subtle window bar
    term_parts = [
        '<div class="te-bar" aria-hidden="true">'
        '<span class="te-dots"><i></i><i></i><i></i></span>'
        '<span class="te-title">israel-macro-data · SDMX</span>'
        "</div>"
    ]
    for blk in media.get("blocks", []):
        rows = "".join(
            f"<tr><td>{esc(r[0])}</td><td>{esc(r[1])}</td></tr>" for r in blk.get("rows", [])
        )
        term_parts.append(f'<div class="te-cmd">$ <b>{esc(blk["cmd"])}</b></div><table>{rows}</table>')
    if media.get("source"):
        term_parts.append(f'<div class="te-src">{esc(media["source"])}</div>')
    return f'<div class="vi"><div class="te">{"".join(term_parts)}</div></div>'


def render_project_card(proj: dict, index: int, outputs_count: int) -> str:
    flip_cls = " f" if index % 2 == 1 else ""
    visual_html = render_project_media(proj)
    tags_html = "".join(f"<li>{esc(t)}</li>" for t in proj.get("tags", []))

    actions = [
        f'<button type="button" class="bt p bt-sm js-open-case" data-project-id="{esc(proj["id"])}">'
        f'לפתיחת הפרויקט <span aria-hidden="true">↗</span></button>'
    ]
    if outputs_count > 0:
        label = f"לתוצרים מהמערכת ({outputs_count})"
        actions.append(
            f'<a class="bt bt-sm js-jump-outputs" href="#outputs" '
            f'data-filter-project="{esc(proj["id"])}">{esc(label)} <span aria-hidden="true">↓</span></a>'
        )

    return (
        f'<article class="ca{flip_cls}" id="proj-{esc(proj["id"])}">'
        f"{visual_html}"
        f"<div>"
        f'<div class="card-eyebrow">'
        f'<span class="ey-cat">{esc(proj["category"])}</span>'
        f'<span class="ey-sep">/</span>'
        f'<span class="ey-yr">{esc(proj["year"])}</span>'
        f"</div>"
        f'<h3>{esc(proj["title"])}</h3>'
        f'<p class="ca-summary">{esc(proj["summary"])}</p>'
        f'<dl class="pr">'
        f'<dt>הבעיה</dt><dd>{esc(proj["problem"])}</dd>'
        f'<dt>התוצאה</dt><dd>{esc(proj["result"])}</dd>'
        f"</dl>"
        f'<ul class="tg">{tags_html}</ul>'
        f'<div class="card-actions">{"".join(actions)}</div>'
        f"</div></article>"
    )


def render_post_card(post: dict, index: int, projects_by_id: dict[str, dict]) -> str:
    flip_cls = " f" if index % 2 == 1 else ""
    fmt = post.get("format", "carousel")
    slug = post["slug"]

    if fmt == "carousel" and post.get("slides"):
        slides = post["slides"]
        total = len(slides)
        slides_html = "".join(
            f'<li><button type="button" class="cr-slide-btn js-open-report" '
            f'data-post-slug="{esc(slug)}" data-slide-index="{i}" '
            f'aria-label="פתיחת הקרוסלה והדוח המלא משקף {i + 1}">'
            f'<img src="{esc(sl["src"])}" width="{sl.get("width", 864)}" '
            f'height="{sl.get("height", 1080)}" alt="{esc(sl.get("alt", f"שקף {i + 1} מתוך {total}"))}" '
            f'loading="lazy">'
            f'<span class="cr-hint">לחיצה לניתוח המלא ↗</span>'
            f"</button></li>"
            for i, sl in enumerate(slides)
        )
        visual_html = (
            f'<div class="vi cr">'
            f'<ul tabindex="0" aria-label="הקרוסלה, {total} שקפים">{slides_html}</ul>'
            f'<button type="button" class="cr-arrow cr-prev" aria-label="לשקף הקודם">‹</button>'
            f'<button type="button" class="cr-arrow cr-next" aria-label="לשקף הבא">›</button>'
            f'<span class="cr-pill cr-count" aria-live="polite">1 / {total}</span>'
            f"</div>"
        )
    else:
        img = post.get("image") or (post["slides"][0] if post.get("slides") else {})
        visual_html = (
            f'<div class="vi single-img">'
            f'<button type="button" class="cr-slide-btn js-open-report" '
            f'data-post-slug="{esc(slug)}" data-slide-index="0">'
            f'<img src="{esc(img.get("src", ""))}" width="{img.get("width", 1080)}" '
            f'height="{img.get("height", 1350)}" alt="{esc(img.get("alt", post["title"]))}" '
            f'loading="lazy">'
            f'<span class="cr-hint">לחיצה לניתוח המלא ↗</span>'
            f"</button></div>"
        )

    tags_html = "".join(f"<li>{esc(tag)}</li>" for tag in post.get("tags", []))

    actions = []
    if post.get("report_url"):
        actions.append(
            f'<button class="bt p bt-sm js-open-report" type="button" '
            f'data-post-slug="{esc(slug)}" data-slide-index="0">'
            f'לניתוח המלא <span aria-hidden="true">↗</span></button>'
        )
    if post.get("carousel_pdf"):
        actions.append(
            f'<a class="bt bt-sm" href="{esc(post["carousel_pdf"])}">הורדת PDF</a>'
        )

    pid = post.get("project_id", "")
    year_label = post.get("year") or str(post.get("date", ""))[:4] or post.get("date_label", "")
    if pid and pid in projects_by_id:
        pname = projects_by_id[pid].get("short_name", projects_by_id[pid]["title"])
        eyebrow_cat = (
            f'<a class="ey-cat" href="#proj-{esc(pid)}" '
            f'data-highlight-target="proj-{esc(pid)}" '
            f'title="מעבר לפרויקט שיצר תוצר זה">{esc(pname)} ↑</a>'
        )
    else:
        eyebrow_cat = f'<span class="ey-cat">{esc(post.get("meta", "ערך נקוב"))}</span>'

    summary_text = post.get("summary") or post.get("finding", "")

    return (
        f'<article class="ca{flip_cls}" data-post="{esc(slug)}" data-project="{esc(pid)}">'
        f"{visual_html}"
        f"<div>"
        f'<div class="card-eyebrow">{eyebrow_cat}<span class="ey-sep">/</span><span class="ey-yr">{esc(year_label)}</span></div>'
        f'<h3>{esc(post["title"])}</h3>'
        f'<p class="ca-summary">{esc(summary_text)}</p>'
        f'<dl class="pr">'
        f'<dt>הבעיה</dt><dd>{esc(post["question"])}</dd>'
        f'<dt>התוצאה</dt><dd>{esc(post["finding"])}</dd>'
        f"</dl>"
        f'<ul class="tg">{tags_html}</ul>'
        f'<div class="card-actions">{"".join(actions)}</div>'
        f"</div></article>"
    )


def build_landing(site: dict, projects: list[dict], posts: list[dict]) -> None:
    tpl = read_text(SRC_DIR / "templates" / "landing.html")
    svg_dir = SRC_DIR / "partials" / "svg"

    nav_links = "".join(
        f'<a href="{esc(l["href"])}">{esc(l["label"])}</a>' for l in site["nav"]["links"]
    )
    mob_nav_links = "".join(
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
        num_html = f'<span class="num">{esc(s["value"])}</span>'
        suf_html = f'<span class="unit">{esc(s["suffix"])}</span>' if s.get("suffix") else ""
        val = f'<bdi dir="ltr">{num_html}{suf_html}</bdi>' if s.get("ltr") else f"{num_html}{suf_html}"
        hero_stats_parts.append(f'<div><dt>{val}</dt><dd>{esc(s["label"])}</dd></div>')
    hero_stats = "".join(hero_stats_parts)

    about_paragraphs = "\n".join(f"<p>{esc(p)}</p>" for p in site["about"]["paragraphs"])
    about_facts = "".join(
        f"<div><dt>{esc(f['term'])}</dt><dd>{esc(f['detail'])}</dd></div>"
        for f in site["about"]["facts"]
    )
    looking_for_items = "".join(
        f"<li>{esc(item)}</li>" for item in site["about"]["looking_for"]["items"]
    )

    # AI in Practice section
    ai_items = "".join(
        f'<li class="ai-row">'
        f'<span class="ai-num">{esc(item["num"])}</span>'
        f"<div>"
        f'<h3>{esc(item["title"])}</h3>'
        f'<p>{esc(item["description"])}</p>'
        f'<p class="ai-rule">{esc(item["rule"])}</p>'
        f"</div>"
        f'<a class="ai-link" href="{esc(item["link_href"])}">{esc(item["link_label"])} ↗</a>'
        f"</li>"
        for item in site["ai"]["items"]
    )

    # Projects & Outputs linkage
    projects_by_id = {p["id"]: p for p in projects}
    outputs_count_by_proj: dict[str, int] = {}
    for post in posts:
        pid = post.get("project_id")
        if pid:
            outputs_count_by_proj[pid] = outputs_count_by_proj.get(pid, 0) + 1

    featured_projects = [p for p in projects if p.get("type") == "featured"]
    secondary_projects = [p for p in projects if p.get("type") != "featured"]

    project_cards = "\n".join(
        render_project_card(proj, idx, outputs_count_by_proj.get(proj["id"], 0))
        for idx, proj in enumerate(featured_projects)
    )

    secondary_items = "".join(
        f'<li><button type="button" class="mo-row-btn js-open-case" data-project-id="{esc(p["id"])}">'
        f'<span class="mo-year">{esc(p["year"])}</span>'
        f'<span class="mo-main"><h4>{esc(p["title"])}</h4><p>{esc(p["summary"])}</p></span>'
        f'<span class="mo-cat">{esc(p["category"])}</span>'
        f'<span class="mo-arrow" aria-hidden="true">↗</span>'
        f"</button></li>"
        for p in secondary_projects
    )

    # Always-visible Gilad-style Outputs Filter Bar (All + each output-producing project)
    featured_posts = [p for p in posts if p.get("featured", True)]
    filter_project_ids = [
        p["id"]
        for p in projects
        if p.get("produces_outputs") or outputs_count_by_proj.get(p["id"], 0) > 0
    ]
    fbtns = [
        f'<button type="button" class="filter-btn active" role="radio" aria-checked="true" data-filter="all">'
        f'הכל <span class="cnt">{len(featured_posts)}</span></button>'
    ]
    for pid in filter_project_ids:
        pname = projects_by_id[pid].get("short_name", projects_by_id[pid]["title"])
        cnt = outputs_count_by_proj.get(pid, 0)
        badge = f'<span class="cnt">{cnt}</span>' if cnt > 0 else '<span class="cnt">בקרוב</span>'
        fbtns.append(
            f'<button type="button" class="filter-btn" role="radio" aria-checked="false" data-filter="{esc(pid)}">'
            f'{esc(pname)} {badge}</button>'
        )
    outputs_filter_bar = (
        f'<div class="filter-bar" role="radiogroup" aria-label="סינון תוצרים לפי פרויקט">'
        f'{"".join(fbtns)}</div>'
    )

    post_cards = "\n".join(
        render_post_card(post, idx, projects_by_id) for idx, post in enumerate(featured_posts)
    )

    # Certifications & Education section
    cert_groups_parts = []
    for grp in site["certifications"]["groups"]:
        rows = []
        for item in grp["items"]:
            url = item.get("url", "").strip()
            inner = (
                f'<span class="cert-badge" aria-hidden="true">{esc(item["badge"])}</span>'
                f'<span><span class="cert-title">{esc(item["title"])}</span>'
                f'<span class="cert-issuer">{esc(item["issuer"])}</span></span>'
                f'<span class="cert-meta">{esc(item["period"])}'
                f'{" <span aria-hidden=\"true\">↗</span>" if url else ""}</span>'
            )
            if url:
                rows.append(
                    f'<li class="cert-item"><a class="cert-row" href="{esc(url)}" target="_blank" rel="noopener">{inner}</a></li>'
                )
            else:
                rows.append(f'<li class="cert-item"><div class="cert-row">{inner}</div></li>')
        cert_groups_parts.append(
            f'<div class="cert-group"><h3>{esc(grp["title"])}</h3><ul class="cert-list">{"".join(rows)}</ul></div>'
        )
    cert_groups_html = "\n".join(cert_groups_parts)

    latest = featured_posts[0] if featured_posts else (posts[0] if posts else None)
    latest_url = latest["report_url"] if latest else "2026/"
    default_modal_title = (
        latest.get("report_modal_title") or f'הדוח המלא · {latest.get("short_title", "")}'
        if latest
        else "הדוח המלא"
    )

    contact = site["contact"]
    contact_draft_note = (
        '<p class="contact-draft-note">* מייל ומספר טלפון זמניים לתצוגה — יש להחליף ב־content/site.json</p>'
        if contact.get("email_is_draft")
        else ""
    )

    vcard_payload = {
        **contact.get("vcard", {}),
        "email": contact.get("email", ""),
        "phone": contact.get("phone", ""),
        "url": site["site_url"].rstrip("/") + "/",
        "linkedin": site["linkedin_url"],
    }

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
        "{{MOB_NAV_LINKS}}": mob_nav_links,
        "{{HERO_CODE_DIVS}}": hero_code_divs,
        "{{HERO_CODE_JSON}}": hero_code_json,
        "{{HERO_EYEBROW}}": esc(site["hero"]["eyebrow"]),
        "{{HERO_H1_LINE1}}": esc(site["hero"]["headline_line_1"]),
        "{{HERO_H1_LINE2_EM}}": esc(site["hero"]["headline_line_2_em"]),
        "{{HERO_LEAD}}": esc(site["hero"]["lead"]),
        "{{HERO_PRIMARY_HREF}}": esc(site["hero"]["primary_cta"]["href"]),
        "{{HERO_PRIMARY_LABEL}}": esc(site["hero"]["primary_cta"]["label"]),
        "{{LATEST_REPORT_URL}}": esc(latest_url),
        "{{LATEST_POST_SLUG}}": esc(latest["slug"] if latest else "2026"),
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
        "{{AI_EYEBROW}}": esc(site["ai"]["eyebrow"]),
        "{{AI_HEADING}}": esc(site["ai"]["heading"]),
        "{{AI_LEAD}}": esc(site["ai"]["lead"]),
        "{{AI_ITEMS}}": ai_items,
        "{{PROJECTS_EYEBROW}}": esc(site["projects_section"]["eyebrow"]),
        "{{PROJECTS_H2_LINE1}}": esc(site["projects_section"]["heading_line_1"]),
        "{{PROJECTS_H2_LINE2_EM}}": esc(site["projects_section"]["heading_line_2_em"]),
        "{{PROJECTS_LEAD}}": esc(site["projects_section"]["lead"]),
        "{{PROJECT_CARDS}}": project_cards,
        "{{MORE_PROJECTS_TITLE}}": esc(site["projects_section"]["more_title"]),
        "{{SECONDARY_PROJECT_ITEMS}}": secondary_items,
        "{{OUTPUTS_EYEBROW}}": esc(site["outputs_section"]["eyebrow"]),
        "{{OUTPUTS_H2_LINE1}}": esc(site["outputs_section"]["heading_line_1"]),
        "{{OUTPUTS_H2_LINE2_EM}}": esc(site["outputs_section"]["heading_line_2_em"]),
        "{{OUTPUTS_LEAD}}": esc(site["outputs_section"]["lead"]),
        "{{OUTPUTS_FILTER_BAR}}": outputs_filter_bar,
        "{{POST_CARDS}}": post_cards,
        "{{CERT_EYEBROW}}": esc(site["certifications"]["eyebrow"]),
        "{{CERT_HEADING}}": esc(site["certifications"]["heading"]),
        "{{CERT_LEAD}}": esc(site["certifications"]["lead"]),
        "{{CERT_GROUPS}}": cert_groups_html,
        "{{CONTACT_H2_LINE1}}": esc(contact["heading_line_1"]),
        "{{CONTACT_H2_LINE2_EM}}": esc(contact["heading_line_2_em"]),
        "{{CONTACT_LEAD}}": esc(contact["lead"]),
        "{{CONTACT_EMAIL}}": esc(contact["email"]),
        "{{CONTACT_DRAFT_NOTE}}": contact_draft_note,
        "{{FOOTER_DISCLAIMER}}": esc(site["footer"]["disclaimer"]),
        "{{FOOTER_COPYRIGHT}}": esc(site["footer"]["copyright"]),
        "{{DEFAULT_MODAL_TITLE}}": esc(default_modal_title),
        "{{POSTS_DATA_JSON}}": json.dumps(posts, ensure_ascii=False),
        "{{PROJECTS_DATA_JSON}}": json.dumps(projects, ensure_ascii=False),
        "{{VCARD_DATA_JSON}}": json.dumps(vcard_payload, ensure_ascii=False),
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
    projects = read_json(CONTENT_DIR / "projects.json")
    posts = read_json(CONTENT_DIR / "posts.json")

    tokens_css = generate_tokens_css(tokens)
    write_text(ASSETS_DIR / "css" / "tokens.css", tokens_css)
    print(f"Generated assets/css/tokens.css from design/design-tokens.json (v{tokens.get('version')})")

    copy_static_assets()
    build_landing(site, projects, posts)
    build_reports(site)
    print("Build complete.")


if __name__ == "__main__":
    main()
