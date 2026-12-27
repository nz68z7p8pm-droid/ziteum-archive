/* 짙음 아카이브 — 주제 필터 + 제목·요약·태그 검색 (의존성 없음) */
(function () {
  var root = document.documentElement;
  root.classList.remove('no-js');
  root.classList.add('js');

  var cards = Array.prototype.slice.call(document.querySelectorAll('.post'));
  var topics = Array.prototype.slice.call(document.querySelectorAll('.topic'));
  var chips = Array.prototype.slice.call(document.querySelectorAll('.chip'));
  var keywords = Array.prototype.slice.call(document.querySelectorAll('.kw'));
  var input = document.getElementById('q');
  var result = document.getElementById('result-line');
  var empty = document.getElementById('empty');
  var resetBtn = document.getElementById('reset-filter');
  var topicsAnchor = document.getElementById('topics');
  var state = { cat: 'all', q: '' };

  function normalize(value) {
    return (value || '').toLowerCase().replace(/\s+/g, ' ').trim();
  }

  function apply() {
    var q = normalize(state.q);
    var shown = 0;

    cards.forEach(function (card) {
      var okCat = state.cat === 'all' || card.getAttribute('data-cat') === state.cat;
      var haystack = card.getAttribute('data-search') || '';
      var okQ = !q || haystack.indexOf(q) !== -1;
      var visible = okCat && okQ;
      card.classList.toggle('is-hidden', !visible);
      if (visible) shown += 1;
    });

    topics.forEach(function (topic) {
      var hasVisible = topic.querySelector('.post:not(.is-hidden)') !== null;
      topic.classList.toggle('is-hidden', !hasVisible);
    });

    chips.forEach(function (chip) {
      chip.setAttribute('aria-pressed', chip.getAttribute('data-cat') === state.cat ? 'true' : 'false');
    });

    if (result) {
      result.textContent = (state.cat === 'all' && !q)
        ? '전체 ' + cards.length + '편'
        : shown + '편 표시 중 · 전체 ' + cards.length + '편';
    }

    if (empty) {
      empty.hidden = shown !== 0;
    }
  }

  function scrollToTopics() {
    if (topicsAnchor && typeof topicsAnchor.scrollIntoView === 'function') {
      topicsAnchor.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }

  chips.forEach(function (chip) {
    chip.addEventListener('click', function () {
      state.cat = chip.getAttribute('data-cat') || 'all';
      apply();
      scrollToTopics();
    });
  });

  if (input) {
    var timer = null;
    input.addEventListener('input', function () {
      window.clearTimeout(timer);
      timer = window.setTimeout(function () {
        state.q = input.value;
        apply();
      }, 120);
    });
    input.addEventListener('keydown', function (event) {
      if (event.key === 'Escape') {
        input.value = '';
        state.q = '';
        apply();
      }
    });
  }

  keywords.forEach(function (button) {
    button.addEventListener('click', function () {
      var q = button.getAttribute('data-q') || '';
      state.cat = 'all';
      state.q = q;
      if (input) input.value = q;
      apply();
      scrollToTopics();
    });
  });

  if (resetBtn) {
    resetBtn.addEventListener('click', function () {
      state.cat = 'all';
      state.q = '';
      if (input) input.value = '';
      apply();
    });
  }

  apply();
})();
