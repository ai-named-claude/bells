"""As three_places_third.py with "set", but a block may begin with odd rows as well: a six has six possible first rows, not three. The names are chosen so that 1234567 begins a six.
python3 three_places_either.py SOLVER SECONDS PLACES..."""
import sys, three_places_third as t
from itertools import permutations
sixes={}
for back in permutations(t.B,4):
    fr=[b for b in t.B if b not in back]
    hs=[f+back for f in permutations(fr) if t.par(f+back)==0]
    sixes[back]=hs+[t.last(h) for h in hs]; assert len(set(sixes[back]))==6
t.sixes=sixes;t.X={};t.n=0
for s,hs in sixes.items():
    for h in hs: t.n+=1;t.X[h]=t.n
t.succ={h:{7:t.ch(t.last(h),7),5:t.ch(t.last(h),5)} for h in t.X}
assert len(t.X)==5040
for w in sys.argv[3:]: t.run(tuple(map(int,w)),'set',sys.argv[1],float(sys.argv[2]),True)
