"""Phase 4: Generate glossary.json from all chapter data.json term extractions.
Also generates figure_orders.json for Phase 5.
"""
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
CHAPTERS_DIR = ROOT / "chapters"
OUTPUT = ROOT / "assets" / "data" / "glossary.json"
FIGURE_ORDERS = ROOT / "_build" / "figure_orders.json"

# Terms that need figures (structure/process/equipment/numerical concepts)
FIGURE_KEYWORDS = [
    "工法", "工", "構造", "断面", "杭", "基礎", "擁壁", "矢板",
    "法面", "盛土", "切土", "堤防", "護岸", "ダム", "トンネル",
    "舗装", "路盤", "橋", "桁", "床版", "支承",
    "ブルドーザ", "バックホウ", "ロードローラ", "スクレーパ", "ダンプ",
    "ショベル", "クレーン", "フィニッシャ",
    "試験", "N値", "CBR", "コーン指数", "スランプ",
    "土圧", "応力", "反力", "荷重", "変形",
    "ドレーン", "排水", "圧密", "液状化",
    "コンクリート", "鉄筋", "PC", "RC",
    "溶接", "ボルト", "開先",
    "シールド", "NATM", "推進",
    "測量", "レベル", "トータルステーション",
]

# Terms that DON'T need figures (pure legal/institutional terms)
NO_FIGURE_KEYWORDS = [
    "法", "規制", "基準", "条", "許可", "届出", "資格",
    "技術者", "監理", "主任", "施工体制", "台帳",
    "JIS", "略語",
]


def needs_figure(term):
    """Determine if a term needs an accompanying figure."""
    for kw in FIGURE_KEYWORDS:
        if kw in term:
            return True
    for kw in NO_FIGURE_KEYWORDS:
        if kw in term:
            return False
    # Default: if it's a construction/engineering term, likely needs figure
    return len(term) >= 4 and any(c in term for c in "工法面杭壁板")


def normalize_term(surface):
    """Normalize term surface form."""
    # Common normalization rules
    s = surface.strip()
    s = s.replace("・", "・")  # Normalize middle dot
    s = re.sub(r'\s+', '', s)
    return s


def generate_glossary():
    """Generate glossary from all chapter data."""
    # Collect all terms from all chapters
    raw_terms = defaultdict(lambda: {"surfaces": set(), "contexts": set(), "pages": set(), "chapters": set()})

    for ch_dir in sorted(CHAPTERS_DIR.iterdir()):
        if not ch_dir.is_dir():
            continue
        data_file = ch_dir / "data.json"
        if not data_file.exists():
            continue

        chapter_id = ch_dir.name
        pages = json.loads(data_file.read_text())

        for page in pages:
            pnum = page.get("page_num", 0)
            for term in page.get("terms", []):
                surface = normalize_term(term.get("surface", ""))
                context = term.get("context", "")
                if not surface:
                    continue

                key = surface.lower()
                raw_terms[key]["surfaces"].add(surface)
                raw_terms[key]["contexts"].add(context)
                raw_terms[key]["pages"].add(pnum)
                raw_terms[key]["chapters"].add(chapter_id)

    # Build glossary entries
    glossary = []
    figure_orders = []
    fig_id_counter = 0

    for key, info in sorted(raw_terms.items()):
        # Use most common surface form
        surfaces = list(info["surfaces"])
        surface = max(surfaces, key=len)  # Use longest form

        # Build context from all contexts
        contexts = [c for c in info["contexts"] if c]
        context_text = "; ".join(contexts[:3])

        # Generate definitions (placeholder - ideally refined by LLM)
        short_def = context_text[:60] if context_text else f"{surface}の定義"
        long_def = context_text[:250] if context_text else f"{surface}について詳しく学習してください。"

        # Pages and chapters
        related_pages = sorted(info["pages"])
        related_chapters = sorted(info["chapters"])

        # Figure determination
        has_figure = needs_figure(surface)
        fig_refs = []

        if has_figure:
            fig_id_counter += 1
            fig_id = f"assets/figures/term_{fig_id_counter:04d}.svg"
            fig_refs.append(fig_id)
            figure_orders.append({
                "term": surface,
                "figure_id": f"term_{fig_id_counter:04d}",
                "spec": {
                    "purpose": f"{surface}の構造・仕組みを理解する図",
                    "type": "概念図",
                    "required_elements": [surface],
                    "labels": [surface],
                    "size_hint": "280x200"
                }
            })

        entry = {
            "term": surface,
            "reading": "",  # Would need furigana generation
            "short_def": short_def,
            "long_def": long_def,
            "examples": [],
            "related_figures": fig_refs,
            "related_pages": related_pages,
            "related_terms": [],  # Will be filled by cross-referencing
            "needs_figure": has_figure,
        }
        glossary.append(entry)

    # Cross-reference related terms
    term_set = {e["term"].lower() for e in glossary}
    for entry in glossary:
        related = set()
        # Find terms mentioned in this term's definition
        for other in glossary:
            if other["term"] == entry["term"]:
                continue
            if other["term"] in entry["long_def"] or other["term"] in entry["short_def"]:
                related.add(other["term"])
        # Also find terms with overlapping pages
        entry_pages = set(entry["related_pages"])
        for other in glossary:
            if other["term"] == entry["term"]:
                continue
            if len(entry_pages & set(other["related_pages"])) >= 2:
                related.add(other["term"])
        entry["related_terms"] = sorted(related)[:5]

    # Save
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(glossary, ensure_ascii=False, indent=2))

    FIGURE_ORDERS.write_text(json.dumps(figure_orders, ensure_ascii=False, indent=2))

    # Stats
    with_fig = sum(1 for e in glossary if e["needs_figure"])
    print(f"Glossary: {len(glossary)} terms ({with_fig} with figures)")
    print(f"Figure orders: {len(figure_orders)} figures to generate")
    print(f"Saved to {OUTPUT}")
    print(f"Figure orders: {FIGURE_ORDERS}")


if __name__ == "__main__":
    generate_glossary()
