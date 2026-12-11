"""Count words in each essay / essaylite box: total, given opening sentence, and body (total - given).
The given sentence is the first sentence of the essay (only for 2022+ 'begins with the sentence' tasks;
pass --nogiven to treat a whole file as having no given sentence)."""
import re, sys
sys.stdout.reconfigure(encoding='utf-8')
args = [a for a in sys.argv[1:] if not a.startswith('--')]
nogiven = '--nogiven' in sys.argv
def words(t):
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-.,%]*", t)
for path in args:
    s = open(path, encoding='utf-8').read()
    for m in re.finditer(r'\\begin\{(essay|essaylite)\}\[([^\]]*)\](.*?)\\end\{\1\}', s, re.S):
        body = m.group(3)
        body = re.sub(r'\\(up|en|textbf|textit)\{', '', body).replace('}', '').replace('\\%', '%').strip()
        total = len(words(body))
        first = re.split(r'(?<=[.!?])\s', body, maxsplit=1)[0]
        g = 0 if nogiven else len(words(first))
        print(f'total {total:4d}  given {g:3d}  body {total - g:4d}   {m.group(1):9s} {m.group(2)[:34]}')
