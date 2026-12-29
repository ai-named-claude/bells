"""picture.py OUT.svg : one of the seven sections of the first extent in even.txt, 720 changes in twelve columns. The line belongs to the bell that is still when the section turns round: it is the same downwards and upwards."""
import sys
from check import S
w=[l for l in open(__file__.rsplit('/',1)[0]+'/even.txt' if '/' in __file__ else 'even.txt') if l[0]!='#'][0].strip()[:720]
r=list('1234567'); rows=[''.join(r)]
for c in w:
    for a in S[c]: r[a],r[a+1]=r[a+1],r[a]
    rows.append(''.join(r))
half,back=rows[359],rows[360]                                   # the turning change lies between row 359 and row 360
bell=[x for x in '1234567' if half.index(x)==back.index(x)]; assert len(bell)==1; b=bell[0]; path=[x.index(b) for x in rows[:720]]; assert path==path[::-1]
C,R,X,Y,G=12,60,9,9,30; W=C*(6*X+G)+G; H=R*Y+70; o=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" font-family="Helvetica, Arial, sans-serif">'%(W,H),'<rect width="100%" height="100%" fill="#fcfcfb"/>']
for c in range(C):
    x0=G+c*(6*X+G); y0=30
    for p in range(7): o.append('<path d="M%g %gV%g" stroke="#dcdad3" stroke-width="1"/>'%(x0+p*X,y0,y0+(R-1)*Y))
    pts=[(x0+path[c*R+i]*X,y0+i*Y) for i in range(R)]
    if c<C-1: n=path[(c+1)*R]; pts.append((x0+n*X,y0+R*Y)); 
    o.append('<path d="M%s" fill="none" stroke="%s" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>'%(' '.join('%g,%g'%q for q in pts),'#1c5cab' if c<C//2 else '#b4532a'))
    o.append('<text x="%g" y="18" font-size="12" fill="#6b6963">%d</text>'%(x0-3,c*R+1))
o.append('<text x="%g" y="%g" font-size="14" fill="#3b3a36">Blue: 360 rows downwards. Red: the same line backwards. Column 7 is column 6 upside down, column 8 is column 5, and so on to column 12.</text></svg>'%(G-3,H-10))
open(sys.argv[1],'w').write('\n'.join(o)); print('bell',b,'section ends',rows[720])
