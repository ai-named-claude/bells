"""touched.py : four drawings are knots as they stand (loop_check.py). Two strings that only touch are easily drawn as if they crossed. Which single crossing, if the strings only touched there, would leave a plain loop?
touched.py FIGURE [list] : the mended drawings as targets for tree.cpp; with "list" only the places."""
import itertools, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import trace as T; from same import read; from jones import jones, PLAIN; from targets import quarter, TURN
def without(line, k):
    """crossing k taken away so that one loop remains: what lies between its two passes is run through backwards"""
    c = read(line); i, j = [n for n, x in enumerate(c) if x[0] != 'e' and x[1] == k]; B = c[i+1:j]; A = c[j+1:]+c[:i]; name = lambda P: {x[1] for x in P if x[0] != 'e'}; f = name(A) & name(B)
    turn = lambda x: x if x[0] == 'e' or x[1] not in f else (x[0], x[1], '-' if x[2] == '+' else '+')
    C = [turn(x) for x in A]+[turn(x) if x[0] != 'e' else ('e', x[2], x[1]) for x in B[::-1]]
    return ' '.join(f'e{x[1]}>{x[2]}' if x[0] == 'e' else f'{x[0]}{x[1]}{x[2]}' for x in C)
assert jones(without('o1+ u2+ o3+ u1+ o2+ u3+', 2)) == PLAIN
if __name__ == '__main__':
    f = sys.argv[1]; way, over = [l for l in open(f'{H}/drawn/{f}.txt').read().split('\n') if l.strip()][:2]; over = over.strip(); p = T.parse(way); X = T.crossings(p)
    for q in itertools.product('ab', repeat=over.count('?')):
        it = iter(q); L = T.lines(p, ''.join(next(it) if x == '?' else x for x in over)); good = [k for k in range(len(X)) if jones(without(L[0][1], k)) == PLAIN]
        if sys.argv[2:]: print(f, ''.join(q), len(X), 'crossings; plain without', '; '.join(f"{k} at {X[k]['x']:.0f},{-X[k]['y']:.0f}" for k in good) or 'none'); continue
        for k in good:
            for name, line in L:
                z = without(line, k); n = f"{f}w{k}{' '+''.join(q) if q else ''} {name}"; print(f'{n}\t{z}')
                if z.count('e') == 4 and all(int(x) in TURN for t in z.split() if t[0] == 'e' for x in t[1:].split('>')): print(f'{n}, quarter\t{quarter(z)}')
