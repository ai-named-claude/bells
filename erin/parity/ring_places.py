"""ring_places.py FILE : rings an extent from place notation, change by change. FILE: line 1 "Q = 1.3.1.3.1.12347", line 2 "S = 3.1.3.1.3.7", line 3 the letters. Counts all rows, odd and even."""
import sys
L=open(sys.argv[1]).read().split('\n'); W={}
for l in L[:2]: k,v=l.split(' = '); W[k]=v.split('.')
row='1234567'; seen=[row]; far=0
for k in L[2].strip():
    for p in W[k]:
        r=list(row); i=0
        while i<7:
            if str(i+1) in p: i+=1
            else: assert i<6 and str(i+2) not in p,p; r[i],r[i+1]=r[i+1],r[i]; i+=2
        far=max(far,max(abs(r.index(b)-row.index(b)) for b in row)); row=''.join(r); seen.append(row)
print('changes',len(seen)-1,'| different rows',len(set(seen[1:])),'| ends at',seen[-1],'| a bell moves at most',far,'place |',{k:L[2].count(k) for k in W},'| TRUE EXTENT' if len(set(seen[1:]))==5040==len(seen)-1 and seen[-1]=='1234567' else '| NOT TRUE')
