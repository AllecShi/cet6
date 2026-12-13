"""Build the online lecture site (ch1..ch14.html; index.html is hand-written) from the TeX sources.
TikZ pictures are compiled once into figs.pdf and split into SVGs (img/figs/fNNN.svg).
usage: python -I tools/build_site.py [--nofigs]"""
import os, re, sys, subprocess, html, shutil, hashlib
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIGDIR = os.path.join(ROOT, 'img', 'figs')
BUILD = os.path.join(ROOT, '.build', 'figs')
VER = '20261211b'
CHAPTERS = [(1, 'tex/ch1.tex'), (2, 'tex/ch2.tex'), (3, 'writing/ch3.tex'), (4, 'writing/ch4.tex'), (5, 'writing/ch5.tex'),
            (6, 'translation/ch6.tex'), (7, 'translation/ch7.tex'), (8, 'translation/ch8.tex'),
            (9, 'listening/ch9.tex'), (10, 'listening/ch10.tex'), (11, 'reading/ch11.tex'), (12, 'reading/ch12.tex'), (13, 'tex/ch13.tex'), (14, 'papers/ch14.tex')]

def read(rel):
    s = open(os.path.join(ROOT, rel), encoding='utf-8').read()
    s = re.sub(r'\\needspace\{[^}]*\}', '', s)
    s = re.sub(r'(?<!\\)%.*', '', s)                      # comments
    return re.sub(r'\\input\{([^}]*)\}', lambda m: read(m.group(1)), s)

# ---------- brace helpers ----------
def group(s, i, o='{', c='}'):
    """s[i] == o ; return (content, index after closing)"""
    d = 0
    for j in range(i, len(s)):
        if s[j] == '\\': continue
        if s[j] == o and (j == 0 or s[j - 1] != '\\'): d += 1
        elif s[j] == c and (j == 0 or s[j - 1] != '\\'):
            d -= 1
            if d == 0: return s[i + 1:j], j + 1
    raise ValueError('unbalanced at ' + s[i:i + 60])

def opt(s, i):
    """optional [..] at s[i] (after spaces) -> (content or None, new index)"""
    j = i
    while j < len(s) and s[j] in ' \t': j += 1
    if j < len(s) and s[j] == '[':
        d = 0
        for k in range(j, len(s)):
            if s[k] == '{': d += 1
            elif s[k] == '}': d -= 1
            elif s[k] == ']' and d == 0: return s[j + 1:k], k + 1
    return None, i

# ---------- figures ----------
FIGS = []          # tikz sources in order
def take_tikz(s):
    out, i = [], 0
    pat = re.compile(r'\\begin\{tikzpicture\}')
    while True:
        m = pat.search(s, i)
        if not m: out.append(s[i:]); break
        e = s.index('\\end{tikzpicture}', m.end()) + len('\\end{tikzpicture}')
        src = s[m.start():e]
        FIGS.append(src); out.append(s[i:m.start()]); out.append('\x00FIG%d\x00' % (len(FIGS) - 1)); i = e
    return ''.join(out)

FIG_PRE = r'''\documentclass[tikz,border=4pt]{standalone}
\usepackage{fontspec}\usepackage{xeCJK}
\setmainfont{Times New Roman}\setCJKmainfont[AutoFakeBold=2.5]{SimSun}
\xeCJKDeclareCharClass{CJK}{"2460 -> "24FF}
\usepackage{xcolor}\usepackage{pifont}
\usetikzlibrary{arrows.meta,positioning,calc,fit,shapes.misc,decorations.pathreplacing}
'''
def fig_preamble():
    p = open(os.path.join(ROOT, 'tex', 'preamble.tex'), encoding='utf-8').read()
    keep = []
    for line in p.split('\n'):
        if re.match(r'\\definecolor|\\newcommand\{\\(km|kmod|kc|kl|kx|ok|no|en|src)\}', line): keep.append(line)
    a = p.index('\\tikzset{'); b = p.index('% 图例')
    keep.append(p[a:b])
    return FIG_PRE + '\n'.join(keep) + '\n'

