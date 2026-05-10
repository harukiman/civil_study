/**
 * Main App Logic
 * Handles: progress tracking, bookmarks, page navigation, localStorage persistence.
 */
(function () {
  "use strict";

  var STORAGE_KEY = "civil_study_progress";

  /**
   * Get persisted state from localStorage.
   */
  function getState() {
    try {
      var raw = localStorage.getItem(STORAGE_KEY);
      if (raw) return JSON.parse(raw);
    } catch (e) { /* ignore */ }
    return {
      viewedPages: {},    // { "01_page_026": true, ... }
      quizResults: {},    // { "01": { correct: 5, total: 10 }, ... }
      bookmarks: [],      // [{ type, id, title, url }]
      lastVisited: null
    };
  }

  /**
   * Save state to localStorage.
   */
  function saveState(state) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch (e) { /* ignore */ }
  }

  /**
   * Mark current page as viewed.
   */
  function markPageViewed(chapterId, pageNum) {
    var state = getState();
    var key = chapterId + "_page_" + pageNum;
    state.viewedPages[key] = true;
    state.lastVisited = { chapter: chapterId, page: pageNum, time: Date.now() };
    saveState(state);
  }

  /**
   * Get chapter progress (% pages viewed).
   */
  function getChapterProgress(chapterId, totalPages) {
    var state = getState();
    var viewed = 0;
    for (var key in state.viewedPages) {
      if (key.startsWith(chapterId + "_page_")) viewed++;
    }
    return totalPages > 0 ? Math.round((viewed / totalPages) * 100) : 0;
  }

  /**
   * Toggle bookmark.
   */
  function toggleBookmark(item) {
    var state = getState();
    var idx = state.bookmarks.findIndex(function (b) { return b.id === item.id; });
    if (idx >= 0) {
      state.bookmarks.splice(idx, 1);
    } else {
      state.bookmarks.push(item);
    }
    saveState(state);
    return idx < 0; // true if added
  }

  /**
   * Check if item is bookmarked.
   */
  function isBookmarked(id) {
    var state = getState();
    return state.bookmarks.some(function (b) { return b.id === id; });
  }

  /**
   * Get all bookmarks.
   */
  function getBookmarks() {
    return getState().bookmarks;
  }

  /**
   * Save quiz result.
   */
  function saveQuizResult(chapterId, correct, total) {
    var state = getState();
    state.quizResults[chapterId] = { correct: correct, total: total, time: Date.now() };
    saveState(state);
  }

  /**
   * Get quiz result for a chapter.
   */
  function getQuizResult(chapterId) {
    return getState().quizResults[chapterId] || null;
  }

  /**
   * Initialize bookmark buttons on the page.
   */
  function initBookmarkButtons() {
    document.querySelectorAll(".bookmark-btn").forEach(function (btn) {
      var id = btn.dataset.bookmarkId;
      if (isBookmarked(id)) {
        btn.classList.add("bookmarked");
        btn.textContent = "★ ブックマーク済み";
      }
      btn.addEventListener("click", function () {
        var item = {
          id: id,
          type: btn.dataset.bookmarkType || "page",
          title: btn.dataset.bookmarkTitle || document.title,
          url: location.href
        };
        var added = toggleBookmark(item);
        btn.classList.toggle("bookmarked", added);
        btn.textContent = added ? "★ ブックマーク済み" : "☆ ブックマーク";
      });
    });
  }

  /**
   * Render progress bars on dashboard.
   */
  function renderProgressBars() {
    document.querySelectorAll("[data-progress-chapter]").forEach(function (el) {
      var chapterId = el.dataset.progressChapter;
      var total = parseInt(el.dataset.progressTotal) || 1;
      var pct = getChapterProgress(chapterId, total);
      var fill = el.querySelector(".fill");
      if (fill) fill.style.width = pct + "%";
      var label = el.querySelector(".progress-label");
      if (label) label.textContent = pct + "%";
    });
  }

  /**
   * Render bookmarks list on dashboard.
   */
  function renderBookmarkList(container) {
    if (!container) return;
    var bookmarks = getBookmarks();
    if (bookmarks.length === 0) {
      container.innerHTML = '<p style="color:var(--c-text-muted)">ブックマークはまだありません</p>';
      return;
    }
    var html = '<ul class="section-list">';
    bookmarks.forEach(function (b) {
      html += '<li><a href="' + b.url + '">' +
        '<span class="section-title">' + escapeHTML(b.title) + '</span>' +
        '<span class="section-pages">' + b.type + '</span>' +
        '</a></li>';
    });
    html += '</ul>';
    container.innerHTML = html;
  }

  function escapeHTML(str) {
    var d = document.createElement("div");
    d.textContent = str;
    return d.innerHTML;
  }

  /**
   * Auto-init on DOMContentLoaded.
   */
  document.addEventListener("DOMContentLoaded", function () {
    // Mark page as viewed if on a content page
    var pageEl = document.querySelector("[data-chapter-id][data-page-num]");
    if (pageEl) {
      markPageViewed(pageEl.dataset.chapterId, pageEl.dataset.pageNum);
    }

    initBookmarkButtons();
    renderProgressBars();

    var bmList = document.getElementById("bookmark-list");
    if (bmList) renderBookmarkList(bmList);
  });

  // Export API
  window.CivilStudyApp = {
    getState: getState,
    markPageViewed: markPageViewed,
    getChapterProgress: getChapterProgress,
    toggleBookmark: toggleBookmark,
    isBookmarked: isBookmarked,
    getBookmarks: getBookmarks,
    saveQuizResult: saveQuizResult,
    getQuizResult: getQuizResult
  };
})();
