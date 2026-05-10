"""Generate quiz.html for each chapter from data.json."""
import json
from pathlib import Path
from html import escape

ROOT = Path(__file__).parent.parent.parent
CHAPTERS_DIR = ROOT / "chapters"
BUILD_DIR = ROOT / "_build"
CHAPTER_MAP = json.loads((BUILD_DIR / "chapter_map.json").read_text())


def generate_quiz_html(chapter_id, pages, ch_info):
    depth = "../../"
    title = ch_info["title"]

    # Collect all problems
    problems = []
    for page in pages:
        for prob in page.get("in_text_problems", []):
            if prob.get("q"):
                prob["source_page"] = page.get("page_num", 0)
                problems.append(prob)

    # Load extra generated quiz questions
    extra_path = CHAPTERS_DIR / chapter_id / "extra_quiz.json"
    if extra_path.exists():
        extra = json.loads(extra_path.read_text())
        problems.extend(extra)

    if not problems:
        return None

    html = f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{escape(title)} 確認問題 - 1級土木施工管理技士</title>
<link rel="stylesheet" href="{depth}assets/css/style.css">
</head>
<body>
<header class="site-header">
  <h1>1級土木施工管理技士 学習テキスト</h1>
  <nav>
    <a href="{depth}index.html">トップ</a>
    <a href="index.html">{escape(title)}</a>
    <a class="active" href="quiz.html">確認問題</a>
  </nav>
</header>

<div class="container">
<div class="breadcrumb">
  <a href="{depth}index.html">トップ</a> <span>&gt;</span>
  <a href="index.html">{escape(title)}</a> <span>&gt;</span>
  <span>確認問題</span>
</div>

<h1>第{ch_info['chapter_num']}章 {escape(title)} - 確認問題</h1>
<p style="color:var(--c-text-muted)">{len(problems)}問</p>

<div id="quiz-container"></div>

</div>

<script src="{depth}assets/js/app.js"></script>
<script src="{depth}assets/js/quiz.js"></script>
<script>
var quizData = {json.dumps(problems, ensure_ascii=False)};
QuizEngine.init(
  document.getElementById("quiz-container"),
  quizData,
  "{chapter_id}"
);
</script>
</body>
</html>"""
    return html


def main():
    print("Generating quiz.html files...")

    for ch in CHAPTER_MAP["chapters"]:
        cid = ch["chapter_id"]
        data_path = CHAPTERS_DIR / cid / "data.json"
        if not data_path.exists():
            continue

        pages = json.loads(data_path.read_text())
        quiz_html = generate_quiz_html(cid, pages, ch)

        if quiz_html:
            out = CHAPTERS_DIR / cid / "quiz.html"
            out.write_text(quiz_html)
            prob_count = sum(len(p.get("in_text_problems", [])) for p in pages)
            print(f"  {cid}/quiz.html: {prob_count} problems")
        else:
            print(f"  {cid}: no problems found")


if __name__ == "__main__":
    main()
