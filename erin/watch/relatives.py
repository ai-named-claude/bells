"""The theorem about four bells where it could fail: relatives of Erin (same frame, other changes) that have peals. Plains everywhere must give an even number of rings, then four bells can't be enough.
python3 relatives.py        reads ../parity/relative-peals.txt"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../parity")
from ring_relative import walk
from check_odd import EV, mul, inv
from itertools import combinations
seen = {}
for l in open(HERE + "/../parity/relative-peals.txt"):
    d, P = (tuple(int(c) - 1 for c in x) for x in l.split()[:2]); B = mul(inv(d), P); rows, calls, q = walk(l); heads = rows[::3]
    if not (len(rows) == len(set(rows)) == 2520): continue
    left = set(EV); rings = 0
    while left:
        rings += 1; r = next(iter(left))
        while r in left: left.discard(r); r = mul(r, P)
    assert all(mul(h, P if c == "P" else B) == heads[(i + 1) % 840] for i, (h, c) in enumerate(zip(heads, calls)))
    def enough(W):
        """watching the bells W: does the same picture always get the same call?"""
        v = {}
        return all(v.setdefault(tuple(h.index(x) for x in W), c) == c for h, c in zip(heads, calls))
    def planted(W):
        """the same test with calls made by a rule on W must say yes"""
        v = {}
        return all(v.setdefault(tuple(h.index(x) for x in W), c) == c for h, c in zip(heads, ("PB"[sum(h.index(x) * 7 ** i for i, x in enumerate(W)) % 5 % 2] for h in heads)))
    four = [W for W in combinations(range(7), 4) if enough(W)]; five = [W for W in combinations(range(7), 5) if enough(W)]; assert all(planted(W) for W in combinations(range(7), 4))
    seen.setdefault((l.split()[0], l.split()[1], rings), []).append((len(four), len(five)))
for k, v in seen.items(): print("relative", k[0], k[1], "| rings with plains only:", k[2], "| peals:", len(v), "| groups of four that are enough:", sorted({a for a, b in v}), "of 35 | groups of five:", sorted({b for a, b in v}), "of 21")
