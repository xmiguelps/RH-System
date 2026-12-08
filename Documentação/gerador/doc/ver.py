import sys, os
import pymupdf
from PIL import Image
pdf=sys.argv[1]; paginas=[int(x) for x in sys.argv[2].split(',')]; esc=float(sys.argv[3]); saida=sys.argv[4]
d=pymupdf.open(pdf)
ims=[]
for n in paginas:
    pix=d[n-1].get_pixmap(matrix=pymupdf.Matrix(esc,esc))
    ims.append(Image.frombytes('RGB',(pix.width,pix.height),pix.samples))
w,h=ims[0].size
cols=min(len(ims),int(sys.argv[5]) if len(sys.argv)>5 else 4)
rows=(len(ims)+cols-1)//cols
sheet=Image.new('RGB',(cols*w,rows*h),'white')
for i,im in enumerate(ims): sheet.paste(im,((i%cols)*w,(i//cols)*h))
os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True)
sheet.save(saida); print(saida,sheet.size)
