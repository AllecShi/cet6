"""Generate papers/YYYY.tex (第 14 章 逐套真题词汇笔记) from the plain-text notes in papers/notes/YYYY.txt.

Notes format (one item per line, fields separated by " | "):
    @ 2026.6 3                       start a set (year.month set)
    ~ 选词填空 | 个人空间与人格        one row of the set's topic table (part | topic)
    # 选词填空                        bank words:   word | 词性 | 释义与搭配      (rows are grouped by 词性)
    # 核心词汇                        reading words: word | 词性 | 释义 | 原文搭配
    # 短语搭配                        phrases:      phrase | 释义 | 原文或例子(可省)
    # 熟词僻义                        word | 常见意思 | 本文意思 | 原文
    ! 提醒内容                         pitfall line, collected into the set's 易错提醒 box
    ? 说明                             a plain paragraph under the set heading
The 翻译 part of every set is copied from translation/真题/YYYY.tex (第 8 章), so the two chapters never disagree.
usage: python -I tools/gen_vocab.py
"""
import os, re, sys, glob
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POS_ORDER = ['n.', 'v.', 'adj.', 'adv.', 'prep.']
POS_NAME = {'n.': '名词', 'v.': '动词', 'adj.': '形容词', 'adv.': '副词', 'prep.': '介词'}

def esc(t):
    return t.replace('&', r'\&').replace('%', r'\%').replace('#', r'\#').replace('$', r'\$').replace('_', r'\_')

def en(t):
    return r'\en{%s}' % esc(t) if t else ''

def translation_bullets(year):
    p = os.path.join(ROOT, 'translation', '真题', '%s.tex' % year)
    out, month, k = {}, None, 0
    if not os.path.exists(p): return out
    s = open(p, encoding='utf-8').read()
    for m in re.finditer(r'\\section\{(\d+) 年 (\d+) 月\}|\\subsection\{([^}]*)\}|\\begin\{itemize\}(.*?)\\end\{itemize\}', s, re.S):
        if m.group(2): month, k = int(m.group(2)), 0
        elif m.group(3) is not None:
            t = re.match(r'第 (\d) 套', m.group(3)); k = int(t.group(1)) if t else 1
        elif m.group(4) and month and (month, k) not in out:
            out[(month, k)] = [x.strip() for x in re.split(r'\\item\b', m.group(4))[1:] if x.strip()]
    return out

def table(spec, head, rows):
    o = ['{\\renewcommand{\\arraystretch}{1.18}\n\\begin{xltabular}{\\linewidth}{%s}\n\\toprule\n%s \\\\\n\\midrule\n' % (spec, ' & '.join(head))]
    o += [' & '.join(r) + ' \\\\\n' for r in rows]
    o.append('\\bottomrule\n\\end{xltabular}}\n\n')
    return ''.join(o)

def pos_key(p):
    first = p.split('/')[0].strip()
    return POS_ORDER.index(first) if first in POS_ORDER else len(POS_ORDER)

def render_group(name, items):
    return r'\needspace{7\baselineskip}' + '\n' + _render_group(name, items)

