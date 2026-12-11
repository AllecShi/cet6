import re, sys
sys.stdout.reconfigure(encoding='utf-8')
P = 'D:/Download/CET6/writing/真题/范文.tex'
s = open(P, encoding='utf-8').read()
def words(t): return re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-.,%]*", t)
def fix(m):
    env, title, body = m.group(1), m.group(2), m.group(3)
    b = re.sub(r'\\(up|en|textbf|textit)\{', '', body).replace('}', '').strip()
    tot = len(words(b)); g = len(words(re.split(r'(?<=[.!?])\s', b, maxsplit=1)[0]))
    tier = '保底版' if env == 'essaylite' else '提分版'
    return f'\\begin{{{env}}}[{tier}（正文 {tot - g} 词，含开头句 {tot} 词）]{body}\\end{{{env}}}'
s2 = re.sub(r'\\begin\{(essay|essaylite)\}\[([^\]]*)\](.*?)\\end\{\1\}', fix, s, flags=re.S)
open(P, 'w', encoding='utf-8').write(s2)
print(re.findall(r'\\begin\{essay(?:lite)?\}\[([^\]]*)\]', s2))
