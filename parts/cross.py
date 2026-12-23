"""cross.py : how often do two bells cross in a whole extent? Counted in real round blocks and in linear algebra over the rationals (exact, by fractions modulo a large prime).
For a method with the calls c: is the number of changes in which bells a and b swap the same in EVERY set of round blocks that has every row once? If it is, its value modulo 4 tells whether an exact part of even order can be:
the bell a and the bell b exchanged by the part end of a two-part cross an odd number of times in each half, so 2 modulo 4 times in all.
Needs numpy, and law.py beside it."""
import sys
import numpy as np
from law import METHODS, Quotient, change, pn
P = 32003


def counts(name, calls, a, b):
    bells, treble, kinds = METHODS[name]; q = Quotient(name, calls, list(range(bells)))   # g = nothing: all states
    G, of = q.classes(); ch = [{c: pn(s) for c, s in k.items()} for k in kinds]
    swaps = []
    for s, c, y, sh, _ in q.arcs:
        r, k = q.reps[s]; n = 0
        for p in ch[k][c]:
            t = change(r, p); n += (r.index(a) < r.index(b)) != (t.index(a) < t.index(b)); r = t
        swaps.append(n)
    # is there f on the states and v on the classes with  swaps(arc) = f(next) - f(state) + sum v ?  Then the total is sum v for every such set.
    import collections
    step = collections.defaultdict(list)
    for i, x in enumerate(q.arcs): step[x[0]].append(i)
    W = np.zeros((q.states, G + 1), dtype=np.int64); known = [False] * q.states; known[0] = True; todo = [0]; tree = set()
    for x in todo:
        for i in step[x]:
            y = q.arcs[i][2]
            if not known[y]: known[y] = True; W[y] = W[x]; W[y, of[i]] += 1; W[y, G] += swaps[i]; todo.append(y); tree.add(i)
    rest = [i for i in range(len(q.arcs)) if i not in tree]; L = np.zeros((len(rest), G + 1), dtype=np.int64)
    for j, i in enumerate(rest): x, _, y, _, _ = q.arcs[i]; L[j] = W[x] - W[y]; L[j, of[i]] += 1; L[j, G] += swaps[i]
    L = np.unique(L, axis=0); A = np.vstack([L, np.array([[1] * G + [0]])]) % P; r = 0; E = len(L)
    for c in range(G):
        o = np.nonzero(A[r:E, c])[0]
        if not len(o): continue
        o = o[0] + r
        if o != r: A[[r, o]] = A[[o, r]]
        A[r, c:] = A[r, c:] * pow(int(A[r, c]), -1, P) % P; o = np.nonzero(A[r + 1:, c])[0] + r + 1
        if len(o): A[o, c:] = (A[o, c:] - np.outer(A[o, c], A[r, c:])) % P
        r += 1
    fixed = not A[r:E, G].any()                                                       # no combination of loops has no rows but a crossing
    left = A[-1]; ok = not left[:G].any()
    val = int(-left[G] % P); return fixed, ok, val - P if val > P // 2 else val


if __name__ == '__main__':
    for name in sys.argv[2:] or ['Grandsire Triples', 'Plain Bob Triples']:
        fixed, ok, C = counts(name, sys.argv[1], METHODS[name][0] - 1, METHODS[name][0] - 2)
        print(f'{name} {sys.argv[1]}:', 'no set of calls has every row once' if not ok else f'two bells cross {C} times in every extent' if fixed else 'the number of crossings can vary', flush=True)
