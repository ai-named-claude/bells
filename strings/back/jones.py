"""jones.py : the Jones polynomial of a traced drawing without its fingers, by the sum over all smoothings; a second method beside the Alexander polynomial in loop_check.py, with nothing in common but the reading of the line. As powers of A."""
import itertools, os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import trace as T; from same import read; from collections import defaultdict
def jones(line):
    c=[x for x in read(line) if x[0]!='e']; n=len(c); X={}
    for i,x in enumerate(c): X.setdefault(x[1],{'s':x[2]})[x[0]]=(i,(i+1)%n)     # arcs i (in), i+1 (out)
    # process crossing by crossing: state = pairing of open arcs ends -> laurent polynomial (dict)
    st={frozenset():{0:1}}; wr=0
    for d in X.values():
        (ui,uo),(oi,oo)=d['u'],d['o']; pos=d['s']=='+'; wr+=1 if pos else -1
        # counterclockwise from the incoming under strand
        a,b,e,f=(ui,oo,uo,oi) if pos else (ui,oi,uo,oo)
        # bracket: A <a b><e f> + A^-1 <a f><b e>  for X[a,b,e,f] ccw starting at the incoming under strand
        new=defaultdict(lambda:defaultdict(int))
        for m,p in st.items():
            for pairs,sh in ((((a,b),(e,f)),1),(((a,f),(b,e)),-1)):
                g={}
                for q in m:
                    x,y=tuple(q); g[x]=y; g[y]=x
                loops=0
                for x,y in pairs:
                    if x==y: loops+=1; continue
                    x2=g.pop(x,None); 
                    if x2 is not None: del g[x2]
                    if x2==y: loops+=1; continue
                    y2=g.pop(y,None)
                    if y2 is not None: del g[y2]
                    u=x if x2 is None else x2; v=y if y2 is None else y2
                    g[u]=v; g[v]=u
                key=frozenset(frozenset((x,y)) for x,y in g.items())
                poly=p
                for _ in range(loops):
                    z=defaultdict(int)
                    for k,v in poly.items(): z[k+2]-=v; z[k-2]-=v
                    poly=z
                for k,v in poly.items(): new[key][k+sh]+=v
        st={k:{a:b for a,b in v.items() if b} for k,v in new.items()}
    assert list(st)==[frozenset()], list(st)[:2]
    P=st[frozenset()]; s=(-1)**(wr%2)
    return {k-3*wr:v*s for k,v in sorted(P.items())}
PLAIN={2:-1,-2:-1}
# known knots: trefoil, figure eight, a plain loop with one twist
assert jones('o1+ u2+ o3+ u1+ o2+ u3+')=={-18:1,-10:-1,-6:-1,-2:-1} and jones('o1- u2- o3+ u4+ o2- u1- o4+ u3+')=={-10:-1,10:-1} and jones('o1+ u1+')==PLAIN
if __name__=='__main__':
    for key in sys.argv[1:]:
        L=[l for l in open(f'{os.path.dirname(os.path.abspath(__file__))}/drawn/{key}.txt').read().split('\n') if l.strip()]; p=T.parse(L[0]); ov=L[1].strip()
        for q in itertools.product('ab',repeat=ov.count('?')):
            it=iter(q); o=''.join(next(it) if x=='?' else x for x in ov); z=T.lines(p,o); J=jones(dict(z)[z[0][0]]); print(key,''.join(q),'PLAIN' if J==PLAIN else 'KNOT',J if J!=PLAIN else '')
