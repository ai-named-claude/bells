"""families.py FILES of walk.cpp (ALL=): are sets free of pure courses odd, counted by the starting set that they were walked from? Line = d P, 840 starts, k<number>, s<thread>.<start>."""
import sys
from collections import defaultdict
for f in sys.argv[1:]:
    S=defaultdict(lambda:[0,0]); name=None
    for l in open(f):
        w=l.split(); assert len(w)==844 and w[842][0]=='k' and w[843][0]=='s',f; name=' '.join(w[:2]); S[w[843]][int(w[842][1:])%2]+=1
    print(name,'| starting sets',len(S),'only even',sum(not o for e,o in S.values()),'only odd',sum(not e for e,o in S.values()),'both',sum(bool(e and o) for e,o in S.values()),'| sets',sum(e+o for e,o in S.values()),'odd',sum(o for e,o in S.values()))
