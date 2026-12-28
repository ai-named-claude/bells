"""shares.py: the sentence on round blocks in exact-parts.md, for the 60 sets of kinds60.txt. For every part end of order 5 or 7 that keeps a set (as a whole): which blocks does it turn into
themselves, by j n-ths of their length? The shares 1/j add up to 0 modulo n, if every six starts from an even row. Then the test the other way: one block read backwards, and it fails.
At the end the same for order 3, where the sum follows no rule."""
import itertools, os
EVEN = ["".join(p) for p in itertools.permutations("1234567") if sum(a > b for a, b in itertools.combinations(p, 2)) % 2 == 0]
def ch(r, *fixed):
    r = list(r); i = 0
    while i < 7:
        if i+1 in fixed: i += 1
        else: r[i], r[i+1] = r[i+1], r[i]; i += 2
    return "".join(r)
def nxt(s, call):
    for p in (3, 1, 3, 1, 3, 7 if call == "p" else 5): s = ch(s, p)
    return s
def name(g, r): return "".join(g[int(x)-1] for x in r)
def order(g):
    k = 1; h = g
    while h != "1234567": h = name(g, h); k += 1
    return k
def powers(g):
    l = [g]
    while l[-1] != "1234567": l.append(name(g, l[-1]))
    return min(l[:-1])                                   # the same for all powers of g, because n is a prime number and l has all of them
P = [g for g in EVEN if order(g) in (3, 5, 7)]; assert len(P) == 70+280+504+720
here = os.path.dirname(os.path.abspath(__file__)); L = [l.split() for l in open(here+"/kinds60.txt") if l[0] != "#"]; assert len(L) == 60
cases = 0; withblock = set(); apart = {5: set(), 7: set()}; turned = failed = 0; numbers = {5: set(), 7: set()}; three = {0: 0, 1: 0, 2: 0}; rings = set()
for kind, S in enumerate(L, 1):
    to = {e[:7]: nxt(e[:7], e[7]) for e in S}; assert len(to) == 840 and set(to.values()) == set(to); block = {}; at = {}; size = []
    for s in to:
        if s not in block:
            n = 0
            while s not in block: block[s] = len(size); at[s] = n; n += 1; s = to[s]
            size.append(n)
    first = next(iter(to))
    for g in P:
        if name(g, first) not in to or not all(name(g, s) in to and name(g, t) == to[name(g, s)] for s, t in to.items()): continue
        n = order(g); share = {}
        for s in to:
            b = block[s]; q = name(g, s)
            if b not in share and block[q] == b:
                d = (at[q]-at[s]) % size[b]; assert d*n % size[b] == 0; j = d*n//size[b]; share[b] = pow(j, -1, n)
        if n == 3: three[sum(share.values()) % 3] += 1; rings.add(sum(a != b for a, b in zip(g, "1234567"))//3); continue
        cases += 1; numbers[n].add(kind); assert sum(share.values()) % n == 0, (kind, g)
        if share:
            withblock.add(kind); assert len(share) > 1; apart[n].add((kind, powers(g))); turned += 1; b = next(iter(share)); failed += (sum(share.values())-2*share[b]) % n != 0
print("sets", len(L), "| with a part end of order 5:", sorted(numbers[5]), "of order 7:", sorted(numbers[7]))
print("(set, part end) cases", cases, "| the shares add up to 0 in all | kinds in which a block is kept", sorted(withblock))
print("cases with such blocks", turned, "| without the powers of the same renaming", len(apart[5])+len(apart[7]), "| of order 5 and 7:", len(apart[5]), len(apart[7]))
print("one kept block read backwards: cases", turned, "sum no longer 0", failed)
print("part ends of order 3: rings of three", sorted(rings), "| how often the shares add up to 0, 1, 2:", *three.values())
