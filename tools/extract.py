"""Pull writing prompts + translation passages for every paper.
usage: python -I extract.py <txtdir> <ocrdir> <out.md>"""
import sys, os, re, glob
sys.stdout.reconfigure(encoding='utf-8')
txt, ocr, out = sys.argv[1:4]
CJK = re.compile(r'[\u4e00-\u9fff]')

def pages_text(base):
    """text-layer first, else OCR pages in order"""
    t = os.path.join(txt, base + '.txt')
    if os.path.exists(t) and os.path.getsize(t) > 3000:
        return open(t, encoding='utf-8', errors='ignore').read(), 'text'
    ps = sorted(glob.glob(os.path.join(ocr, base + '_p*.txt')))
    return '\n'.join(open(p, encoding='utf-8').read() for p in ps), 'ocr'

def writing(s):
    out = []
    for m in re.finditer(r'Directions:?\s*For\s*this\s*part,?\s*you\s*are\s*allowed\s*30\s*minutes\s*to\s*write', s, re.I | re.S):
        seg = s[m.start(): m.start() + 900]
        seg = re.split(r'Part\s*I[I\]][^V]|Listening', seg)[0]
        out.append(re.sub(r'\s+', ' ', seg).strip())
    return out

def translation(s):
    out = []
    for m in re.finditer(r'translate\s*a\s*passage\s*from\s*Chinese', s, re.I | re.S):
        seg = s[m.end(): m.end() + 1600]
        lines = [l.strip() for l in seg.split('\n')]
        keep = []
        for l in lines:
            if len(CJK.findall(l)) >= 4 and not re.search(r'第\d+页|共\d+页|真题|试卷|答案|KEYS|Answer|大学英语', l):
                keep.append(l)
            elif keep and (re.search(r'KEYS|Part|答案|参考|解析|2019|202\d', l)):
                break
        out.append(''.join(keep))
    return out

bases = sorted({os.path.basename(f)[:-4] for f in glob.glob('D:/Download/CET6/CET6试卷/*/*.pdf') if not f.endswith('_ans.pdf')})
with open(out, 'w', encoding='utf-8') as fh:
    for b in bases:
        s, src = pages_text(b)
        fh.write(f'\n## {b} ({src})\n')
        for w in writing(s):
            fh.write('W: ' + w + '\n')
        for t in translation(s):
            fh.write('T: ' + t + '\n')
print('done', len(bases))
