"""rule.py : the rule of three, checked with the 147 methods (methods.txt), and what it forbids.

In a composition of these methods in which every row comes equally often, each of these numbers of leads is a multiple of 3:
  front A: leads of methods with 36 as 1st or 2nd change     front B: with 36 as 2nd or 3rd change
  back  A: with 14 as 9th or 10th change                     back  B: with 14 as 10th or 11th change
(changes counted from the lead head; the second half of a lead is the mirror image of the first).

The proof is in README.md.  Checked here, for every method, every row to start from, and every way to put the bells in pairs:
the weights of the four rows of a lead with the treble in one place add up to 2 (modulo 3) if the method has the mark, and to 0 if not."""
import collections, itertools, os, sys
import check
M=check.methods()
def marks(f): return ('36' in f[0:2],'36' in f[1:3],'14' in f[8:10],'14' in f[9:11])
PARTNER={1:2,2:1,5:6,6:5}; PLACE=(1,2,5,6)                                      # the marks in the same order: treble in 1, 2, 5, 6
def ways(a,b,c,d): return [{frozenset((a,b)),frozenset((c,d))},{frozenset((a,c)),frozenset((b,d))},{frozenset((a,d)),frozenset((b,c))}]
def weights(row):
    """(x, the weight of the row for each of the three ways to put the four other bells in pairs)"""
    t=row.index('1')+1; x=row[PARTNER[t]-1]; places=[p for p in range(1,7) if p not in (t,PARTNER[t])]; W=ways(*places); four=sorted(set('23456')-{x})
    return x,[W.index({frozenset(row.index(b)+1 for b in two) for two in pair}) for pair in ways(*four)]
if __name__=='__main__':
    rows=[''.join(p) for p in itertools.permutations('123456')]; W={r:weights(r) for r in rows if r.index('1')+1 in PLACE}
    for t in PLACE:                                                               # an extent: for each partner x every weight equally often
        c=collections.Counter((W[r][0],k,w) for r in W if r[t-1]=='1' for k,w in enumerate(W[r][1])); assert len(c)==45 and set(c.values())=={8}
    after={c:{r:check.ring(r,c) for r in rows} for f in M.values() for c in f}; tests=0
    for name,f in M.items():
        for start in rows[:120]:
            r=start; at=collections.defaultdict(list)
            for c in f:
                if r in W: at[r.index('1')+1].append(W[r])
                r=after[c][r]
            for t,mark in zip(PLACE,marks(f)):
                a,b,c,d=at[t]; assert a[0]==b[0] and c[0]==d[0]                    # the same partner before and after
                for i in range(3):
                    for j in range(3): tests+=1; assert (a[1][i]+b[1][i]+c[1][j]+d[1][j])%3==2*mark,(name,start,t)
    print('the weights of a lead add up as they should:',tests,'cases, all',len(M),'methods from all 120 rows')
    for path in ('18000.txt','17640.txt'):
        L=[l.split('|')[2].strip() for l in open(os.path.join(check.HERE,path)) if l[0]!='#']; print(path,': leads in a part with the four marks',[sum(marks(M[n])[i] for n in L) for i in range(4)])
    short={'Surprise':'S','4ths place Delight':'4D','3rds place Delight':'3D','Treble Bob':'TB'}; cls={n:short[check.group(f)] for n,f in M.items()}
    number=lambda names: tuple(sum(marks(M[n])[i] for n in names) for i in range(4))
    for g in short.values(): print(g,':',list(cls.values()).count(g),'methods, with the four marks',number([n for n in M if cls[n]==g]))
    print('five equal parts, one lead of every method in a part and some to spare: do spare leads exist that make every number a multiple of 3?')
    for k in (4,3,2,1):
        for group in itertools.combinations(('S','4D','3D','TB'),k):
            names=[n for n in M if cls[n] in group]; must=number(names); kinds={tuple(M[n][:-1]):marks(M[n]) for n in names}; out=[]; n=-(-len(names)//6)        # two methods that differ in the lead end only are one kind
            while True:                                                           # an extent holds six leads for each part
                spare=6*n-len(names); ways_=collections.Counter({(0,must):1})
                for m in kinds.values():
                    new=collections.Counter()
                    for (j,s),c in ways_.items():
                        for q in range(spare-j+1): new[j+q,tuple((a+q*b)%3 for a,b in zip(s,m))]+=c
                    ways_=new
                good=sum(c for (j,s),c in ways_.items() if j==spare and not any(x%3 for x in s)); total=sum(c for (j,s),c in ways_.items() if j==spare)
                out.append(f'{720*n}: {good} of {total} choices of {spare} spare'); n+=1
                if good: break
            print('  ',' '.join(group),len(names),'methods',must,'|','; '.join(out))