def build_figs():
    os.makedirs(BUILD, exist_ok=True); os.makedirs(FIGDIR, exist_ok=True)
    doc = fig_preamble() + '\\begin{document}\n' + '\n'.join(FIGS) + '\n\\end{document}\n'
    h = hashlib.md5(doc.encode()).hexdigest()
    stamp = os.path.join(BUILD, 'figs.hash')
    if os.path.exists(stamp) and open(stamp).read() == h and all(os.path.exists(os.path.join(FIGDIR, 'f%03d.svg' % k)) for k in range(len(FIGS))):
        print('figs up to date'); return
    open(os.path.join(BUILD, 'figs.tex'), 'w', encoding='utf-8').write(doc)
    r = subprocess.run(['xelatex', '-interaction=nonstopmode', '-halt-on-error', 'figs.tex'], cwd=BUILD, capture_output=True, text=True, encoding='utf-8', errors='ignore')
    if r.returncode: print(r.stdout[-2500:]); raise SystemExit('figure compile failed')
    for f in os.listdir(FIGDIR):
        if f.endswith('.svg'): os.remove(os.path.join(FIGDIR, f))
    for k in range(len(FIGS)):
        subprocess.run(['pdftocairo', '-svg', '-f', str(k + 1), '-l', str(k + 1), os.path.join(BUILD, 'figs.pdf'), os.path.join(FIGDIR, 'f%03d.svg' % k)], check=True)
    open(stamp, 'w').write(h)
    print('figs built', len(FIGS))

def svg_size(k):
    t = open(os.path.join(FIGDIR, 'f%03d.svg' % k), encoding='utf-8', errors='ignore').read(600)
    m = re.search(r'width="([\d.]+)(pt)?" height="([\d.]+)(pt)?"', t)
    return (float(m.group(1)), float(m.group(3))) if m else (400, 100)

# ---------- inline conversion ----------
INLINE = {'textbf': '<b>{}</b>', 'en': '<i class="en">{}</i>', 'km': '<b class="k-main">{}</b>', 'kmod': '<b class="k-mod">{}</b>',
          'kc': '<b class="k-cl">{}</b>', 'kl': '<b class="k-link">{}</b>', 'kx': '<span class="k-red">{}</span>', 'up': '<u class="up">{}</u>',
          'src': '<span class="srcnote">［{}］</span>', 'textit': '<i>{}</i>', 'textup': '<span class="en-up">{}</span>', 'texttt': '<code>{}</code>',
          'emph': '<em>{}</em>', 'uline': '<u>{}</u>', 'mbox': '{}', 'hbox': '{}'}
SIMPLE = [(r'\ldots', '…'), (r'\dots', '…'), (r'\quad', '\u2003'), (r'\qquad', '\u2003\u2003'), (r'\ok', '<b class="okm">✓</b>'), (r'\no', '<b class="nom">✗</b>'),
          (r'\%', '%'), (r'\&', '&amp;'), (r'\,', '\u2009'), (r'\ ', ' '), (r'\#', '#'), (r'\$', '$'), (r'\_', '_'),
          (r'\medskip', ''), (r'\smallskip', ''), (r'\bigskip', ''), (r'\noindent', ''), (r'\centering', ''), (r'\small', ''), (r'\footnotesize', ''),
          (r'\scriptsize', ''), (r'\large', ''), (r'\Large', ''), (r'\normalsize', ''), (r'\selectfont', ''), (r'\par', '<br>'), (r'\strut', '')]
LIGS = [('``', '“'), ("''", '”'), ('---', '—'), ('--', '–'), ('~', '\u00a0')]

def inline(s):
    # \url{..}
    s = re.sub(r'\\url\{([^}]*)\}', lambda m: '<a href="%s">%s</a>' % (m.group(1), m.group(1)), s)
    s = re.sub(r'\\ding\{51\}', '✓', s); s = re.sub(r'\\ding\{55\}', '✗', s); s = re.sub(r'\\ding\{113\}', '☐', s)
    s = re.sub(r'\\ref\{sec:featured\}', '<a href="ch5.html#featured">5.7</a>', s)
    s = re.sub(r'\\label\{[^}]*\}', '', s)
    s = re.sub(r'\\addcontentsline\{[^}]*\}\{[^}]*\}\{[^}]*\}', '', s)
    s = re.sub(r'\\blank(\[[^\]]*\])?', '<span class="blank"></span>', s)
    s = re.sub(r'\\renewcommand\{\\arraystretch\}\{[^}]*\}', '', s)
    s = re.sub(r'\\setlength\{[^}]*\}\{[^}]*\}', '', s)
    s = re.sub(r'\\linespread\{[^}]*\}', '', s)
    # nested macros with one argument, innermost first
    for _ in range(6):
        changed = False
        def rep(m):
            nonlocal changed
            changed = True
            return INLINE[m.group(1)].format(m.group(2))
        s = re.sub(r'\\(' + '|'.join(INLINE) + r')\{([^{}]*)\}', rep, s)
        if not changed: break
    s = re.sub(r'\{\\color\{[^}]*\}([^{}]*)\}', r'\1', s)
    for a, b in SIMPLE: s = s.replace(a, b)
    s = s.replace('\\\\', '<br>')
    for a, b in LIGS: s = s.replace(a, b)
    s = re.sub(r'(?<!\\)[{}]', '', s)
    return s

