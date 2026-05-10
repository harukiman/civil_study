"""Merge batch JSON files into per-chapter data.json files."""
import json
from pathlib import Path

BUILD = Path(__file__).parent
RAW = BUILD / "raw_pages"
CHAPTERS_DIR = BUILD.parent / "chapters"

# Chapter definitions: chapter_id -> list of batch file prefixes
CHAPTER_BATCHES = {
    "01_dobokuippan": ["ch01_batch01", "ch01_batch02", "ch01_batch03"],
    "02_sento_doboku": [
        "ch02_batch01", "ch02_batch02", "ch02_batch03", "ch02_batch04",
        "ch02_batch05", "ch02_batch06", "ch02_batch07", "ch02_batch08",
        "ch02_batch10", "ch02_batch12", "ch02_batch14",
    ],
    "03_houki": ["ch03_batch01", "ch03_batch03"],
    "04_kyoutsuu": ["ch04_batch01"],
}


def load_batch(name: str) -> list:
    path = RAW / f"{name}.json"
    if not path.exists():
        print(f"  WARNING: {path} not found")
        return []
    try:
        data = json.loads(path.read_text())
        if isinstance(data, list):
            return data
        elif isinstance(data, dict) and "pages" in data:
            return data["pages"]
        else:
            print(f"  WARNING: {path} has unexpected format")
            return [data] if "page_num" in data else []
    except json.JSONDecodeError as e:
        print(f"  ERROR: {path} invalid JSON: {e}")
        return []


def merge_chapter(chapter_id, batch_names):
    print(f"\n=== {chapter_id} ===")
    all_pages = []
    for name in batch_names:
        pages = load_batch(name)
        print(f"  {name}: {len(pages)} pages")
        all_pages.extend(pages)

    # Deduplicate by page_num (keep first occurrence)
    seen = set()
    unique = []
    for p in all_pages:
        pn = p.get("page_num")
        if pn not in seen:
            seen.add(pn)
            unique.append(p)

    # Sort by page_num
    unique.sort(key=lambda p: p.get("page_num", 0))

    # Write to chapter data.json
    out_dir = CHAPTERS_DIR / chapter_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "data.json"
    out_path.write_text(json.dumps(unique, ensure_ascii=False, indent=2))

    # Stats
    term_count = sum(len(p.get("terms", [])) for p in unique)
    fig_count = sum(len(p.get("figures", [])) for p in unique)
    tbl_count = sum(len(p.get("tables", [])) for p in unique)
    prob_count = sum(len(p.get("in_text_problems", [])) for p in unique)
    avg_terms = term_count / max(len(unique), 1)

    print(f"  Total: {len(unique)} pages, {term_count} terms (avg {avg_terms:.1f}/page), "
          f"{fig_count} figures, {tbl_count} tables, {prob_count} problems")
    print(f"  Saved to {out_path}")

    return {
        "chapter_id": chapter_id,
        "pages": len(unique),
        "terms": term_count,
        "figures": fig_count,
        "tables": tbl_count,
        "problems": prob_count,
    }


def main():
    print("Merging batch files into chapter data.json...")

    # List available batch files
    available = sorted(f.stem for f in RAW.glob("*.json"))
    print(f"Available batch files: {available}")

    stats = []
    for chapter_id, batches in CHAPTER_BATCHES.items():
        s = merge_chapter(chapter_id, batches)
        stats.append(s)

    # Summary
    print("\n=== SUMMARY ===")
    total_pages = sum(s["pages"] for s in stats)
    total_terms = sum(s["terms"] for s in stats)
    total_figs = sum(s["figures"] for s in stats)
    total_probs = sum(s["problems"] for s in stats)
    for s in stats:
        avg = s["terms"] / max(s["pages"], 1)
        print(f"  {s['chapter_id']}: {s['pages']}p, {s['terms']}t({avg:.1f}/p), "
              f"{s['figures']}f, {s['problems']}q")
    print(f"  TOTAL: {total_pages} pages, {total_terms} terms, "
          f"{total_figs} figures, {total_probs} problems")

    # Save merge stats
    (BUILD / "merge_stats.json").write_text(
        json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
