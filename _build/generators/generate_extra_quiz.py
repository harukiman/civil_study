"""Phase 6: Generate additional quiz questions from chapter content.
Creates ~10 extra problems per chapter from terms and content data.
"""
import json
import random
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
CHAPTERS_DIR = ROOT / "chapters"
BUILD_DIR = ROOT / "_build"
CHAPTER_MAP = json.loads((BUILD_DIR / "chapter_map.json").read_text())

random.seed(42)  # Reproducible


def generate_term_quiz(term, all_terms, chapter_terms):
    """Generate a 4-choice quiz from a term definition."""
    surface = term.get("surface", "")
    context = term.get("context", "")
    if not surface or not context or len(context) < 10:
        return None

    # Question: What is this term?
    correct = context[:80]

    # Generate distractors from other terms in same chapter
    distractors = []
    for t in chapter_terms:
        if t.get("surface") == surface:
            continue
        tc = t.get("context", "")
        if tc and len(tc) >= 10 and tc != context:
            distractors.append(tc[:80])
        if len(distractors) >= 6:
            break

    if len(distractors) < 3:
        return None

    random.shuffle(distractors)
    choices = distractors[:3] + [correct]
    random.shuffle(choices)
    ans_idx = choices.index(correct)

    return {
        "q": f"「{surface}」について正しい説明はどれか。",
        "choices": choices,
        "ans": ans_idx,
        "explanation": f"{surface}：{context}",
        "source": "generated"
    }


def generate_true_false_quiz(term, chapter_terms):
    """Generate a true/false style quiz."""
    surface = term.get("surface", "")
    context = term.get("context", "")
    if not surface or not context or len(context) < 15:
        return None

    # Find a wrong term to create a false statement
    wrong_terms = [t for t in chapter_terms
                   if t.get("surface") != surface
                   and t.get("context", "")
                   and len(t.get("context", "")) >= 10]
    if not wrong_terms:
        return None

    wrong = random.choice(wrong_terms)
    wrong_context = wrong.get("context", "")[:80]

    choices = [
        context[:80],
        wrong_context,
        f"{surface}は{wrong.get('surface', '')}と同義である",
        f"{surface}は使用されていない"
    ]
    random.shuffle(choices)
    ans_idx = choices.index(context[:80])

    return {
        "q": f"「{surface}」の説明として最も適切なものはどれか。",
        "choices": choices,
        "ans": ans_idx,
        "explanation": f"{surface}：{context}",
        "source": "generated"
    }


def generate_chapter_quizzes(chapter_id, pages, target_count=10):
    """Generate extra quiz questions for a chapter."""
    # Collect all terms with good context
    all_terms = []
    for page in pages:
        for term in page.get("terms", []):
            if term.get("context") and len(term.get("context", "")) >= 15:
                all_terms.append(term)

    if len(all_terms) < 10:
        return []

    # Select diverse terms (spread across pages)
    selected = []
    used_surfaces = set()
    step = max(1, len(all_terms) // (target_count * 2))

    for i in range(0, len(all_terms), step):
        t = all_terms[i]
        s = t.get("surface", "")
        if s not in used_surfaces and len(s) >= 2:
            used_surfaces.add(s)
            selected.append(t)
        if len(selected) >= target_count * 2:
            break

    # Generate quizzes
    quizzes = []
    for i, term in enumerate(selected):
        if len(quizzes) >= target_count:
            break
        if i % 2 == 0:
            q = generate_term_quiz(term, all_terms, all_terms)
        else:
            q = generate_true_false_quiz(term, all_terms)
        if q:
            quizzes.append(q)

    return quizzes


def main():
    print("Generating extra quiz questions...")

    for ch in CHAPTER_MAP["chapters"]:
        cid = ch["chapter_id"]
        data_path = CHAPTERS_DIR / cid / "data.json"
        if not data_path.exists():
            continue

        pages = json.loads(data_path.read_text())
        existing_count = sum(len(p.get("in_text_problems", [])) for p in pages)

        extra = generate_chapter_quizzes(cid, pages, target_count=10)

        if extra:
            # Add to last page's in_text_problems (or create a dedicated section)
            # Better: save as separate file
            out_path = CHAPTERS_DIR / cid / "extra_quiz.json"
            out_path.write_text(json.dumps(extra, ensure_ascii=False, indent=2))
            print(f"  {cid}: {len(extra)} extra questions (existing: {existing_count})")
        else:
            print(f"  {cid}: no extra questions generated (existing: {existing_count})")


if __name__ == "__main__":
    main()
