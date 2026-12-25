"""rule_orders.py : rules of the form "the third of the bells in (i,j) goes back; if it is not in front, the next pair": all 1956 ordered lists of the six pairs of places 4 to 7, for a plane of each of the two classes. Which of them give a weak solution? At the end: the set of the first class read backwards fits too, it belongs to the other class."""
import itertools, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from double import plain, bob, ev, S, RL
def planes(L):
    L=[w for w in L.split()]; return lambda a,b: next(x for l in L if a in l and b in l for x in l if x not in (a,b))
PP=list(itertools.combinations((4,5,6,7),2))
for name,L in (("this one",'124 135 167 237 256 346 457'),("other class",'124 235 346 457 561 672 713')):
    th=planes(L); T={(a,b):th(a,b) for a in '1234567' for b in '1234567' if a!=b}; work=[]; n=0
    for k in range(1,7):
        for w in itertools.permutations(PP,k):
            n+=1; A=set(); ok=True
            for s in S:
                g=None
                for i,j in w:
                    t=T[s[i-1],s[j-1]]
                    if t in s[:3]: g=t; break
                if g is None: ok=False; break
                if s[1]==g: A.add(s)
            if not ok or len(A)!=840: continue
            for o in RL:
                a=[x for x in range(3) if o[x] in A]; b={x for x in range(3) if plain(o[x]) in A}
                if len(a)!=len(b) or not any({x if c=='p' else (x-1)%3 for x,c in zip(a,y)}==b for y in itertools.product('pb',repeat=len(a))): ok=False; break
            if ok: work.append((w,frozenset(A)))
    print(name,'lists tried',n,'work',len(work),'different sets',len({a for _,a in work}),'shortest',min((w for w,_ in work),key=len,default=None))
    if name=="this one": S13=work[0][1]
# kind 13 read backwards
def last(s): return s[0]+s[2]+s[1]+s[4]+s[3]+s[6]+s[5]
odd=str.maketrans('12','21'); B={last(s).translate(odd) for s in S13}; print('backwards: six each once',len({s[3:] for s in B}))
L2='124 235 346 457 561 672 713'
def fits(B):
    for o in RL:
        a=[x for x in range(3) if o[x] in B]; b={x for x in range(3) if plain(o[x]) in B}
        if len(a)!=len(b) or not any({x if c=='p' else (x-1)%3 for x,c in zip(a,y)}==b for y in itertools.product('pb',repeat=len(a))): return False
    return True
print('fits',fits(B))
