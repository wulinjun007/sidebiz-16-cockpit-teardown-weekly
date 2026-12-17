/* 16 · 智能座舱交互拆解周刊 — UI interactions + local scoring generator */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  var REDUCE = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);

  document.documentElement.classList.add('js');

  /* ---------------- header, scroll progress, active nav ---------------- */
  (function () {
    var links = $$('.nav-links a');
    var nav = $('.nav-links');
    var bar = $('#progressBar');
    var secs = $$('main section[id]');
    var current = '';
    function navId(sec) { return sec.getAttribute('data-nav') || sec.id; }
    function setActive(id) {
      if (id === current) return;
      current = id;
      links.forEach(function (a) {
        var on = a.getAttribute('data-nav-link') === id;
        a.classList.toggle('is-active', on);
        if (on) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
        if (on && nav) {
          var ar = a.getBoundingClientRect(), nr = nav.getBoundingClientRect();
          if (ar.left < nr.left || ar.right > nr.right) {
            nav.scrollLeft += ar.left - nr.left - (nr.width - ar.width) / 2;
          }
        }
      });
    }
    var ticking = false;
    function update() {
      ticking = false;
      var y = window.pageYOffset || document.documentElement.scrollTop || 0;
      if (bar) {
        var max = document.documentElement.scrollHeight - window.innerHeight;
        bar.style.width = (max > 0 ? Math.min(100, Math.max(0, y / max * 100)) : 0) + '%';
      }
      var probe = y + 150;
      var id = '';
      for (var i = 0; i < secs.length; i++) {
        if (secs[i].offsetTop <= probe) id = navId(secs[i]);
      }
      if (!id) id = 'issue';
      if (id === 'top') id = 'issue';
      setActive(id);
    }
    function onScroll() { if (!ticking) { ticking = true; window.requestAnimationFrame(update); } }
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);
    update();
  })();

  /* ---------------- reveal on scroll + counters ---------------- */
  (function () {
    var els = $$('.reveal');
    if (REDUCE || !('IntersectionObserver' in window)) {
      els.forEach(function (el) { el.classList.add('is-visible'); });
    } else {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting) {
            en.target.classList.add('is-visible');
            io.unobserve(en.target);
          }
        });
      }, { rootMargin: '0px 0px -6% 0px', threshold: 0.04 });
      els.forEach(function (el, i) {
        el.style.setProperty('--d', ((i % 4) * 45) + 'ms');
        io.observe(el);
      });
    }

    var counters = $$('[data-count]');
    function run(el) {
      var target = parseFloat(el.getAttribute('data-count')) || 0;
      if (REDUCE) { el.textContent = String(target); return; }
      var start = null, dur = 760;
      function step(ts) {
        if (start === null) start = ts;
        var p = Math.min(1, (ts - start) / dur);
        var eased = 1 - Math.pow(1 - p, 3);
        el.textContent = String(Math.round(target * eased));
        if (p < 1) window.requestAnimationFrame(step);
      }
      window.requestAnimationFrame(step);
    }
    if ('IntersectionObserver' in window && !REDUCE) {
      var cio = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting) { run(en.target); cio.unobserve(en.target); }
        });
      }, { threshold: 0.4 });
      counters.forEach(function (el) { el.textContent = '0'; cio.observe(el); });
    }
  })();

  /* ---------------- leaderboard filter (GitHub 20) ---------------- */
  (function () {
    var btns = $$('[data-lb-filter]');
    if (!btns.length) return;
    var rows = $$('.lb-row');
    btns.forEach(function (b) {
      b.setAttribute('aria-pressed', b.classList.contains('is-on') ? 'true' : 'false');
      b.addEventListener('click', function () {
        var f = b.getAttribute('data-lb-filter');
        btns.forEach(function (x) {
          var on = x === b;
          x.classList.toggle('is-on', on);
          x.setAttribute('aria-pressed', on ? 'true' : 'false');
        });
        rows.forEach(function (row) {
          row.classList.toggle('is-hidden', f !== 'all' && row.getAttribute('data-status') !== f);
        });
      });
    });
  })();

  /* ---------------- design 50 filter ---------------- */
  (function () {
    var btns = $$('[data-dr-filter]');
    if (!btns.length) return;
    var rows = $$('.dr-row');
    var count = $('#designCount');
    btns.forEach(function (b) {
      b.setAttribute('aria-pressed', b.classList.contains('is-on') ? 'true' : 'false');
      b.addEventListener('click', function () {
        var f = b.getAttribute('data-dr-filter');
        btns.forEach(function (x) {
          var on = x === b;
          x.classList.toggle('is-on', on);
          x.setAttribute('aria-pressed', on ? 'true' : 'false');
        });
        var n = 0;
        rows.forEach(function (row) {
          var show = f === 'all' || row.getAttribute('data-cat') === f;
          row.classList.toggle('is-hidden', !show);
          if (show) n++;
        });
        if (count) count.textContent = String(n);
      });
    });
  })();

  /* ---------------- copy command buttons ---------------- */
  (function () {
    function copyText(text) {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        return navigator.clipboard.writeText(text);
      }
      return new Promise(function (resolve, reject) {
        try {
          var ta = document.createElement('textarea');
          ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
          document.body.appendChild(ta); ta.select();
          document.execCommand('copy'); ta.remove(); resolve();
        } catch (e) { reject(e); }
      });
    }
    $$('.copy-btn').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var text = btn.getAttribute('data-copy') || '';
        var label = btn.querySelector('span');
        copyText(text).then(function () {
          if (label) label.textContent = '已复制';
          btn.classList.add('is-copied');
          setTimeout(function () { if (label) label.textContent = '复制'; btn.classList.remove('is-copied'); }, 1400);
        }).catch(function () { if (label) label.textContent = '复制失败'; });
      });
    });
  })();

  /* ---------------- branch flow diagram ---------------- */
  (function () {
    var root = $('#branch'); if (!root) return;
    var NOTE = window.BRANCH_NOTE || {};
    var btns = $$('.branch-tabs button[data-b]', root);
    var edges = $$('.e', root), nodes = $$('.nd', root);
    var note = $('#branchNote'), stepBtn = $('#stepBtn');
    var cur = 'n', timer = null;
    function paintNodes() {
      nodes.forEach(function (n) {
        var k = n.getAttribute('data-n');
        var on = edges.some(function (e) {
          return e.classList.contains('on') && (e.getAttribute('data-a') === k || e.getAttribute('data-b') === k);
        });
        n.classList.toggle('on', on);
      });
    }
    function show(b) {
      cur = b;
      clearInterval(timer);
      btns.forEach(function (x) {
        var on = x.getAttribute('data-b') === b;
        x.classList.toggle('is-on', on);
        x.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
      edges.forEach(function (e) { e.classList.toggle('on', e.classList.contains(b)); });
      paintNodes();
      if (note) note.textContent = NOTE[b] || '';
    }
    btns.forEach(function (x) { x.addEventListener('click', function () { show(x.getAttribute('data-b')); }); });
    if (stepBtn) {
      stepBtn.addEventListener('click', function () {
        clearInterval(timer);
        edges.forEach(function (e) { e.classList.remove('on'); });
        paintNodes();
        var list = edges.filter(function (e) { return e.classList.contains(cur); });
        var i = 0;
        if (REDUCE) { list.forEach(function (e) { e.classList.add('on'); }); paintNodes(); return; }
        timer = setInterval(function () {
          if (i >= list.length) { clearInterval(timer); return; }
          list[i++].classList.add('on');
          paintNodes();
        }, 420);
      });
    }
    show('n');
  })();

  /* ---------------- generator (local scoring) ---------------- */
  var DATA = window.TD_DATA;
  if (!DATA) return;
  var KIND = { tap: '点按', find: '查找后点按', type: '输入文字', drag: '拖动', voice: '语音', auto: '系统自动', wait: '等待', physical: '实体键' };
  var KIND_SHORT = { tap: '点按', find: '查找', type: '输入', drag: '拖动', voice: '语音', auto: '自动', wait: '等待', physical: '实体键' };
  var KIND_COLOR = { tap: '#ffd60a', find: '#64d2ff', type: '#bf5af2', drag: '#ff9f0a', voice: '#30d158', auto: '#8e8e93', wait: '#8e8e93', physical: '#ff9f0a' };
  var COUNTED = { tap: 1, find: 1, type: 1, drag: 1, voice: 1, physical: 1 };
  var DEF = { tap: 1.0, find: 1.5, type: 1.2, drag: 1.3, physical: 0.5, thr: 12 };
  var DIMS = [['steps', '步骤数'], ['glance', '视线离路估算'], ['target', '触控目标尺寸'], ['voice', '语音容错'], ['exc', '异常态说明']];
  var NO_GLANCE = { park: '泊车影像本身就要看屏，不按离路计', ota: '驻车时进行，不按离路计' };
  var SYS_COLOR = { ex30: '#ffd60a', ps2: '#64d2ff', demo: '#30d158' };
  var FENCE = '\u0060\u0060\u0060';

  function rec(sys, task) { return DATA.records[sys + '.' + task]; }
  function glances(step, P) {
    if (step.kind === 'type') {
      var n = step.glances || 5, a = [];
      for (var i = 0; i < n; i++) a.push(P.type);
      return a;
    }
    var v = P[step.kind];
    return v ? [v] : [];
  }
  function score(sys, task, P, mm) {
    var r = rec(sys, task); if (!r) return null;
    var steps = r.steps || [], n = 0, gl = [];
    steps.forEach(function (s) { if (COUNTED[s.kind]) n++; gl = gl.concat(glances(s, P)); });
    var T = Math.round(gl.reduce(function (a, b) { return a + b; }, 0) * 10) / 10;
    var mx = gl.length ? Math.max.apply(null, gl) : 0;
    var d = {};
    d.steps = { v: Math.max(0, 20 - 4 * Math.max(0, n - 1)), why: '主路径 ' + n + ' 次操作（系统自动和等待不计）' };
    if (NO_GLANCE[task]) d.glance = { v: null, why: NO_GLANCE[task] };
    else d.glance = { v: Math.round(20 * Math.max(0, Math.min(1, 1 - T / 12))), why: '估算累计 ' + T + ' 秒，单次最长 ' + mx + ' 秒（参照 NHTSA 2 秒 / 12 秒）', T: T, mx: mx, over: T > 12 || mx > 2 };
    if (mm === '' || mm == null || isNaN(+mm)) d.target = { v: null, why: '公开资料没有尺寸，填入实测或官方数据后才评' };
    else d.target = { v: Math.round(Math.min(20, 20 * (+mm) / P.thr)), why: (+mm) + ' mm，对照 ' + P.thr + ' mm（建议值）' };
    if (r.voice === null) d.voice = { v: null, why: '这个任务不靠语音' };
    else d.voice = { v: Math.min(20, 5 * (r.voice || []).length), why: '资料里写明 ' + (r.voice || []).length + ' 项（每项 5 分）' };
    d.exc = { v: Math.min(20, 4 * (r.exc || []).length), why: '资料里写明 ' + (r.exc || []).length + ' 种异常或恢复（每种 4 分）' };
    var ev = DIMS.filter(function (k) { return d[k[0]].v !== null; });
    var total = ev.length ? Math.round(ev.reduce(function (a, k) { return a + d[k[0]].v; }, 0) / ev.length * 5) : 0;
    return { sys: sys, task: task, n: n, T: T, mx: mx, d: d, total: total, evaluated: ev.length, rec: r };
  }
  function sysById(id) { return DATA.systems.filter(function (s) { return s.id === id; })[0]; }
  function taskById(id) { return DATA.tasks.filter(function (s) { return s.id === id; })[0]; }
  function src(k) { return k ? DATA.sources[k] : null; }
  function wrapTxt(t, n) {
    var out = [], cur = '', w = 0;
    var toks = String(t).match(/[A-Za-z0-9_.\-\/+:()=×]+ ?|[^]/g) || [];
    toks.forEach(function (tk) {
      var tw = 0;
      for (var i = 0; i < tk.length; i++) tw += tk.charCodeAt(i) < 128 ? 0.55 : 1;
      if (w + tw > n && cur) { out.push(cur.replace(/\s+$/, '')); cur = ''; w = 0; }
      cur += tk; w += tw;
    });
    if (cur) out.push(cur.replace(/\s+$/, ''));
    return out;
  }

  /* —— 流程图（自绘 SVG） —— */
  function flowSvg(sc, P) {
    var r = sc.rec, steps = r.steps || [], br = r.branch || [];
    var small = !!(window.innerWidth && window.innerWidth < 640);
    var W = small ? 160 : 178, HH = 82, G = small ? 14 : 20, x0 = 12, RH = 112;
    var COLS = small ? 2 : 3;
    var wrapN = small ? 10.2 : 12;
    var rows = Math.max(1, Math.ceil(steps.length / COLS));
    var brRows = br.length ? Math.ceil(br.length / COLS) : 0;
    var w = x0 * 2 + COLS * W + (COLS - 1) * G;
    var h = 14 + rows * RH + (br.length ? 28 + brRows * RH : 0) + 2;
    var o = [];
    o.push('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + w + ' ' + h + '" width="' + w + '" height="' + h + '" role="img" aria-label="' + esc(sysById(sc.sys).name + ' · ' + taskById(sc.task).name + ' 交互流程，' + steps.length + ' 步' + (br.length ? '，' + br.length + ' 个分支' : '')) + '" class="flow">');
    function pos(i, y0) {
      var row = Math.floor(i / COLS), col = i % COLS;
      if (row % 2 === 1) col = COLS - 1 - col;
      return [x0 + col * (W + G), y0 + row * RH];
    }
    function box(s, x, y, dashed, i) {
      var col = KIND_COLOR[s.kind] || '#8e8e93';
      var g = glances(s, P).reduce(function (a, b) { return a + b; }, 0);
      var lines = wrapTxt(s.a, wrapN);
      var dark = (s.kind === 'auto' || s.kind === 'wait');
      o.push('<g class="fs k-' + s.kind + '">');
      o.push('<rect x="' + x + '" y="' + y + '" width="' + W + '" height="' + HH + '" rx="14" fill="' + (dark ? '#111113' : '#18181b') + '" stroke="' + (dashed ? '#ff9f0a' : '#2e2e33') + '" stroke-width="1.4"' + (dashed ? ' stroke-dasharray="5 4"' : '') + '/>');
      o.push('<text x="' + (x + 12) + '" y="' + (y + 21) + '" font-size="10.5" font-weight="600" fill="' + col + '" font-family="SF Mono, ui-monospace, Menlo, monospace">' + (i != null ? (i + 1) + ' · ' : '') + esc(KIND_SHORT[s.kind] || s.kind) + (g ? ' · ≈' + (Math.round(g * 10) / 10) + 's' : '') + '</text>');
      if (!s.q && s.src) o.push('<text x="' + (x + W - 10) + '" y="' + (y + 21) + '" font-size="10" text-anchor="end" fill="#ff9f0a" font-weight="600">待查证</text>');
      lines.slice(0, 3).forEach(function (l, j) {
        o.push('<text x="' + (x + 12) + '" y="' + (y + 42 + j * 16) + '" font-size="12.5" fill="' + (dark ? '#a1a1a6' : '#f5f5f7') + '">' + esc(l) + '</text>');
      });
      o.push('</g>');
    }
    function arrows(list, y0, col) {
      for (var i = 0; i < list.length - 1; i++) {
        var a = pos(i, y0), b = pos(i + 1, y0);
        if (a[1] === b[1]) {
          var dir = b[0] > a[0] ? 1 : -1;
          var x1 = dir > 0 ? a[0] + W + 2 : a[0] - 2;
          var x2 = dir > 0 ? b[0] - 2 : b[0] + W + 2;
          o.push('<path d="M' + x1 + ' ' + (a[1] + HH / 2) + ' L' + x2 + ' ' + (b[1] + HH / 2) + '" stroke="' + col + '" stroke-width="1.6" fill="none" opacity=".7"/>');
          o.push('<path d="M' + (x2 - 5 * dir) + ' ' + (a[1] + HH / 2 - 4) + ' l' + (5 * dir) + ' 4 l' + (-5 * dir) + ' 4" stroke="' + col + '" stroke-width="1.6" fill="none" opacity=".7"/>');
        } else {
          var cx = a[0] + W / 2, cy = b[0] + W / 2;
          o.push('<path d="M' + cx + ' ' + (a[1] + RH - 24) + ' L' + cx + ' ' + (a[1] + RH - 10) + ' L' + cy + ' ' + (a[1] + RH - 10) + ' L' + cy + ' ' + (b[1] - 4) + '" stroke="' + col + '" stroke-width="1.6" fill="none" opacity=".7"/>');
          o.push('<path d="M' + (cy - 4) + ' ' + (b[1] - 9) + ' l4 5 l4 -5" stroke="' + col + '" stroke-width="1.6" fill="none" opacity=".7"/>');
        }
      }
    }
    steps.forEach(function (s, i) { var q = pos(i, 14); box(s, q[0], q[1], false, i); });
    arrows(steps, 14, '#5a5a60');
    if (br.length) {
      var by = 14 + rows * RH + 24;
      o.push('<text x="' + x0 + '" y="' + (by - 8) + '" font-size="10.5" fill="#ff9f0a" font-weight="600">分支 / 可选操作</text>');
      br.forEach(function (s, i) { var q = pos(i, by); box(s, q[0], q[1], true, null); });
      arrows(br, by, '#ff9f0a');
    }
    o.push('</svg>');
    return o.join('');
  }

  /* —— Mermaid 文本（贴进 Notion / GitHub / Obsidian 可渲染） —— */
  function clean(t) { return String(t).replace(/["\[\]{}()<>|#;]/g, ' '); }
  function mermaid(sc) {
    var r = sc.rec, L = ['flowchart LR'];
    function lab(s) { return (KIND[s.kind] || s.kind) + '：' + clean(s.a); }
    (r.steps || []).forEach(function (s, i) {
      var sh = (s.kind === 'auto' || s.kind === 'wait') ? ['([', '])'] : ['[', ']'];
      L.push('  S' + i + sh[0] + '"' + lab(s) + '"' + sh[1]);
      if (i) L.push('  S' + (i - 1) + ' --> S' + i);
    });
    (r.branch || []).forEach(function (s, i) {
      L.push('  B' + i + '["' + lab(s) + '"]');
      L.push((i ? '  B' + (i - 1) : '  S0') + ' -.-> B' + i);
    });
    (r.exc || []).forEach(function (e, i) {
      L.push('  E' + i + '{{"异常：' + clean(e.t) + '"}}');
      L.push('  S' + Math.max(0, (r.steps || []).length - 1) + ' -.- E' + i);
    });
    return L.join('\n');
  }

  /* —— 对比图 —— */
  function compareSvg(list) {
    var W = 680, cols = ['#ffd60a', '#64d2ff', '#30d158'];
    var rowH = 18 * list.length + 12;
    var H = 54 + DIMS.length * (rowH + 16) + 6;
    var o = [];
    o.push('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="多车型分维度对比" class="cmp-svg">');
    list.forEach(function (sc, j) {
      var c = SYS_COLOR[sc.sys] || cols[j % 3];
      var x = 12 + j * 210;
      o.push('<circle cx="' + (x + 5) + '" cy="18" r="4" fill="' + c + '"/>');
      o.push('<text x="' + (x + 15) + '" y="23" font-size="12.5" fill="#f5f5f7" font-weight="600">' + esc(sysById(sc.sys).name) + '</text>');
      o.push('<text x="' + (x + 15) + '" y="42" font-size="11" fill="#8e8e93">总分 ' + sc.total + ' / 100 · 评 ' + sc.evaluated + '/5 项</text>');
    });
    var xL = 96, xR = 560, barW = 400;
    DIMS.forEach(function (dm, i) {
      var y = 60 + i * (rowH + 16);
      o.push('<text x="12" y="' + (y + 14) + '" font-size="12.5" fill="#d1d1d6">' + dm[1] + '</text>');
      list.forEach(function (sc, j) {
        var v = sc.d[dm[0]].v, yy = y + j * 18;
        var c = SYS_COLOR[sc.sys] || cols[j % 3];
        o.push('<rect x="' + xL + '" y="' + yy + '" width="' + barW + '" height="11" rx="5.5" fill="#1f1f23"/>');
        if (v === null) {
          o.push('<text x="' + (xL + 8) + '" y="' + (yy + 9.5) + '" font-size="10" fill="#6e6e73">未评 · ' + esc(sc.d[dm[0]].why.slice(0, 28)) + '</text>');
        } else {
          o.push('<rect x="' + xL + '" y="' + yy + '" width="' + Math.max(barW * v / 20, v ? 6 : 0) + '" height="11" rx="5.5" fill="' + c + '"/>');
          o.push('<text x="' + xR + '" y="' + (yy + 9.5) + '" font-size="11" fill="#f5f5f7" font-family="SF Mono, ui-monospace, Menlo, monospace">' + v + '/20</text>');
        }
      });
      if (i < DIMS.length - 1) o.push('<line x1="12" y1="' + (y + rowH + 5) + '" x2="' + (W - 12) + '" y2="' + (y + rowH + 5) + '" stroke="rgba(255,255,255,.07)" stroke-width="1"/>');
    });
    o.push('</svg>');
    return o.join('');
  }

  /* —— 状态 —— */
  var S = { issue: '第 1 期（样刊）', task: 'nav', sys: ['ex30', 'ps2'], P: Object.assign({}, DEF), mm: {} };
  function current() { return S.sys.map(function (id) { return score(id, S.task, S.P, S.mm[id]); }).filter(Boolean); }

  function card(sc) {
    var s = sysById(sc.sys), t = taskById(sc.task), r = sc.rec;
    var color = SYS_COLOR[sc.sys] || '#ffd60a';
    var rows = DIMS.map(function (dm) {
      var x = sc.d[dm[0]];
      var pct = x.v === null ? 0 : Math.round(x.v * 5);
      var cls = sc.sys === 'ps2' ? ' dim-blue' : (sc.sys === 'demo' ? ' dim-green' : '');
      return '<div class="td-dim' + cls + '"><span class="dname">' + dm[1] + '</span><span class="dbar"><i style="width:' + pct + '%"></i></span><span class="dval">' + (x.v === null ? '未评' : x.v + '/20') + '</span><span class="dwhy">' + esc(x.why) + '</span></div>';
    }).join('');
    var qs = [];
    function addQ(lbl, arr) {
      (arr || []).forEach(function (x) {
        var so = src(x.src);
        qs.push('<li><b>' + esc(lbl) + '</b> ' + esc(x.a || x.t) + (x.q ? '<br><q lang="en">' + esc(x.q) + '</q>' : ' <em>（原文未写，待查证）</em>') + (so ? ' <a href="' + esc(so.url) + '" target="_blank" rel="noopener">来源</a> <span class="small">访问 ' + esc(so.access) + '</span>' : '') + '</li>');
      });
    }
    addQ('步骤', r.steps); addQ('分支', r.branch); addQ('语音', r.voice); addQ('异常', r.exc);
    var badge = s.basis === '示例' ? '<span class="tag demo">示例</span>' : '<span class="tag pub">基于公开资料</span>';
    var warn = sc.d.glance && sc.d.glance.over ? '<p class="td-warn">估算累计 ' + sc.T + ' 秒 / 单次 ' + sc.mx + ' 秒，超过 NHTSA 指南的 12 秒或 2 秒（估算值，非实测）。</p>' : '';
    var judg = '';
    if (r.hl) judg += '<div class="td-j judge"><span>亮点（判断）</span><p>' + esc(r.hl) + '</p></div>';
    if (r.issue) judg += '<div class="td-j judge"><span>问题（判断）</span><p>' + esc(r.issue) + '</p></div>';
    if (r.fix) judg += '<div class="td-j"><span>改进建议</span><p>' + esc(r.fix) + '</p></div>';
    return '<article class="td-card"><div class="td-head"><div class="td-title"><span class="td-kicker">拆解卡 · TEARDOWN CARD</span><h3>' + esc(s.name) + ' · ' + esc(t.name) + '</h3><div class="td-badges">' + badge + '<span class="pill pill-sm">' + esc(t.ctx) + '</span></div></div>' +
      '<div class="score-ring" style="--p:' + sc.total + ';--c:' + color + '" aria-label="总分 ' + sc.total + ' 分，满分 100"><span class="sr-in"><b>' + sc.total + '</b><small>/100 · 评 ' + sc.evaluated + '/5</small></span></div></div>' +
      '<p class="td-meta">' + esc(s.ver) + '</p>' +
      '<div class="td-flow" tabindex="0" role="group" aria-label="流程图，可横向滚动">' + flowSvg(sc, S.P) + '</div>' + warn +
      (r.gap ? '<p class="td-gap">资料缺口：' + esc(r.gap) + '</p>' : '') +
      '<div class="td-dims" aria-label="五维评分">' + rows + '</div>' +
      (judg ? '<div class="td-judg">' + judg + '</div>' : '') +
      '<details class="td-quotes"><summary>原文摘录与来源（' + qs.length + ' 条）</summary><ul>' + qs.join('') + '</ul></details></article>';
  }

  function md(list) {
    var t = taskById(S.task), L = [];
    L.push('# 座舱交互拆解周刊 · ' + S.issue + ' · ' + t.name, '');
    L.push('> 基于公开资料（用户手册、官方支持页、法规与评测机构公告），作者未实车体验；没写到的项目不等于车上没有。评分对象是「公开资料里能看到的交互」。', '');
    L.push('| 车型 / 系统 | 版本口径 | 总分 | 评了几项 | 步骤 | 视线估算 | 触控目标 | 语音容错 | 异常态 |', '|---|---|---|---|---|---|---|---|---|');
    list.forEach(function (sc) {
      var s = sysById(sc.sys);
      L.push('| ' + s.name + (s.basis === '示例' ? '（示例）' : '') + ' | ' + s.ver + ' | ' + sc.total + ' | ' + sc.evaluated + '/5 | ' + DIMS.map(function (d) { var v = sc.d[d[0]].v; return v === null ? '未评' : v; }).join(' | ') + ' |');
    });
    L.push('');
    list.forEach(function (sc) {
      var s = sysById(sc.sys), r = sc.rec;
      L.push('## ' + s.name + ' · ' + t.name, '', '- 场景：' + t.ctx, '- 版本：' + s.ver, '- 口径：' + s.basis, '');
      L.push('### 交互流程', '', FENCE + 'mermaid', mermaid(sc), FENCE, '');
      (r.steps || []).forEach(function (x, i) {
        var so = src(x.src);
        L.push((i + 1) + '. **' + (KIND[x.kind] || x.kind) + '**：' + x.a + (x.q ? ' — “' + x.q + '”' : '（原文未写，待查证）') + (so ? ' [来源](' + so.url + ')' : ''));
      });
      if (r.branch) { L.push('', '分支：'); r.branch.forEach(function (x) { L.push('- ' + x.a + (x.q ? ' — “' + x.q + '”' : '')); }); }
      L.push('', '### 状态与反馈（异常态）', '');
      if (!(r.exc || []).length) L.push('- 所引页面没有写。');
      (r.exc || []).forEach(function (x) { L.push('- ' + x.t + (x.q ? ' — “' + x.q + '”' : '')); });
      L.push('', '### 评分', '');
      DIMS.forEach(function (d) { var x = sc.d[d[0]]; L.push('- ' + d[1] + '：' + (x.v === null ? '未评' : x.v + '/20') + '（' + x.why + '）'); });
      L.push('- 总分：' + sc.total + '/100（评了 ' + sc.evaluated + '/5 项，按已评项平均）', '');
      if (r.gap) L.push('> 资料缺口：' + r.gap, '');
      L.push('### 亮点（判断）', r.hl, '', '### 问题（判断）', r.issue, '', '### 改进建议', r.fix, '');
    });
    L.push('## 来源（访问时间为上海时间）', '');
    var seen = {};
    list.forEach(function (sc) {
      ['steps', 'branch', 'voice', 'exc'].forEach(function (g) {
        (sc.rec[g] || []).forEach(function (x) {
          if (x.src && !seen[x.src]) { seen[x.src] = 1; var so = src(x.src); L.push('- ' + so.title + '：' + so.url + '（访问 ' + so.access + '）'); }
        });
      });
    });
    L.push('', '## 参数（建议值）', '', '视线估算：点按 ' + S.P.tap + ' 秒、查找后点按 ' + S.P.find + ' 秒、输入文字每次看屏 ' + S.P.type + ' 秒、拖动 ' + S.P.drag + ' 秒、实体键 ' + S.P.physical + ' 秒；语音和系统自动不计。触控目标对照 ' + S.P.thr + ' mm。这些是作者设定的估算参数，不是实测。');
    return L.join('\n');
  }

  function json(list) {
    return JSON.stringify({
      issue: S.issue, task: S.task, params: S.P, targetMm: S.mm, basis: '基于公开资料；示例项已标注',
      results: list.map(function (sc) {
        return { system: sc.sys, total: sc.total, evaluated: sc.evaluated, dims: Object.keys(sc.d).reduce(function (a, k) { a[k] = sc.d[k].v; return a; }, {}), steps: sc.n, glanceSec: sc.T, maxGlanceSec: sc.mx };
      })
    }, null, 1);
  }

  function renderRegs() {
    return '<div class="src-list">' + DATA.regs.map(function (g) {
      var so = src(g.src);
      return '<article class="src-item"><h3>' + esc(g.name) + '</h3><p>' + esc(g.zh) + '</p><blockquote><q>' + esc(g.q) + '</q></blockquote>' +
        (so ? '<a href="' + esc(so.url) + '" target="_blank" rel="noopener">来源 · ' + esc(so.title) + ' ↗</a> <span class="small">访问 ' + esc(so.access) + '</span>' : '') + '</article>';
    }).join('') + '</div>';
  }

  function render() {
    var list = current(), t = taskById(S.task);
    var sum = $('#tdSum');
    if (sum) {
      sum.innerHTML = '<span class="sum-item"><i class="amber"></i><b>' + esc(S.issue) + '</b></span>' +
        '<span class="sum-item">任务 <b>' + esc(t.name) + '</b></span>' +
        '<span class="sum-item">' + list.length + ' 个系统</span>' +
        list.map(function (sc) { return '<span class="sum-item"><i style="background:' + (SYS_COLOR[sc.sys] || '#ffd60a') + '"></i>' + esc(sysById(sc.sys).name) + ' <b>' + sc.total + '</b></span>'; }).join('');
    }
    var oc = $('#o-card');
    if (oc) oc.innerHTML = list.length ? '<div class="td-list">' + list.map(card).join('') + '</div>' : '<p class="td-empty">至少选一个系统。</p>';
    var om = $('#o-cmp');
    if (om) om.innerHTML = list.length ? '<div class="cmp-wrap">' + compareSvg(list) + '</div><p class="fine">未评的维度不进总分；总分 = 已评维度平均 × 5。修改左侧估算参数，分数会即时变化。</p>' : '<p class="td-empty">至少选一个系统。</p>';
    var mdEl = $('#o-md');
    if (mdEl) mdEl.textContent = md(list);
    var os = $('#o-src');
    if (os) os.innerHTML = renderRegs();
  }

  function dl(name, text, type) {
    var b = new Blob([text], { type: type });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(b);
    a.download = name;
    document.body.appendChild(a);
    a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 500);
  }

  function bind() {
    var f = $('#tdForm'); if (!f) return;
    function readForm() {
      S.task = (f.querySelector('input[name=task]:checked') || {}).value || 'nav';
      S.sys = $$('input[name=sys]:checked', f).map(function (x) { return x.value; });
      S.issue = ($('#issueNo') && $('#issueNo').value) || '第 1 期';
      ['tap', 'find', 'type', 'drag', 'thr'].forEach(function (k) {
        var el = $('#p-' + k); if (!el) return;
        var v = parseFloat(el.value);
        if (!isNaN(v) && v > 0) S.P[k] = v;
      });
      $$('input[data-mm]', f).forEach(function (x) { S.mm[x.getAttribute('data-mm')] = x.value.trim(); });
      render();
    }
    f.addEventListener('input', readForm);
    f.addEventListener('change', readForm);
    var reset = $('#resetParams');
    if (reset) reset.addEventListener('click', function () {
      var set = function (id, v) { var el = $(id); if (el) el.value = v; };
      set('#issueNo', '第 1 期（样刊）');
      set('#p-tap', '1.0'); set('#p-find', '1.5'); set('#p-type', '1.2'); set('#p-drag', '1.3'); set('#p-thr', '12');
      $$('input[name=task]', f).forEach(function (x) { x.checked = x.value === 'nav'; });
      $$('input[name=sys]', f).forEach(function (x) { x.checked = x.value === 'ex30' || x.value === 'ps2'; });
      $$('input[data-mm]', f).forEach(function (x) { x.value = ''; });
      S.P = Object.assign({}, DEF); S.mm = {};
      readForm();
    });
    var dlMd = $('#dlMd'), dlJson = $('#dlJson');
    if (dlMd) dlMd.addEventListener('click', function () { dl('cockpit-teardown-' + S.task + '.md', md(current()), 'text/markdown;charset=utf-8'); });
    if (dlJson) dlJson.addEventListener('click', function () { dl('cockpit-teardown-' + S.task + '.json', json(current()), 'application/json'); });
    var tabs = $$('.out-tabs [role=tab]');
    function sel(i) {
      tabs.forEach(function (b, j) {
        b.setAttribute('aria-selected', i === j ? 'true' : 'false');
        b.tabIndex = i === j ? 0 : -1;
        var panel = $('#' + b.getAttribute('aria-controls'));
        if (panel) panel.hidden = i !== j;
      });
    }
    tabs.forEach(function (b, i) {
      b.addEventListener('click', function () { sel(i); });
      b.addEventListener('keydown', function (e) {
        var j = null;
        if (e.key === 'ArrowRight' || e.key === 'ArrowDown') j = (i + 1) % tabs.length;
        if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') j = (i - 1 + tabs.length) % tabs.length;
        if (e.key === 'Home') j = 0;
        if (e.key === 'End') j = tabs.length - 1;
        if (j !== null) { e.preventDefault(); sel(j); tabs[j].focus(); }
      });
    });
    render();
  }

  var lastCols = window.innerWidth < 640;
  window.addEventListener('resize', function () {
    var c = window.innerWidth < 640;
    if (c !== lastCols) { lastCols = c; render(); }
  });
  window.TD = { score: score, mermaid: mermaid, md: md, json: json, current: current, state: S, render: render, flowSvg: flowSvg, DEF: DEF };
  bind();
})();