def _render_group(name, items):
    n = len(items[0]) if items else 0
    if name.startswith('选词填空'):
        items = sorted(items, key=lambda r: pos_key(r[1]))
        rows = [(r[1], en(r[0]), esc(r[2])) for r in items]
        return ('\\textbf{%s}：15 个选项按词性分组（做题时先给选项标词性，见第 11 章）\n\n' % name +
                table('l >{\\hsize=.7\\hsize}X >{\\hsize=1.3\\hsize}X', ['词性', '选项词', '释义与搭配'], rows))
    if name.startswith('核心词汇'):
        rows = [(en(r[0]), r[1], esc(r[2]), en(r[3]) if len(r) > 3 else '') for r in items]
        return ('\\textbf{%s}（长篇匹配与仔细阅读）\n\n' % name +
                table('>{\\hsize=.75\\hsize}X l >{\\hsize=.9\\hsize}X >{\\hsize=1.35\\hsize}X', ['单词', '词性', '释义', '原文搭配'], rows))
    if name.startswith('短语'):
        rows = [(en(r[0]), esc(r[1]), en(r[2]) if len(r) > 2 else '') for r in items]
        return '\\textbf{%s}\n\n' % name + table('>{\\hsize=.95\\hsize}X >{\\hsize=.8\\hsize}X >{\\hsize=1.25\\hsize}X', ['短语', '释义', '原文或例子'], rows)
    if name.startswith('熟词僻义'):
        rows = [(en(r[0]), esc(r[1]), '\\textbf{%s}' % esc(r[2]), en(r[3]) if len(r) > 3 else '') for r in items]
        return ('\\textbf{%s}：认识的词，在文中却是另一个意思\n\n' % name +
                table('l >{\\hsize=.7\\hsize}X >{\\hsize=.8\\hsize}X >{\\hsize=1.5\\hsize}X', ['单词', '常见意思', '本文意思', '原文'], rows))
    raise SystemExit('unknown group ' + name)

def gen(year):
    src = os.path.join(ROOT, 'papers', 'notes', '%s.txt' % year)
    sets, cur, grp = [], None, None
    for raw in open(src, encoding='utf-8'):
        line = raw.strip()
        if not line or line.startswith('//'): continue
        if line.startswith('@'):
            ym, k = line[1:].split(); y, mo = ym.split('.')
            cur = {'y': int(y), 'm': int(mo), 'k': int(k), 'topics': [], 'groups': [], 'tips': [], 'notes': []}; sets.append(cur); grp = None
        elif line.startswith('?'):
            cur['notes'].append(line[1:].strip())
        elif line.startswith('~'):
            cur['topics'].append([x.strip() for x in line[1:].split('|')])
        elif line.startswith('#'):
            grp = [line[1:].strip(), []]; cur['groups'].append(grp)
        elif line.startswith('!'):
            cur['tips'].append(line[1:].strip())
        else:
            grp[1].append([x.strip() for x in line.split('|')])
    tb = translation_bullets(year)
    single = {m for m in {s['m'] for s in sets} if sum(1 for s in sets if s['m'] == m) == 1}
    out, month = ['%% 由 tools/gen_vocab.py 从 papers/notes/%s.txt 生成，请改 notes 后重新生成\n' % year], None
    for s in sets:
        if s['m'] != month:
            month = s['m']; out.append('\\section{%d 年 %d 月}\n' % (s['y'], s['m']))
        out.append('\\subsection{%s}\n' % ('%d 年 %d 月' % (s['y'], s['m']) if s['m'] in single else '%d 年 %d 月 第 %d 套' % (s['y'], s['m'], s['k'])))
        for t in s['notes']:
            out.append('%s\n\n' % esc(t))
        if s['topics']:
            out.append(table('l X', ['题型', '本套话题'], [(esc(a), esc(b)) for a, b in s['topics']]))
        for name, items in s['groups']:
            out.append(render_group(name, items))
        bl = tb.get((s['m'], s['k']))
        if bl:
            out.append('\\textbf{翻译}（与第 8 章同一套题的难点一致）\n\n\\begin{itemize}\n' + ''.join('\\item %s\n' % x for x in bl) + '\\end{itemize}\n\n')
        if s['tips']:
            out.append('\\begin{mythbox}[易错提醒]\n\\begin{itemize}\n' + ''.join('\\item %s\n' % esc(x) for x in s['tips']) + '\\end{itemize}\n\\end{mythbox}\n\n')
    open(os.path.join(ROOT, 'papers', '%s.tex' % year), 'w', encoding='utf-8').write(''.join(out))
    print(year, len(sets), 'sets', sum(len(g[1]) for s in sets for g in s['groups']), 'entries')

if __name__ == '__main__':
    for f in sorted(glob.glob(os.path.join(ROOT, 'papers', 'notes', '*.txt'))):
        gen(os.path.basename(f)[:-4])
