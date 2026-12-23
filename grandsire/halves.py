"""halves.py : why no peal of Grandsire Triples has two identical halves and only two singles, one at the end of each half. The steps of the argument in README.md, tried on every case or on random ones. Uses ringout.py for the ringing."""
import itertools, random
from ringout import ring
def after(h, c): return ''.join(h[int(x) - 1] for x in M[c])
M = {c: ring(c)[-1] for c in 'pbshq'}; heads = ['1' + ''.join(p) for p in itertools.permutations('234567')]
even = lambda r: sum(r[a] > r[b] for a in range(7) for b in range(a + 1, 7)) % 2 == 0
inn = [h for h in heads if even(h)]; B = {h: after(h, 'b') for h in inn}; P = {h: after(h, 'p') for h in inn}; back = {v: k for k, v in B.items()}
qset = {}
for h in inn:
    if h not in qset:
        q = [h]; x = back[P[h]]
        while x != h: q.append(x); x = back[P[x]]
        for y in q: qset[y] = tuple(sorted(q))
Q = sorted(set(qset.values())); assert len(Q) == 72 and {len(q) for q in Q} == {5}
def rounds(nxt):
    seen = set(); k = 0
    for x in nxt:
        if x not in seen:
            k += 1
            while x not in seen: seen.add(x); x = nxt[x]
    return k
random.seed(1); kinds = set()
for _ in range(3000):                                                  # 1. any choice of plained Q-sets: an even number of round blocks (Thompson)
    on = set(random.sample(Q, random.randint(0, 72))); kinds.add(rounds({h: P[h] if qset[h] in on else B[h] for h in inn}) % 2)
print('1. all 120 bob blocks, 3000 random choices of Q-sets: number of round blocks modulo 2:', kinds)
swap = {'2': '3', '3': '2', '4': '5', '5': '4'}; g = lambda h: ''.join(swap.get(x, x) for x in h)
assert all(even(g(h)) for h in inn) and all(g(h) not in qset[h] for h in inn); half = {h: min(h, g(h)) for h in inn}; kinds = set(); many = 0
for _ in range(3000):                                                  # 2. two identical halves in course: count leads that differ by the part end once
    on = set()
    for q in random.sample(Q, random.randint(0, 72)): on |= {q, tuple(sorted(map(g, q)))}
    k = rounds({h: half[P[h] if qset[h] in on else B[h]] for h in set(half.values())}); kinds.add(k % 2); many += k == 2
print('2. the same counted by halves (180 leads, part end 1325476): round blocks modulo 2:', kinds, '; exactly two came', many, 'times')
bad = [h for h in inn for c, D in (('h', B), ('q', P)) if half[after(h, c)] == half[D[h]]]
print("3. leads after which Holt's single, for a bob or for a plain lead, leads to the same lead head as without it, but for the part end:", len(bad))
