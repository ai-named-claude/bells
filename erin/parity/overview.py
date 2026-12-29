"""overview.py FOLDER HASHFILES... : FOLDER has the .all files of walk.cpp (FREE=1, FRESH=1500); HASHFILES are what walk.cpp writes (d P, number of the kind, k, forced plains, forced bobs, symmetries); a kind that stands in several counts once.
Per relative: starting sets, how many of them led to an odd k without a forced course; and, over all files, kinds WITH a forced course of one call, how many of them odd."""
import sys,glob
from collections import defaultdict
W=defaultdict(dict)
for f in sys.argv[2:]:
    for l in open(f):
        w=l.split()
        if len(w)==7 and int(w[4])+int(w[5]): W[w[0]+' '+w[1]][w[2]]=int(w[3])%2
R=[]
for f in sorted(glob.glob(sys.argv[1]+'/*.all')):
    S=defaultdict(lambda:[0,0])
    for l in open(f): w=l.split(' ',2); t=l.rsplit(' ',2); S[t[2]][int(t[1][1:])%2]+=1; name=' '.join(w[:2])
    R.append((name,len(S),sum(bool(o) for e,o in S.values()),sum(map(sum,S.values())),sum(o for e,o in S.values()),len(W[name]),sum(W[name].values())))
def cls(r): return ('1. odd sets without a forced course: the rule is broken' if r[4] else '2. odd sets seen, each with a forced course: the rule was tested and held' if r[6] else '3. no odd set seen at all: the rule was not tested')
R.sort(key=lambda r:(cls(r),r[2]/r[1],-r[1])); last=None
print('Seven bells: sets drawn for 46 relatives. Counted as odd: the number of round blocks.\n')
for r in R:
    if cls(r)!=last: last=cls(r); print('\n'+last+' ('+str(sum(cls(x)==last for x in R))+')\n                    |  without a forced course           | with one\n relative           | starts with odd |    sets     odd   |    sets     odd')
    print(' %s   %5d %8d   %7d %7d   %7d %7d'%r)