# ---------- tables ----------
def table(body):
    body = re.sub(r'\\(toprule|bottomrule)', '', body)
    head = None
    if '\\midrule' in body:
        parts = body.split('\\midrule')
        head, rows_src = parts[0], '\\midrule'.join(parts[1:])
    else:
        rows_src = body
    def rows(t):
        out = []
        for r in re.split(r'\\\\', t):
            r = r.replace('\\midrule', '').strip()
            if not r: continue
            out.append([inline(c.strip()) for c in r.split('&')])
        return out
    h = '<div class="tbl"><table>'
    if head:
        hr = rows(head)
        if hr: h += '<thead><tr>' + ''.join('<th>%s</th>' % c for c in hr[0]) + '</tr></thead>'
    h += '<tbody>' + ''.join('<tr>' + ''.join('<td>%s</td>' % c for c in r) + '</tr>' for r in rows(rows_src)) + '</tbody></table></div>'
    return h

# ---------- block conversion ----------
BOX = {'keybox': ('key', ''), 'mythbox': ('myth', '常见误区'), 'thinkbox': ('think', ''), 'promptbox': ('prompt', ''),
       'zhbox': ('zhsrc', ''), 'exbox': ('ex', ''), 'essay': ('essay', ''), 'essaylite': ('essay lite', '')}
SEC = {}
def split_items(inner):
    """split on top-level \\item only (nested lists keep their own items)"""
    items, depth, cur = [], 0, None
    for m in re.finditer(r'\\(begin|end)\{(?:itemize|enumerate)\}|\\item\b', inner):
        if m.group(1) == 'begin': depth += 1
        elif m.group(1) == 'end': depth -= 1
        elif depth == 0:
            if cur is not None: items.append(inner[cur:m.start()])
            cur = m.end()
    if cur is not None: items.append(inner[cur:])
    return items

def block(s, ch):
    out, i = [], 0
    tok = re.compile(r'\\begin\{(\w+)\}|\\(chapter|section|subsection)(\*?)\{|\x00FIG(\d+)\x00|\\legend\b|\n\s*\n')
    para = []
    def flush():
        t = ''.join(para).strip(); para.clear()
        if t:
            t = inline(t)
            if t.strip(): out.append('<p>%s</p>' % t)
    while i < len(s):
        m = tok.search(s, i)
        if not m: para.append(s[i:]); break
        para.append(s[i:m.start()])
        if m.group(0).strip() == '' :
            flush(); i = m.end(); continue
        if m.group(4) is not None:
            flush(); k = int(m.group(4)); w, hgt = svg_size(k)
            out.append('<div class="texfig"><img src="img/figs/f%03d.svg?v=%s" width="%d" height="%d" alt="示意图" loading="lazy"></div>' % (k, VER, round(w * 1.33), round(hgt * 1.33)))
            i = m.end(); continue
        if m.group(0) == '\\legend':
            flush(); out.append(LEGEND); i = m.end(); continue
        if m.group(2):
            flush(); title, j = group(s, m.end() - 1)
            t = inline(title)
            if m.group(2) == 'chapter': out.append('\x01H1' + t)
            elif m.group(2) == 'section':
                if m.group(3): out.append('<h2 id="s%d-x%d">%s</h2>' % (ch, len(out), t))
                else:
                    SEC[ch] = SEC.get(ch, 0) + 1; SEC[(ch, 's')] = 0
                    sid = 'featured' if 'sec:featured' in s[j:j + 40] else 's%d-%d' % (ch, SEC[ch])
                    out.append('<h2 id="%s"><span class="n">%d.%d</span>%s</h2>' % (sid, ch, SEC[ch], t))
            else:
                SEC[(ch, 's')] = SEC.get((ch, 's'), 0) + 1
                out.append('<h3 id="s%d-%d-%d">%s</h3>' % (ch, SEC.get(ch, 0), SEC[(ch, 's')], t))
            i = j; continue
        env = m.group(1)
        flush()
        # find matching \end{env}
        depth, k = 1, m.end()
        bpat = re.compile(r'\\(begin|end)\{' + env + r'\}')
        while depth:
            mm = bpat.search(s, k)
            depth += 1 if mm.group(1) == 'begin' else -1; k = mm.end()
        inner = s[m.end():mm.start()]; i = k
        if env in BOX:
            title, j = opt(inner, 0); inner = inner[j:]
            cls, dflt = BOX[env]
            title = inline(title) if title else dflt
            if env == 'exbox' and title:
                out.append('<div class="ex"><div class="exh"><span class="tag">%s</span></div>%s</div>' % (title, block(inner, ch)))
            elif env in ('essay', 'essaylite'):
                out.append('<div class="%s"><div class="etitle">%s</div>%s</div>' % (cls, title, block(inner, ch)))
            else:
                out.append('<div class="%s">%s%s</div>' % (cls, '<b>%s</b>' % title if title else '', block(inner, ch)))
        elif env == 'answer':
            title, j = opt(inner, 0); inner = inner[j:]
            out.append('<details class="figfold ans"><summary>%s（先自己做，再展开）</summary>%s</details>' % (inline(title) if title else '参考答案', block(inner, ch)))
        elif env in ('itemize', 'enumerate'):
            o, j = opt(inner, 0); inner = inner[j:]
            items = split_items(inner)
            tag = 'ol' if env == 'enumerate' else 'ul'
            attr = ' type="A"' if (o and 'Alph' in o) else (' class="check"' if (o and 'ding' in o) else '')
            out.append('<%s%s>%s</%s>' % (tag, attr, ''.join('<li>%s</li>' % re.sub(r'(<br>\s*)+$', '', block(x, ch).replace('<p>', '').replace('</p>', '<br>').strip()) for x in items), tag))
        elif env in ('tabularx', 'tabular', 'longtable', 'xltabular'):
            # strip width / column spec args
            j = 0
            if env in ('tabularx', 'xltabular'): _, j = group(inner, inner.index('{'))
            _, j = group(inner, inner.index('{', j))
            out.append(table(inner[j:]))
        elif env == 'center':
            out.append(block(inner, ch))
        elif env == 'titlepage' or env == 'minipage':
            continue
        else:
            out.append(block(inner, ch))
    flush()
    return '\n'.join(out)

