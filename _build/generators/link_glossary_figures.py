"""Link glossary terms to content figures from chapter data."""
import json
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
CHAPTERS_DIR = ROOT / "chapters"
GLOSSARY_PATH = ROOT / "assets" / "data" / "glossary.json"


def main():
    glossary = json.loads(GLOSSARY_PATH.read_text())

    # Build figure index: caption keywords -> figure path
    fig_index = []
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
                caption = fig.get("caption", "")
                fig_index.append({
                    "id": fig_id,
                    "caption": caption,
                    "chapter": ch_dir.name,
                    "page": page.get("page_num", 0),
                    "path": f"chapters/{ch_dir.name}/figures/{fig_id}.svg"
                })

    # Link terms to figures
    linked = 0
    for entry in glossary:
        term = entry["term"]
        matched_figs = []
        for fig in fig_index:
            # Check if term appears in figure caption
            if term in fig["caption"] or (len(term) >= 3 and term[:3] in fig["caption"]):
                matched_figs.append(fig["path"])
        if matched_figs:
            entry["related_figures"] = matched_figs[:3]
            linked += 1

    GLOSSARY_PATH.write_text(json.dumps(glossary, ensure_ascii=False, indent=2))
    print(f"Linked {linked}/{len(glossary)} terms to content figures")
    print(f"Total figures in index: {len(fig_index)}")


if __name__ == "__main__":
    main()
