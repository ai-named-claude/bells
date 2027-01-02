"""The square tray: 7 x 7, three fields, ten pieces.  Counts, in its own way, the solutions of every date, possible or not."""
from functools import lru_cache
from collections import Counter
from check import parse, forms
TRAY="""
+1 /4 +2 Nov Dec Jan Feb
+3 /400 /100 Jun Jul Aug Oct
1 2 3 4 5 Mar May
6 7 8 9 10 Apr Sep
11 12 31 13 14 15 16
17 18 19 20 21 29 30
22 23 24 25 26 27 28
""".split('\n')[1:-1]
TRAY=[r.split() for r in TRAY]; WHERE={n:(y,x) for y,r in enumerate(TRAY) for x,n in enumerate(r)}; assert len(WHERE)==49
MON='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(); YEAR=['+1','+2','+3','/100','/4','/400']; LEN=[31,28,31,30,31,30,31,31,30,31,30,31]
PIECES=['###','###','##/#','##/##','##/##','###/##','###/##','###/#.#','####/##.#','###/..##/..#/..#']
FIELD={'year':YEAR,'month':MON,'day':[str(d) for d in range(1,32)]}
def leap(k): return k in ('/4','/400')
def kind(y): return ('/400' if y%400==0 else '/100' if y%100==0 else '/4') if y%4==0 else f'+{y%4}'
KINDS=sorted(set(PIECES),key=PIECES.index); HAVE=tuple(PIECES.count(k) for k in KINDS)
def field(name):
    cells=[WHERE[n] for n in FIELD[name]]; at={c:i for i,c in enumerate(cells)}; cover=[[] for _ in cells]
    for k,p in enumerate(KINDS):
        for f in forms(parse(p)):
            for dy in range(7):
                for dx in range(7):
                    m=[at.get((y+dy,x+dx)) for y,x in f]
                    if None not in m:
                        b=sum(1<<i for i in m)
                        for i in m: cover[i].append((b,k))
    near=[[j for j,d in enumerate(cells) if abs(c[0]-d[0])+abs(c[1]-d[1])==1] for c in cells]
    @lru_cache(maxsize=None)
    def go(free,have):                     # {what was used: number of ways}; takes the free square with the fewest free neighbours first
        if not free: return {(0,)*len(KINDS):1}
        c=min((i for i in range(len(cells)) if free>>i&1),key=lambda i:(sum(free>>j&1 for j in near[i]),i)); out=Counter()
        for b,k in cover[c]:
            if have[k] and not b&~free:
                for u,n in go(free&~b,tuple(h-(i==k) for i,h in enumerate(have))).items(): out[tuple(v+(i==k) for i,v in enumerate(u))]+=n
        return dict(out)
    return lambda name_,have: go(sum(1<<i for i,n in enumerate(FIELD[name]) if n!=name_),have)
Y,M,D=field('year'),field('month'),field('day'); sub=lambda a,b:tuple(x-y for x,y in zip(a,b))
def count(y,m,d):
    return sum(a*b*D(str(d),sub(sub(HAVE,u),v)).get(sub(sub(HAVE,u),v),0) for u,a in Y(y,HAVE).items() for v,b in M(MON[m-1],sub(HAVE,u)).items())
if __name__=='__main__':
    T={(y,m,d):count(y,m,d) for y in YEAR for m in range(1,13) for d in range(1,32)}; exists=lambda y,m,d: d<=LEN[m-1]+(m==2 and leap(y))
    assert all((n>0)==exists(*k) for k,n in T.items()); print('all',len(T),'questions right:',sum(n>0 for n in T.values()),'dates open,',sum(n==0 for n in T.values()),'closed')
    for y in YEAR[1:4]: assert all(T[y,m,d]==T['+1',m,d] for m in range(1,13) for d in range(1,32))
    assert all(T['/4',m,d]==T['/400',m,d] for m in range(1,13) for d in range(1,32))
    for y in ('+1','/4'):
        R=[(T[y,m,d],d,MON[m-1]) for m in range(1,13) for d in range(1,32) if exists(y,m,d)]; print(y,'dates',len(R),'solutions',sum(r[0] for r in R),'fewest',sorted(R)[:12],'most',sorted(R)[-4:])
        print('   February',[T[y,2,d] for d in range(1,32)]); print('   29th',[T[y,m,29] for m in range(1,13)],'30th',[T[y,m,30] for m in range(1,13)],'31st',[T[y,m,31] for m in range(1,13)])
        for m in range(1,13): print('  ',MON[m-1],sum(T[y,m,d] for d in range(1,32)),end='')
        print()