LEGEND = ('<div class="legend-row"><span class="chipk c-main">主干</span> 主语·谓语·宾语/表语　<span class="chipk c-mod">修饰</span> 定语·状语·非谓语　'
          '<span class="chipk c-cl">从句</span>　<span class="chipk c-link">连接</span> 连接词　<span class="k-red">⟶</span> 语序调整</div>')

PAGE = '''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · 六级讲义</title>
<link rel="stylesheet" href="assets/katex/katex.min.css">
<link rel="stylesheet" href="assets/style.css?v={ver}">
<link rel="stylesheet" href="assets/study.css?v=20261214c">
</head>
<body>
<div class="layout">
<nav class="toc"></nav>
<article>
<div class="eyebrow">第 {n} 章 · {part}</div>
<h1>{title}</h1>
{body}
</article>
</div>
<script src="assets/katex/katex.min.js"></script>
<script src="assets/katex/auto-render.min.js"></script>
<script src="assets/common.js?v={ver}"></script>
<script>initPage({n});</script>
<script src="assets/lessons.js?v=20261214c"></script>
<script src="assets/study.js?v=20261214c"></script>
</body>
</html>
'''
PART = {1: '基础篇', 2: '基础篇', 3: '写作篇', 4: '写作篇', 5: '写作篇', 6: '翻译篇', 7: '翻译篇', 8: '翻译篇', 9: '听力篇', 10: '听力篇', 11: '阅读篇', 12: '阅读篇', 13: '冲刺篇', 14: '词汇篇'}

def main():
    docs = []
    for n, rel in CHAPTERS:
        docs.append((n, take_tikz(read(rel))))
    if '--nofigs' not in sys.argv: build_figs()
    for n, src in docs:
        body = block(src, n)
        m = re.search(r'\x01H1(.*)', body); title = m.group(1).strip() if m else '第 %d 章' % n
        body = re.sub(r'\x01H1.*\n?', '', body)
        # first paragraph -> lead
        body = body.replace('<p>', '<p class="lead">', 1)
        open(os.path.join(ROOT, 'ch%d.html' % n), 'w', encoding='utf-8').write(PAGE.format(title=title, body=body, n=n, part=PART[n], ver=VER))
        print('ch%d' % n, title, len(body))

if __name__ == '__main__':
    main()
