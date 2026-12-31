#!/usr/bin/env python3
"""brute.py N : every covering of the N x 2N rectangle by dominoes, and every way to draw one diagonal in each,
such that the diagonals join up to one line from the lower left corner to the upper right one (Douglas McKenna's
"domino curve motifs", Bridges 2024).  Slow and simple: it is the check for count.cpp."""
import sys
from itertools import product
def coverings(n):
    W,H=2*n,n; used=[[0]*W for _ in range(H)]; out=[]; cur=[]
    def rec():
        for y in range(H):
            for x in range(W):
                if not used[y][x]:
                    if x+1<W and not used[y][x+1]:
                        used[y][x]=used[y][x+1]=1; cur.append((x,y,1)); rec(); cur.pop(); used[y][x]=used[y][x+1]=0
                    if y+1<H and not used[y+1][x]:
                        used[y][x]=used[y+1][x]=1; cur.append((x,y,0)); rec(); cur.pop(); used[y][x]=used[y+1][x]=0
                    return
        out.append(tuple(cur))
    rec(); return out
def ends(d,s):
    x,y,h=d; w,t=(2,1) if h else (1,2)
    return ((x,y),(x+w,y+t)) if s else ((x+w,y),(x,y+t))
def choices(cov,n):
    """all choices of a diagonal in every domino with even degree everywhere except at the two corners, connected"""
    S,E=(0,0),(2*n,n); res=[]
    touch={}
    for i,d in enumerate(cov):
        for s in (0,1):
            for p in ends(d,s): touch.setdefault(p,[]).append((i,s))
    # linear equations over GF(2): one unknown per domino
    rows=[]
    for p,l in touch.items():
        m=0; c=1 if p in (S,E) else 0
        for i,s in l:
            m^=1<<i
            if not s: c^=1
        rows.append((m,c))
    if S not in touch or E not in touch: return []
    piv=[]
    for m,c in rows:
        for pm,pc,b in piv:
            if m>>b&1: m^=pm; c^=pc
        if m==0:
            if c: return []
            continue
        b=m.bit_length()-1
        piv=[(pm^m,pc^c,pb) if pm>>b&1 else (pm,pc,pb) for pm,pc,pb in piv]+[(m,c,b)]
    k=len(cov); pb={b for _,_,b in piv}; free=[i for i in range(k) if i not in pb]
    for v in product((0,1),repeat=len(free)):
        x=0
        for i,b in zip(free,v): x|=b<<i
        for m,c,b in piv:
            if (bin(m&x&~(1<<b)).count('1')+c)&1: x|=1<<b
        es=[ends(d,x>>i&1) for i,d in enumerate(cov)]
        par={}
        def f(a):
            while par.setdefault(a,a)!=a: a=par[a]
            return a
        for a,b in es: par[f(a)]=f(b)
        if len({f(a) for a,_ in es})==1: res.append((x,es))
    return res
def degrees(es):
    d={}
    for a,b in es: d[a]=d.get(a,0)+1; d[b]=d.get(b,0)+1
    return d
def rot(cov,n): return tuple(sorted((2*n-x-(2 if h else 1),n-y-(1 if h else 2),h) for x,y,h in cov))
if __name__=='__main__':
    n=int(sys.argv[1]); C=coverings(n)
    good=0; draw=0; simple=0; rc=0; rg=0; rd=0; two=0
    for c in C:
        r=choices(c,n); isr=rot(c,n)==tuple(sorted(c)); rc+=isr
        if r:
            good+=1; draw+=len(r); two+=len(r)>1
            simple+=sum(max(degrees(es).values())==2 or n==1 for _,es in r)
            if isr:
                rg+=1
                for _,es in r:
                    e={frozenset(q) for q in es}; f={frozenset((2*n-a,n-b) for a,b in q) for q in es}; rd+=e==f
    print(f"order {n}: coverings {len(C)}, with a motif {good}, drawings {draw} (coverings with more than one: {two}), without self-contact {simple}; "
          f"rotatable coverings {rc}, with a motif {rg}, rotatable drawings {rd}")
