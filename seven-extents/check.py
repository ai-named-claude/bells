"""check.py FILE ... : rings the compositions row by row and checks what is said about them.  Needs nothing but Python and methods.txt beside it.

  python3 check.py *of*.txt

Checked: every method is what the rules ask for (below); each lead starts from the row that is written down; each block ends in rounds.
A file with several extents: every extent has each of the 720 rows exactly once.  A file with one block: how often each row comes.  Then the methods are counted, and the calls.
Two methods that differ in nothing but the lead end (12 or 16) are the same thing under a call: such a method counts only if it has a lead that ends without a call."""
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
CALL={'-':'14','s':'1234'}
def main(path):
    M=methods(); twin=collections.Counter(tuple(f[:-1]) for f in M.values()); blocks=[[]]
    for l in open(path):
        if l.startswith('# extent'): blocks.append([])
        elif l[0].isdigit() or l[0]==' ' and l.strip(): blocks[-1].append([x.strip() for x in l.split('|')])
    blocks=[b for b in blocks if b]; seen=set(); each=[]; calls=collections.Counter(); total=0; twice=0; never=set()
    for b in blocks:
        row=ROUNDS; times=collections.Counter(); here=set(); called=set()
        for i,l in enumerate(b):
            assert int(l[0])==i+1 and row==l[1],l; f=M[l[2]]; (called if len(l)==4 and twin[tuple(f[:-1])]==2 else here).add(l[2]); twice+=i>0 and b[i-1][2]==l[2]; end=f[-1]
            if len(l)==4: end=CALL.get(l[3],l[3]); assert end[0]=='1'; calls[end]+=1
            for c in f[:-1]+[end]: times[row]+=1; row=ring(row,c)
        assert row==ROUNDS,row; assert len(times)==720; often=sorted(collections.Counter(times.values()).items()); total+=sum(times.values()); each.append(len(here)); seen|=here; never|=called
        if len(blocks)>1: assert often==[(1,720)],often
    print(os.path.basename(path)+':',total,'changes in',len(blocks),'extents, each with all 720 rows once' if len(blocks)>1 else f'block; every row {often[0][0]} times' if len(often)==1 else f'block {often}')
    print('   methods in each:',*each,'| different methods',len(seen),'of 147:',', '.join(f'{sum(group(M[n])==g for n in seen)} of {sum(group(f)==g for f in M.values())} {g}' for g in ('Surprise','4ths place Delight','3rds place Delight','Treble Bob')))
    print('   calls:',', '.join(f'{v} x {k}' for k,v in sorted(calls.items())),'| a method follows itself',twice,'times'+(' | not counted, because it is called at every lead: '+', '.join(sorted(never-seen)) if never-seen else ''))
if __name__=='__main__':
    for path in sys.argv[1:]: main(path)
