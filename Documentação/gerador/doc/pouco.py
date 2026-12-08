import sys
import pymupdf
d = pymupdf.open('TCC-corrigido.pdf')
print('paginas', len(d))
for i, p in enumerate(d, 1):
    t = p.get_text().strip()
    imgs = p.get_images()
    # ocupacao vertical: maior y de qualquer bloco
    blocos = p.get_text('blocks')
    ys = [b[3] for b in blocos if b[3] < p.rect.height - 60]
    ymax = max(ys) if ys else 0
    if len(t) < 250 and not imgs or ymax < 250:
        print('pouco conteudo: pag', i, 'chars', len(t), 'imgs', len(imgs), 'ymax', round(ymax))
