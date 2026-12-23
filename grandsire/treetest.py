"""treetest.py : are the tree conditions of split.py right? Random trees of Q-sets (each new one meets the blocks so far in exactly one block) must contain none of the forbidden pairs, threes and fours;
connected choices of 2, 3 or 4 Q-sets on one side with fewer than 4K + 1 blocks must contain at least one."""
import itertools, os, random, sys, tempfile
d = tempfile.mkdtemp(); open(d + '/x.st', 'w'); open(d + '/x.sy', 'w'); sys.argv = ['split.py', '30', d, d + '/x']
from split import blocks, tree, even, Q
random.seed(3); bad = trees = rings = missed = 0; big = 0
for e in (0, 1):
    side = [k for k in range(144) if int(even[Q[k][0]]) == e]; T = tree[e]
    for _ in range(1500):
        c = [random.choice(side)]; u = set(blocks[c[0]])
        while True:
            z = [k for k in side if len(blocks[k] & u) == 1]
            if not z: break
            k = random.choice(z); c.append(k); u |= blocks[k]; assert len(u) == 4 * len(c) + 1
        big = max(big, len(c)); trees += 1; s = set(c); bad += any(s.issuperset(r) for r in T)
    for n in (2, 3, 4):
        for _ in range(30000):
            c = [random.choice(side)]; u = set(blocks[c[0]])
            while len(c) < n: k = random.choice([k for k in side if k not in c and blocks[k] & u]) if n < 4 or random.random() < .2 else random.choice(side); c.append(k); c = list(dict.fromkeys(c)); u |= blocks[k]
            comp = {c[0]}
            while True:
                m = {k for k in c if any(blocks[k] & blocks[j] for j in comp)} | comp
                if m == comp: break
                comp = m
            if len(comp) == n and len(u) < 4 * n + 1: rings += 1; missed += not any(set(c).issuperset(r) for r in T)
print(f'random trees {trees} (up to {big} Q-sets), with a forbidden ring in them: {bad} | connected choices that are no trees {rings}, without a listed ring: {missed}')
