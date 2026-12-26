"""Fourteen halfpennies (Dudeney 429; he: thirteen), with proof in whole numbers.  Every step is 2 times a rational point of the unit circle, so it is exactly 2 long;
then everything else is a comparison of fractions: each centre inside 4 by 2, each two centres more than 1 apart.
   python3 halfpennies_exact.py FILE     FILE: the points as printed by halfpennies2.py"""
import sys,re
from fractions import Fraction as Fr
import numpy as np
from scipy.optimize import minimize
def main():
    t=open(sys.argv[1]).read().strip().split('\n'); t=[l for l in t if l.startswith('best')][-1]
    p=np.array([[float(a),float(b)] for a,b in re.findall(r'\(([\d.e-]+), ([\d.e-]+)\)',t)]); n=len(p); I,J=np.triu_indices(n,1)
    if len(sys.argv)>2: p[:,1]=2-p[:,1]
    d=p[1:]-p[:-1]; a=np.arctan2(d[:,1],d[:,0])
    # unknowns: first point, 13 angles, margin m: walls at least 1e-7 away, distances at least 1+m
    def pts(v):
        s=2*np.stack([np.cos(v[2:n+1]),np.sin(v[2:n+1])],1); return np.vstack([v[:2],v[:2]+np.cumsum(s,0)])
    def f(v):
        q=pts(v); m=v[-1]; D=q[I]-q[J]; e=1e-7
        return np.concatenate([np.hypot(D[:,0],D[:,1])-1-m,q[:,0]-e,4-q[:,0]-e,q[:,1]-e,2-q[:,1]-e])
    v=np.concatenate([p[0],a,[0.]]); 
    for _ in range(5): v=minimize(lambda v:-v[-1],v,constraints=[{'type':'ineq','fun':f}],method='SLSQP',options={'maxiter':500,'ftol':1e-14}).x
    print('margin',v[-1],'smallest slack',f(v).min()); q=pts(v)
    for D in (10**5,10**7,10**9):
        P=[(Fr(float(v[0])).limit_denominator(D),Fr(float(v[1])).limit_denominator(D))]; U=[]
        for w in v[2:n+1]:
            # rational point of the circle: ((1-u^2)/(1+u^2), 2u/(1+u^2)); use a quarter turn first where the angle is near half a turn
            h=np.tan(w/2); turn=abs(h)>3; u=Fr(float(np.tan((w-np.pi/2)/2) if turn else h)).limit_denominator(D); x=(1-u*u)/(1+u*u); y=2*u/(1+u*u)
            if turn: x,y=-y,x
            U.append((u,turn)); assert x*x+y*y==1; P.append((P[-1][0]+2*x,P[-1][1]+2*y))
        inside=all(0<=x<=4 and 0<=y<=2 for x,y in P); D2=min((P[i][0]-P[j][0])**2+(P[i][1]-P[j][1])**2 for i in range(n) for j in range(i)); steps=all((P[i][0]-P[i+1][0])**2+(P[i][1]-P[i+1][1])**2==4 for i in range(n-1))
        print('denominators up to',D,': inside',inside,', every step exactly 2',steps,', least distance squared - 1 =',float(D2-1))
        if inside and steps and D2>1:
            print(n,'COINS, PROVED'); print('start',P[0][0],P[0][1]); print('u:',' '.join(str(u)+('*' if t else '') for u,t in U)); print('centres',[(round(float(x),5),round(float(y),5)) for x,y in P])
            near=sorted(((float((P[i][0]-P[j][0])**2+(P[i][1]-P[j][1])**2)**.5,j+1,i+1) for i in range(n) for j in range(i)))[:14]; print('nearest pairs',[(round(a,5),b,c) for a,b,c in near]); break
main()
