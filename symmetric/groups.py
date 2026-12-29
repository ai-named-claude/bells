"""groups.py : which symmetries can an extent of pure Triples have (changes 1 3 5 7, all 5040 rows once, coming round)?
A symmetry is a map of rows  r -> g r f^e : rename the bells by g, and if e = 1 read the row from right to left (places 1..7 become 7..1). It carries changes to changes (1<->7, 3<->5 if e = 1).
On the closed line of 5040 rows it acts as a shift or as a turning round. All groups of such maps that pass the simple tests are listed, up to renaming:
  - a shift by s rows keeps odd and even as s says, and leaves no row in its place;
  - a turning round of the ring has two still points, both rows or both changes.
The facts behind turn_ok are checked by brute force when this file is run.
Bells and places 0..6. A map is (g, e), g a tuple: the bell x becomes g[x]."""
import itertools, sys
I=tuple(range(7)); F=tuple(6-i for i in range(7))
P={'1':(0,2,1,4,3,6,5),'3':(1,0,2,4,3,6,5),'5':(1,0,3,2,4,6,5),'7':(1,0,3,2,5,4,6)}; FL={'1':'7','7':'1','3':'5','5':'3','a':'a','b':'b'}
EVEN={'a':(1,0,2,3,4,6,5),'b':(0,2,1,3,5,4,6)}                      # a = 345, b = 147, two pairs each: only for single tries in fold.py, not part of the list below
TRIPLES=dict(P)
def mul(a,b): return tuple(a[x] for x in b)                       # first b, then a
def inv(a):
    r=[0]*7
    for i,x in enumerate(a): r[x]=i
    return tuple(r)
def sign(a): return sum(a[i]>a[j] for i in range(7) for j in range(i+1,7))%2
def typ(a):
    s=set(); t=[]
    for i in range(7):
        if i not in s:
            n=0
            while i not in s: s.add(i); i=a[i]; n+=1
            t.append(n)
    return tuple(sorted((x for x in t if x>1),reverse=True))
def act(m,r): g,e=m; r=mul(g,r); return mul(r,F) if e else r        # row r: r[place] = bell
def comp(m,n): return (mul(m[0],n[0]),m[1]^n[1])                    # first n, then m  (right multiplication by F commutes)
def power(m,k):
    r=(I,0)
    for _ in range(k): r=comp(m,r)
    return r
def order(m):
    k=1; x=m
    while x!=(I,0): x=comp(m,x); k+=1
    return k
ALL=[(g,e) for g in itertools.permutations(range(7)) for e in (0,1)]
def shift_ok(m):                                                  # the whole cyclic group of m acts as shifts; m is the shift by 5040/n times a unit
    n=order(m)
    if 5040%n: return False
    s=5040//n                                                     # s even for every n that occurs (n at most 14), so m keeps odd and even
    for k in range(1,n):
        g,e=power(m,k)
        if (sign(g)+e)%2!=(s*k)%2: return False
        if e and typ(g)==(2,2,2): return False                    # g r f = r for some r: a row left in its place
    return True
def turn_ok(m):                                                   # a turning round has exactly two still points on the ring of 5040 rows, both rows or both changes
    g,e=m
    if e: return False                                            # still rows: g must be like F, and then 48 rows stay, not two. Still changes: g r F = r p needs (p F)^2 = 1, but F p F is another change
    return typ(g)==(2,2,2)                                        # no still rows; still changes: g r = r p
def classes():
    G=[]; seen=set()
    for m in ALL:
        if not shift_ok(m): continue
        C=frozenset(power(m,k) for k in range(order(m)))
        key=(order(m),m[1],typ(m[0]))
        if key in seen: continue                                  # cyclic groups with the same type of generator are conjugate
        seen.add(key); G.append((key,m,C))
    return G
def groups():
    out=[]
    for key,m,C in sorted(classes()):
        out.append((key,None,m,None))
        n=order(m); inv_m=power(m,n-1); found={}
        for h in ALL:
            if h in C or not turn_ok(h): continue
            if comp(comp(h,m),h)!=inv_m: continue
            R=[comp(h,power(m,k)) for k in range(n)]
            if not all(turn_ok(x) for x in R): continue
            kinds=tuple(sorted(x[1] for x in R)); found.setdefault((sum(kinds),),[]).append(h)
        for k,hs in sorted(found.items()):                        # up to renaming by the normaliser of C: try to carry one to the other
            reps=[]
            for h in hs:
                D=frozenset(C)|frozenset(comp(h,x) for x in C)
                if any(D==E for _,E in reps): continue
                same=False
                for h2,E in reps:
                    for g in itertools.permutations(range(7)):
                        gi=inv(g)
                        if frozenset((mul(mul(g,a),gi),e) for a,e in E)==D: same=True; break
                    if same: break
                if not same: reps.append((h,D))
            for h,D in reps: out.append((key,k[0],m,h))
    return out
if __name__=='__main__':
    rows=list(itertools.permutations(range(7)))
    for g in rows:                                                # every map with e = 1 and order 2
        if mul(g,g)!=I: continue
        still=sum(act((g,1),r)==r for r in rows); assert still==(48 if typ(g)==(2,2,2) else 0)
        if not still: assert not any(act((g,1),r)==mul(r,P[c]) for r in rows for c in TRIPLES)
    L=groups()
    for (n,e,t),k,m,h in L:
        print('%2d %s, part end %-10s %s to learn: %d changes'%(n,'alternating' if e else 'equal parts' if n>1 else 'part       ',t or '-','| palindromic |' if h else '|             |',5040//n//(1 if h is None else 2)))
    print(len(L),'groups')
