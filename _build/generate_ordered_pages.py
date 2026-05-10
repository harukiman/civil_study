"""Generate ordered_pages.json from photo analysis."""
import json
from pathlib import Path

OUTPUT = Path(__file__).parent / "ordered_pages.json"
GAPS_OUTPUT = Path(__file__).parent / "chapter_gaps.json"

# All sequential files
files = []
for i in range(6206, 6486):
    if i == 6315:  # gap - no such file
        continue
    files.append(f"IMG_{i}.JPG")

# Non-sequential duplicate
DUPLICATE_FILE = "IMG_5D3F877B-E9AF-4CD4-9EB5-3306B2F855F6.jpeg"

# Page number mapping based on calibration:
# Offset changes due to 3 two-page spreads and 1 gap in file numbering
#
# Calibration points (file# -> verified page):
#   6206->26, 6207->27, 6209->29, 6210->30 (offset 6180)
#   6260->81, 6270->91, 6300->121 (offset 6179, after spread at 6237)
#   6316->136, 6320->140, 6370->190, 6400->220, 6419->239 (offset 6180, gap reset)
#   6440->261, 6450->271, 6470->291, 6475->296, 6476->297, 6477->298,
#   6478->299, 6479->300, 6480->301, 6481->302 (offset 6179, after 2nd spread)
#   6482->304, 6483->305, 6485->307 (offset 6178, after 3rd spread at 6481)

def get_page_num(file_num):
    if file_num <= 6236:
        return file_num - 6180  # offset 6180
    elif file_num == 6237:
        return 57  # spread: covers p57-58
    elif file_num <= 6314:
        return file_num - 6179  # offset 6179 (after 1st spread)
    elif file_num <= 6420:
        return file_num - 6180  # offset 6180 (gap at 6315 resets offset)
    elif file_num <= 6481:
        return file_num - 6179  # offset 6179 (after 2nd spread at 6420)
    else:
        return file_num - 6178  # offset 6178 (after 3rd spread at 6481)

def get_chapter(file_num):
    if file_num <= 6236:
        return "01_dobokuippan"
    elif file_num <= 6422:
        return "02_sento_doboku"
    elif file_num <= 6481:
        return "03_houki"
    else:
        return "04_kyoutsuu"

CHAPTER_NAMES = {
    "01_dobokuippan": "土木一般",
    "02_sento_doboku": "専門土木",
    "03_houki": "法規",
    "04_kyoutsuu": "共通工学",
    "05_seko_kanri": "施工管理法",
}

# Section mapping (approximate, based on sampled photos)
# Format: (start_file_num, section_name)
SECTIONS = [
    # Chapter 1
    (6206, "1. 土工"),
    (6218, "2. コンクリート"),
    (6226, "3. 基礎工"),
    (6233, "例題演習(土木一般)"),
    # Chapter 2
    (6237, "1. 鋼構造物"),
    (6248, "例題演習(鋼構造物)"),
    (6252, "2. コンクリート構造物"),
    (6265, "例題演習(コンクリート構造物)"),
    (6268, "3. 河川"),
    (6278, "例題演習(河川)"),
    (6282, "4. ダム"),
    (6292, "例題演習(ダム)"),
    (6296, "5. 道路・舗装"),
    (6310, "例題演習(道路・舗装)"),
    (6316, "6. コンクリート舗装"),
    (6322, "例題演習(コンクリート舗装)"),
    (6326, "7. ダム・トンネル"),
    (6340, "例題演習(ダム・トンネル)"),
    (6345, "8. 海岸・港湾"),
    (6365, "例題演習(海岸・港湾)"),
    (6370, "9. 鉄道・地下構造物"),
    (6390, "例題演習(鉄道・地下構造物)"),
    (6395, "10. 上下水道・薬液注入工法等"),
    (6419, "例題演習(上下水道等)"),
    # Chapter 3
    (6423, "1. 労働基準法"),
    (6430, "2. 労働安全衛生法"),
    (6440, "例題演習(労働安全衛生法)"),
    (6443, "3. 建設業法"),
    (6450, "4. 道路関係法"),
    (6455, "5. 河川法"),
    (6460, "6. 建築基準法"),
    (6463, "7. 火薬類取締法"),
    (6466, "8. 騒音規制法"),
    (6473, "例題演習(騒音規制法)"),
    (6475, "9. 振動規制法"),
    (6477, "10. 港則法・海洋汚染防止法・海上衝突予防法"),
    (6481, "例題演習(港則法等)"),
    # Chapter 4
    (6482, "1. 測量"),
    (6485, "例題演習(測量)"),
]

