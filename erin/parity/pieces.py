"""pieces.py : into how many separate pieces do the calls divide the 2520 starts of a relative? And in small pieces: ALL balanced legal choices in one piece, with n = starts chosen and k = round blocks.
Input: lines "d P" on standard input. For pieces of at most 40 starts: which pairs (n, k mod 2) occur without a forced pure course, and which with one."""
import sys
from collections import Counter,defaultdict
from itertools import permutations
from check_odd import EV,mul,inv
def piece(P,B):
    q=[tuple(range(7))]; seen={q[0]}
    for x in q:
        for c in (P,B):
            y=mul(x,c)
            if y not in seen: seen.add(y); q.append(y)
    return q
def choices(d,P,B,R):
    ix={r:i for i,r in enumerate(R)}; n=len(R); pl=[ix[mul(r,P)] for r in R]; bo=[ix[mul(r,B)] for r in R]
    # joints: sources r, r', r'' share their followers. Sources of a follower y: the two starts that lead to it by plain and by bob, and so on round the ring
    J=[]; left=set(range(n)); inP={y:x for x,y in enumerate(pl)}; inB={y:x for x,y in enumerate(bo)}
    while left:
        x=min(left); ring=[]; y=x
        while y not in ring: ring.append(y); y=inP[bo[y]]      # y goes plain to where the one before goes by bob
        assert len(ring)==3; left-=set(ring); J.append((ring,[pl[z] for z in ring]))
    # legal patterns of a joint
    pat=[]
    for s,t in J:
        L=[]
        for a in range(8):
            for b in range(8):
                S=[s[i] for i in range(3) if a>>i&1]; T=[t[i] for i in range(3) if b>>i&1]
                if len(S)!=len(T): continue
                W=[]
                def rec(i,got,ch):
                    if i==len(S): W.append(dict(ch)); return
                    for c,y in (('p',pl[S[i]]),('b',bo[S[i]])):
                        if y in T and y not in got: rec(i+1,got|{y},ch+[(S[i],(c,y))])
                rec(0,frozenset(),[])
                if W: L.append((frozenset(S),frozenset(T),W))
        pat.append((frozenset(s),frozenset(t),L))
    out=[]
    def go(j,on,off,ways):
        if j==len(pat): out.append((on,ways)); return
        s,t,L=pat[j]
        for S,T,W in L:
            yes=S|T; no=(s-S)|(t-T)
            if yes&no or yes&off or no&on: continue
            go(j+1,on|yes,off|no,ways+[W])
    go(0,frozenset(),frozenset(),[]); return out,pl,bo
def judge(on,ways,pl,bo):
    to={}; forced={}
    for W in ways:
        to.update(W[0])
        if len(W)==1: forced.update({x:c for x,(c,y) in W[0].items()})
    left=set(on); k=0
    while left:
        k+=1; x=next(iter(left))
        while x in left: left.remove(x); x=to[x][1]
    pure=False
    for f,c in ((pl,'p'),(bo,'b')):
        for x in on:
            y=x; ok=True
            while ok:
                ok=y in on and forced.get(y)==c; y=f[y]
                if y==x: break
            pure|=ok
    return k,pure
if __name__=='__main__':
    for l in sys.stdin:
        d,P=(tuple(int(c)-1 for c in x) for x in l.split()[:2]); B=mul(inv(d),P); R=piece(P,B); print(l.strip(),'| starts in a piece',len(R),'pieces',2520//len(R),end='')
        if len(R)<=40:
            out,pl,bo=choices(d,P,B,R); T=Counter(); 
            for on,ways in out: k,pure=judge(on,ways,pl,bo); T[pure,len(on),k%2]+=1
            print(' | choices',len(out)); print('    free of forced pure courses, (n, k mod 2): number',{(n,k):c for (p,n,k),c in sorted(T.items()) if not p}); print('    with one',{(n,k):c for (p,n,k),c in sorted(T.items()) if p})
        else: print()
