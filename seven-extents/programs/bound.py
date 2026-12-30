"""bound.py DIR CLASSES CALLS E WORKERS RESULT : a firm upper limit from the weights in RESULT (weigh.py), also when weigh.py ran out of time.
Asks every extent of the complete list whether it can have methods with a higher sum of weights than the highest known, until none can.  With V the highest, E extents hold at most (E V + sum of (1000-w(g))) / 1000 methods."""
import sys, collections, time, random, multiprocessing as mp
D,C,calls,E,WORK,RES=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]; sys.argv=['weigh.py',D,C,calls,str(E),str(WORK),'1','/dev/null']; import weigh as Y; T0=time.time()
w=collections.defaultdict(int)
for l in open(RES):
    if l.startswith('weights'): w.update({int(a):int(b) for a,b in (x.split(':') for x in l.split()[1:] if ':' in x)})
W={g:w[g] for g in range(147)}; REST=sum(1000-W[g] for g in Y.MINE); V=0
for l in open(RES):
    if l.startswith('block'): b=[(int(a),tuple(map(int,h)),c) for a,h,c in (x.split(',') for x in l.split()[1:])]; V=max(V,sum(W[g] for g in Y.counts(b)))
def job(a): i,more=a; return i,Y.ask(Y.X[i],W,more,600)
if __name__=='__main__':
    lim=[(Y.limit(c,W),i) for i,c in enumerate(Y.CNT)]; rnd=random.Random(1); rnd.shuffle(lim); lim.sort(key=lambda x:-x[0]//200); left=[(l,i) for l,i in lim if l>V]; print('begin',V,'extents to ask',len(left),'of',len(lim),flush=True); n=0; late=time.time()
    with mp.Pool(WORK) as p:
        while left:
            now=left[:40*WORK]; left=left[40*WORK:]
            for i,r in p.imap_unordered(job,[(i,V) for _,i in now],chunksize=2):
                assert r!='time',i
                if r: V=max(V,sum(W[g] for g in r[1]))
            n+=len(now); left=[(l,i) for l,i in left if l>V]
            if time.time()-late>20: late=time.time(); print(f'{time.time()-T0:.0f} s asked {n}, left {len(left)}, highest {V}, limit would be {(E*V+REST)/1000:.3f}',flush=True)
    print(f'{time.time()-T0:.0f} s FIRM: at most {(E*V+REST)//1000} methods ({(E*V+REST)/1000:.3f}), highest {V}')
