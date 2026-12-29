"""check.py FILE : rings a word of x, a (125T) and b (18ET) from rounds on twelve bells, again and again until rounds comes back, and says what it is. Shares nothing with the search: the changes are written down as pairs that swap."""
import sys
SWAP={'x':(0,2,4,6,8,10),'a':(2,5,7,9),'b':(1,3,5,8)}              # a: 34 67 89 0E ; b: 23 45 67 90
def ring(w):
    row=list('1234567890ET'); seen=set(); stay=[0]*12; most=0; places=[]
    for c in w:
        seen.add(''.join(row)); places.append(row.index('1'))
        old=row[:]
        for i in SWAP[c]: row[i],row[i+1]=row[i+1],row[i]
        for i in range(12): stay[i]=stay[i]+1 if row[i]==old[i] else 0
        most=max(most,max(stay))
    return seen,''.join(row),most+1,places
def main(f):
    w=open(f).read().strip(); assert set(w)<=set('xab'); n=1; r=e=end_of(w)
    while r!='1234567890ET': r=''.join(e['1234567890ET'.index(x)] for x in r); n+=1
    w*=n; seen,end,blows,places=ring(w)
    n=len(w); parts=max(k for k in range(1,200) if n%k==0 and w[:n//k]*k==w)
    hunt=all(places[i]==min(i%24,23-i%24) for i in range(n))
    print(n,'changes,',len(seen),'different rows, ends',end,', most blows in one place',blows,', equal parts',parts,', bell 1 plain hunts throughout',hunt,', every other change is x',set(w[0::2])=={'x'} and 'x' not in w[1::2],
          '|',{k:w.count(k) for k in 'xab'},'| part end',''.join(end_of(w[:n//parts])))
    return w
def end_of(w): return ring(w)[1]
if __name__=='__main__':
    for f in sys.argv[1:]: main(f)
