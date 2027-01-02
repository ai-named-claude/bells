"""How many solutions every date has (equal pieces are not told apart).   python3 stats.py FILE LINE"""
import sys
from functools import lru_cache
from collections import Counter
from check import parse, forms
def counter(field, kinds):
    """function(window, tuple of how many of each kind) -> Counter {used tuple: ways}"""
    at={q:i for i,q in enumerate(field)}; n=len(field); by=[[] for _ in field]
    for k,p in enumerate(kinds):
        for f in forms(parse(p)):
            for y,x in field:
                m=0
                for a,b in f:
                    i=at.get((y+a-f[0][0],x+b-f[0][1]))
                    if i is None: break
                    m|=1<<i
                else: by[(m&-m).bit_length()-1].append((m,k))
    @lru_cache(maxsize=None)
    def go(free,have):
        if not free: return {(0,)*len(kinds):1}
        c=(free&-free).bit_length()-1; r=Counter()
        for m,k in by[c]:
            if have[k] and not m&~free:
                for u,w in go(free&~m,have[:k]+(have[k]-1,)+have[k+1:]).items(): r[u[:k]+(u[k]+1,)+u[k+1:]]+=w
        return dict(r)
    return lambda w,have: go((1<<n)-1&~(1<<w),have)
def stats(line):
    title,abc,pieces,mon=[x.strip() for x in line.split('|')]; shape,kindsm=mon.split(); a,b,c=(int(x)-1 for x in abc.split())
    P=Counter(pieces.split()+['##/##/#','###/#.#']); canon={}; K=Counter()
    for p,n in P.items(): K[forms(parse(p))[0]]+=n
    shapes=sorted(K); kinds=['/'.join(''.join('#' if (y,x) in s else '.' for x in range(max(x for y,x in s)+1)) for y in range(max(y for y,x in s)+1)) for s in shapes]; have=tuple(K[s] for s in shapes)
    days,months,years=parse(title),parse(shape),parse('###/###'); label=[0]*31; label[a],label[b],label[c]=31,30,29; rest=iter(range(1,29)); label=[x or next(rest) for x in label]
    Y,M,D=counter(years,kinds),counter(months,kinds),counter(days,kinds); sub=lambda h,u:tuple(x-y for x,y in zip(h,u)); out={}
    for y in (0,1):
        for m in range(12):
            left=Counter()
            for u,w in Y(y,have).items():
                for v,z in M(m,sub(have,u)).items(): left[sub(sub(have,u),v)]+=w*z
            for d in range(31): out[y,m,label[d]]=sum(n*D(d,l).get(l,0) for l,n in left.items())
    return out,kindsm,kinds,have
if __name__=='__main__':
    L=[l for l in open(sys.argv[1]) if l.strip()]
    for i in ([int(sys.argv[2])] if len(sys.argv)>2 else range(len(L))):
        out,km,kinds,have=stats(L[i]); real=[n for (y,m,d),n in out.items() if d<=(31 if km[m]=='L' else 30 if km[m]=='T' else 29 if y else 28)]; wrong=sum(n>0 for (y,m,d),n in out.items())-len([1 for n in real if n])
        print(i,'pieces',sum(have),'kinds',len(kinds),'dates',len(real),'unsolvable',real.count(0),'impossible dates that open',wrong,'| solutions: least',min(real),'median',sorted(real)[len(real)//2],'most',max(real),'total',sum(real),'| one solution only:',real.count(1))
