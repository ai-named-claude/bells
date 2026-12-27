"""one_chief.py : Jayne wrote that Roth's giant crane (plate V, 5) is her "One Chief" (Fig. 600, pp. 253 to 259). As drawn the crane is a knot (loop_check.py). Every crossing in turn is taken away (touched.py): is the rest One Chief, crossing by crossing?
It is for numbers 11 and 12 and for no other: there the two middle strings cross twice on their way to the right hand, the second time behind the thumb; on the left they cross once.
In Fig. 600 the hands hide how the two middle strings go on. drawn/f600.txt has it so that at the left hand the upper one goes to the index finger, at the right hand the lower one: both readings of that hidden crossing are tried."""
import itertools, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import trace as T; from same import same; from touched import without; from jones import jones, PLAIN
def drawn(f):
    way, over = [l for l in open(f'{H}/drawn/{f}.txt').read().split('\n') if l.strip()][:2]; over = over.strip(); p = T.parse(way)
    for q in itertools.product('ab', repeat=over.count('?')): it = iter(q); yield ''.join(q), T.crossings(p), T.lines(p, ''.join(next(it) if x == '?' else x for x in over), mirror=False)
hits = []; C = list(drawn('f600'))
for q, _, L in C: print('One Chief, hidden crossing', q, ':', 'plain loop' if jones(L[0][1]) == PLAIN else 'KNOT')
_, X, L = next(iter(drawn('r55'))); print('giant crane as drawn:', 'plain loop' if jones(L[0][1]) == PLAIN else 'KNOT')
for k in range(len(X)):
    for name, line in L:
        z = without(line, k)
        for q, _, M in C:
            if same(z, M[0][1]): hits.append(k); print(f"giant crane without crossing {k} at {X[k]['x']:.0f},{-X[k]['y']:.0f}, {name}: One Chief, hidden crossing {q}")
print('ALL GOOD' if hits == [11, 12] else 'BAD')
