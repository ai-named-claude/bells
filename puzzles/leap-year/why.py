import sys
from stats import *
L=[l for l in open(sys.argv[1]) if l.strip()]; line=L[int(sys.argv[2])]
title,abc,pieces,mon=[x.strip() for x in line.split('|')]; shape,km=mon.split(); a,b,c=(int(x)-1 for x in abc.split())
P=Counter(pieces.split()+['##/##/#','###/#.#']); K=Counter()
for p,n in P.items(): K[forms(parse(p))[0]]+=n
shapes=sorted(K); kinds=['/'.join(''.join('#' if (y,x) in s else '.' for x in range(max(x for y,x in s)+1)) for y in range(max(y for y,x in s)+1)) for s in shapes]; have=tuple(K[s] for s in shapes)
days,months,years=parse(title),parse(shape),parse('###/###'); label=[0]*31; label[a],label[b],label[c]=31,30,29; rest=iter(range(1,29)); label=[x or next(rest) for x in label]
Y,M,D=counter(years,kinds),counter(months,kinds),counter(days,kinds); sub=lambda h,u:tuple(x-y for x,y in zip(h,u)); show=lambda u:' + '.join(f'{n}x{k}' if n>1 else k for n,k in zip(u,kinds) if n)
print(len(kinds),show(have)); allK={}
for y in (0,1):
    for u,w in Y(y,have).items():
        print('YEAR','leap' if y else 'ordinary','uses',show(u))
        for m in range(12):
            for v,z in M(m,sub(have,u)).items():
                l=sub(sub(have,u),v); ds=sorted(label[d] for d in range(31) if D(d,l).get(l,0)); allK.setdefault((y,v),[ds,l,{}])[2][m]=z
for (y,v),(ds,l,ms) in sorted(allK.items()):
    miss=sorted(set(range(1,32))-set(ds)); print('leap' if y else 'ord ','months:',show(v),'| windows',' '.join(f'{m}{km[m]}x{z}' for m,z in ms.items()),'| days: all but',miss if len(miss)<31 else 'ALL (none)')
