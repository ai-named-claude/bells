"""cutout.py PLATES < cutout.in : the pictures of roth/, cut out of the scanned pages of Jayne's book (PLATES: folder with r439.jpg to r448.jpg, the pages 376 to 385 as archive.org shows them). frames.txt: NAME PAGE x0 y0 x1 y1 [turn] for every drawing.
cutout.in: KEY NAME TOP BOTTOM [x0 y0 x1 y1]... : so much more of the plate above and below, in points of the 1400 wide picture, and places where a piece of another drawing is wiped out. Darkness in four levels."""
import json, os, sys
H=os.path.dirname(os.path.abspath(__file__))+'/'; TOP={}
from PIL import Image, ImageDraw
R=sys.argv[1]+'/'; J={}
for l in open(H+'frames.txt'):
    if l.strip(): n,*r=l.split(); J[n]=r
for l in sys.stdin:
    if not l.strip(): continue
    key,name,tp,bt,*er=l.split(); tp,bt=int(tp),int(bt); page,x0,y0,x1,y1,*t=J[name]; k=2.86; x0,y0,x1,y1=map(float,(x0,y0,x1,y1))
    if int(page)%2==0: x0-=1000; x1-=1000
    q=(y1-y0 if t else x1-x0)/1400
    if t: x1+=tp*q; x0-=bt*q
    else: y0-=tp*q; y1+=bt*q
    im=Image.open(f'{R}r{page}.jpg').convert('L').crop((int(x0*k),int(y0*k),int(x1*k),int(y1*k)))
    if t: im=im.rotate(int(t[0]),expand=True)
    im=im.resize((1400,int(im.height*1400/im.width)),Image.LANCZOS); d=ImageDraw.Draw(im)
    while er: v=[int(v) for v in er[:4]]; d.rectangle([v[0],v[1]+tp,v[2],v[3]+tp],fill=255); er=er[4:]
    im=im.resize((1120,round(im.height*.8)),Image.LANCZOS); im=im.point(lambda v: 3 if v>205 else 2 if v>150 else 1 if v>95 else 0); im.putpalette([20,20,20, 95,95,95, 175,175,175, 255,255,255]+[255]*(3*252)); im.save(H+f'../roth/{key}.png',bits=2,optimize=True)
    TOP[key]=tp; print(key,im.size,os.path.getsize(H+f'../roth/{key}.png'))
json.dump(TOP,open(H+'../roth/top.json','w'),indent=0)
