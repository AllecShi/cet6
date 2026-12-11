"""Dump vocabulary / sentence-pattern / difficulty sections from answer-booklet OCR.
usage: python -I mine.py <ocrdir> <txtdir> <out.txt>"""
import sys, os, re, glob
sys.stdout.reconfigure(encoding='utf-8')
ocr, txt, out = sys.argv[1:4]
HEAD = re.compile(r'(重点词汇|亮点词汇|写作句型|难点注释|亮点表达|翻译要点|高分句型|词汇积累)')
STOP = re.compile(r'(Part\s*I|Section|听力原文|Conversation|第\d+页|共\d+页|Passage|^\d+\.\s*[A-D]\)|答案|老师说|范文译文|参考范文)')
def sources():
    files = {}
    for f in glob.glob(os.path.join(ocr, '*_ans_p*.txt')):
        b = re.sub(r'_p\d+\.txt$', '', os.path.basename(f)); files.setdefault(b, []).append(f)
    for b, fs in sorted(files.items()):
        t = os.path.join(txt, b + '.txt')
        if os.path.exists(t) and os.path.getsize(t) > 3000:
            yield b, open(t, encoding='utf-8', errors='ignore').read()
        else:
            yield b, '\n'.join(open(f, encoding='utf-8').read() for f in sorted(fs))
with open(out, 'w', encoding='utf-8') as fh:
    for b, s in sources():
        lines = s.split('\n'); i = 0
        while i < len(lines):
            m = HEAD.search(lines[i])
            if m:
                fh.write(f'\n### {b} · {m.group(1)}\n')
                j = i + 1
                while j < len(lines) and j < i + 40 and not STOP.search(lines[j]) and not HEAD.search(lines[j]):
                    if lines[j].strip(): fh.write(lines[j].strip() + '\n')
                    j += 1
                i = j
            else:
                i += 1
print('ok')
