/* Home page: fills the Lecture Library teaser from assets/lectures-summary.json (a tiny file written by tools/build_index.py). */
(function () {
  var stats = document.getElementById('lib-mini');
  var topics = document.getElementById('lib-topics');
  var people = document.getElementById('lib-speakers');
  if (!stats || !topics || !people) return;

  function fmt(n) { return Number(n).toLocaleString('en-US'); }
  function link(href, label, n) {
    var a = document.createElement('a');
    a.href = href;
    a.appendChild(document.createTextNode(label));
    if (n != null) { var i = document.createElement('i'); i.textContent = fmt(n); a.appendChild(i); }
    var li = document.createElement('li');
    li.appendChild(a);
    return li;
  }
  function q(key, val) { var p = new URLSearchParams(); p.set(key, val); return 'lectures.html?' + p.toString(); }

  fetch('assets/lectures-summary.json').then(function (r) { return r.json(); }).then(function (d) {
    var t = d.totals;
    stats.innerHTML = '';
    [[t.videos, 'lectures'], [t.hours, 'hours'], [t.speakers, 'speakers'], [t.series, 'series']].forEach(function (x) {
      var li = document.createElement('li');
      var b = document.createElement('b'); b.textContent = fmt(x[0]);
      li.appendChild(b); li.appendChild(document.createTextNode(x[1]));
      stats.appendChild(li);
    });
    topics.innerHTML = '';
    d.cats.filter(function (c) { return c.name !== 'Other Talks' && c.n > 0; })
      .sort(function (a, b) { return b.n - a.n; }).slice(0, 12)
      .forEach(function (c) { topics.appendChild(link(q('cat', c.name), c.name, c.n)); });
    people.innerHTML = '';
    d.speakers.slice(0, 6).forEach(function (s) { people.appendChild(link(q('sp', s.name), s.name, s.n)); });
  }).catch(function () { /* keep the static fallback text */ });
})();
