#!/usr/bin/env python3
"""Convert a research-posts-pipeline full report (04_draft markdown) into a site report body.

Input folder: content/reports/<slug>/source/
  report.md    the locked full report from 04_draft (copied as-is, never edited by hand)
  header.html  <header class="top"> ... </header> (h1, lead, hero chart, nav)
  charts.tpl.js  chart code with a __DATA__ placeholder; data.json  output of make_data.py (numbers from 02_data)
  viz.json     one entry per [VISUAL: viz_NN] anchor: {"html": chart element, "cap": source line, "note": caveat}

Output: content/reports/<slug>/body.html (then run build.py).

Rules that this script applies so the pipeline text stays untouched:
  - "## N. title" becomes a chapter <section id="sN">; the first "##" before chapter 1 becomes #bottom,
    and a "מקורות" chapter becomes #sources.
  - "[VISUAL: viz_NN]" + the following "**מה רואים כאן:**" line become <figure class="viz">.
  - "> **צלילה לאנליסטים:**" blockquotes become a collapsed <details class="deep">.
  - <!-- cov --> comments are dropped; `code` becomes LTR mono; signed numbers and ranges get <bdi dir="ltr">.
Usage: python3 src/scripts/research_to_report.py <slug>
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

NUM = r"\d[\d,]*(?:\.\d+)?%?"
SIGNED = re.compile(rf"(?<![\w\u0590-\u05FF.%])([+\-−]{NUM}(?:\s?[–]\s?[+\-−]?{NUM})?|{NUM}\s?[–]\s?[+\-−]?{NUM})")


def inline(text: str) -> str:
    text = re.sub(r"<!--.*?-->", "", text).strip()
    codes: list[str] = []

    def keep_code(m: re.Match) -> str:
        codes.append(m.group(1))
        return f"\x00{len(codes) - 1}\x00"

    text = re.sub(r"`([^`]+)`", keep_code, text)
    text = html.escape(text, quote=False)
    # Hebrew prefix hyphen -> maqaf (ב-2026 -> ב־2026)
    text = re.sub(r"(?<=[\u05D0-\u05EA])-(?=[^\s])", "־", text)
    text = re.sub(r"(?<=[\u05D0-\u05EA])\"(?=[\u05D0-\u05EA])", "״", text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*(?!\s)([^*]+?)\*(?!\*)", r"<i>\1</i>", text)

    def wrap(m: re.Match) -> str:
        s = m.group(1).replace("-", "−") if m.group(1)[0] == "-" else m.group(1)
        s = re.sub(r"(?<=[\s–])-(?=\d)", "−", s)
        return f'<bdi dir="ltr">{s}</bdi>'

    parts = re.split(r"(<[^>]+>)", text)
    text = "".join(p if p.startswith("<") else SIGNED.sub(wrap, p) for p in parts)
    for i, c in enumerate(codes):
        c_html = html.escape(c.replace("-", "−") if re.fullmatch(r"-[\d.]+%?", c) else c, quote=False)
        text = text.replace(f"\x00{i}\x00", f'<bdi dir="ltr" class="m">{c_html}</bdi>')
    return text


def table(rows: list[str]) -> str:
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    head, body = cells[0], cells[2:]
    out = ['<div class="scroll"><table><thead><tr>']
    out += [f"<th>{inline(c)}</th>" for c in head]
    out.append("</tr></thead><tbody>")
    for r in body:
        out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


def deep(lines: list[str]) -> str:
    body = [re.sub(r"^>\s?", "", l) for l in lines]
    title = inline(body[0]).replace("<b>", "").replace("</b>", "").rstrip(":")
    items = [inline(re.sub(r"^-\s+", "", l)) for l in body[1:] if l.strip()]
    lis = "".join(f"<li>{i}</li>" for i in items)
    return f'<details class="deep"><summary>{title}</summary><ul>{lis}</ul></details>'


def figure(vid: str, see: str, viz: dict) -> str:
    v = viz[vid]
    num = vid.split("_")[1]
    see_html = inline(see).replace("<b>מה רואים כאן:</b>", "").strip()
    return (
        f'<figure class="viz" id="viz-{num}"><p class="see"><b>מה רואים כאן</b>{see_html}</p>'
        f'{v["html"]}<figcaption><p class="cap">{inline(v["cap"])}</p>'
        f'<p class="cap warn"><b>שימו לב:</b> {inline(v["note"])}</p></figcaption></figure>'
    )


def convert(md: str, viz: dict) -> str:
    lines = md.splitlines()
    out: list[str] = ["<main>"]
    i, open_sec, used = 0, False, set()
    # skip title + metadata blockquote before the first "---"
    while i < len(lines) and lines[i].strip() != "---":
        i += 1

    def close():
        nonlocal open_sec
        if open_sec:
            out.append("</div></section>")
            open_sec = False

    while i < len(lines):
        l = lines[i]
        s = l.strip()
        if not s or s == "---":
            i += 1
            continue
        if s.startswith("## "):
            close()
            title = s[3:]
            m = re.match(r"(\d+)\.\s*(.*)", title)
            if m:
                sid, label, title = f"s{m.group(1)}", f"פרק {m.group(1)}", m.group(2)
            elif "מקורות" in title:
                sid, label, title = "sources", "נספח", re.sub(r"\s*\(`?Source Ledger`?\)", "", title)
            else:
                sid, label = "bottom", "בקצרה"
            out.append(f'<section id="{sid}"><p class="sl">{label}</p><h2>{inline(title)}</h2><div class="sec-body">')
            open_sec = True
        elif s.startswith("#### "):
            out.append(f"<h4>{inline(s[5:])}</h4>")
        elif s.startswith("### "):
            t = s[4:]
            hid = re.match(r"(\d+\.\d+)", t)
            attr = f' id="s{hid.group(1).replace(".", "-")}"' if hid else ""
            out.append(f"<h3{attr}>{inline(t)}</h3>")
        elif m := re.match(r"\[VISUAL:\s*(viz_\d+)\]", s):
            vid = m.group(1)
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            see = lines[j].strip() if j < len(lines) and "מה רואים כאן" in lines[j] else ""
            out.append(figure(vid, see, viz))
            used.add(vid)
            i = j + 1 if see else i + 1
            continue
        elif s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i])
                i += 1
            out.append(table(rows))
            continue
        elif s.startswith(">"):
            block = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                block.append(lines[i].strip())
                i += 1
            out.append(deep(block) if "צלילה" in block[0] else f'<p class="no">{inline(" ".join(re.sub(r"^>\s?", "", b) for b in block))}</p>')
            continue
        elif re.match(r"^[*-]\s", s):
            items = []
            while i < len(lines) and re.match(r"^\s*[*-]\s", lines[i]):
                items.append(inline(re.sub(r"^\s*[*-]\s+", "", lines[i])))
                i += 1
            out.append("<ul>" + "".join(f"<li>{x}</li>" for x in items) + "</ul>")
            continue
        elif re.match(r"^\d+\.\s", s):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s", lines[i].strip()):
                items.append(inline(re.sub(r"^\d+\.\s+", "", lines[i].strip())))
                i += 1
            out.append("<ol>" + "".join(f"<li>{x}</li>" for x in items) + "</ol>")
            continue
        else:
            out.append(f"<p>{inline(s)}</p>")
        i += 1
    close()
    out.append("</main>")
    missing = sorted(set(k for k in viz if k.startswith("viz_")) - used)
    if missing:
        sys.exit(f"viz.json entries without an anchor in report.md: {missing}")
    return "\n".join(out)


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    folder = ROOT / "content" / "reports" / sys.argv[1]
    src = folder / "source"
    viz = json.loads((src / "viz.json").read_text(encoding="utf-8"))
    md = (src / "report.md").read_text(encoding="utf-8")
    anchors = set(re.findall(r"\[VISUAL:\s*(viz_\d+)\]", md))
    lost = sorted(anchors - set(viz))
    if lost:
        sys.exit(f"report.md has [VISUAL] anchors with no viz.json entry: {lost}")
    body = (src / "header.html").read_text(encoding="utf-8").strip() + "\n" + convert(md, viz) + "\n"
    (folder / "body.html").write_text(body, encoding="utf-8")
    print(f"Wrote {(folder / 'body.html').relative_to(ROOT)} ({len(body):,} bytes, {len(anchors)} visuals)")
    tpl, data = src / "charts.tpl.js", src / "data.json"
    if tpl.exists():
        if not data.exists():
            sys.exit("charts.tpl.js needs source/data.json (run source/make_data.py first)")
        js = tpl.read_text(encoding="utf-8").replace("__DATA__", data.read_text(encoding="utf-8").strip())
        (folder / "charts.js").write_text(js, encoding="utf-8")
        print(f"Wrote {(folder / 'charts.js').relative_to(ROOT)} from charts.tpl.js + data.json")


if __name__ == "__main__":
    main()
