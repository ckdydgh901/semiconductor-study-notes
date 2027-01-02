/* Q&A 표시 단계: 질문 아래 좌우 화살표로 단계를 바꾸고 Supabase에 저장해 기기끼리 맞춘다.
   인터넷이 없으면 이 기기(localStorage)에만 남고, 다음에 열 때 올린다. */
(function () {
  'use strict';
  var URL_ = 'https://bwdonnfsdpniyabslabw.supabase.co/rest/v1/qa_marks';
  var KEY = 'sb_publishable_WYCZHfliN-lecCHLFbOx3Q_n6LrqDWr';   /* 공개용 키 */
  var STORE = 'qaMarks';
  var NAMES = ['표시 없음', '파랑', '빨강', '노란 형광펜', '빨간 형광펜', '빨간 형광펜에 굵게'];

  var cards = Array.prototype.slice.call(document.querySelectorAll('details.qa-card'));
  if (!cards.length) return;

  var marks = {};
  try { marks = JSON.parse(localStorage.getItem(STORE)) || {}; } catch (e) {}
  function keep() { try { localStorage.setItem(STORE, JSON.stringify(marks)); } catch (e) {} }

  var texts = {};
  function paint(id) {
    var s = marks[id] ? marks[id].s : 0;
    texts[id].className = 'qt m' + s;
    texts[id].title = NAMES[s];
  }

  var PATH = 'M7 11 H21 V6.5 Q21 2.5 24.5 4.8 L36.5 13.6 Q39.5 16 36.5 18.4 L24.5 27.2 Q21 29.5 21 25.5 V21 H7 Q3 21 3 17 V15 Q3 11 7 11 Z';
  function arrow(left) {
    return '<svg viewBox="0 0 41 32" aria-hidden="true"><g' + (left ? ' transform="translate(41 0) scale(-1 1)"' : '') + '>' +
      '<path class="body" d="' + PATH + '"/><path class="gloss" d="M8 14 H23 L24 10"/></g></svg>';
  }

  var timers = {};
  function send(ids) {
    if (!ids.length) return;
    var rows = ids.map(function (id) { return { question_id: id, stage: marks[id].s, updated_at: marks[id].t }; });
    fetch(URL_ + '?on_conflict=question_id', {
      method: 'POST', keepalive: true,
      headers: { apikey: KEY, 'Content-Type': 'application/json', Prefer: 'resolution=merge-duplicates,return=minimal' },
      body: JSON.stringify(rows)
    }).catch(function () {});
  }
  function queue(id) {
    clearTimeout(timers[id]);
    timers[id] = setTimeout(function () { delete timers[id]; send([id]); }, 600);
  }
  window.addEventListener('pagehide', function () {
    var ids = Object.keys(timers);
    ids.forEach(function (id) { clearTimeout(timers[id]); delete timers[id]; });
    send(ids);
  });

  function step(id, d) {
    var s = marks[id] ? marks[id].s : 0;
    marks[id] = { s: (s + d + NAMES.length) % NAMES.length, t: new Date().toISOString() };
    keep(); paint(id); queue(id);
  }

  cards.forEach(function (card) {
    var id = card.id, sum = card.querySelector('summary'), q = sum && sum.querySelector('.q');
    if (!id || !q) return;
    var span = document.createElement('span');
    while (q.firstChild) span.appendChild(q.firstChild);
    q.appendChild(span); texts[id] = span;
    var bar = document.createElement('span');
    bar.className = 'qa-marks';
    [[-1, '이전 단계'], [1, '다음 단계']].forEach(function (x) {
      var b = document.createElement('button');
      b.type = 'button'; b.setAttribute('aria-label', x[1]); b.innerHTML = arrow(x[0] < 0);
      b.addEventListener('click', function (e) { e.preventDefault(); e.stopPropagation(); step(id, x[0]); });
      bar.appendChild(b);
    });
    sum.appendChild(bar);
    paint(id);
  });

  /* 서버와 맞추기: 문항마다 더 나중에 바꾼 쪽을 쓴다 */
  function sync() {
    fetch(URL_ + '?select=question_id,stage,updated_at', { headers: { apikey: KEY }, cache: 'no-store' })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (rows) {
        var remote = {};
        rows.forEach(function (r) {
          remote[r.question_id] = Date.parse(r.updated_at);
          var m = marks[r.question_id];
          if (!m || Date.parse(m.t) < remote[r.question_id]) marks[r.question_id] = { s: r.stage, t: r.updated_at };
        });
        keep();
        Object.keys(texts).forEach(paint);
        send(Object.keys(marks).filter(function (id) { return !(id in remote) || Date.parse(marks[id].t) > remote[id]; }));
      })
      .catch(function () {});
  }
  sync();
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'visible') sync(); });
})();
