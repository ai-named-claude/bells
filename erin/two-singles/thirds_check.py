"""thirds_check.py STARTS V : checks one choice of 840 starts for two ordinary singles, from the rows. u = 1234567 and u' = 2143567 are entered from the singles, V and V' lead into them.
Every even row in one six, balance and a legal pairing at every joint, the ends at the singles left out. Prints the pieces that no Q-set can join, the joints, and the bells in thirds at both singles."""
import sys, itertools
from collections import Counter, defaultdict
P=lambda s: s[2]+s[0]+s[4]+s[1]+s[6]+s[3]+s[5]
B=lambda s: s[2]+s[0]+s[4]+s[1]+s[3]+s[5]+s[6]
def ring(r,places):
    r=list(r)
    i=0
    while i<7:
        if str(i+1) in places: i+=1
        else: r[i],r[i+1]=r[i+1],r[i]; i+=2
    return ''.join(r)
def six(s):
    out=[s]
    for p in '31313': out.append(ring(out[-1],p))
    return out                                               # six rows, the last one stands before the call
assert ring(six('1234567')[-1],'7')==P('1234567') and ring(six('1234567')[-1],'5')==B('1234567')
def check(S,v):
    X=lambda u: u[1]+u[0]+u[3]+u[2]+u[4:]; u,uu='1234567','2143567'
    end=six(v)[-1]; vv=next(s for s in S|{x for x in map(''.join,itertools.permutations('1234567'))} if six(s)[-1]==X(end)) ; assert {u,uu,v,vv}<=S,'ends missing'
    rows=Counter(r for s in S for r in six(s)[::2]); assert len(S)==840 and len(rows)==2520 and set(rows.values())=={1},'rows'
    src=S-{v,vv}; tgt=S-{u,uu}; J=defaultdict(lambda:[[],[]])
    key=lambda t: (t[:4],frozenset(t[4:]))
    for s in src: J[key(P(s))][0].append(s)
    for t in tgt: J[key(t)][1].append(t)
    par={s:s for s in S}
    def f(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    q=0
    for k,(a,b) in J.items():
        assert len(a)==len(b),('balance',k); W=[]
        for c in itertools.product('PB',repeat=len(a)):
            to=[P(s) if x=='P' else B(s) for x,s in zip(c,a)]
            if set(to)==set(b): W.append(to)
        assert W,('no legal pairing',k); q+=len(W)>1
        for to in W:
            for s,t in zip(a,to): par[f(s)]=f(t)
    par[f(v)]=f(u); par[f(vv)]=f(u); par[f(uu)]=f(u)
    n=Counter(f(s) for s in S); return vv,q,sorted(n.values(),reverse=True),n[f(u)]
if __name__=='__main__':
    for l in open(sys.argv[1]):
        S=set(l.split()); vv,q,c,main=check(S,sys.argv[2]); e=six(sys.argv[2])[-1]
        print('V\'',vv,'| rows before the single, and after it',e,ring(e,'567'),'| Q-sets',q,'| pieces that nothing joins',len(c),'sizes',dict(Counter(c)),'| with the singles',main)
