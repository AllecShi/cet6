"""Render PDF pages to PNG for checking. usage: python peek.py file.pdf outdir 1,3,5-7 [dpi]"""
import sys, os
import pymupdf
pdf, out, spec = sys.argv[1], sys.argv[2], sys.argv[3]
dpi = int(sys.argv[4]) if len(sys.argv) > 4 else 80
os.makedirs(out, exist_ok=True)
doc = pymupdf.open(pdf)
pages = []
for part in spec.split(','):
    if '-' in part:
        a, b = part.split('-'); pages += range(int(a), int(b) + 1)
    else:
        pages.append(int(part))
for p in pages:
    if 1 <= p <= doc.page_count:
        doc[p - 1].get_pixmap(dpi=dpi).save(os.path.join(out, f'p{p:03d}.png'))
print(doc.page_count)
