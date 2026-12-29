"""check.py COMPOSITION ... : rings the compositions row by row and checks what is said about them.  Needs nothing but Python and methods.txt beside it.

  python3 check.py 17640.txt 18000.txt

Checked: every method is what the rules ask for (below); each lead starts from the row that is written down; the end is rounds;
how often each of the 720 rows comes; that whole classes of the 147 are rung (Surprise, 4ths place Delight, 3rds place Delight, Treble Bob);
and for every method that each working bell rings each of the five place bells: all the work."""
import collections, os, sys
ROUNDS='123456'; HERE=os.path.dirname(os.path.abspath(__file__))
def ring(row,places):                                     # one change; x: everybody moves; 14: the bells in 1st and 4ths place stay
    out=list(row); i=1; places='' if places=='x' else places
    while i<=6:
        if str(i) in places: i+=1; continue
        assert i<6 and str(i+1) not in places,places
        out[i-1],out[i]=out[i],out[i-1]; i+=2
    return ''.join(out)
def lead(half,end): h=half.split('.'); assert len(h)==12; return h+h[-2::-1]+[end]
def odd(row): return sum(a>b for i,a in enumerate(row) for b in row[i+1:])%2
def methods():
    out={}
    for l in open(os.path.join(HERE,'methods.txt')):
        if l[0]=='#': continue
        name,kind,half,end,head=l.rstrip('\n').split(' | '); f=lead(half,end); rows=[ROUNDS]; heads=[]
        for k in range(5):
            for c in f: rows.append(ring(rows[-1],c))
            heads.append(rows[-1])
        assert len(f)==24 and heads[0]==head and head in ('135264','156342','164523','142635') and heads[4]==ROUNDS, name        # Plain Bob lead heads
        assert len(set(rows[:120]))==120,name                                                                            # the plain course is true
        assert [r.index('1')+1 for r in rows[:24]]==[1,2,1,2,3,4,3,4,5,6,5,6,6,5,6,5,4,3,4,3,2,1,2,1],name                # the treble dodges
        assert not any(rows[i][p]==rows[i+1][p]==rows[i+2][p] for i in range(118) for p in range(6)),name                 # never three blows in one place
        assert end in ('12','16') and all(len(c)<=2 for c in half.split('.')),name                                         # at least two pairs of bells change over
        assert all('5' not in c for c in half.split('.')[:11]),name                                                       # no 5ths but at the half lead
        assert all(odd(rows[i])!=odd(rows[i+2]) for i in range(24) if i%4<2),name                                             # each dodge: the treble comes to a place once in course, once out of course
        inner=[any(p in '2345' for p in half.split('.')[k]) for k in (3,7)]                                                # a place made inside when the treble goes from 2 to 3, 4 to 5
        assert kind==('Surprise' if all(inner) else 'Delight' if any(inner) else 'Treble Bob'),name
        out[name+' '+kind]=f
    assert len(out)==147==len({tuple(f) for f in out.values()}); return out
def group(f): return 'Surprise' if f[3]=='14' and f[7]=='36' else '4ths place Delight' if f[3]=='14' else '3rds place Delight' if f[7]=='36' else 'Treble Bob'
def main(path):
    M=methods(); part=[[x.strip() for x in l.split('|')] for l in open(path) if l[0]!='#']; calls=collections.Counter(l[3] for l in part if len(l)==4)
    row=ROUNDS; times=collections.Counter(); work=collections.defaultdict(set); plain=set(); parts=0; order=[]
    while parts==0 or row!=ROUNDS:
        for l in part:
            if parts==0: assert row==l[1],l
            f=M[l[2]]; order.append(l[2]); work[l[2]]|={(b,p) for p,b in enumerate(row) if b!='1'}
            if len(l)<4: plain.add(l[2])
            for c in f[:-1]+[{'-':'14','s':'1234'}[l[3]] if len(l)==4 else f[-1]]: times[row]+=1; row=ring(row,c)
        parts+=1; assert parts<9
    G=sorted({group(M[n]) for n in work}); assert set(work)=={n for n in M if group(M[n]) in G} and all(len(w)==25 for w in work.values())
    print(os.path.basename(path)+':',sum(times.values()),'changes in',parts,'equal parts of',len(part),'leads; calls in a part:',dict(calls))
    print('   rows:',len(times),'; so often each:',dict(sorted(collections.Counter(times.values()).items())))
    print('   all',len(work),'methods of',' + '.join(G)+', every one with all the work for every working bell;',sum(a!=b for a,b in zip(order,order[1:])),'changes of method; methods with a lead that ends without a call:',len(plain))
if __name__=='__main__':
    for path in sys.argv[1:]: main(path)
