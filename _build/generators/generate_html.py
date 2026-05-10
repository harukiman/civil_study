"""Generate HTML pages from chapter data.json files."""
import json
import re
from pathlib import Path
from html import escape

ROOT = Path(__file__).parent.parent.parent
CHAPTERS_DIR = ROOT / "chapters"
ASSETS_DIR = ROOT / "assets"
BUILD_DIR = ROOT / "_build"

CHAPTER_MAP = json.loads((BUILD_DIR / "chapter_map.json").read_text())

# Load glossary terms for term highlighting
_GLOSSARY_TERMS = set()
_glossary_path = ASSETS_DIR / "data" / "glossary.json"
if _glossary_path.exists():
    _gdata = json.loads(_glossary_path.read_text())
    _GLOSSARY_TERMS = {e["term"] for e in _gdata if len(e["term"]) >= 2}


_page_terms = []


def set_page_terms(terms):
    """Set the terms for the current page being rendered."""
    global _page_terms
    surfaces = set()
    for t in terms:
        s = t.get("surface", "")
        if len(s) >= 2:
            surfaces.add(s)
    _page_terms = sorted(surfaces, key=len, reverse=True)


def wrap_terms(text_html):
    """Wrap known terms in term-link spans. Uses per-page terms + global glossary."""
    # Combine page terms with global glossary terms
    all_terms = list(_page_terms)
    if _GLOSSARY_TERMS:
        for t in sorted(_GLOSSARY_TERMS, key=len, reverse=True):
            if t not in all_terms and len(t) >= 4:
                all_terms.append(t)
    if not all_terms:
        return text_html
    # Limit to avoid over-highlighting
    terms_to_check = all_terms[:100]
    for term in terms_to_check:
        escaped_term = escape(term)
        if escaped_term in text_html and f'data-term="{escaped_term}"' not in text_html:
            replacement = f'<span class="term-link" data-term="{escaped_term}">{escaped_term}</span>'
            text_html = text_html.replace(escaped_term, replacement, 1)
    return text_html


def depth_to_root(chapter_id):
    """Returns relative path from chapter page to root."""
    return "../.."


def html_head(title, depth="../../"):
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{escape(title)} - 1級土木施工管理技士</title>
<link rel="stylesheet" href="{depth}assets/css/style.css">
<link rel="stylesheet" href="{depth}assets/css/print.css" media="print">
</head>
<body>
"""


def site_header(depth="../../", active_chapter=None):
    nav_items = []
    nav_items.append(f'<a href="{depth}index.html">トップ</a>')
    for ch in CHAPTER_MAP["chapters"]:
        if ch["page_range"] is None:
            continue
        cls = ' class="active"' if ch["chapter_id"] == active_chapter else ""
        nav_items.append(
            f'<a href="{depth}chapters/{ch["chapter_id"]}/index.html"{cls}>'
            f'{ch["title"]}</a>'
        )
    nav_html = "\n    ".join(nav_items)
    return f"""<header class="site-header">
  <h1>1級土木施工管理技士 学習テキスト</h1>
  <nav>
    {nav_html}
  </nav>
</header>
"""


def html_footer(depth="../../"):
    return f"""
