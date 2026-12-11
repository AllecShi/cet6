"""Collect '话题词汇' blocks from answer-booklet OCR pages, tagged writing (first pages) / translation (last pages).
usage: python -I mine_topics.py <ocrdir> <out.txt>"""
import sys, os, re, glob
sys.stdout.reconfigure(encoding='utf-8')
ocr, out = sys.argv[1:3]
STOP = re.compile(r'(六级\s*20\d\d|第\d+页|共\d+页|Part\s*I|Section|听力|Conversation|^\d+\s*$|CET6|写作句型|亮点|老师说)')
pages = {}
for f in glob.glob(os.path.join(ocr, '*_ans_p*.txt')):
    m = re.match(r'(.*_ans)_p(\d+)\.txt$', os.path.basename(f)); pages.setdefault(m.group(1), []).append((int(m.group(2)), f))
with open(out, 'w', encoding='utf-8') as fh:
    for b in sorted(pages):
        ps = sorted(pages[b]); last = ps[-1][0]
        for n, f in ps:
            tag = 'W' if n <= 3 else 'T'
            lines = open(f, encoding='utf-8').read().split('\n')
            for i, l in enumerate(lines):
                if '话题词汇' in l or '重点词汇' in l or '亮点词汇' in l:
                    blk = []
                    for l2 in lines[i + 1: i + 14]:
                        if STOP.search(l2): break
                        if l2.strip(): blk.append(l2.strip())
                    if blk:
                        fh.write(f'### {b} p{n} [{tag}]\n' + '\n'.join(blk) + '\n\n')
print('ok')
