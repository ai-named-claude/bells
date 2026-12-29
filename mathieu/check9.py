"""check9.py FILE : rings a word of 1, 5 and 9 from rounds on nine bells, again and again until rounds comes back, and says what it is. Shares nothing with the search: a change is the place where one bell stays."""
import sys
def ring(w):
    row=list('123456789'); seen=set(); places=[]; stay=[0]*9; most=0
    for c in w:
        seen.add(''.join(row)); places.append(row.index('1')); k=int(c)-1; i=0
        while i<9:
            if i==k: stay[i]+=1; most=max(most,stay[i]); i+=1
            else: assert i+1!=k; row[i],row[i+1]=row[i+1],row[i]; stay[i]=stay[i+1]=0; i+=2
    return seen,''.join(row),most+1,places
def even(r): return sum(r[i]>r[j] for i in range(9) for j in range(i+1,9))%2==0
def main(f):
    w=open(f).read().strip(); assert set(w)<=set('159'); n=1; r=e=ring(w)[1]
    while r!='123456789': r=''.join(e[int(x)-1] for x in r); n+=1
    w*=n; n=len(w); seen,end,blows,places=ring(w)
    parts=max(k for k in range(1,200) if n%k==0 and w[:n//k]*k==w); hunt=all(places[i]==min(i%18,17-i%18) for i in range(n))
    print(n,'changes,',len(seen),'different rows, all in course',all(map(even,seen)),', ends',end,', most blows in one place',blows,', equal parts',parts,', bell 1 plain hunts throughout',hunt,'|',{k:w.count(k) for k in '159'},'| part end',ring(w[:n//parts])[1]); return w
if __name__=='__main__':
    for f in sys.argv[1:]: main(f)