<script src="{depth}assets/js/app.js"></script>
<script src="{depth}assets/js/glossary.js"></script>
<script>GlossaryEngine.init("{depth}");</script>
</body>
</html>"""


def render_body_block(block):
    """Render a body_block to HTML."""
    btype = block.get("type", "paragraph")

    if btype == "paragraph":
        text = wrap_terms(escape(block.get("text", "")))
        return f'<p>{text}</p>'

    elif btype == "list":
        items = block.get("items", [])
        li = "\n".join(f"<li>{wrap_terms(escape(i))}</li>" for i in items)
        return f'<ul class="content-list">\n{li}\n</ul>'

    elif btype == "callout":
        style = block.get("style", "")
        text = escape(block.get("text", ""))
        items = block.get("items", [])

        css_class = "callout"
        if "試験" in style:
            css_class += " callout-exam"
        elif "メモ" in style:
            css_class += " callout-memo"
        elif "アドバイス" in style:
            css_class += " callout-advice"
        elif "ポイント" in style:
            css_class += " callout-point"

        content = text
        if items:
            li = "\n".join(f"<li>{escape(i)}</li>" for i in items)
            content = f'<ul class="content-list">\n{li}\n</ul>'

        return f'<div class="{css_class}">{content}</div>'

    elif btype == "definition":
        term = escape(block.get("term", ""))
        items = block.get("items", [])
        html = f'<div class="card"><h4>{term}</h4>'
        for item in items:
            label = escape(item.get("label", ""))
            val = escape(item.get("value", item.get("formula", "")))
            html += f"<p><strong>{label}</strong>: {val}</p>"
        html += "</div>"
        return html

    elif btype in ("table_ref", "figure_ref"):
        return ""  # Handled separately

    return f'<p>{escape(str(block))}</p>'


def render_table(table):
    """Render a table to HTML."""
    caption = escape(table.get("caption", ""))
    rows = table.get("rows", [])
    if not rows:
        return ""

    html = f'<figure class="figure"><figcaption>{caption}</figcaption>\n'
    html += '<table class="data-table">\n'

    # First row as header
    if rows:
        html += "<thead><tr>"
        for cell in rows[0]:
            html += f"<th>{escape(str(cell))}</th>"
        html += "</tr></thead>\n"

    html += "<tbody>"
    for row in rows[1:]:
        html += "<tr>"
        for cell in row:
            html += f"<td>{escape(str(cell))}</td>"
        html += "</tr>\n"
    html += "</tbody></table></figure>\n"
    return html


def render_figure(fig, chapter_id):
    """Render a figure reference."""
    fig_id = fig.get("id", "")
    caption = escape(fig.get("caption", ""))
    svg_path = CHAPTERS_DIR / chapter_id / "figures" / f"{fig_id}.svg"
    if svg_path.exists():
        return f"""<figure class="figure" id="{fig_id}">
  <img loading="lazy" src="figures/{fig_id}.svg" alt="{caption}">
  <figcaption>{caption}</figcaption>
</figure>
"""
    else:
        return f"""<figure class="figure" id="{fig_id}">
  <div style="background:var(--c-bg);border:1px dashed var(--c-border);border-radius:var(--radius);padding:var(--sp-lg);text-align:center;color:var(--c-text-muted)">
    <p style="font-size:var(--fs-sm)">📐 {caption}</p>
  </div>
  <figcaption>{caption}</figcaption>
</figure>
"""


def render_page(page, chapter_id, prev_page=None, next_page=None):
    """Render a full page HTML."""
    set_page_terms(page.get("terms", []))
    page_num = page.get("page_num", 0)
    section = page.get("section", "")
    depth = "../../"

    title = f"p.{page_num} {section}"
    html = html_head(title, depth)
    html += site_header(depth, chapter_id)

    # Breadcrumb
    ch_title = ""
    for ch in CHAPTER_MAP["chapters"]:
        if ch["chapter_id"] == chapter_id:
            ch_title = ch["title"]
            break

    html += f"""<div class="container">
<div class="breadcrumb">
  <a href="{depth}index.html">トップ</a> <span>&gt;</span>
  <a href="index.html">{escape(ch_title)}</a> <span>&gt;</span>
  <span>p.{page_num}</span>
</div>

<div class="page-content" data-chapter-id="{chapter_id}" data-page-num="{page_num}">
  <div style="display:flex;justify-content:space-between;align-items:center">
    <h2>{escape(section)}</h2>
    <button class="bookmark-btn" data-bookmark-id="{chapter_id}_p{page_num}"
            data-bookmark-title="p.{page_num} {escape(section)}"
            data-bookmark-type="page">☆ ブックマーク</button>
  </div>
"""

    # Headings
    for h in page.get("headings", []):
        level = min(h.get("level", 3), 4)
        html += f"<h{level}>{escape(h['text'])}</h{level}>\n"

    # Body blocks
    for block in page.get("body_blocks", []):
        html += render_body_block(block) + "\n"

    # Tables
    for table in page.get("tables", []):
        html += render_table(table)

    # Figures
    for fig in page.get("figures", []):
        html += render_figure(fig, chapter_id)

    html += "</div>\n"

    # Page navigation
    prev_link = f'<a href="page_{prev_page:03d}.html">&larr; 前のページ</a>' if prev_page else '<span class="disabled">&larr;</span>'
    next_link = f'<a href="page_{next_page:03d}.html">次のページ &rarr;</a>' if next_page else '<span class="disabled">&rarr;</span>'
    html += f'<nav class="page-nav">{prev_link}{next_link}</nav>\n'

    html += "</div>\n"
    html += html_footer(depth)
    return html


def render_chapter_index(chapter_id, pages):
    """Render chapter index.html."""
    depth = "../../"
    ch_info = None
    for ch in CHAPTER_MAP["chapters"]:
        if ch["chapter_id"] == chapter_id:
            ch_info = ch
            break
    if not ch_info:
        return ""

    title = ch_info["title"]
    html = html_head(title, depth)
    html += site_header(depth, chapter_id)

    html += f"""<div class="container">
