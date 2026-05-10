"""Generate search_index.json from chapter data.json files."""
import json
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
CHAPTERS_DIR = ROOT / "chapters"
OUTPUT = ROOT / "assets" / "data" / "search_index.json"


def bigrams(text):
    """Generate 2-grams from text."""
    text = text.lower().replace(" ", "").replace("\n", "")
    return list(set(text[i:i+2] for i in range(len(text) - 1)))


def build_index():
    entries = []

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
            section = page.get("section", "")

            # Page text content
            texts = []
            for h in page.get("headings", []):
                texts.append(h.get("text", ""))
            for block in page.get("body_blocks", []):
                if "text" in block:
                    texts.append(block["text"])
                if "items" in block:
                    for item in block["items"]:
                        if isinstance(item, str):
                            texts.append(item)
                        elif isinstance(item, dict):
                            texts.append(str(item.get("text", item.get("label", ""))))

            full_text = " ".join(texts)
            if full_text:
                entries.append({
                    "type": "page",
                    "title": f"p.{pnum} {section}",
                    "url": f"chapters/{chapter_id}/page_{pnum:03d}.html",
                    "text": full_text[:300],
                    "grams": []
                })

            # Terms
            for term in page.get("terms", []):
                surface = term.get("surface", "")
                context = term.get("context", "")
                entries.append({
                    "type": "term",
                    "title": surface,
                    "url": f"chapters/{chapter_id}/page_{pnum:03d}.html",
                    "text": f"{surface}: {context}",
                    "grams": []
                })

            # Problems
            for prob in page.get("in_text_problems", []):
                q_text = prob.get("q", "")
                if q_text:
                    entries.append({
                        "type": "quiz",
                        "title": f"問題 (p.{pnum})",
                        "url": f"chapters/{chapter_id}/quiz.html",
                        "text": q_text[:200],
                        "grams": []
                    })

    # Deduplicate terms (keep first occurrence)
    seen_terms = set()
    deduped = []
    for e in entries:
        if e["type"] == "term":
            key = e["title"].lower()
            if key in seen_terms:
                continue
            seen_terms.add(key)
        deduped.append(e)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(deduped, ensure_ascii=False))
    print(f"Search index: {len(deduped)} entries ({sum(1 for e in deduped if e['type']=='page')} pages, "
          f"{sum(1 for e in deduped if e['type']=='term')} terms, "
          f"{sum(1 for e in deduped if e['type']=='quiz')} quiz)")


if __name__ == "__main__":
    build_index()
