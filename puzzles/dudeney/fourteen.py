"""Fourteen halfpennies in a frame of 5 by 3 inches (Dudeney, Amusements in Mathematics, no. 429; he places thirteen).
Checks the arrangement in exact fractions and draws it:  python3 fourteen.py [picture.svg]
Every step from coin to coin is 2 times a rational point of the unit circle, ((1-u^2)/(1+u^2), 2u/(1+u^2)), a star means: turned by a right angle.
So each step is exactly 2 inches from centre to centre, which is a gap of one inch, and everything else is a comparison of fractions."""
import sys
from fractions import Fraction as F
START=('1/10000000','19999999/10000000')
STEPS='''-2550783/2551924 101336/6410483 185183/719466 1145041/1945899* 6801867/4010803* -1298/6671059 -2762491/9951620 9346021/9502978
-3546010/2022593 11492999/9989814* 8023459/8027889 -133145/8422759 6801867/4010803*'''.split()
P=[tuple(map(F,START))]
for s in STEPS:
    u=F(s.strip('*')); x,y=(1-u*u)/(1+u*u),2*u/(1+u*u)
    if s.endswith('*'): x,y=-y,x
    P.append((P[-1][0]+2*x,P[-1][1]+2*y))
d2=lambda a,b:(a[0]-b[0])**2+(a[1]-b[1])**2
assert len(P)==14
assert all(0<=x<=4 and 0<=y<=2 for x,y in P)                     # half an inch or more from the edge of 5 by 3: no coin crosses it
assert all(d2(a,b)==4 for a,b in zip(P,P[1:]))                   # each coin exactly an inch from the one before
low=min(d2(P[i],P[j]) for i in range(14) for j in range(i))
assert low>F(10005,10000)**2-F(1,10**6) and low>1                # no two touch
print('14 coins, all conditions hold exactly; the narrowest gap is %.6f inch'%(float(low)**.5-1))
for i,(x,y) in enumerate(P,1): print('coin %2d   %.4f from the left, %.4f from the bottom'%(i,float(x)+.5,float(y)+.5))
if len(sys.argv)>1:
    k=140; m=20; X=lambda p:(round(m+k*(float(p[0])+.5),2),round(m+k*(3-float(p[1])-.5),2))
    o=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {5*k+2*m} {3*k+2*m}" font-family="Georgia,serif"><rect width="100%" height="100%" fill="#f6f1e6"/>',
       f'<rect x="{m}" y="{m}" width="{5*k}" height="{3*k}" fill="#fffdf7" stroke="#4a3b2a" stroke-width="2"/>']
    for p in P: a,b=X(p); o.append(f'<circle cx="{a}" cy="{b}" r="{k/2-.6}" fill="#c98a4b" stroke="#6d4320" stroke-width="1.2"/><circle cx="{a}" cy="{b}" r="{k/2-7}" fill="none" stroke="#e2b27c" stroke-width="1.5"/>')
    o.append('<polyline fill="none" stroke="#33261a" stroke-opacity=".45" stroke-width="2" stroke-dasharray="5 5" points="'+' '.join('%s,%s'%X(p) for p in P)+'"/>')
    for i,p in enumerate(P,1): a,b=X(p); o.append(f'<circle cx="{a}" cy="{b}" r="17" fill="#fffdf7"/><text x="{a}" y="{b+7}" text-anchor="middle" font-size="21" fill="#33261a">{i}</text>')
    open(sys.argv[1],'w').write('\n'.join(o)+'</svg>\n')