<div class="breadcrumb">
  <a href="{depth}index.html">トップ</a> <span>&gt;</span>
  <span>{escape(title)}</span>
</div>

<h1>第{ch_info['chapter_num']}章 {escape(title)}</h1>

<div class="card" data-progress-chapter="{chapter_id}" data-progress-total="{len(pages)}">
  <strong>学習進捗</strong>
  <div class="progress-bar"><div class="fill" style="width:0%"></div></div>
  <span class="progress-label" style="font-size:var(--fs-sm);color:var(--c-text-muted)">0%</span>
</div>

<h3>ページ一覧</h3>
<ul class="section-list">
"""

    current_section = ""
    for p in pages:
        section = p.get("section", "")
        pnum = p.get("page_num", 0)
        if section != current_section:
            current_section = section
            html += f'<li style="background:var(--c-bg);font-weight:600;padding:var(--sp-sm) var(--sp-md);color:var(--c-primary-dark)">{escape(section)}</li>\n'
        first_heading = ""
        for h in p.get("headings", []):
            first_heading = h.get("text", "")
            break
        html += f'<li><a href="page_{pnum:03d}.html"><span class="section-title">p.{pnum} {escape(first_heading)}</span></a></li>\n'

    html += """</ul>

<div style="margin-top:var(--sp-lg)">
  <a href="quiz.html" style="display:block;text-align:center;padding:var(--sp-md);background:var(--c-primary);color:#fff;border-radius:var(--radius);font-weight:600">確認問題に挑戦</a>
</div>

</div>
"""
    html += html_footer(depth)
    return html


def render_index():
    """Render the top-level index.html."""
    html = html_head("トップ", "")
    html += site_header("", None)

    html += """<div class="container">
<h1>1級土木施工管理技士 学習テキスト</h1>

<div class="search-box">
  <input type="text" id="search-input" placeholder="用語・キーワードで検索...">
</div>
<div id="search-results"></div>

<h2>章一覧</h2>
<ul class="chapter-list">
"""

    for ch in CHAPTER_MAP["chapters"]:
        if ch["page_range"] is None:
            continue
        cid = ch["chapter_id"]
        html += f"""<li>
  <a class="chapter-card" href="chapters/{cid}/index.html">
    <span class="ch-num">第{ch['chapter_num']}章</span>
    <span class="ch-title">{escape(ch['title'])}</span>
    <span class="ch-meta">{ch['photo_count']}ページ</span>
    <div class="progress-bar" data-progress-chapter="{cid}" data-progress-total="{ch['photo_count']}">
      <div class="fill" style="width:0%"></div>
    </div>
  </a>
</li>
"""

    html += """</ul>

<h2>ブックマーク</h2>
<div id="bookmark-list"></div>

</div>

<script src="assets/js/app.js"></script>
<script src="assets/js/search.js"></script>
<script>
  SearchEngine.initUI(
    document.getElementById("search-input"),
    document.getElementById("search-results"),
    "."
  );
</script>
</body>
</html>"""
    return html


def generate_all():
    """Generate all HTML files."""
    print("Generating HTML files...")

    # Top-level index
    index_html = render_index()
    (ROOT / "index.html").write_text(index_html)
    print("  index.html")

    total_pages = 0

    for ch in CHAPTER_MAP["chapters"]:
        cid = ch["chapter_id"]
        data_path = CHAPTERS_DIR / cid / "data.json"
        if not data_path.exists():
            print(f"  {cid}: data.json not found, skipping")
            continue

        pages = json.loads(data_path.read_text())
        if not pages:
            continue

        ch_dir = CHAPTERS_DIR / cid

        # Chapter index
        ch_index = render_chapter_index(cid, pages)
        (ch_dir / "index.html").write_text(ch_index)
        print(f"  {cid}/index.html")

        # Individual pages
        for i, page in enumerate(pages):
            pnum = page.get("page_num", 0)
            prev_p = pages[i - 1].get("page_num") if i > 0 else None
            next_p = pages[i + 1].get("page_num") if i < len(pages) - 1 else None

            page_html = render_page(page, cid, prev_p, next_p)
            (ch_dir / f"page_{pnum:03d}.html").write_text(page_html)
            total_pages += 1

        print(f"  {cid}: {len(pages)} pages")

    print(f"\nTotal: {total_pages} page HTML files generated")


if __name__ == "__main__":
    generate_all()
