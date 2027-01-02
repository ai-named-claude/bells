"""Wallis's i = 9, word for word.  'Dotes, virgo, caelo may each of them change with tot sunt ... as at g, and 1/4 of that quadruple, as at h
(when tot sunt, or sunt quot, comes next before tibi, then will quot tibi change with sidera) ... and again each of them with sunt quot.'"""
from tables import A
from wallis import names
from wallis1 import sw,case,WANT
from collections import defaultdict,Counter
def nine(base):
    fam=[('as it stands',base)]
    for u in('Ts','sq'):
        for v in 'dVc':
            x=sw(base,u,v); fam.append((f'{u}<->{v}',x))
            i=x.index('t')
            if x[i-2:i]==u: fam.append((f'{u}<->{v}, then {x[i-1]}t<->S',sw(x,x[i-1:i+1],'S')))
    return fam
T={}
for n,b in((6,'TsqdtVSc'),(7,'TsqdVtSc')):
    F=nine(b); print('case',n,b); S=set()
    for name,x in F:
        e={z for y in names(x,'dVc') for z in names(y,'Tsq')}
        print('  ',name.ljust(26),x,len(e),'true' if e<=set(A) else 'FALSE','new' if not e&S else 'seen'); S|=e
    print('   together',len(S),'= 36 *',len(S)//36)
types={n:set(case(n)) for n in WANT}
U=set().union(*types.values())
print('types all true:',all(t<=set(A) for t in types.values()),' sizes',{n:len(t) for n,t in types.items()})
for a in types:
    for b in types:
        if a<b and types[a]&types[b]: print('  common to',a,'and',b,':',len(types[a]&types[b]))
rub=lambda x:''.join({'T':'a','s':'a','q':'a','d':'b','V':'b','c':'b'}.get(c,c) for c in x)
print('pattern abbaSatb (Knuth: missed by Wallis) is in types',[n for n in types if any(rub(x)=='abbaSatb' for x in types[n])])
miss=set(A)-U; print('missing',len(miss),' all with tibi right behind dotes, Virgo or caelo and in the fifth foot:',all(x[x.index('t')-1] in 'dVc' and A[x][1]=='t' for x in miss),' lines of that kind in all',sum(x[x.index('t')-1] in 'dVc' and A[x][1]=='t' for x in A))
