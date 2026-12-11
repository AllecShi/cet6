/* 六级全题型讲义 — shared runtime: nav, KaTeX, widgets, language diagrams (Dg).
   Plain script (no modules, no fetch) so pages work when opened from file://  */

/* ===== Chapter registry: add new chapters here ===== */
var CHAPTERS = [
  {n:1, file:'ch1.html', title:'分数构成与提分路线',     desc:'四个部分的分值，写作翻译按什么档次给分，600 / 700 分在听力阅读要错几题以内，六周计划'},
  {n:2, file:'ch2.html', title:'句子基本功',             desc:'五种基本句型、主干与修饰、三类从句、非谓语，以及最常扣分的语法错误'},
  {n:3, file:'ch3.html', title:'写作：题型与结构',       desc:'2019–2026 真题题型统计，三段式骨架，审题与列提纲的固定步骤'},
  {n:4, file:'ch4.html', title:'写作：常用词句与搭配',   desc:'80 个提分句式、12 种高级语法结构、20 个高频动词搭配、15 个话题的词汇搭配与论点句'},
  {n:5, file:'ch5.html', title:'写作：历年真题精讲',     desc:'每套题的题目、题型、提纲和可借用句，代表题配保底版与提分版范文'},
  {n:6, file:'ch6.html', title:'翻译：七个核心技巧',     desc:'找主干、拆分与合并、语序调整、增译与省译、词性转换、被动与无主句'},
  {n:7, file:'ch7.html', title:'翻译：主题词汇与句型',   desc:'常考中文结构的固定译法、数字写法，节日饮食艺术、经济科技生态等话题词汇'},
  {n:8, file:'ch8.html', title:'翻译：历年真题精讲',     desc:'2019–2026 每套翻译原文、难点拆解与参考译文'},
  {n:9, file:'ch9.html', title:'听力：题型与解题技巧',   desc:'三类听力的分值，预读—听记—速选，九类信号词，真题中的同义改写与五种干扰项'},
  {n:10, file:'ch10.html', title:'听力：精听训练与高频词', desc:'连读、弱读、失去爆破等语音现象，精听四步法，六大场景高频词与常见替换'},
  {n:11, file:'ch11.html', title:'阅读：三种题型的解法', desc:'倒序做题与时间分配，选词填空看词性，长篇匹配找同义改写，仔细阅读排除六种干扰项'},
  {n:12, file:'ch12.html', title:'阅读：长难句与同义替换', desc:'长难句三步拆解、五种常见结构，真题中的同义替换对、态度词与学术动词'},
  {n:13, file:'ch13.html', title:'易错点与考前清单',     desc:'写作、翻译、听力、阅读各十个失分点，交卷前自查清单，考前一周安排'},
  {n:14, file:'ch14.html', title:'逐套真题词汇笔记',     desc:'每套真题的话题、选词填空按词性分组、阅读核心词与原文搭配、短语、熟词僻义、翻译难点、易错提醒'}
];