def get_section(file_num):
    section = SECTIONS[0][1]
    for start, name in SECTIONS:
        if file_num >= start:
            section = name
        else:
            break
    return section

def get_confidence(file_num):
    """Higher confidence for verified calibration points."""
    verified = {6206, 6207, 6209, 6210, 6230, 6235, 6236, 6237, 6238, 6239,
                6240, 6250, 6260, 6270, 6280, 6300, 6314, 6316, 6320, 6340,
                6350, 6370, 6400, 6410, 6415, 6418, 6419, 6421, 6422, 6423,
                6440, 6450, 6470, 6475, 6476, 6477, 6478, 6479, 6480, 6481,
                6482, 6483, 6485}
    if file_num in verified:
        return "high"
    # Near verified points
    for v in verified:
        if abs(file_num - v) <= 2:
            return "high"
    return "medium"

# Build entries
entries = []
for fname in files:
    file_num = int(fname.split("_")[1].split(".")[0])
    page = get_page_num(file_num)
    chapter = get_chapter(file_num)
    section = get_section(file_num)
    conf = get_confidence(file_num)

    entry = {
        "file": fname,
        "page_num": page,
        "chapter_id": chapter,
        "chapter_name": CHAPTER_NAMES[chapter],
        "section": section,
        "confidence": conf,
        "is_spread": file_num in (6237, 6420, 6481),  # two-page spreads
        "spread_pages": {6237: [57, 58], 6420: [240, 241], 6481: [302, 303]}.get(file_num),
    }
    entries.append(entry)

# Add duplicate file entry
entries.append({
    "file": DUPLICATE_FILE,
    "page_num": 27,
    "chapter_id": "01_dobokuippan",
    "chapter_name": "土木一般",
    "section": "1. 土工",
    "confidence": "high",
    "is_duplicate_of": "IMG_6207.JPG",
    "is_spread": False,
    "spread_pages": None,
})

# Sort by chapter then page number
entries.sort(key=lambda e: (e["chapter_id"], e["page_num"]))

# Calculate chapter gaps
chapter_pages = {}
for e in entries:
    ch = e["chapter_id"]
    if ch not in chapter_pages:
        chapter_pages[ch] = set()
    if e.get("is_duplicate_of"):
        continue
    chapter_pages[ch].add(e["page_num"])
    if e.get("spread_pages"):
        for p in e["spread_pages"]:
            chapter_pages[ch].add(p)

gaps = {}
for ch, pages in sorted(chapter_pages.items()):
    if not pages:
        continue
    min_p, max_p = min(pages), max(pages)
    missing = sorted(set(range(min_p, max_p + 1)) - pages)
    gaps[ch] = {
        "page_range": [min_p, max_p],
        "total_pages": max_p - min_p + 1,
        "photos_count": len([e for e in entries if e["chapter_id"] == ch and not e.get("is_duplicate_of")]),
        "missing_pages": missing,
        "missing_count": len(missing),
    }

# Note about Chapter 5
gaps["05_seko_kanri"] = {
    "page_range": None,
    "total_pages": 0,
    "photos_count": 0,
    "missing_pages": [],
    "missing_count": 0,
    "note": "施工管理法 - 撮影漏れにより写真なし(プロンプトに記載の通り)",
}

# Write outputs
OUTPUT.write_text(json.dumps(entries, ensure_ascii=False, indent=2))
GAPS_OUTPUT.write_text(json.dumps(gaps, ensure_ascii=False, indent=2))

print(f"Generated {len(entries)} entries to {OUTPUT}")
print(f"Chapter gaps saved to {GAPS_OUTPUT}")
print()
for ch, info in sorted(gaps.items()):
    if info.get("note"):
        print(f"  {ch}: {info['note']}")
    else:
        r = info["page_range"]
        print(f"  {ch}: pages {r[0]}-{r[1]}, {info['photos_count']} photos, {info['missing_count']} missing: {info['missing_pages'][:10]}")
