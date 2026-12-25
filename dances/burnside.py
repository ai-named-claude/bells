"""The same numbers without listing: Burnside's lemma, for n pairs and exactly c colours, colours without names.   python3 burnside.py [MOST PAIRS]"""
import sys
from math import gcd, factorial
from collections import Counter
def group(n, D):
    k = len(D); N = n*k//gcd(n, k); own = lambda i, j: 2*(i % n) if D[(j-i) % k] else 2*(j % n)+1; out = set()
    for t in range(8):
        for a in range(N):
            for b in range(N):
                p = {}; ok = True
                for i in range(N):
                    for j in range(N):
                        x, y = (-i if t & 1 else i), (-j if t & 2 else j)
                        if t & 4: x, y = y, x
                        o, q = own(i, j), own(x+a, y+b)
                        if p.setdefault(o, q) != q: ok = False; break
                    if not ok: break
                if ok: out.add(tuple(p[i] for i in range(2*n)))
    return out
def cycles(p):
    seen, c = set(), Counter()
    for i in range(len(p)):
        l = 0
        while i not in seen: seen.add(i); i = p[i]; l += 1
        if l: c[l] += 1
    return c
def kinds(m, most=None):                                              # cycle types of the permutations of m colours, with their numbers
    def parts(m, most):
        if m == 0: yield (); return
        for a in range(min(m, most), 0, -1):
            for r in parts(m-a, a): yield (a,)+r
    for p in parts(m, m):
        z = 1
        for l, k in Counter(p).items(): z *= l**k*factorial(k)
        yield Counter(p), factorial(m)//z
def atmost(n, D, top):
    G = Counter(tuple(sorted(cycles(p).items())) for p in group(n, D)); size = sum(G.values()); out = []
    for m in range(1, top+1):
        s = 0
        for q, many in kinds(m):
            for c, k in G.items():
                f = 1
                for l, e in c: f *= sum(d*q[d] for d in q if l % d == 0)**e
                s += many*k*f
        assert s % (size*factorial(m)) == 0; out.append(s//(size*factorial(m)))
    return out
if __name__ == '__main__':
    for D, t in (((1, 0), 'ordinary dance (over, under)'), ((1, 0, 0), 'new dance (over, under, under)')):
        print(t)
        for n in range(1, (int(sys.argv[1]) if len(sys.argv) > 1 else 8)+1):
            a = atmost(n, D, min(2*n, 8)); e = [y-x for x, y in zip([0]+a, a)]
            if D == (1, 0, 0) and n % 3 == 0 and n < 9: e[1] -= 1       # the two weaves that look the same (listall.cpp)
            print(f'  {2*n:2} ribbons:', ' '.join(f'{x:,}' for x in e))
