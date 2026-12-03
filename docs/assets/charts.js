/* Small chart library for docs/index.html. No dependencies. Numbers come from data.js (window.MP). */
(function () {
  'use strict';
  var D = window.MP, NS = 'http://www.w3.org/2000/svg';
  var MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

  function el(n, a, p, t) {
    var e = document.createElementNS(NS, n), k;
    for (k in a) if (a[k] !== undefined) e.setAttribute(k, a[k]);
    if (t !== undefined) e.textContent = t;
    if (p) p.appendChild(e);
    return e;
  }
  function toT(s) { // a decimal year
    var m;
    if ((m = /^(\d{4}):Q(\d)$/.exec(s))) return +m[1] + (+m[2] - 0.5) / 4;
    if ((m = /^(\d{4})-(\d\d)$/.exec(s))) return +m[1] + (+m[2] - 0.5) / 12;
    m = s.split('-');
    return +m[0] + (+m[1] - 1) / 12 + (+m[2] - 0.5) / 365.25;
  }
  function when(s) {
    var m;
    if ((m = /^(\d{4}):Q(\d)$/.exec(s))) return 'Q' + m[2] + ' ' + m[1];
    m = s.split('-');
    return (m[2] ? +m[2] + ' ' : '') + MON[+m[1] - 1] + ' ' + m[0];
  }
  function f(v, d, sign) {
    if (v === null || v === undefined) return '–';
    var s = Math.abs(v).toLocaleString('en-US', { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 });
    return (v < 0 ? '−' : sign && v > 0 ? '+' : '') + s;
  }
  function nice(lo, hi, n) {
    var raw = (hi - lo) / n, p = Math.pow(10, Math.floor(Math.log10(raw))), r = raw / p;
    var st = (r < 1.5 ? 1 : r < 3.5 ? 2 : r < 7.5 ? 5 : 10) * p, a = [], v;
    for (v = Math.ceil(lo / st) * st; v <= hi + st * 1e-9; v += st) a.push(Math.abs(v) < st * 1e-9 ? 0 : v);
    return a;
  }

  /* ---- configuration: one entry per figure ---- */
  var C = {
    spx: { type: 'line', log: 1, ticks: [75, 100, 150, 200, 300, 400], unit: '', dec: 0, s: [['price', 'Price', 1], ['eps', 'Earnings per share', 3], ['pe', 'Price/earnings', 2]],
      notes: [['2020-12', 'pe', 'Earnings slump, multiple balloons', 'm', -30]] },
    issue: { type: 'bars', unit: '$bn', dec: 0, s: [['etf', 'ETF shares created', 1], ['nfc', 'Operating companies, net', 2]], from: '2024:Q1', fromText: 'window of this study' },
    rotate: { type: 'line', unit: '$trn', k: 0.001, dec: 1, tdec: 2, sign: 1, zero: 1, s: [['etf', 'ETFs', 1], ['mf', 'Mutual funds', 2]] },
    ust10: { type: 'line', unit: '%', dec: 0, tdec: 2, zero: 1, s: [['real', 'Real yield', 1], ['be', 'Breakeven inflation', 3]], total: 'Nominal yield' },
    swap: { type: 'line', unit: 'bp', dec: 0, tdec: 1, hi: 0, zero: 1, ramp: 1, s: [['t2', '2-year', 'r1'], ['t5', '5-year', 'r2'], ['t10', '10-year', 'r3'], ['t30', '30-year', 'r4']] },
    repo: { type: 'line', unit: '$bn', dec: 0, zero: 1, s: [['rrp', 'Cash at the Fed (reverse repo)', 2], ['spon', 'Sponsored repo, private', 1]] },
    tff: { type: 'line', unit: '$bn', dec: 0, sign: 1, zero: 1, s: [['am', 'Asset managers', 1], ['lev', 'Leveraged funds', 2]] },
    crude: { type: 'line', unit: 'mb', dec: 0, zero: 1, s: [['comm', 'Commercial stocks', 1], ['spr', 'Strategic reserve', 2]] }
  };

  function frame(box, w, h, label) {
    box.textContent = '';
    return el('svg', { viewBox: '0 0 ' + w + ' ' + h, width: w, height: h, role: 'img', 'aria-label': label }, box);
  }
  function tip(box) {
    var t = document.createElement('div');
    t.className = 'tip'; t.hidden = true; box.appendChild(t);
    return t;
  }
  function tipRow(t, cls, name, val) {
    var r = document.createElement('div'), a = document.createElement('i'), b = document.createElement('span'), c = document.createElement('b');
    if (cls) a.className = 'c' + cls; b.textContent = name; c.textContent = val;
    r.appendChild(a); r.appendChild(b); r.appendChild(c); t.appendChild(r);
  }

  function timeChart(box, key) {
    var c = C[key], d = D[key], w = Math.max(280, box.clientWidth), small = w < 560, h = small ? 250 : 320;
    var k = c.k || 1, M = { t: 12, r: small ? 54 : 62, b: 26, l: small ? 46 : 48 };
    var X = d.x.map(toT), x0 = X[0], x1 = X[X.length - 1], pad = c.type === 'bars' ? 0.14 : 0;
    var all = [];
    c.s.forEach(function (s) { d[s[0]].forEach(function (v) { if (v !== null) all.push(v * k); }); });
    var lo = Math.min.apply(0, all), hi = Math.max.apply(0, all);
    if (c.zero || c.type === 'bars') { lo = Math.min(lo, 0); hi = Math.max(hi, 0); }
    if (c.log) { lo *= 0.94; hi *= 1.07; } else { var g = (hi - lo) * 0.05; if (lo !== 0) lo -= g; if (hi !== 0) hi += g; }
    function px(t) { return M.l + (t - x0 + pad) / (x1 - x0 + 2 * pad) * (w - M.l - M.r); }
    function py(v) { var q = c.log ? Math.log(v / lo) / Math.log(hi / lo) : (v - lo) / (hi - lo); return h - M.b - q * (h - M.t - M.b); }
    var last = d.x.length - 1;
    var svg = frame(box, w, h, box.parentNode.querySelector('.ct').textContent + '. ' + c.s.map(function (s) {
      return s[1] + ': ' + f(d[s[0]][0] * k, c.tdec || c.dec) + ' in ' + when(d.x[0]) + ', ' + f(d[s[0]][last] * k, c.tdec || c.dec) + ' in ' + when(d.x[last]);
    }).join('; ') + (c.unit ? ' (' + c.unit + ')' : '') + '.');

    if (c.from) {
      var bx = px(toT(c.from) - 0.125);
      el('rect', { x: bx, y: M.t, width: w - M.r - bx, height: h - M.t - M.b, 'class': 'band' }, svg);
      el('text', { x: bx + 6, y: h - M.b - 8, 'class': 'nt' }, svg, small ? '' : c.fromText);
    }
    (c.ticks || nice(lo, hi, 5)).forEach(function (v) {
      if (v < lo || v > hi) return;
      el('line', { x1: M.l, x2: w - M.r, y1: py(v), y2: py(v), 'class': v === 0 ? 'zero' : 'grid' }, svg);
      el('text', { x: M.l - 8, y: py(v) + 4, 'text-anchor': 'end', 'class': 'ax' }, svg, f(v, c.dec));
    });
    var span = x1 - x0, yr, step = span > 18 ? 4 : span > 9 ? 2 : 1;
    if (small && span > 6) step = span > 18 ? 6 : span > 9 ? 3 : 2;
    if (span < 3) {
      for (yr = Math.ceil(x0 * 2) / 2; yr <= x1; yr += small ? 1 : 0.5) {
        el('line', { x1: px(yr), x2: px(yr), y1: h - M.b, y2: h - M.b + 4, 'class': 'zero' }, svg);
        el('text', { x: px(yr), y: h - 7, 'text-anchor': 'middle', 'class': 'ax' }, svg, (yr % 1 ? 'Jul ' : 'Jan ') + Math.floor(yr));
      }
    } else for (yr = Math.ceil(x0); yr <= x1; yr++) {
      if (yr % step) continue;
      el('line', { x1: px(yr), x2: px(yr), y1: h - M.b, y2: h - M.b + 4, 'class': 'zero' }, svg);
      el('text', { x: px(yr), y: h - 7, 'text-anchor': 'middle', 'class': 'ax' }, svg, yr);
    }

    if (c.type === 'bars') {
      var bw = Math.max(1.5, (px(0.25) - px(0)) * 0.36);
      c.s.forEach(function (s, j) {
        d[s[0]].forEach(function (v, i) {
          var y = py(v * k), z = py(0);
          el('rect', { x: px(X[i]) - bw - 0.5 + j * (bw + 1), y: Math.min(y, z), width: bw, height: Math.max(0.5, Math.abs(y - z)), 'class': 'b' + s[2] }, svg);
        });
      });
    } else {
      c.s.forEach(function (s) {
        var p = '', pen = 0;
        d[s[0]].forEach(function (v, i) {
          if (v === null) { pen = 0; return; }
          p += (pen ? 'L' : 'M') + px(X[i]).toFixed(1) + ' ' + py(v * k).toFixed(1); pen = 1;
        });
        el('path', { d: p, 'class': 'ln l' + s[2] }, svg);
      });
      var ends = c.s.map(function (s) {
        var v = d[s[0]], i = last;
        while (v[i] === null) i--;
        return { s: s, v: v[i] * k, x: px(X[i]), y: py(v[i] * k) };
      }).sort(function (a, b) { return a.y - b.y; });
      ends.forEach(function (e, i) {
        e.ty = i && e.y - ends[i - 1].ty < 14 ? ends[i - 1].ty + 14 : e.y;
        el('circle', { cx: e.x, cy: e.y, r: 4, 'class': 'dot b' + e.s[2] }, svg);
        el('text', { x: e.x + 9, y: e.ty + 4, 'class': 'ev' }, svg, f(e.v, c.tdec !== undefined ? Math.min(c.tdec, 1) : c.dec, c.sign));
      });
      if (!small) (c.notes || []).forEach(function (n) {
        var i = d.x.indexOf(n[0]);
        el('text', { x: px(X[i]), y: py(d[n[1]][i] * k) + n[4], 'text-anchor': 'middle', 'class': 'nt' }, svg, n[2]);
      });
    }

    /* hover and keyboard read-out */
    var cross = el('line', { y1: M.t, y2: h - M.b, 'class': 'cross', visibility: 'hidden' }, svg), t = tip(box), cur = last;
    function show(i) {
      cur = Math.max(0, Math.min(last, i));
      var x = px(X[cur]), sum = 0;
      cross.setAttribute('x1', x); cross.setAttribute('x2', x); cross.setAttribute('visibility', 'visible');
      t.textContent = '';
      var hd = document.createElement('em'); hd.textContent = when(d.x[cur]); t.appendChild(hd);
      c.s.forEach(function (s) {
        var v = d[s[0]][cur]; sum += v;
        tipRow(t, s[2], s[1], v === null ? 'no reading' : f(v * k, c.tdec || c.dec, c.sign) + (c.unit ? ' ' + c.unit : ''));
      });
      if (c.total) tipRow(t, '', c.total, f(sum, c.tdec) + ' ' + c.unit);
      t.hidden = false;
      t.style.left = (x > w / 2 ? Math.max(0, x - t.offsetWidth - 12) : Math.min(w - t.offsetWidth, x + 12)) + 'px';
      t.style.top = M.t + 'px';
    }
    function hide() { t.hidden = true; cross.setAttribute('visibility', 'hidden'); }
    svg.addEventListener('pointermove', function (e) {
      var q = (e.clientX - svg.getBoundingClientRect().left) * w / svg.getBoundingClientRect().width, best = 0, bd = 1e9;
      X.forEach(function (v, i) { var z = Math.abs(px(v) - q); if (z < bd) { bd = z; best = i; } });
      show(best);
    });
    svg.addEventListener('pointerleave', hide);
    box.tabIndex = 0;
    box.onkeydown = function (e) {
      if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.preventDefault(); show(t.hidden ? last : cur + (e.key === 'ArrowLeft' ? -1 : 1)); }
      if (e.key === 'Escape') hide();
    };
    box.onblur = hide;
  }

  /* horizontal bars; rows: [label, value, colour class, shown text] */
  function hbars(box, rows, opt) {
    var w = Math.max(280, box.clientWidth), lab = opt.lab || 130, rh = opt.rh || 30, h = rows.length * rh + 12;
    var vals = rows.map(function (r) { return r[1]; }), lo = Math.min(0, Math.min.apply(0, vals)), hi = Math.max(0, Math.max.apply(0, vals));
    if (opt.lim) { lo = Math.min(lo, opt.lim[0]); hi = Math.max(hi, opt.lim[1]); }
    var room = 66, L = lab + (lo < 0 ? room : 0), R = w - room;
    function px(v) { return L + (v - lo) / (hi - lo) * (R - L); }
    var svg = frame(box, w, h, opt.label + ' ' + rows.map(function (r) { return r[0] + ' ' + r[3]; }).join('; ') + '.');
    rows.forEach(function (r, i) {
      var y = 6 + i * rh + (rh - 30) / 2, a = px(Math.min(0, r[1])), b = px(Math.max(0, r[1]));
      el('text', { x: 0, y: y + 19, 'class': 'hl' }, svg, r[0]);
      el('rect', { x: a, y: y + 5, width: Math.max(1, b - a), height: 19, 'class': 'b' + r[2] }, svg);
      el('text', { x: r[1] < 0 ? a - 7 : b + 7, y: y + 19, 'text-anchor': r[1] < 0 ? 'end' : 'start', 'class': 'ev' }, svg, r[3]);
    });
    el('line', { x1: px(0), x2: px(0), y1: 4, y2: h - 4, 'class': 'zero' }, svg);
  }
  function sell(k) {
    return function (box) {
      hbars(box, D.sell.cls.map(function (n, i) { var v = D.sell[k][i]; return [n, v, v < 0 ? 2 : 1, f(v, 0, 1)]; }),
        { label: 'Change in net contracts, 10 to 24 November 2026.', lab: 124 });
    };
  }
  var B = {
    sellspx: sell('spx'), sellndx: sell('ndx'),
    ai: function (box) {
      hbars(box, D.ai.firms.map(function (n, i) { var v = D.ai.free[i]; return [n, v, v < 0 ? 2 : 1, f(v, 0, 1)]; }),
        { label: 'Operating cash flow minus capital spending, $bn.', lab: 78, rh: 46 });
    },
    g3: function (box) { /* stacked: real and inflation parts, in basis points */
      var R = [['United States', 96, 17, 0], ['Japan', 146, 82, 15], ['Germany', 156, 0, 0]];
      var w = Math.max(280, box.clientWidth), small = w < 520, L = small ? 0 : 112, rh = small ? 66 : 54, h = R.length * rh + 8, s = (w - L - 66) / 243;
      var svg = frame(box, w, h, 'Rise in 10-year yields since end-2023. United States 113 basis points: 96 real, 17 inflation compensation. Japan 243: 82 to 97 inflation compensation. Germany 156, not split here.');
      R.forEach(function (r, i) {
        var y = i * rh + (small ? 26 : 8), x = L, g = r[0] === 'Germany';
        el('text', { x: 0, y: small ? y - 8 : y + 22, 'class': 'hl' }, svg, r[0]);
        [[r[1], g ? 'n' : '1', g ? 'Split changes by year, see below' : 'Real ' + (r[3] ? '146–161' : '96')], [r[3], 'h', ''], [r[2], '3', r[3] ? 'Inflation 82–97' : '17']].forEach(function (p) {
          if (!p[0]) return;
          el('rect', { x: x, y: y, width: p[0] * s - 2, height: 34, 'class': 'b' + p[1] }, svg);
          if (p[0] * s > p[2].length * 6.6 + 10) el('text', { x: x + 9, y: y + 22, 'class': 'in' + (g ? ' dk' : '') }, svg, p[2]);
          x += p[0] * s;
        });
        el('text', { x: x + 6, y: y + 22, 'class': 'ev' }, svg, '+' + (r[1] + r[2] + r[3]) + 'bp');
      });
    }
  };

  function draw(fig) {
    var key = fig.getAttribute('data-chart'), box = fig.querySelector('.plot');
    if (!box || !box.clientWidth) return;
    if (C[key]) timeChart(box, key); else if (B[key]) B[key](box);
  }
  /* index.html?fig=<chart>, ?fig=hero or ?fig=social shows one part alone: bin/build_readme_images.sh photographs it */
  var solo = /[?&]fig=(\w+)/.exec(location.search);
  if (solo) {
    document.documentElement.className = 'solo solo-' + solo[1];
    var one = document.querySelector('figure[data-chart="' + solo[1] + '"]');
    if (one) { document.querySelector('.hero').remove(); document.body.appendChild(one); }
  }
  var figs = [].slice.call(document.querySelectorAll('figure[data-chart]'));
  figs.forEach(function (fig) {
    var c = C[fig.getAttribute('data-chart')], pl = fig.querySelector('.plot');
    if (c) {
      var lg = document.createElement('div'); lg.className = 'lg';
      c.s.forEach(function (s) {
        var a = document.createElement('span'), i = document.createElement('i');
        i.className = 'c' + s[2]; a.appendChild(i); a.appendChild(document.createTextNode(s[1])); lg.appendChild(a);
      });
      fig.insertBefore(lg, pl);
    }
    draw(fig);
  });
  var rt, lastW = window.innerWidth;
  window.addEventListener('resize', function () {
    if (window.innerWidth === lastW) return;
    lastW = window.innerWidth; clearTimeout(rt); rt = setTimeout(function () { figs.forEach(draw); }, 120);
  });

  /* claims ledger: filter by grade */
  var bar = document.getElementById('ledger-filter'), tb = document.querySelector('#ledger tbody');
  if (bar && tb) {
    var trs = [].slice.call(tb.rows), cats = ['Measured', 'Identity', 'Bounded', 'Hypothesis', 'Open', 'Retracted'], n = {};
    trs.forEach(function (r) {
      var g = r.cells[1].textContent.trim(), c = /^Refuted/.test(g) ? 'Retracted' : /^(Open|Cause)/.test(g) ? 'Open' : g.split(' ')[0];
      r.setAttribute('data-g', c); n[c] = (n[c] || 0) + 1;
    });
    var pick = function (c) {
      trs.forEach(function (r) { r.hidden = c !== 'All' && r.getAttribute('data-g') !== c; });
      [].forEach.call(bar.children, function (b) { b.setAttribute('aria-pressed', String(b.value === c)); });
    };
    ['All'].concat(cats).forEach(function (c) {
      var b = document.createElement('button');
      b.type = 'button'; b.value = c; b.textContent = c + ' ' + (c === 'All' ? trs.length : n[c] || 0);
      b.onclick = function () { pick(c); }; bar.appendChild(b);
    });
    pick('All');
  }

  /* a link to a folded part opens it */
  function openHash() {
    var t = location.hash.length > 1 && document.getElementById(location.hash.slice(1));
    while (t) { if (t.tagName === 'DETAILS') t.open = true; t = t.parentElement; }
  }
  window.addEventListener('hashchange', openHash); openHash();

  /* light and dark */
  var btn = document.getElementById('theme');
  if (btn) btn.onclick = function () {
    var r = document.documentElement, dark = r.getAttribute('data-theme') ? r.getAttribute('data-theme') === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
    r.setAttribute('data-theme', dark ? 'light' : 'dark');
    try { localStorage.setItem('mp-theme', dark ? 'light' : 'dark'); } catch (e) { /* storage blocked */ }
  };
})();
