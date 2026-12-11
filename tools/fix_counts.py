import sys
sys.stdout.reconfigure(encoding='utf-8')
P = 'D:/Download/CET6/writing/真题/范文.tex'
s = open(P, encoding='utf-8').read()
# (section marker, old label, new label) — replace the first label after the marker
fixes = [('AI 与创造力', '提分版（约 180 词）', '提分版（约 185 词）'),
         ('正确使用社交媒体', '保底版（约 170 词）', '保底版（约 165 词）'),
         ('正确使用社交媒体', '提分版（约 180 词）', '提分版（约 170 词）'),
         ('传统文化与文化自信', '保底版（约 165 词）', '保底版（约 160 词）'),
         ('环保生活方式', '保底版（约 170 词）', '保底版（约 155 词）')]
for mark, old, new in fixes:
    i = s.index('\\subsection{' + mark)
    j = s.index(old, i)
    s = s[:j] + new + s[j + len(old):]
open(P, 'w', encoding='utf-8').write(s)
P2 = 'D:/Download/CET6/writing/真题/2019-2021.tex'
t = open(P2, encoding='utf-8').read().replace('\\src{约 195 词。名言型', '\\src{约 190 词。名言型')
open(P2, 'w', encoding='utf-8').write(t)
print('ok')
