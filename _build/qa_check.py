"""Phase 8: QA checks for the civil study app."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
CHAPTERS_DIR = ROOT / "chapters"
ASSETS_DIR = ROOT / "assets"


def check_html_links():
    """Check all internal links in HTML files."""
    print("=== Link Check ===")
    html_files = list(ROOT.glob("**/*.html"))
    broken = 0
    total = 0

    for hf in html_files:
        content = hf.read_text()
        # Find href attributes
        hrefs = re.findall(r'href="([^"#]+)', content)
        for href in hrefs:
            if href.startswith("http") or href.startswith("javascript"):
                continue
            total += 1
            # Resolve relative path
            target = (hf.parent / href).resolve()
            if not target.exists():
                broken += 1
                if broken <= 20:
                    rel = hf.relative_to(ROOT)
                    print(f"  BROKEN: {rel} -> {href}")

    print(f"  Total links: {total}, Broken: {broken}")
    return broken


def check_figure_coverage():
    """Check figure references vs actual SVG files."""
    print("\n=== Figure Coverage ===")
    referenced = set()
    existing = set()

    for ch_dir in sorted(CHAPTERS_DIR.iterdir()):
        if not ch_dir.is_dir():
            continue
        data_file = ch_dir / "data.json"
        if not data_file.exists():
            continue
        pages = json.loads(data_file.read_text())
        for page in pages:
            for fig in page.get("figures", []):
                fig_id = fig.get("id", "")
                referenced.add(f"{ch_dir.name}/figures/{fig_id}.svg")

    for svg in ROOT.glob("chapters/*/figures/*.svg"):
        rel = svg.relative_to(ROOT / "chapters")
        existing.add(str(rel))

    missing = referenced - existing
    extra = existing - referenced

    print(f"  Referenced: {len(referenced)}")
    print(f"  Existing SVGs: {len(existing)}")
    print(f"  Missing: {len(missing)}")
    if missing and len(missing) <= 20:
        for m in sorted(missing):
            print(f"    {m}")
    print(f"  Extra (unreferenced): {len(extra)}")
    return len(missing)


def check_data_quality():
    """Check data.json quality."""
    print("\n=== Data Quality ===")
    issues = 0

    for ch_dir in sorted(CHAPTERS_DIR.iterdir()):
        if not ch_dir.is_dir():
            continue
        data_file = ch_dir / "data.json"
        if not data_file.exists():
            continue

        pages = json.loads(data_file.read_text())
        empty_pages = 0
        no_terms = 0

        for page in pages:
            blocks = page.get("body_blocks", [])
            terms = page.get("terms", [])
            if not blocks:
                empty_pages += 1
            if not terms:
                no_terms += 1

        if empty_pages > 0:
            print(f"  {ch_dir.name}: {empty_pages} pages with no body blocks")
            issues += empty_pages
        if no_terms > len(pages) * 0.3:
            print(f"  {ch_dir.name}: {no_terms}/{len(pages)} pages with no terms")
            issues += 1

    if issues == 0:
        print("  All chapters pass quality checks")
    return issues


def check_offline():
    """Check for external resource references."""
    print("\n=== Offline Check (CDN-free) ===")
    external = 0
    html_files = list(ROOT.glob("**/*.html"))

    for hf in html_files:
        content = hf.read_text()
        # Check for CDN or external URLs
        ext_refs = re.findall(r'(https?://[^\s"\'<>]+)', content)
        for ref in ext_refs:
            external += 1
            if external <= 10:
                rel = hf.relative_to(ROOT)
                print(f"  EXTERNAL: {rel} -> {ref[:80]}")

    if external == 0:
        print("  No external resources found - fully offline!")
    else:
        print(f"  Total external references: {external}")
    return external


def check_json_data():
    """Check JSON data files."""
    print("\n=== JSON Data Files ===")
    data_files = [
        ASSETS_DIR / "data" / "glossary.json",
        ASSETS_DIR / "data" / "search_index.json",
        ASSETS_DIR / "data" / "manifest.json",
        ASSETS_DIR / "data" / "photos_map.json",
    ]

    for df in data_files:
        if df.exists():
            data = json.loads(df.read_text())
            if isinstance(data, list):
                print(f"  {df.name}: {len(data)} entries")
            elif isinstance(data, dict):
                print(f"  {df.name}: {len(data)} keys")
        else:
            print(f"  MISSING: {df.name}")


def check_js_files():
    """Check JS files exist and are non-empty."""
    print("\n=== JavaScript Files ===")
    js_files = ["app.js", "glossary.js", "quiz.js", "search.js"]
    for jf in js_files:
        path = ASSETS_DIR / "js" / jf
        if path.exists():
            size = path.stat().st_size
            print(f"  {jf}: {size} bytes")
        else:
            print(f"  MISSING: {jf}")


def main():
    print("=" * 50)
    print("QA CHECK REPORT")
    print("=" * 50)

    broken_links = check_html_links()
    missing_figs = check_figure_coverage()
    data_issues = check_data_quality()
    external = check_offline()
    check_json_data()
    check_js_files()

    print("\n" + "=" * 50)
    print("SUMMARY")
    print("=" * 50)

    total_html = len(list(ROOT.glob("**/*.html")))
    total_svg = len(list(ROOT.glob("**/*.svg")))
    print(f"  HTML files: {total_html}")
    print(f"  SVG files: {total_svg}")
    print(f"  Broken links: {broken_links}")
    print(f"  Missing figures: {missing_figs}")
    print(f"  Data issues: {data_issues}")
    print(f"  External refs: {external}")

    if broken_links == 0 and external == 0:
        print("\n  STATUS: PASS (offline-ready)")
    else:
        print("\n  STATUS: ISSUES FOUND")


if __name__ == "__main__":
    main()
