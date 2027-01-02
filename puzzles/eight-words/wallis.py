"""Wallis's second half (Virgo tibi as long short short long), cases 11 to 23, expanded as the letters say.
T=Tot t=tibi s=sunt d=dotes V=Virgo q=quot S=sidera c=caelo.  The places of the units named are filled in every order."""
import itertools
from collections import Counter,defaultdict
from tables import A,B
def perm_units(line,units):
    "line: string; units: substrings of it that change places among themselves"
    pos=sorted((line.index(u),u) for u in units)
    gaps=[];i=0
    for p,u in pos: gaps.append(line[i:p]); i=p+len(u)
    gaps.append(line[i:])
    for o in itertools.permutations(units):
        yield gaps[0]+''.join(u+g for u,g in zip(o,gaps[1:]))
def names(line,group):
    for o in itertools.permutations(group):
        m=dict(zip(group,o)); yield ''.join(m.get(c,c) for c in line)
n=['Ts','d','c']; o=['d','sq','c']; p=['d','c']; q=['Ts','d','S','c']; r=['S','c']
CASES={11:('VtTsdqSc',[n],36),12:('VtTsqdSc',[n],36),13:('VtTdsqSc',[o],36),14:('TsVtdqSc',[n],36),15:('TsVtqdSc',[n],36),16:('TsdVtqSc',[n],36),
17:('TdsVtqSc',[p],12),18:('TsdScVtq',[q],144),19:('TdsScVtq',[p,r],24),20:('TdcsSVtq',[p],12),21:('STdscVtq',[p,r],24),22:('STdcsVtq',[p],12),23:('SdTcsVtq',[p,r],24)}
def expand(line,groups):
    "first the swaps r (sidera with the word caelo of the base), then the naming of dotes and caelo"
    L=[line]
    for g in reversed(groups):
        L=[y for x in L for y in (perm_units(x,g) if g is not p else names(x,'dc'))]
    return [y for x in L for y in names(x,'Tsq')]
BESIDE={**CASES,23:('SdTcsVtq',[p,['S','d']],24)}      # the same, but in case 23 sidera changes places with the word beside it, which is dotes there and not caelo
def run(cases):
    seen=defaultdict(list)
    for k,(line,g,want) in cases.items():
        e=expand(line,g); bad=[x for x in e if x not in B]
        print(k,line,len(e),'Wallis',want,'different',len(set(e)),'not hexameters',len(bad),bad[:3])
        for x in set(e): seen[x].append(k)
    print('together',sum(c[2] for c in cases.values()),'different',len(seen),'of',len(B),'missing',len(set(B)-set(seen)))
    print('twice',Counter(tuple(v) for v in seen.values() if len(v)>1)); print('missing',sorted(set(B)-set(seen))[:40])
if __name__=='__main__':
    print('CASE 23 BY THE LETTER'); run(CASES); print('\nCASE 23 WITH THE WORD BESIDE SIDERA'); run(BESIDE)
