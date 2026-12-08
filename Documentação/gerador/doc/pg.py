import sys
import pymupdf
d = pymupdf.open('TCC-corrigido.pdf')
for n in map(int, sys.argv[1:]):
    p = d[n-1]
    print('=== pag', n)
    print(p.get_text()[:600])
