/* Lecture Library: client-side faceted browser for assets/lectures-data.json
   No dependencies. Filters are AND across facets and OR within a facet.
   State is mirrored into the URL so any filtered view can be shared or bookmarked. */
(function () {
  'use strict';

  var DATA_URL = 'assets/lectures-data.json';
  var PAGE = 30;

  var $ = function (s, el) { return (el || document).querySelector(s); };
  var $$ = function (s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); };
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  /* Kannada script -> Roman (approximate), so "ಕುವೆಂಪು" finds "Kuvempu" and Kannada titles are searchable in Roman. */
  var K_IND = { 'ಅ': 'a', 'ಆ': 'aa', 'ಇ': 'i', 'ಈ': 'ii', 'ಉ': 'u', 'ಊ': 'uu', 'ಋ': 'ru', 'ಎ': 'e', 'ಏ': 'ee', 'ಐ': 'ai', 'ಒ': 'o', 'ಓ': 'oo', 'ಔ': 'au' };
  var K_SIGN = { 'ಾ': 'aa', 'ಿ': 'i', 'ೀ': 'ii', 'ು': 'u', 'ೂ': 'uu', 'ೃ': 'ru', 'ೆ': 'e', 'ೇ': 'ee', 'ೈ': 'ai', 'ೊ': 'o', 'ೋ': 'oo', 'ೌ': 'au' };
  var K_CON = { 'ಕ': 'k', 'ಖ': 'kh', 'ಗ': 'g', 'ಘ': 'gh', 'ಙ': 'ng', 'ಚ': 'ch', 'ಛ': 'chh', 'ಜ': 'j', 'ಝ': 'jh', 'ಞ': 'ny', 'ಟ': 't', 'ಠ': 'th', 'ಡ': 'd', 'ಢ': 'dh',
    'ಣ': 'n', 'ತ': 't', 'ಥ': 'th', 'ದ': 'd', 'ಧ': 'dh', 'ನ': 'n', 'ಪ': 'p', 'ಫ': 'ph', 'ಬ': 'b', 'ಭ': 'bh', 'ಮ': 'm', 'ಯ': 'y', 'ರ': 'r', 'ಱ': 'r', 'ಲ': 'l',
    'ವ': 'v', 'ಶ': 'sh', 'ಷ': 'sh', 'ಸ': 's', 'ಹ': 'h', 'ಳ': 'l', 'ೞ': 'l' };
  var HAS_KN = /[\u0c80-\u0cff]/;
  function knToRoman(s) {
    var out = '';
    for (var i = 0; i < s.length; i++) {
      var c = s.charAt(i), nx = s.charAt(i + 1);
      if (K_CON[c]) {
        out += K_CON[c];
        if (K_SIGN[nx]) { out += K_SIGN[nx]; i++; }
        else if (nx === '್') { i++; }
        else out += 'a';
      } else if (K_IND[c]) out += K_IND[c];
      else if (c === 'ಂ') out += /[ಪಫಬಭಮ]/.test(nx) ? 'm' : 'n';
      else if (c === 'ಃ') out += 'h';
      else if (c === '್' || c === '಼') { /* ignore */ }
      else out += c;
    }
    return out;
  }

  /* Loose transliteration folding so "Geete", "Gita", "Upanishad", "Upanishat" and "Valmeeki" all meet. */
  function fold(s) {
    s = String(s);
    if (HAS_KN.test(s)) s = knToRoman(s);
    s = s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
    s = s.replace(/[^a-z0-9 ]+/g, ' ');
    s = s.replace(/(sh|ch|th|dh|bh|kh|gh|ph|jh)/g, function (m) { return m.charAt(0); })
      .replace(/w/g, 'v').replace(/aa/g, 'a').replace(/ee|ii/g, 'i').replace(/oo|uu/g, 'u')
      .replace(/e/g, 'i').replace(/o/g, 'u').replace(/d/g, 't');
    return s.replace(/\s+/g, ' ').trim();
  }
  /* word-prefix match: every query token must start some word of the haystack */
  function hasWord(hay, tok) { return (' ' + hay).indexOf(' ' + tok) >= 0; }

  var D = null;             // loaded data
  var S = [];               // series (with derived fields)
  var st = {                // UI state
    q: '', cat: -1, sub: '', sp: [], ab: [], wk: [], tg: [], fm: [], y0: '', y1: '',
    sort: 'views', view: 'series', limit: PAGE
  };
  var sortTouched = false;
  var expanded = {};        // facet key -> show-all flag
  var facetText = {};       // facet key -> filter-box text
  var qTokens = [];

  /* ---------- helpers ---------- */
  function fmtNum(n) { return n.toLocaleString('en-IN'); }
  function fmtDur(min) {
    if (!min) return '';
    if (min < 60) return min + ' min';
    var h = Math.floor(min / 60), m = min % 60;
    return h + ' h' + (m ? ' ' + m + ' m' : '');
  }
  var MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  function fmtDate(iso, monthOnly) {
    if (!iso) return '';
    var p = iso.split('-');
    if (monthOnly) return MON[+p[1] - 1] + ' ' + p[0];
    return (+p[2]) + ' ' + MON[+p[1] - 1] + ' ' + p[0];
  }
  function yr(iso) { return iso ? +iso.slice(0, 4) : 0; }
  function ytUrl(id) { return 'https://www.youtube.com/watch?v=' + id; }
  function thumb(id) { return 'https://i.ytimg.com/vi/' + id + '/mqdefault.jpg'; }

  /* ---------- load ---------- */
  function load() {
    fetch(DATA_URL).then(function (r) {
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return r.json();
    }).then(function (data) {
      D = data;
      prepare();
      readUrl();
      buildFacets();
      bindStatic();
      renderAll();
    }).catch(function (e) {
      $('#results-heading').textContent = 'Could not load the lecture index.';
      $('#list').innerHTML = '<div class="empty-state">Please check that <code>assets/lectures-data.json</code> was uploaded next to this page. (' + esc(e.message) + ')</div>';
    });
  }

  function prepare() {
    S = D.series;
    S.forEach(function (s, i) {
      s._i = i;
      s._n = s.d.length;
      var parts = [s.t, D.cats[s.c].name, s.u, s.f];
      s.s.forEach(function (k) { parts.push(D.speakers[k]); });
      s.a.forEach(function (k) { parts.push(D.about[k]); });
      s.g.forEach(function (k) { parts.push(D.tags[k]); });
      if (s.w >= 0) parts.push(D.works[s.w]);
      s._h = fold(parts.join(' | '));
      s._ht = fold(s.t);
      s._hs = fold(s.s.map(function (k) { return D.speakers[k]; }).join(' '));
      s._y0 = yr(s.l0); s._y1 = yr(s.l1);
      s._key = s.l1 || s.u1 || '';
      s._up = s.u1 || '';
    });
    var years = [];
    S.forEach(function (s) { if (s._y0) years.push(s._y0, s._y1); });
    D._ymin = Math.min.apply(null, years);
    D._ymax = Math.max.apply(null, years);
    $('#gen-date').textContent = D.generated;
    var t = D.totals;
    $('#lib-stats').innerHTML =
      stat(fmtNum(t.videos), 'lectures') + stat(fmtNum(t.hours), 'hours of recordings') +
      stat(fmtNum(t.series), 'series and talks') + stat(fmtNum(t.speakers), 'speakers');
  }
  function stat(b, s) { return '<div class="stat"><b>' + b + '</b><span>' + s + '</span></div>'; }

  /* ---------- URL <-> state ---------- */
  function readUrl() {
    var p = new URLSearchParams(location.search);
    st.q = p.get('q') || '';
    var c = p.get('cat');
    if (c) { var ci = D.cats.findIndex(function (x) { return x.name === c; }); st.cat = ci; }
    st.sub = st.cat >= 0 ? (p.get('sub') || '') : '';
    ['sp', 'ab', 'wk', 'tg', 'fm'].forEach(function (k) { st[k] = p.getAll(k); });
    st.y0 = p.get('from') || ''; st.y1 = p.get('to') || '';
    if (p.get('sort')) { st.sort = p.get('sort'); sortTouched = true; }
    if (p.get('view') === 'lectures') st.view = 'lectures';
    $('#q').value = st.q;
    $('#sort').value = st.sort;
  }
  function writeUrl() {
    var p = new URLSearchParams();
    if (st.q) p.set('q', st.q);
    if (st.cat >= 0) { p.set('cat', D.cats[st.cat].name); if (st.sub) p.set('sub', st.sub); }
    ['sp', 'ab', 'wk', 'tg', 'fm'].forEach(function (k) { st[k].forEach(function (v) { p.append(k, v); }); });
    if (st.y0) p.set('from', st.y0);
    if (st.y1) p.set('to', st.y1);
    if (sortTouched && st.sort !== 'views') p.set('sort', st.sort);
    if (st.view !== 'series') p.set('view', st.view);
    var qs = p.toString();
    history.replaceState(null, '', location.pathname + (qs ? '?' + qs : ''));
    return location.origin + location.pathname + (qs ? '?' + qs : '');
  }

  /* ---------- filtering ---------- */
  var FACETS = [
    { key: 'sp', title: 'Speaker', ph: 'Find a speaker…', init: 10, vals: function (s) { return s.s; }, names: function () { return D.speakers; } },
    { key: 'ab', title: 'Kavi, author or person', ph: 'Find a name…', init: 10, vals: function (s) { return s.a; }, names: function () { return D.about; } },
    { key: 'wk', title: 'Kavya or text', ph: 'Find a text…', init: 10, vals: function (s) { return s.w >= 0 ? [s.w] : []; }, names: function () { return D.works; } }
  ];

  function pass(s, skip) {
    if (skip !== 'q' && qTokens.length) {
      for (var i = 0; i < qTokens.length; i++) if (!hasWord(s._h, qTokens[i])) return false;
    }
    if (skip !== 'cat' && st.cat >= 0) {
      if (s.c !== st.cat) return false;
      if (skip !== 'sub' && st.sub && s.u !== st.sub) return false;
    }
    if (skip !== 'sp' && st.sp.length && !s.s.some(function (k) { return st.sp.indexOf(D.speakers[k]) >= 0; })) return false;
    if (skip !== 'ab' && st.ab.length && !s.a.some(function (k) { return st.ab.indexOf(D.about[k]) >= 0; })) return false;
    if (skip !== 'wk' && st.wk.length && !(s.w >= 0 && st.wk.indexOf(D.works[s.w]) >= 0)) return false;
    if (skip !== 'tg' && st.tg.length && !s.g.some(function (k) { return st.tg.indexOf(D.tags[k]) >= 0; })) return false;
    if (skip !== 'fm' && st.fm.length && st.fm.indexOf(s.f) < 0) return false;
    if (skip !== 'yr' && (st.y0 || st.y1)) {
      if (!s._y0) return false;
      var a = st.y0 ? +st.y0 : -1, b = st.y1 ? +st.y1 : 9999;
      if (s._y1 < a || s._y0 > b) return false;
    }
    return true;
  }

  /* ---------- facets ---------- */
  function buildFacets() {
    var h = '';
    h += '<details class="facet" open data-f="cat"><summary>Topic area</summary><div class="opts" id="o-cat"></div></details>';
    FACETS.forEach(function (f, i) {
      h += '<details class="facet" ' + (i === 0 ? 'open' : '') + ' data-f="' + f.key + '"><summary>' + esc(f.title) +
        '<span class="sel-count" id="sc-' + f.key + '" hidden></span></summary>' +
        '<input type="text" id="ft-' + f.key + '" placeholder="' + esc(f.ph) + '" aria-label="' + esc(f.ph) + '" autocomplete="off">' +
        '<div class="opts" id="o-' + f.key + '"></div></details>';
    });
    h += '<details class="facet" open data-f="tg"><summary>Theme</summary><div class="chips" id="o-tg"></div></details>';
    h += '<details class="facet" data-f="fm"><summary>Format</summary><div class="opts" id="o-fm"></div></details>';
    h += '<details class="facet" data-f="yr"><summary>Lecture year</summary><div class="opts" id="o-yr"></div></details>';
    h += '<p style="margin-top:12px"><button type="button" class="linkbtn" id="reset-all">Reset all filters</button></p>';
    $('#facets').innerHTML = h;

    FACETS.forEach(function (f) {
      $('#ft-' + f.key).addEventListener('input', function (e) {
        facetText[f.key] = e.target.value;
        renderListFacet(f);
      });
    });
    $('#facets').addEventListener('click', onFacetClick);
    $('#facets').addEventListener('change', onFacetChange);
  }

  function toggleIn(arr, v) {
    var i = arr.indexOf(v);
    if (i >= 0) arr.splice(i, 1); else arr.push(v);
  }

  function onFacetClick(e) {
    var t = e.target;
    var more = t.closest('[data-more]');
    if (more) { var k = more.getAttribute('data-more'); expanded[k] = !expanded[k]; renderFacets(); return; }
    var chip = t.closest('[data-tag]');
    if (chip) { toggleIn(st.tg, chip.getAttribute('data-tag')); changed(); return; }
    if (t.id === 'reset-all') { resetAll(); return; }
  }

  function onFacetChange(e) {
    var t = e.target;
    if (t.matches('input[data-cat]')) {
      var ci = +t.getAttribute('data-cat');
      if (st.cat === ci) { st.cat = -1; st.sub = ''; } else { st.cat = ci; st.sub = ''; }
      changed(); return;
    }
    if (t.matches('input[data-sub]')) {
      var sub = t.getAttribute('data-sub');
      st.sub = st.sub === sub ? '' : sub;
      changed(); return;
    }
    if (t.matches('input[data-f]')) {
      toggleIn(st[t.getAttribute('data-f')], t.value);
      changed(); return;
    }
    if (t.id === 'y0' || t.id === 'y1') { st[t.id] = t.value; changed(); return; }
  }

  function renderFacets() {
    renderCatFacet();
    FACETS.forEach(renderListFacet);
    renderTagFacet();
    renderFormatFacet();
    renderYearFacet();
  }

  function countBy(skip, fn) {
    var counts = {};
    S.forEach(function (s) { if (pass(s, skip)) fn(s, counts); });
    return counts;
  }

  function renderCatFacet() {
    var catCounts = countBy('cat', function (s, c) { c[s.c] = (c[s.c] || 0) + s._n; });
    var subCounts = {};
    if (st.cat >= 0) {
      subCounts = countBy('sub', function (s, c) { if (s.c === st.cat) c[s.u] = (c[s.u] || 0) + s._n; });
    }
    var h = '';
    D.cats.forEach(function (c, i) {
      var n = catCounts[i] || 0;
      var sel = st.cat === i;
      if (!n && !sel) return;
      h += '<label class="opt' + (n ? '' : ' zero') + '"><input type="checkbox" data-cat="' + i + '"' + (sel ? ' checked' : '') +
        '><span class="lbl">' + esc(c.name) + '</span><span class="n">' + fmtNum(n) + '</span></label>';
      if (sel) {
        c.subs.forEach(function (u) {
          var m = subCounts[u] || 0;
          if (!m && st.sub !== u) return;
          h += '<label class="opt sub' + (m ? '' : ' zero') + '"><input type="checkbox" data-sub="' + esc(u) + '"' + (st.sub === u ? ' checked' : '') +
            '><span class="lbl">' + esc(u) + '</span><span class="n">' + fmtNum(m) + '</span></label>';
        });
      }
    });
    $('#o-cat').innerHTML = h || '<p class="small muted">No topics match.</p>';
  }

  function renderListFacet(f) {
    var counts = new Array(f.names().length);
    for (var z = 0; z < counts.length; z++) counts[z] = 0;
    S.forEach(function (s) {
      if (!pass(s, f.key)) return;
      f.vals(s).forEach(function (k) { counts[k] += s._n; });
    });
    var names = f.names();
    var sel = st[f.key];
    var ftext = fold(facetText[f.key] || '');
    var items = [];
    names.forEach(function (n, i) {
      var isSel = sel.indexOf(n) >= 0;
      if (!counts[i] && !isSel) return;
      if (ftext && !ftext.split(' ').every(function (t) { return hasWord(fold(n), t); })) return;
      items.push({ n: n, c: counts[i], sel: isSel });
    });
    items.sort(function (a, b) { return (b.sel - a.sel) || (b.c - a.c) || a.n.localeCompare(b.n); });
    var total = items.length;
    var shown = items;
    var showAll = expanded[f.key] || !!ftext;
    if (!showAll) shown = items.filter(function (x, i) { return x.sel || i < f.init; });
    var h = shown.map(function (x) {
      return '<label class="opt' + (x.c ? '' : ' zero') + '"><input type="checkbox" data-f="' + f.key + '" value="' + esc(x.n) + '"' +
        (x.sel ? ' checked' : '') + '><span class="lbl">' + esc(x.n) + '</span><span class="n">' + fmtNum(x.c) + '</span></label>';
    }).join('');
    if (!total) h = '<p class="small muted">Nothing matches.</p>';
    if (!ftext && total > f.init) {
      h += '<button type="button" class="linkbtn showmore" data-more="' + f.key + '">' +
        (expanded[f.key] ? 'Show fewer' : 'Show all ' + fmtNum(total)) + '</button>';
    }
    $('#o-' + f.key).innerHTML = h;
    var sc = $('#sc-' + f.key);
    sc.hidden = !sel.length;
    sc.textContent = sel.length;
  }

  function renderTagFacet() {
    var counts = countBy('tg', function (s, c) { s.g.forEach(function (k) { c[k] = (c[k] || 0) + s._n; }); });
    var h = D.tags.map(function (t, i) {
      var on = st.tg.indexOf(t) >= 0;
      var n = counts[i] || 0;
      if (!n && !on) return '';
      return '<button type="button" class="chip' + (n ? '' : ' zero') + '" data-tag="' + esc(t) + '" aria-pressed="' + on + '">' + esc(t) +
        ' <span style="opacity:.7">' + fmtNum(n) + '</span></button>';
    }).join('');
    $('#o-tg').innerHTML = h || '<p class="small muted">No themes in this selection.</p>';
  }

  function renderFormatFacet() {
    var counts = countBy('fm', function (s, c) { c[s.f] = (c[s.f] || 0) + s._n; });
    var formats = Object.keys(counts).concat(st.fm.filter(function (x) { return !(x in counts); }));
    var order = ['Lecture series', 'Single lecture', 'Concert / Music talk', 'Performance', 'Event / Book launch'];
    formats.sort(function (a, b) { return order.indexOf(a) - order.indexOf(b); });
    $('#o-fm').innerHTML = formats.map(function (f) {
      return '<label class="opt"><input type="checkbox" data-f="fm" value="' + esc(f) + '"' + (st.fm.indexOf(f) >= 0 ? ' checked' : '') +
        '><span class="lbl">' + esc(f) + '</span><span class="n">' + fmtNum(counts[f] || 0) + '</span></label>';
    }).join('');
  }

  function renderYearFacet() {
    var el = $('#o-yr');
    if (el.dataset.built) { $('#y0').value = st.y0; $('#y1').value = st.y1; return; }
    var opts = '<option value="">any</option>';
    for (var y = D._ymax; y >= D._ymin; y--) opts += '<option value="' + y + '">' + y + '</option>';
    el.innerHTML = '<div class="years"><label>From <select id="y0">' + opts + '</select></label>' +
      '<label>to <select id="y1">' + opts + '</select></label></div>' +
      '<p class="small muted" style="margin:6px 0 0">Year the lecture was delivered, where the description states it.</p>';
    el.dataset.built = '1';
    $('#y0').value = st.y0; $('#y1').value = st.y1;
  }

  /* ---------- results ---------- */
  function relevance(s) {
    var sc = 0;
    qTokens.forEach(function (t) {
      if (hasWord(s._ht, t)) sc += 100;
      if (hasWord(s._hs, t)) sc += 60;
    });
    return sc + Math.log(1 + s.v);
  }

  function sorted(list, view) {
    var by = st.sort;
    var cmp;
    if (by === 'relevance' && qTokens.length && view === 'series') cmp = function (a, b) { return relevance(b) - relevance(a); };
    else if (by === 'views') cmp = function (a, b) { return b.v - a.v; };
    else if (by === 'recent') cmp = function (a, b) { return (b._up || '').localeCompare(a._up || ''); };
    else if (by === 'lecturenew') cmp = function (a, b) { return (b._key || '').localeCompare(a._key || ''); };
    else if (by === 'oldest') cmp = function (a, b) { return (a.l0 || a.u1 || '9').localeCompare(b.l0 || b.u1 || '9'); };
    else if (by === 'title') cmp = function (a, b) { return a.t.localeCompare(b.t); };
    else if (by === 'size') cmp = function (a, b) { return b._n - a._n; };
    else if (by === 'long') cmp = function (a, b) { return b.m - a.m; };
    else cmp = function (a, b) { return b.v - a.v; };
    return list.slice().sort(cmp);
  }

  function spkButtons(s) {
    if (!s.s.length) return '<span class="muted">Speaker not stated</span>';
    return s.s.map(function (k) {
      return '<button type="button" data-spk="' + esc(D.speakers[k]) + '" title="Show only this speaker">' + esc(D.speakers[k]) + '</button>';
    }).join(', ');
  }

  function pills(s) {
    var h = '<div class="tagrow">';
    h += '<button type="button" class="pill" data-cat-i="' + s.c + '">' + esc(D.cats[s.c].name) + '</button>';
    h += '<button type="button" class="pill alt" data-cat-i="' + s.c + '" data-sub-n="' + esc(s.u) + '">' + esc(s.u) + '</button>';
    if (s.w >= 0 && D.works[s.w].toLowerCase() !== s.u.toLowerCase()) h += '<button type="button" class="pill alt" data-wk="' + esc(D.works[s.w]) + '">Text: ' + esc(D.works[s.w]) + '</button>';
    s.a.slice(0, 4).forEach(function (k) {
      h += '<button type="button" class="pill alt" data-ab="' + esc(D.about[k]) + '">About: ' + esc(D.about[k]) + '</button>';
    });
    return h + '</div>';
  }

  function seriesCard(s) {
    var first = s.d[0];
    var years = s._y0 ? (s._y0 === s._y1 ? '' + s._y0 : s._y0 + '–' + s._y1) : '';
    var meta = [];
    if (s._n > 1) meta.push(s._n + ' lectures');
    if (s.m) meta.push(fmtDur(s.m) + (s._n > 1 ? ' in all' : ''));
    if (years) meta.push('delivered ' + years);
    else if (s.u1) meta.push('uploaded ' + fmtDate(s.u1, true));
    meta.push(fmtNum(s.v) + ' views');
    var h = '<article class="item" data-i="' + s._i + '">' +
      '<a class="thumb" href="' + ytUrl(first[0]) + '" target="_blank" rel="noopener" aria-label="Watch ' + esc(s.t) + '">' +
      '<img loading="lazy" alt="" src="' + thumb(first[0]) + '">' + (s._n > 1 ? '<span class="count">' + s._n + ' lectures</span>' : '') + '</a>' +
      '<div><h3><a href="' + ytUrl(first[0]) + '" target="_blank" rel="noopener">' + esc(s.t) + '</a></h3>' +
      '<div class="by">' + spkButtons(s) + '</div>' + pills(s) +
      '<div class="meta">' + meta.join(' · ') + '</div>';
    if (s._n > 1) {
      h += '<details class="eps" data-eps="' + s._i + '"><summary>Show all ' + s._n + ' lectures</summary><div class="epbody"></div></details>';
    }
    return h + '</div></article>';
  }

  function epList(s) {
    return '<ol class="eplist">' + s.d.map(function (v) {
      var when = v[3] ? fmtDate(v[3]) : (v[4] ? 'uploaded ' + fmtDate(v[4], true) : '');
      return '<li><a href="' + ytUrl(v[0]) + '" target="_blank" rel="noopener">' + esc(dispTitle(v[1])) + '</a><span class="m">' +
        esc([fmtDur(v[2]), when].filter(Boolean).join(' · ')) + '</span></li>';
    }).join('') + '</ol>';
  }

  /* YouTube titles often begin "Day - 2/5  Real title"; show the real title and keep the position as "(2/5)". */
  var DAY_RE = /^\s*Dayv?(?:\s*-+)*\s*(?:(\d+)\s*\/\s*(\d+))?(?:\s*-+)*\s*/i;
  function dispTitle(t) {
    var m = DAY_RE.exec(t);
    if (!m) return t.replace(/\s+/g, ' ').trim();
    var rest = t.slice(m[0].length).replace(/\s+/g, ' ').trim();
    if (!rest) return t.replace(/\s+/g, ' ').trim();
    return (m[1] && m[2] && m[2] !== '1' && !/part/i.test(rest)) ? rest + ' (' + m[1] + '/' + m[2] + ')' : rest;
  }

  function lectureCard(s, v) {
    var when = v[3] ? 'delivered ' + fmtDate(v[3]) : (v[4] ? 'uploaded ' + fmtDate(v[4], true) : '');
    return '<article class="item">' +
      '<a class="thumb" href="' + ytUrl(v[0]) + '" target="_blank" rel="noopener" aria-label="Watch ' + esc(dispTitle(v[1])) + '"><img loading="lazy" alt="" src="' + thumb(v[0]) + '"></a>' +
      '<div><h3><a href="' + ytUrl(v[0]) + '" target="_blank" rel="noopener">' + esc(dispTitle(v[1])) + '</a></h3>' +
      '<div class="by">' + spkButtons(s) + '</div>' + pills(s) +
      '<div class="meta">' + [fmtDur(v[2]), when, fmtNum(v[5]) + ' views'].filter(Boolean).join(' · ') + '</div></div></article>';
  }

  function activeChips() {
    var chips = [];
    function add(label, remove) { chips.push({ label: label, remove: remove }); }
    if (st.q) add('Search: “' + st.q + '”', function () { st.q = ''; $('#q').value = ''; });
    if (st.cat >= 0) add('Topic: ' + D.cats[st.cat].name + (st.sub ? ' › ' + st.sub : ''), function () { st.cat = -1; st.sub = ''; });
    [['sp', 'Speaker'], ['ab', 'About'], ['wk', 'Text'], ['tg', 'Theme'], ['fm', 'Format']].forEach(function (p) {
      st[p[0]].forEach(function (v) { add(p[1] + ': ' + v, function () { toggleIn(st[p[0]], v); }); });
    });
    if (st.y0 || st.y1) add('Year: ' + (st.y0 || 'any') + ' – ' + (st.y1 || 'any'), function () { st.y0 = ''; st.y1 = ''; });
    return chips;
  }

  var currentChips = [];
  function renderResults() {
    qTokens = fold(st.q).split(' ').filter(Boolean);
    var matched = S.filter(function (s) { return pass(s, ''); });
    var nLect = matched.reduce(function (a, s) { return a + s._n; }, 0);
    var heading = fmtNum(nLect) + (nLect === 1 ? ' lecture' : ' lectures') + ' in ' + fmtNum(matched.length) + (matched.length === 1 ? ' series' : ' series or talks');
    if (st.view === 'lectures') heading = fmtNum(nLect) + (nLect === 1 ? ' lecture' : ' lectures');
    $('#results-heading').textContent = heading;

    // chips
    currentChips = activeChips();
    $('#active').innerHTML = currentChips.map(function (c, i) {
      return '<span class="tag">' + esc(c.label) + '<button type="button" data-rm="' + i + '" aria-label="Remove filter">×</button></span>';
    }).join('') + (currentChips.length ? '<button type="button" class="linkbtn clear" id="clear-all">Clear all</button>' : '');
    $('#copy-row').hidden = !currentChips.length;

    // sort option availability
    var sortSel = $('#sort');
    var hasRel = !!sortSel.querySelector('option[value="relevance"]');
    if (qTokens.length && !hasRel) {
      var o = document.createElement('option'); o.value = 'relevance'; o.textContent = 'Best match';
      sortSel.insertBefore(o, sortSel.firstChild);
    }
    if (!qTokens.length && hasRel) {
      sortSel.removeChild(sortSel.querySelector('option[value="relevance"]'));
      if (st.sort === 'relevance') st.sort = 'views';
    }
    if (qTokens.length && !sortTouched && st.sort !== 'relevance') st.sort = 'relevance';
    sortSel.value = st.sort;

    var list = $('#list'), more = $('#more');
    if (!matched.length) {
      list.innerHTML = '<div class="empty-state"><p><b>No lectures match these filters.</b></p><p class="small">Try removing a filter or checking the spelling.</p>' +
        (currentChips.length ? '<button type="button" class="btn" id="clear-all-2">Clear all filters</button>' : '') + '</div>';
      more.innerHTML = '';
      return;
    }
    var html, total;
    if (st.view === 'series') {
      var rows = sorted(matched, 'series');
      total = rows.length;
      html = rows.slice(0, st.limit).map(seriesCard).join('');
    } else {
      var flat = [];
      matched.forEach(function (s) { s.d.forEach(function (v) { flat.push({ s: s, v: v }); }); });
      var by = st.sort;
      var key = function (x) { return x.v[3] || x.v[4] || ''; };
      var cmp = by === 'oldest' ? function (a, b) { return key(a).localeCompare(key(b)); }
        : by === 'title' ? function (a, b) { return dispTitle(a.v[1]).localeCompare(dispTitle(b.v[1])); }
        : by === 'recent' ? function (a, b) { return (b.v[4] || '').localeCompare(a.v[4] || ''); }
        : by === 'lecturenew' ? function (a, b) { return key(b).localeCompare(key(a)); }
        : by === 'long' ? function (a, b) { return b.v[2] - a.v[2]; }
        : by === 'relevance' ? function (a, b) { return relevance(b.s) - relevance(a.s) || b.v[5] - a.v[5]; }
        : function (a, b) { return b.v[5] - a.v[5]; };
      flat.sort(cmp);
      total = flat.length;
      html = flat.slice(0, st.limit).map(function (x) { return lectureCard(x.s, x.v); }).join('');
    }
    list.innerHTML = html;
    more.innerHTML = total > st.limit
      ? '<button type="button" class="btn ghost" id="show-more">Show ' + Math.min(PAGE, total - st.limit) + ' more (' + fmtNum(total - st.limit) + ' remaining)</button>'
      : (total > PAGE ? '<span class="small muted">That is everything for this selection.</span>' : '');
  }

  /* ---------- wiring ---------- */
  function renderAll() {
    qTokens = fold(st.q).split(' ').filter(Boolean);
    renderResults();
    renderFacets();
    $$('.seg button').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-view') === st.view)); });
    var nf = currentChips.length;
    $('#filters-toggle').textContent = nf ? 'Filters (' + nf + ')' : 'Filters';
    writeUrl();
  }
  function changed() { st.limit = PAGE; renderAll(); }
  function resetAll() {
    st.q = ''; st.cat = -1; st.sub = ''; st.sp = []; st.ab = []; st.wk = []; st.tg = []; st.fm = []; st.y0 = ''; st.y1 = '';
    $('#q').value = ''; facetText = {};
    FACETS.forEach(function (f) { var i = $('#ft-' + f.key); if (i) i.value = ''; });
    changed();
  }

  function bindStatic() {
    var timer;
    $('#q').addEventListener('input', function (e) {
      clearTimeout(timer);
      var v = e.target.value;
      timer = setTimeout(function () { st.q = v.trim(); changed(); }, 140);
    });
    $('#sort').addEventListener('change', function (e) { st.sort = e.target.value; sortTouched = true; changed(); });
    $$('.seg button').forEach(function (b) {
      b.addEventListener('click', function () { st.view = b.getAttribute('data-view'); changed(); });
    });
    $('#filters-toggle').addEventListener('click', function () {
      var f = $('#facets'); var open = f.classList.toggle('open');
      this.setAttribute('aria-expanded', String(open));
    });
    $('#copy-link').addEventListener('click', function () {
      var url = writeUrl();
      var msg = $('#copy-msg');
      var done = function () { msg.textContent = ' Link copied.'; setTimeout(function () { msg.textContent = ''; }, 2500); };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(done, function () { msg.textContent = ' ' + url; });
      else msg.textContent = ' ' + url;
    });

    $('#list').addEventListener('click', function (e) {
      var t = e.target.closest('button');
      if (!t) return;
      if (t.hasAttribute('data-spk')) { st.sp = [t.getAttribute('data-spk')]; changed(); scrollTop(); return; }
      if (t.hasAttribute('data-cat-i')) {
        st.cat = +t.getAttribute('data-cat-i'); st.sub = t.getAttribute('data-sub-n') || ''; changed(); scrollTop(); return;
      }
      if (t.hasAttribute('data-wk')) { st.wk = [t.getAttribute('data-wk')]; changed(); scrollTop(); return; }
      if (t.hasAttribute('data-ab')) { st.ab = [t.getAttribute('data-ab')]; changed(); scrollTop(); return; }
      if (t.id === 'clear-all-2') resetAll();
    });
    $('#list').addEventListener('toggle', function (e) {
      var d = e.target;
      if (d.matches && d.matches('details.eps') && d.open) {
        var body = $('.epbody', d);
        if (!body.firstChild) body.innerHTML = epList(S[+d.getAttribute('data-eps')]);
      }
    }, true);
    $('#more').addEventListener('click', function (e) {
      if (e.target.id === 'show-more') { st.limit += PAGE; renderResults(); }
    });
    $('#active').addEventListener('click', function (e) {
      var rm = e.target.closest('[data-rm]');
      if (rm) { currentChips[+rm.getAttribute('data-rm')].remove(); changed(); return; }
      if (e.target.id === 'clear-all') resetAll();
    });
  }
  function scrollTop() { var el = $('.lib-search'); if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' }); }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', load); else load();
})();
