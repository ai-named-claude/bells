"""Parker's peal once more: read every six in the direction in which its head is an even row. Are these 840 heads a complete set in which the 7 is never bobbed, and does it have the table of counts found by tables.py?
python3 parker_set.py never-bobbed.txt"""
import one as O, both as B, keeps, sys, re, os
T = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "parker.py")).read(); CALLS = "".join(re.search(r'CALLS = """(.*?)"""', T, re.S)[1].split()); END = {"p": B.CH[7], "b": B.CH[5], "s": (1, 0, 3, 2, 4, 5, 6)}
r = B.ONE; S = set(); turned = 0
for c in CALLS:
    r = B.mul(r, END[c]); R = B.sixrows(r); r = R[-1]
    if B.par(R[0]) == 0: S.add(R[0])
    else: S.add(r); turned += 1
assert r == B.ONE and len(S) == 840 and len({x for h in S for x in B.sixrows(h)}) == 5040 and not any(B.par(h) for h in S)
B.check(S, B.ONE, B.ONE); print("complete set; sixes read backwards:", turned)
for x in range(7): print("bell", x + 1, "can go without a bob:", all(keeps.fits(S, x, s, "p") for s in (3, 5, 6)))
AL = O.rule_allowed("...p.pp"); print("blocks when the 7 is never bobbed:", O.loops(S, AL))
tab = lambda S: {B.mul(so[0], B.PLAIN)[:4]: sum(x in S for x in so) for so, ta in O.JT}
t = tab(S); im = set()
for l in open(sys.argv[1]):
    K = {tuple(int(c) - 1 for c in w) for w in l.split()}; k = tab(K); im |= {tuple(sorted((tuple(g[x] for x in a), n) for a, n in k.items())) for g in B.ROWS if g[6] == 6}
print("its table is one of the", len(im), "tables of sets that never bob the 7:", tuple(sorted(t.items())) in im)
