"""pick.py PROBLEMS FOLDER SETS... : one set for every different table of every problem, as input for fill.cpp, a file per problem. SETS: lines of walk.cpp (ALL=)."""
import sys
from collections import Counter
from multiprocessing import get_context
from check_odd import num
from tables import finger
def places(d):
    d=[int(c)-1 for c in d]; fix=[i for i in range(7) if d[i]==i]; assert len(fix)==4,'d is no 3-cycle'; return tuple(fix)+tuple(i for i in range(7) if d[i]!=i)
def one(l):
    w=l.split(); G=places(w[0]); R=[tuple(num[int(x)][i] for i in G) for x in w[2:842]]; assert len(R)==840; return finger(R)
if __name__=='__main__':
    seen={}; T={}
    for b in open(sys.argv[1]).read().split('problem ')[1:]: T[tuple(b.split()[:2])]='problem '+b.rstrip()
    L=[l for p in sys.argv[3:] for l in open(p)]
    with get_context('fork').Pool(28) as pool: F=pool.map(one,L,chunksize=60)
    for l,f in zip(L,F): seen.setdefault(tuple(l.split()[:2]),{}).setdefault(f,l)
    for k,t in seen.items():      # one input file per problem, named d.P, in the folder argv[2]
        with open(sys.argv[2]+'/'+'.'.join(k),'w') as o: print(T[k],file=o); [print('TABLE',*l.split()[2:842],file=o) for l in t.values()]
    print('sets',len(L),'problems',len(seen),'tables',sum(map(len,seen.values())))