var SVGNS = 'http://www.w3.org/2000/svg';
/* numeric versions of main figures, drawn while the matching derivation is open: NUMFIG[id] = function(svgId){...} */
var NUMFIG = {};
function mk(tag, attrs, parent){
  var e = document.createElementNS(SVGNS, tag);
  for (var k in attrs) if (attrs[k] !== undefined && attrs[k] !== null) e.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(e);
  return e;
}
/* text with simple sub/superscripts: "V_{CC}", "R_b", "x^{2}" */
function rtext(parent, x, y, str, cls, anchor){
  var t = mk('text', {x:x, y:y, class:cls||'t', 'text-anchor':anchor||'start'}, parent);
  var re = /_\{([^}]*)\}|_([A-Za-z0-9'+−])|\^\{([^}]*)\}|\^([A-Za-z0-9])|([^_^]+)/g, m, off = 0;
  while ((m = re.exec(String(str))) !== null){
    var sub = m[1] !== undefined ? m[1] : m[2];
    var sup = m[3] !== undefined ? m[3] : m[4];
    if (sub !== undefined){ var s = mk('tspan', {dy: 4 - off, 'font-size':'0.74em'}, t); s.textContent = sub; off = 4; }
    else if (sup !== undefined){ var s2 = mk('tspan', {dy: -6 - off, 'font-size':'0.74em'}, t); s2.textContent = sup; off = -6; }
    else { var n = mk('tspan', {dy: -off}, t); n.textContent = m[5]; off = 0; }
  }
  return t;
}
function addMarkers(svg){
  if (svg.__mk) return svg.__mk;
  var id = svg.id || ('s' + Math.random().toString(36).slice(2, 8));
  svg.id = id;
  var defs = mk('defs', {}, svg), names = {};
  ['ink', 'red', 'blue', 'acc', 'amber'].forEach(function(c){
    /* slim notched head; the line ends inside the head so its square end never shows at the tip */
    var m = mk('marker', {id: id + '-' + c, viewBox:'0 0 12 8', refX:8, refY:4, markerWidth:7, markerHeight:4.67, orient:'auto-start-reverse'}, defs);
    mk('path', {d:'M0,0.4 L12,4 L0,7.6 L3,4 z', class:'mk-' + c}, m);
    names[c] = 'url(#' + id + '-' + c + ')';
  });
  svg.__mk = names;
  return names;
}

/* ===== Language diagrams =====
   Colour convention (legend shown in ch2 / ch6):
   主干 teal (cb-main) · 修饰成分 amber (cb-mod) · 从句 blue (cb-cl) · 连接词 violet (cb-link) · 中→英 语序调整 red arrows */
function tw(str, fs){ /* text width estimate without touching layout: CJK ≈ 1em, latin ≈ 0.53em */
  fs = fs || 15; var w = 0; String(str).split('').forEach(function(c){ w += /[\u2E80-\uFFEF]/.test(c) ? fs : (/[A-Z]/.test(c) ? fs * 0.64 : (c === ' ' ? fs * 0.28 : fs * 0.52)); }); return w; }
function Dg(svgOrId){
  this.svg = typeof svgOrId === 'string' ? document.getElementById(svgOrId) : svgOrId;
  this.mk = addMarkers(this.svg);
  this.g = mk('g', {}, this.svg);
}
Dg.prototype = {
  text: function(x, y, s, cls, anchor){ return rtext(this.g, x, y, s, cls, anchor); },
  line: function(x1, y1, x2, y2, cls){ return mk('line', {x1:x1, y1:y1, x2:x2, y2:y2, class:cls||'cvthin'}, this.g); },
  arrow: function(x1, y1, x2, y2, color){ color = color || 'ink';
    return mk('line', {x1:x1, y1:y1, x2:x2, y2:y2, class:'arr-' + color, 'marker-end':this.mk[color]}, this.g); },
  curve: function(x1, y1, x2, y2, bend, color){ color = color || 'red'; var mx = (x1 + x2) / 2, my = (y1 + y2) / 2 + (bend || 0);
    return mk('path', {d:'M' + x1 + ',' + y1 + ' Q' + mx + ',' + my + ' ' + x2 + ',' + y2, class:'arr-' + color, 'marker-end':this.mk[color]}, this.g); },
  box: function(x, y, w, h, cls){ return mk('rect', {x:x, y:y, width:w, height:h, rx:6, class:'cb ' + (cls || 'cb-plain')}, this.g); },
  /* box with 1..n centred lines of text */
  tbox: function(x, y, w, h, lines, cls, tcls){ this.box(x, y, w, h, cls); lines = [].concat(lines);
    var self = this, y0 = y + h / 2 - (lines.length - 1) * 10 + 5;
    lines.forEach(function(t, i){ self.text(x + w / 2, y0 + i * 20, t, tcls || 'tb', 'middle'); }); },
  /* a row of chunks [[text, role, label], ...] starting at x; returns the x after the last chunk and the chunk boxes */
  chunks: function(x, y, items, fs){
    fs = fs || 15; var self = this, out = [], h = 30, gap = 8;
    items.forEach(function(it){ var w = tw(it[0], fs) + 18;
      self.box(x, y, w, h, 'cb-' + (it[1] || 'plain'));
      self.text(x + w / 2, y + 20, it[0], 'tb', 'middle');
      if (it[2]) self.text(x + w / 2, y + h + 17, it[2], 'ts', 'middle');
      out.push({x:x, y:y, w:w, h:h, cx:x + w / 2}); x += w + gap; });
    return {x:x, boxes:out};
  },
  /* sentence analysis: rows of chunks, each row its own line */
  sentence: function(rows, x0, y0, dy){ var self = this, res = []; dy = dy || 66;
    rows.forEach(function(r, i){ res.push(self.chunks(x0 || 10, (y0 || 10) + i * dy, r)); }); return res; },
  /* Chinese → English alignment: zh chunks on top, en chunks below, link pairs [i, j]; crossed links are red */
  align: function(zh, en, links, o){
    o = o || {}; var y1 = o.y1 || 10, y2 = o.y2 || 120, self = this;
    var A = this.chunks(o.x || 10, y1, zh), B = this.chunks(o.x || 10, y2, en);
    this.text(4, y1 - 2, '', 'ts');
    links.forEach(function(l){ var a = A.boxes[l[0]], b = B.boxes[l[1]], moved = l[2] !== undefined ? l[2] : Math.abs(l[0] - l[1]) > 0;
      self.arrow(a.cx, a.y + a.h + (zh[l[0]][2] ? 24 : 4), b.cx, b.y - 4, moved ? 'red' : 'ink'); });
    return {zh:A, en:B};
  },
  /* horizontal bars: [[label, value, cls]] ; max = full length */
  bars: function(data, o){ o = o || {}; var self = this, x0 = o.x || 150, w = o.w || 380, max = o.max || Math.max.apply(null, data.map(function(d){ return d[1]; })), y = o.y || 10, bh = o.bh || 24;
    data.forEach(function(d, i){ var yy = y + i * (bh + 12), L = Math.max(2, w * d[1] / max);
      self.text(x0 - 10, yy + bh / 2 + 5, d[0], 't', 'end');
      self.box(x0, yy, L, bh, d[2] || 'cb-main');
      self.text(x0 + L + 8, yy + bh / 2 + 5, d[3] !== undefined ? d[3] : String(d[1]), 'tval'); });
  }
};


/* ===== Plot helper ===== */
function Plot(svgOrId, box, xr, yr){
  this.svg = typeof svgOrId === 'string' ? document.getElementById(svgOrId) : svgOrId;
  this.mk = addMarkers(this.svg);
  this.b = box; this.xr = xr; this.yr = yr;
  this.g = mk('g', {}, this.svg);
  this.d = mk('g', {}, this.svg);
}
Plot.prototype = {
  X: function(v){ var b = this.b; return b.x + (v - this.xr[0]) / (this.xr[1] - this.xr[0]) * b.w; },
  Y: function(v){ var b = this.b; return b.y + b.h - (v - this.yr[0]) / (this.yr[1] - this.yr[0]) * b.h; },
  axes: function(o){
    o = o || {}; var b = this.b, self = this, g = this.g;
    var ax = (this.yr[0] <= 0 && this.yr[1] >= 0 && !o.xAtBottom) ? this.Y(0) : b.y + b.h;
    var ay = (this.xr[0] <= 0 && this.xr[1] >= 0 && !o.yAtLeft) ? this.X(0) : b.x;
    (o.xt || []).forEach(function(v){ if (o.grid !== false) mk('line', {x1:self.X(v), y1:b.y, x2:self.X(v), y2:b.y + b.h, class:'grid'}, g);
      /* o.xtShift: label just right of its tick, for plots whose vertical segments sit exactly on the ticks */
      var sh = o.xtShift; rtext(g, self.X(v) + (sh ? 4 : 0), ax + 16, o.xf ? o.xf(v) : String(v), 'ts', sh ? 'start' : 'middle'); });
    (o.yt || []).forEach(function(v){ if (o.grid !== false) mk('line', {x1:b.x, y1:self.Y(v), x2:b.x + b.w, y2:self.Y(v), class:'grid'}, g);
      /* y axis through the middle: labels go to the left edge of the plot, clear of the curves */
      rtext(g, (ay > b.x + 1 ? b.x : ay) - 6, self.Y(v) + 4, o.yf ? o.yf(v) : String(v), 'ts', 'end'); });
    mk('line', {x1:b.x - 4, y1:ax, x2:b.x + b.w + 10, y2:ax, class:'axis', 'marker-end':this.mk.ink}, g);
    mk('line', {x1:ay, y1:b.y + b.h + 4, x2:ay, y2:b.y - 10, class:'axis', 'marker-end':this.mk.ink}, g);
    if (o.xl) rtext(g, b.x + b.w + 16, ax - 4, o.xl, 't');
    if (o.yl) rtext(g, ay + 8, b.y - 2, o.yl, 't');
    return this;
  },
  /* sample f over [a,b]; values outside y-range break the path */
  fn: function(f, cls, a, bnd, n, layer){
    a = a === undefined ? this.xr[0] : a; bnd = bnd === undefined ? this.xr[1] : bnd; n = n || 400;
    var d = '', pen = false, lo = this.yr[0] - (this.yr[1] - this.yr[0]) * 0.02, hi = this.yr[1] + (this.yr[1] - this.yr[0]) * 0.02;
    for (var i = 0; i <= n; i++){ var x = a + (bnd - a) * i / n, y = f(x);
      if (!isFinite(y) || y < lo || y > hi){ pen = false; continue; }
      d += (pen ? 'L' : 'M') + this.X(x).toFixed(1) + ',' + this.Y(y).toFixed(1); pen = true; }
    return mk('path', {d:d, class:cls || 'cv'}, layer || this.g);
  },
  poly: function(pts, cls, layer){ var self = this;
    return mk('polyline', {points:pts.map(function(p){ return self.X(p[0]).toFixed(1) + ',' + self.Y(p[1]).toFixed(1); }).join(' '), class:cls || 'cv'}, layer || this.g); },
  text: function(x, y, s, cls, anchor, layer){ return rtext(layer || this.g, this.X(x), this.Y(y), s, cls || 'ts', anchor); },
  dot: function(x, y, layer){ return mk('circle', {cx:this.X(x), cy:this.Y(y), r:6, class:'dot'}, layer || this.d); },
  rect: function(x1, y1, x2, y2, cls, layer){ return mk('rect', {x:this.X(Math.min(x1, x2)), y:this.Y(Math.max(y1, y2)), width:Math.abs(this.X(x2) - this.X(x1)), height:Math.abs(this.Y(y2) - this.Y(y1)), class:cls || 'zone'}, layer || this.g); },
  vline: function(x, cls, layer){ return mk('line', {x1:this.X(x), y1:this.b.y, x2:this.X(x), y2:this.b.y + this.b.h, class:cls || 'cvdash'}, layer || this.g); },
  hline: function(y, cls, layer){ return mk('line', {x1:this.b.x, y1:this.Y(y), x2:this.b.x + this.b.w, y2:this.Y(y), class:cls || 'cvdash'}, layer || this.g); },
  clear: function(){ this.d.innerHTML = ''; return this.d; }
};

/* ===== Slider binding: <input type=range id=..> + <output for=..> ===== */
function bindSliders(ids, fmt, cb){
  function run(){ var v = {}; ids.forEach(function(id){ var el = document.getElementById(id); v[id] = parseFloat(el.value);
      var out = document.querySelector('output[for="' + id + '"]'); if (out) out.textContent = fmt && fmt[id] ? fmt[id](v[id]) : el.value; });
    cb(v); }
  ids.forEach(function(id){ document.getElementById(id).addEventListener('input', run); });
  run();
  return run;
}

/* ===== Page init: nav, toc, widgets, KaTeX ===== */
function initPage(chNum){
  // loose text / inline tags directly inside a figure panel -> one block, so the wide two-column grid keeps them together
  document.querySelectorAll('article .panel').forEach(function(p){
    var INL = /^(B|I|EM|STRONG|SPAN|A|SUB|SUP|CODE|BR)$/, run = [];
    function flush(){ if (!run.length) return; if (run.some(function(n){ return n.nodeType === 1 || n.textContent.trim(); })){
      var w = document.createElement('div'); w.className = 'ptext'; run[0].before(w); run.forEach(function(n){ w.appendChild(n); }); } run = []; }
    Array.prototype.slice.call(p.childNodes).forEach(function(n){ if (n.nodeType === 3 || (n.nodeType === 1 && INL.test(n.tagName))) run.push(n); else flush(); });
    flush();
  });
  var here = CHAPTERS.filter(function(c){ return c.n === chNum; })[0];
  var idx = CHAPTERS.indexOf(here), prev = idx > 0 ? CHAPTERS[idx - 1] : null, next = here && idx < CHAPTERS.length - 1 ? CHAPTERS[idx + 1] : null;
  // sidebar (desktop: fixed on the left, no top bar; phones: slides in from a slim top bar)
  try { var th = localStorage.getItem('cet6-theme'); if (th) document.documentElement.setAttribute('data-theme', th); } catch(e){}
  var layout = document.querySelector('.layout');
  var side = document.querySelector('nav.toc');
  if (!side){ side = document.createElement('nav'); layout.insertBefore(side, layout.firstChild); }
  side.className = 'sidebar'; side.setAttribute('aria-label', '目录');
  var hs = document.querySelectorAll('article h2[id]');
  var html = '<div class="sb-book">大学英语六级 · 全题型自学讲义</div><a class="sb-title" href="index.html">六级讲义</a>' +
    '<a class="sb-home' + (chNum === 0 ? ' on' : '') + '" href="index.html">首页 · 学习路线</a><div class="sb-group-t">章节</div><ol>';
  CHAPTERS.forEach(function(c){
    var cur = c.n === chNum;
    html += '<li' + (cur ? ' class="cur"' : '') + '><a class="sb-ch" href="' + c.file + '"><span>第 ' + c.n + ' 章　' + c.title + '</span></a>';
    if (cur){ html += '<div class="sb-secs">' + Array.prototype.map.call(hs, function(h){
        var n = h.querySelector('.n'), t = h.innerHTML.replace(/<span class="n">[^<]*<\/span>/, '').replace(/<a [^>]*class="src"[^>]*>[^<]*<\/a>/g, '').trim();
        return '<a href="#' + h.id + '">' + (n ? '<span class="sn">' + n.textContent + '</span>' : '') + '<span>' + t + '</span></a>'; }).join('') + '</div>'; }
    html += '</li>';
  });
  html += '</ol>';
  html += '<div class="sb-tools"><div>外观：<button type="button" id="themeBtn"></button></div>' +
    '<div class="sb-cols" id="sbCols" hidden>栏数：<button type="button" data-c="1">1</button><button type="button" data-c="2">2</button><button type="button" data-c="3">3</button>' +
    '<button type="button" class="lock" title="锁定栏数（缩放时也保持）" aria-pressed="false"></button></div></div>';
  side.innerHTML = html;
  var themeBtn = document.getElementById('themeBtn');
  function thGet(){ try { return localStorage.getItem('cet6-theme'); } catch(e){ return null; } }
  function thLabel(){ var t = thGet(); themeBtn.textContent = t === 'dark' ? '深色' : t === 'light' ? '浅色' : '跟随系统'; }
  themeBtn.addEventListener('click', function(){
    var t = thGet(), nt = t === null ? 'light' : t === 'light' ? 'dark' : null;
    if (nt) document.documentElement.setAttribute('data-theme', nt); else document.documentElement.removeAttribute('data-theme');
    try { nt ? localStorage.setItem('cet6-theme', nt) : localStorage.removeItem('cet6-theme'); } catch(e){}
    thLabel(); });
  thLabel();
  var links = side.querySelectorAll('.sb-secs a');
  if (links.length){
    var io = new IntersectionObserver(function(ents){ ents.forEach(function(en){ if (en.isIntersecting){
      links.forEach(function(a){ var on = a.getAttribute('href') === '#' + en.target.id; a.classList.toggle('on', on);
        if (on && side.scrollHeight > side.clientHeight){ var r = a.getBoundingClientRect(), sr = side.getBoundingClientRect(); if (r.top < sr.top || r.bottom > sr.bottom) a.scrollIntoView({block:'nearest'}); } }); } }); }, {rootMargin:'-10% 0px -80% 0px'});
    hs.forEach(function(h){ io.observe(h); });
  }
  // phone top bar
  var bar = document.createElement('div'); bar.className = 'topbar';
  bar.innerHTML = '<button type="button" class="menu" aria-expanded="false">目录</button><span>' + (here ? '第 ' + here.n + ' 章　' + here.title : '六级讲义') + '</span>';
  document.body.insertBefore(bar, document.body.firstChild);
  var mask = document.createElement('div'); mask.className = 'sb-mask'; document.body.appendChild(mask);
  var menu = bar.querySelector('.menu');
  function setOpen(v){ document.body.classList.toggle('sb-open', v); menu.setAttribute('aria-expanded', v ? 'true' : 'false'); }
  menu.addEventListener('click', function(){ setOpen(!document.body.classList.contains('sb-open')); });
  mask.addEventListener('click', function(){ setOpen(false); });
  side.addEventListener('click', function(e){ if (e.target.closest('a')) setOpen(false); });

  // prev / next at the bottom of the article
  var art = document.querySelector('article');
  if (art && here){
    var pn = document.createElement('nav'); pn.className = 'page-nav'; pn.setAttribute('aria-label', '上一章 / 下一章');
    pn.innerHTML = (prev ? '<a class="pv" href="' + prev.file + '"><small>上一章</small>第 ' + prev.n + ' 章　' + prev.title + '</a>' : '<a class="pv" href="index.html"><small>返回</small>首页 · 学习路线</a>') +
      (next ? '<a class="nx" href="' + next.file + '"><small>下一章</small>第 ' + next.n + ' 章　' + next.title + '</a>' : '<span></span>');
    art.appendChild(pn);
  }
  // very wide screens (or a page zoomed far out): each numbered section (h2) becomes a card and the
  // cards are laid out in 2-3 columns, every next card going into the currently shortest column.
  // Done before KaTeX so moving the sections touches a light DOM and forces no extra layout.
  document.body.dataset.cols = '1';
  if (art && chNum > 0) masonry(art);

  // reveal steps
  document.querySelectorAll('.reveal').forEach(function(r){
    var steps = r.querySelectorAll('.rs'), k = 0;
    steps.forEach(function(s, i){ s.hidden = true; var sn = document.createElement('span'); sn.className = 'sn'; sn.textContent = '第' + (i + 1) + '步'; s.insertBefore(sn, s.firstChild); });
    var c = document.createElement('div'); c.className = 'rctl';
    c.innerHTML = '<button type="button" class="nx">先自己想，再看第 1 步</button><button type="button" class="al">显示全部</button><button type="button" class="rz">收起</button>';
    r.appendChild(c);
    function upd(){ steps.forEach(function(s, i){ s.hidden = i >= k; });
      var nx = c.querySelector('.nx'); nx.disabled = k >= steps.length; nx.textContent = k >= steps.length ? '已全部显示' : (k === 0 ? '先自己想，再看第 1 步' : '下一步（第 ' + (k + 1) + ' / ' + steps.length + ' 步）');
      setTimeout(function(){ fitSvgs(r); }, 0); }
    c.querySelector('.nx').onclick = function(){ k = Math.min(steps.length, k + 1); upd(); };
    c.querySelector('.al').onclick = function(){ k = steps.length; upd(); };
    c.querySelector('.rz').onclick = function(){ k = 0; upd(); };
    upd();
  });
  // tabs
  document.querySelectorAll('.tabs').forEach(function(t){
    var btns = t.querySelectorAll(':scope > .tabbar > button'), pans = t.querySelectorAll(':scope > .tab');
    function show(i){ btns.forEach(function(b, j){ b.classList.toggle('on', i === j); }); pans.forEach(function(p, j){ p.hidden = i !== j; }); if (t.__on) t.__on(i); }
    btns.forEach(function(b, i){ b.type = 'button'; b.onclick = function(){ show(i); }; });
    show(0);
  });
  // quiz
  document.querySelectorAll('.q[data-a]').forEach(function(q){
    var a = +q.dataset.a, ex = q.querySelector('.qex'), bs = q.querySelectorAll('.opts button');
    var hint = document.createElement('div'); hint.className = 'qhint'; hint.hidden = true; q.appendChild(hint);
    if (ex) ex.hidden = true;
    bs.forEach(function(b, i){ b.type = 'button'; b.onclick = function(){ bs.forEach(function(x){ x.classList.remove('right', 'wrong'); });
      if (i === a){ b.classList.add('right'); if (ex) ex.hidden = false; hint.hidden = true; }
      else { b.classList.add('wrong'); hint.hidden = false; hint.textContent = '✗ 不对，再想想。' + (q.dataset.hint || '回到上面对应的图看看。'); if (ex) ex.hidden = true; } }; });
  });
  // KaTeX
  if (window.renderMathInElement){
    renderMathInElement(document.body, {delimiters:[{left:'\\[', right:'\\]', display:true}, {left:'\\(', right:'\\)', display:false}], throwOnError:false, strict:false,
      ignoredTags:['script', 'noscript', 'style', 'textarea', 'pre', 'code', 'option', 'svg']});
  }
  // subscripts in text written by scripts (readouts, buttons): U_BE -> U<sub>BE</sub>
  fixSubs(document.body);
  /* text written later by scripts (readouts, buttons): fix subscripts in what was added / changed only.
     Attached after masonry so moving the sections around is not re-scanned. */
  new MutationObserver(function(ms){
    var set = new Set();
    ms.forEach(function(m){
      if (m.type === 'characterData'){ if (m.target.parentNode) set.add(m.target.parentNode); return; }
      m.addedNodes.forEach(function(n){
        if (n.nodeType === 3){ if (n.parentNode) set.add(n.parentNode); }
        else if (n.nodeType === 1 && !(n.classList && (n.classList.contains('sec') || n.classList.contains('mcol') || n.classList.contains('mason')))) set.add(n);
      });
    });
    set.forEach(function(el){ fixSubs(el); });
  }).observe(document.body, {childList:true, subtree:true, characterData:true});
  // phones: figures always fit the screen width; tap one to see it large (scrollable)
  document.querySelectorAll('.fig').forEach(function(f){
    var svgs = f.querySelectorAll(':scope > svg'); if (!svgs.length) return;
    var h = document.createElement('div'); h.className = 'zoomhint'; h.textContent = '点图放大查看'; svgs[svgs.length - 1].after(h);
    svgs.forEach(function(sv){ sv.addEventListener('click', function(e){
      if (!matchMedia('(max-width:700px)').matches) return;
      var z = document.createElement('div'); z.className = 'figzoom';
      z.innerHTML = '<div class="fzbar"><span>左右滑动查看全图</span><button type="button">关闭</button></div>';
      var c = sv.cloneNode(true); c.removeAttribute('id'); c.style.cursor = 'zoom-out'; z.appendChild(c);
      document.body.appendChild(z); document.body.style.overflow = 'hidden';
      function close(){ z.remove(); document.body.style.overflow = ''; }
      z.querySelector('button').onclick = close; c.onclick = close; }); });
  });
  // grow each figure's viewBox so no label is cut off at the edge (lazily: only figures near the screen)
  fitLazy();
  if (art && art.__relay) art.__relay();
  // a derivation tagged data-fig/data-draw relabels the main figure with numbers while it is open
  document.querySelectorAll('details[data-fig][data-draw]').forEach(function(d){
    var svg = document.getElementById(d.dataset.fig), f = NUMFIG[d.dataset.draw], saved = null;
    if (!svg || !f) return;
    d.addEventListener('toggle', function(){
      if (d.open){
        if (!saved) saved = {html:svg.innerHTML, vb:svg.getAttribute('viewBox'), mk:svg.__mk};
        svg.innerHTML = ''; svg.__mk = null; svg.setAttribute('viewBox', d.dataset.vb); f(svg.id); svg.classList.add('numon');
      } else if (saved){
        svg.innerHTML = saved.html; svg.__mk = saved.mk; svg.setAttribute('viewBox', saved.vb); svg.classList.remove('numon');
      }
      setTimeout(function(){ fitSvgs(svg.parentNode); }, 0);
    });
  });
  /* opening a fold / switching a tab: re-fit only the figures inside it */
  document.querySelectorAll('.tabs > .tabbar > button, details').forEach(function(b){ var scope = b.tagName === 'DETAILS' ? b : b.closest('.tabs');
    b.addEventListener(b.tagName === 'DETAILS' ? 'toggle' : 'click', function(){ setTimeout(function(){ fitSvgs(scope); }, 0); }); });
  if (location.hash){ var t0 = document.getElementById(location.hash.slice(1)); if (t0) setTimeout(function(){ t0.scrollIntoView(); }, 50); }
}

function masonry(art){
  var h2s = Array.prototype.slice.call(art.querySelectorAll(':scope > h2'));
  if (h2s.length < 3) return;
  var box = document.createElement('div'); box.className = 'mason'; h2s[0].before(box);
  var secs = h2s.map(function(h){
    var sec = document.createElement('section'); sec.className = 'sec'; box.appendChild(sec);
    var n = h;
    while (n){ var nx = n.nextSibling; sec.appendChild(n); n = nx;
      if (n && n.nodeType === 1 && (n.tagName === 'H2' || n.classList.contains('page-nav'))) break; }
    return sec;
  });
  var cur = 0, KEY = 'cet6-cols', locked = null, manual = 0;
  try { locked = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch(e){}
  /* recommended: one column until the page is really wide; phones always one */
  /* matchMedia instead of innerWidth: reading innerWidth on a phone forces a full layout of the page mid-script */
  function mq(w){ return matchMedia('(min-width:' + w + 'px)').matches; }
  function rec(){ return mq(3600) ? 3 : (mq(2400) ? 2 : 1); }
  function want(){ if (!mq(900)) return 1; return locked ? locked : (manual || rec()); }
  var ui = document.getElementById('sbCols'), LOCK = '<svg viewBox="0 0 16 16" width="14" height="14"><rect x="3" y="7" width="10" height="7" rx="1.5" fill="currentColor"/><path d="M5 7V5a3 3 0 0 1 6 0' + '%' + '" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>';
  function sync(){
    if (!ui) return; ui.hidden = false;
    ui.querySelectorAll('[data-c]').forEach(function(b){ b.classList.toggle('on', +b.dataset.c === cur); });
    var lk = ui.querySelector('.lock'); lk.classList.toggle('on', !!locked); lk.setAttribute('aria-pressed', locked ? 'true' : 'false');
    lk.innerHTML = LOCK.replace('%', locked ? 'v2' : 'v0'); lk.title = locked ? '已锁定为 ' + locked + ' 栏，点击解锁' : '锁定栏数（缩放时也保持）';
  }
  function save(){ try { if (locked) localStorage.setItem(KEY, JSON.stringify(locked)); else localStorage.removeItem(KEY); } catch(e){} }
  if (ui){
    ui.querySelectorAll('[data-c]').forEach(function(b){ b.addEventListener('click', function(){
      var n = +b.dataset.c; if (locked){ locked = n; save(); } else manual = n; lay(); }); });
    ui.querySelector('.lock').addEventListener('click', function(){
      if (locked){ manual = locked; locked = null; } else { locked = cur; manual = 0; } save(); sync(); });
  }
  function lay(){
    var n = want(); document.body.dataset.cols = String(n); if (n === cur){ sync(); return; } cur = n;
    box.innerHTML = ''; box.className = 'mason' + (n > 1 ? ' on' : '');
    if (n === 1){ secs.forEach(function(sec){ box.appendChild(sec); }); }
    else {
      var cols = []; for (var i = 0; i < n; i++){ var c = document.createElement('div'); c.className = 'mcol'; box.appendChild(c); cols.push(c); }
      secs.forEach(function(sec){ var c = cols.reduce(function(a, b){ return b.offsetHeight < a.offsetHeight ? b : a; }); c.appendChild(sec); });
    }
    if (n > 1 || secs.__laid) fitLazy(); secs.__laid = true; sync();
  }
  lay();
  /* multi-column: balance the columns again once formulas are typeset (heights change) */
  art.__relay = function(){ if (cur > 1){ cur = 0; lay(); } };
  /* zooming / resizing drops a choice that was not locked and goes back to the recommended count */
  var tm, lastW = null; addEventListener('load', function(){ lastW = window.innerWidth; });
  window.addEventListener('resize', function(){ clearTimeout(tm); tm = setTimeout(function(){
    if (window.innerWidth === lastW) return; lastW = window.innerWidth; manual = 0; lay(); }, 150); });
}


/* ===== text subscripts written at runtime ===== */
var SUB_RE = /([A-Za-z0-9)α-ωΑ-Ω'])(?:_\{([^}]*)\}|_([A-Za-z0-9']+)|\^\{([^}]*)\})/;
var SUB_SKIP = 'svg,script,style,.katex,textarea,option,sub,sup';
function fixSubs(root){
  if (!root || root.nodeType !== 1 || !root.isConnected || root.closest(SUB_SKIP)) return;
  /* skip whole KaTeX / SVG subtrees at once instead of testing every text node with closest() */
  var w = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, {acceptNode: function(n){
    if (n.nodeType === 1) return n.matches(SUB_SKIP) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_SKIP;
    return SUB_RE.test(n.nodeValue) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_SKIP; }}), n, todo = [];
  while ((n = w.nextNode())) todo.push(n);
  todo.forEach(function(n){
    var f = document.createDocumentFragment(), s = n.nodeValue, m;
    while ((m = SUB_RE.exec(s))){
      f.appendChild(document.createTextNode(s.slice(0, m.index + 1)));
      var sub = m[2] !== undefined ? m[2] : m[3], e = document.createElement(sub !== undefined ? 'sub' : 'sup');
      e.textContent = sub !== undefined ? sub : m[4]; f.appendChild(e);
      s = s.slice(m.index + m[0].length);
    }
    f.appendChild(document.createTextNode(s));
    n.parentNode.replaceChild(f, n);
  });
}
/* ===== make the viewBox big enough for everything drawn ===== */
/* batched: all style writes, then all measurements, then all viewBox writes, so the page is laid out once, not once per figure */
function fitList(svgs){
  svgs = svgs.filter(function(svg){ return !svg.closest('.katex'); });
  /* --vw = drawing width: CSS caps the on-screen scale so small and wide figures read at a similar size */
  svgs.forEach(function(svg){ svg.classList.add('sz'); svg.style.setProperty('--vw', svg.viewBox.baseVal.width); svg.style.setProperty('--vh', svg.viewBox.baseVal.height); });
  var todo = [];
  svgs.forEach(function(svg){
    if (!svg.getBoundingClientRect().width) return;
    var vb = svg.viewBox.baseVal, b; try { b = svg.getBBox(); } catch(e){ return; }
    if (!b.width) return;
    var x0 = Math.min(vb.x, b.x - 4), y0 = Math.min(vb.y, b.y - 4), x1 = Math.max(vb.x + vb.width, b.x + b.width + 4), y1 = Math.max(vb.y + vb.height, b.y + b.height + 4);
    if (x0 < vb.x || y0 < vb.y || x1 > vb.x + vb.width || y1 > vb.y + vb.height) todo.push([svg, [x0, y0, x1 - x0, y1 - y0]]);
  });
  todo.forEach(function(t){ var svg = t[0];
    svg.setAttribute('viewBox', t[1].map(function(v){ return +v.toFixed(1); }).join(' '));
    svg.style.setProperty('--vw', svg.viewBox.baseVal.width); svg.style.setProperty('--vh', svg.viewBox.baseVal.height); });
}
function fitSvgs(root){
  if (!root) return;
  var list = Array.prototype.slice.call(root.querySelectorAll('article svg[viewBox]'));
  if (root.matches && root.matches('article svg[viewBox]')) list.push(root);
  fitList(list);
}
/* load time: set the size variables on every figure (cheap), measure each one only when it comes near the screen */
var FIT_IO = null;
function fitLazy(){
  var all = Array.prototype.slice.call(document.querySelectorAll('article svg[viewBox]')).filter(function(s){ return !s.closest('.katex'); });
  all.forEach(function(svg){ svg.classList.add('sz'); svg.style.setProperty('--vw', svg.viewBox.baseVal.width); svg.style.setProperty('--vh', svg.viewBox.baseVal.height); });
  if (!window.IntersectionObserver){ fitList(all); return; }
  if (FIT_IO) FIT_IO.disconnect();
  FIT_IO = new IntersectionObserver(function(es){
    var vis = es.filter(function(e){ return e.isIntersecting; }).map(function(e){ return e.target; });
    vis.forEach(function(s){ FIT_IO.unobserve(s); });
    if (vis.length) fitList(vis);
  }, {rootMargin:'800px 0px'});
  all.forEach(function(s){ FIT_IO.observe(s); });
}
