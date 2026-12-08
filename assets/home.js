/* Home page: fills the Lecture Library numbers from assets/lectures-summary.json (a tiny file written by tools/build_index.py). */
(function () {
  var stats = document.getElementById('lib-mini');
  if (!stats) return;
  function fmt(n) { return Number(n).toLocaleString('en-US'); }
  fetch('assets/lectures-summary.json').then(function (r) { return r.json(); }).then(function (d) {
    var t = d.totals;
    stats.textContent = '';
    [[t.videos, 'lectures'], [t.hours, 'hours'], [t.speakers, 'speakers'], [t.series, 'series']].forEach(function (x, i) {
      if (i) stats.appendChild(document.createTextNode(' \u00b7 '));
      var b = document.createElement('b'); b.textContent = fmt(x[0]);
      stats.appendChild(b); stats.appendChild(document.createTextNode(' ' + x[1]));
    });
  }).catch(function () { /* keep the static fallback text */ });
})();
