/**
 * Quiz Engine
 * Handles quiz rendering, scoring, and review functionality.
 */
(function () {
  "use strict";

  /**
   * Initialize a quiz from data.
   * @param {HTMLElement} container - DOM element to render quiz into
   * @param {Array} questions - Array of {q, choices, answer, explain}
   * @param {string} chapterId - Chapter identifier for saving results
   */
  function initQuiz(container, questions, chapterId) {
    if (!container || !questions || questions.length === 0) return;

    var state = {
      answers: new Array(questions.length).fill(-1),
      submitted: false,
      correct: 0
    };

    renderQuiz(container, questions, state, chapterId);
  }

  function renderQuiz(container, questions, state, chapterId) {
    var html = '<div class="quiz-container">';
    html += '<h3>確認問題 (' + questions.length + '問)</h3>';

    questions.forEach(function (q, i) {
      html += '<div class="quiz-question" data-q="' + i + '">';
      html += '<div class="q-num">問題 ' + (i + 1) + '</div>';
      html += '<div class="q-text">' + escapeHTML(q.q) + '</div>';
      html += '<ul class="quiz-choices">';
      q.choices.forEach(function (c, j) {
        var cls = "";
        if (state.submitted) {
          if (j === q.answer) cls = " correct";
          else if (j === state.answers[i] && j !== q.answer) cls = " wrong";
        } else if (j === state.answers[i]) {
          cls = " selected";
        }
        html += '<li data-q="' + i + '" data-c="' + j + '" class="' + cls + '">';
        html += '<strong>' + (j + 1) + '.</strong> ' + escapeHTML(c);
        html += '</li>';
      });
      html += '</ul>';

      // Explanation
      var showExplain = state.submitted ? " show" : "";
      html += '<div class="quiz-explain' + showExplain + '">';
      if (state.submitted) {
        var isCorrect = state.answers[i] === q.answer;
        html += '<strong>' + (isCorrect ? "○ 正解！" : "× 不正解") + '</strong><br>';
      }
      html += escapeHTML(q.explain || "");
      html += '</div>';
      html += '</div>';
    });

    // Submit / Result
    if (!state.submitted) {
      html += '<div style="text-align:center;margin:var(--sp-lg) 0">';
      html += '<button class="quiz-submit-btn" style="padding:12px 32px;background:var(--c-primary);color:#fff;border:none;border-radius:var(--radius);font-size:var(--fs-base);cursor:pointer">採点する</button>';
      html += '</div>';
    } else {
      html += '<div class="quiz-result">';
      html += '<div class="score">' + state.correct + ' / ' + questions.length + '</div>';
      html += '<div style="color:var(--c-text-muted);margin-top:var(--sp-sm)">';
      html += '正答率 ' + Math.round((state.correct / questions.length) * 100) + '%';
      html += '</div>';
      html += '<button class="quiz-retry-btn" style="margin-top:var(--sp-md);padding:8px 24px;background:var(--c-primary);color:#fff;border:none;border-radius:var(--radius);cursor:pointer">もう一度</button>';
      html += '</div>';
    }

    html += '</div>';
    container.innerHTML = html;

    // Event listeners
    if (!state.submitted) {
      container.querySelectorAll(".quiz-choices li").forEach(function (li) {
        li.addEventListener("click", function () {
          var qi = parseInt(this.dataset.q);
          var ci = parseInt(this.dataset.c);
          state.answers[qi] = ci;
          // Update visual selection
          this.parentElement.querySelectorAll("li").forEach(function (l) {
            l.classList.remove("selected");
          });
          this.classList.add("selected");
        });
      });

      var submitBtn = container.querySelector(".quiz-submit-btn");
      if (submitBtn) {
        submitBtn.addEventListener("click", function () {
          // Check all answered
          var unanswered = state.answers.filter(function (a) { return a === -1; }).length;
          if (unanswered > 0) {
            alert("未回答の問題が " + unanswered + " 問あります。");
            return;
          }
          // Score
          state.correct = 0;
          questions.forEach(function (q, i) {
            if (state.answers[i] === q.answer) state.correct++;
          });
          state.submitted = true;

          // Save result
          if (window.CivilStudyApp) {
            window.CivilStudyApp.saveQuizResult(chapterId, state.correct, questions.length);
          }

          renderQuiz(container, questions, state, chapterId);

          // Scroll to first wrong
          var firstWrong = container.querySelector(".quiz-choices li.wrong");
          if (firstWrong) {
            firstWrong.scrollIntoView({ behavior: "smooth", block: "center" });
          }
        });
      }
    } else {
      var retryBtn = container.querySelector(".quiz-retry-btn");
      if (retryBtn) {
        retryBtn.addEventListener("click", function () {
          state.answers = new Array(questions.length).fill(-1);
          state.submitted = false;
          state.correct = 0;
          renderQuiz(container, questions, state, chapterId);
        });
      }
    }
  }

  function escapeHTML(str) {
    if (!str) return "";
    var d = document.createElement("div");
    d.textContent = str;
    return d.innerHTML;
  }

  // Export
  window.QuizEngine = {
    init: initQuiz
  };
})();
