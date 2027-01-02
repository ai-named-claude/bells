"""Wallis's first half (tibi short short), cases 1 to 10.  Where his letters can be read in two ways, both are tried."""
import itertools
from collections import Counter,defaultdict
from tables import A
from wallis import perm_units,names
def sw(x,u,v):
    "units u and v change places"
    L=list(perm_units(x,[u,v])); return [y for y in L if y!=x][0]
def both(line,ops,order):
    L=[line]
    for k in order:
        u,v=ops[k]; L=L+[sw(x,u,v) for x in L]
    return L
def case(n,alt=0):
    c=('Tt','S'); d=('Tt','V'); f=('Tt','d')
    if n==1: L=both('TtsdVqSc',{'c':c},'c'); b=1
    if n==2: L=both('TtsdqVSc',{'c':c,'d':d},'cd' if alt else 'dc'); b=1
    if n==3:
        L=[]
        for x in perm_units('TtsqdVSc',['Tt','sq','d','V','c']):
            if x.index('S')<7 and x[x.index('S')+1:]=='Tt': continue      # tot tibi not in the place of caelo
            L+= [x,sw(x,'Tt','S')]
        b=0
    if n==4: L=both('TtdsVqSc',{'c':c,'f':f},'cf' if alt else 'fc'); b=1
    if n==5:
        L=[]
        for x in perm_units('TsdqVtSc',['Ts','d','V','c']):
            L.append(x)
            if 'Tst' in x: L.append(sw(x,'st','S'))
        b=0
    if n in(6,7):
        base={6:'TsqdtVSc',7:'TsqdVtSc'}[n]; L=[base]
        for u in('Ts','sq'):
            for v in 'dVc':
                x=sw(base,u,v); L.append(x)
                i=x.index('t')
                if x[i-2:i]==u: L.append(sw(x,x[i-1:i+1],'S'))
        b=1
    if n==8: L=['TdtsVqSc']; b=1
    if n==9: L=[x for x in perm_units('TdtsqVSc',['d','sq','V','c']) if not x.startswith('Tsq')]; b=0
    if n==10:
        L=both('TdsVqtSc',{'l':('qt','S'),'m':('V','qt')},'lm' if alt else 'ml'); b=1
    out=[]
    for x in L:
        for y in (names(x,'dVc') if b else [x]): out+=list(names(y,'Tsq'))
    return out
WANT={1:72,2:144,3:1152,4:144,5:180,6:324,7:324,8:36,9:108,10:144}
if __name__=='__main__':
    best=None
    for alts in itertools.product((0,1),repeat=3):
        alt=dict(zip((2,4,10),alts)); seen=defaultdict(list); rep=[]
        for n in WANT:
            e=case(n,alt.get(n,0)); 
            if alts==(0,0,0): print(n,len(e),'Wallis',WANT[n],'different',len(set(e)),'not hexameters',sum(x not in A for x in e))
            for x in e: seen[x].append(n)
        good=set(seen)&set(A)
        tw=Counter(tuple(v) for v in seen.values() if len(v)>1)
        print(alts,'written',sum(map(len,seen.values())),'different',len(good),'of',len(A),'missing',len(set(A)-good),'more than once',sum(tw.values()),dict(tw))
        if best is None or len(good)>best[0]: best=(len(good),alts,set(A)-good)
    print(best[0],best[1]); m=sorted(best[2])
    # the missing ones with the names of tot, sunt, quot and of dotes, Virgo, caelo rubbed out
    pat=Counter(''.join({'T':'1','s':'1','q':'1','d':'2','V':'2','c':'2'}.get(c,c) for c in x) for x in m); print(len(m),pat)
