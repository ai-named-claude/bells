"""cube_patterns.py OUT KINDS : all colourings of the 12 edges of a cube with three colours, up to the 48 symmetries of the cube and the 6 renamings. One line each: canonical word (edges (i,j), i != j, i = out corner, j = in corner), number of colourings, edges per colour, corner types, and which known kinds use it on which cubes."""
import sys, itertools, collections, os
E = [(i, j) for i in range(4) for j in range(4) if i != j]; at = {e: k for k, e in enumerate(E)}
gens = [[at[(p[i], p[j])] for i, j in E] for p in ((1, 0, 2, 3), (1, 2, 3, 0))] + [[at[(j, i)] for i, j in E]]
todo = set(itertools.product(range(3), repeat=12)); classes = []
seen = set()
for w in itertools.product(range(3), repeat=12):
    if w in seen: continue
    orb = {w}; st = [w]
    while st:
        x = st.pop()
        for g in gens:
            y = tuple(x[k] for k in g)
            if y not in orb: orb.add(y); st.append(y)
        for t in ((1, 0, 2), (1, 2, 0)):
            y = tuple(t[c] for c in x)
            if y not in orb: orb.add(y); st.append(y)
    seen |= orb; classes.append((min(orb), len(orb)))
print(len(classes), 'patterns', sum(n for _, n in classes), 'colourings')
with open(sys.argv[1], 'w') as f:
    for w, n in classes: f.write(''.join(map(str, w)) + ' %d\n' % n)
