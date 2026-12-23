"""law.py [NAME...] : which exact part numbers does a hidden counter forbid, or tie to one part end?

An exact n-part extent consists of n equal parts, each the one before with the bells relabelled by the part end h.
Take the group {1, g, ..., g^(n-1)} and h = g^k, k prime to n. Everything is counted modulo g ("orbits").
A counter modulo the prime m: f on the states (row at a call, and the kind of the block that follows), v on the rows, a number c with
    f(g s) = f(s) + c,   v(g r) = v(r),   f(next state) - f(state) = sum of v over the rows between them, for every call.
One part has one row of every orbit, so its changes add up to T = sum of v over the orbits; and it leads from s to h s, so they add up to k c.
So k c = T modulo m for EVERY counter. Linear algebra gives all pairs (c, T). (0, T) with T not 0, or (1, 0) with m | n: no such extent at all.  (1, T): k = T is forced.
Needs numpy."""
import collections, itertools, math, sys
import numpy as np


def change(r, places):
    r = list(r); f = [i for i in range(len(r)) if i + 1 not in places]
    for i, j in zip(f[::2], f[1::2]):
        assert j == i + 1, places
        r[i], r[j] = r[j], r[i]
    return tuple(r)


def pn(s):
    return [set() if x == 'x' else {int(c) for c in x} for x in s.split('.')]


def rep(a, k): return '.'.join([a] * k)


# name: (bells, first bell fixed, kinds of blocks; each a dict call -> changes). A call is made in the block at whose end it falls.
def plainish(work, ends): return [{c: work + '.' + e for c, e in ends.items()}]


GR = '3.1.' + rep('7.1', 5)
METHODS = {
    'Grandsire Doubles': (5, True, plainish('3.1.' + rep('5.1', 3), {'p': '5.1', 'b': '3.1', 's': '3.123'})),
    'Grandsire Triples': (7, True, plainish(GR, {'p': '7.1', 'b': '3.1', 's': '3.123'})),
    'Plain Bob Doubles': (5, True, plainish(rep('5.1', 4) + '.5', {'p': '125', 'b': '145', 's': '123'})),
    'Plain Bob Triples': (7, True, plainish(rep('7.1', 6) + '.7', {'p': '127', 'b': '147', 's': '12347'})),
    'Plain Bob Minor': (6, True, plainish(rep('x.16', 5) + '.x', {'p': '12', 'b': '14', 's': '1234'})),
    'Cambridge Minor': (6, True, plainish('x.36.x.14.x.12.x.36.x.14.x.56.x.14.x.36.x.12.x.14.x.36.x', {'p': '12', 'b': '14', 's': '1234'})),
    'Stedman Doubles': (5, False, [{c: '1.3.1.3.1.' + e for c, e in {'p': '5', 's': '345'}.items()}, {c: '3.1.3.1.3.' + e for c, e in {'p': '5', 's': '345'}.items()}]),
    'Stedman Triples': (7, False, [{c: '1.3.1.3.1.' + e for c, e in {'p': '7', 'b': '5', 's': '567'}.items()}, {c: '3.1.3.1.3.' + e for c, e in {'p': '7', 'b': '5', 's': '567'}.items()}]),
    'Erin Triples': (7, False, [{c: '3.1.3.1.3.' + e for c, e in {'p': '7', 'b': '5', 's': '567'}.items()}]),
}


def span(rows, p):
    """the space spanned by pairs modulo p, reduced"""
    A = np.array(sorted(set(rows)), dtype=np.int64).reshape(-1, 2) % p; out = []; r = 0
    for c in (0, 1):
        q = [i for i in range(r, len(A)) if A[i, c]]
        if not q: continue
        A[[r, q[0]]] = A[[q[0], r]]; A[r] = A[r] * pow(int(A[r, c]), -1, p) % p
        for i in range(len(A)):
            if i != r: A[i] = (A[i] - A[i, c] * A[r]) % p
        r += 1
    return [tuple(map(int, a)) for a in A[:r]]


class Quotient:
    """the calls of a method modulo the part end g. arcs: (state orbit, call, next orbit, shift, row orbits passed): next = g^shift * its representative"""
    def __init__(self, name, calls, g):
        self.bells, self.treble, kinds = METHODS[name]; start = (tuple(range(self.bells)), 0); self.g = g
        n = 1; x = list(g)
        while x != list(range(self.bells)): x = [g[i] for i in x]; n += 1
        self.n = n; self.start = start
        ch = [{c: pn(s) for c, s in k.items() if c in calls} for k in kinds]
        def power(s):
            o = [s]
            for _ in range(n - 1): o.append((tuple(g[b] for b in o[-1][0]), s[1]))
            return o
        self.orb = {}; todo = [start]; reps = []; row = {}; self.arcs = []; full = False
        def rowid(r):
            if r not in row:
                y, i = r, len(set(row.values()))
                i = self.rows
                for _ in range(n): row[y] = i; y = tuple(g[b] for b in y)
                self.rows += 1
            return row[r]
        self.rows = 0
        def state(s):
            if s not in self.orb:
                i = len(reps); reps.append(s)
                for k, y in enumerate(power(s)): assert y not in self.orb; self.orb[y] = (i, k)
                todo.append(s)
            return self.orb[s]
        self.false = 0; todo.clear(); state(start)
        while todo:
            r, k = s = todo.pop()
            for c, seq in ch[k].items():
                x, passed = r, []
                for p in seq: passed.append(rowid(x)); x = change(x, p)
                if len(set(passed)) < len(passed): self.false += 1; continue                # two rows of one orbit in one block: never in an exact n-part
                self.arcs.append((self.orb[s][0], c, *state((x, (k + 1) % len(kinds))), passed))
        self.states = len(reps); self.reps = reps
        self.L = self.loops(); self.reached = n == 1 or math.gcd(n, *map(int, self.L[:, -1])) == 1   # some way of calling leads from rounds to g rounds
        self.all_rows = len({r for a in self.arcs for r in a[4]}) * n == math.factorial(self.bells - self.treble) * (self.bells if self.treble else 1)

    def classes(self):
        "rows that always come together make one class: gives, for every arc, its classes"
        by = collections.defaultdict(set)
        for i, a in enumerate(self.arcs):
            for r in a[4]: by[r].add(i)
        group = {}; cl = {r: group.setdefault(frozenset(by[r]), len(group)) for r in range(self.rows)}
        return len(group), [sorted({cl[r] for r in a[4]}) for a in self.arcs]

    def write(self, path):
        G, of = self.classes()
        with open(path, 'w') as f:
            print(self.states, G, self.n, len(self.arcs), file=f)
            for a, c in zip(self.arcs, of): print(a[0], a[2], a[3], len(c), *c, file=f)
        with open(path[:-4] + '.calls', 'w') as f: print(*(a[1] for a in self.arcs), file=f)

    def loops(self):
        """Along a tree of calls every state gets its path from the start: how often each class of rows was passed, and the shift. Each further arc then closes a loop.
        Gives the loops as rows (classes..., shift). A counter is just a choice of v and c for which every loop adds up to 0: sum of v = c * shift."""
        G, of = self.classes(); step = collections.defaultdict(list)
        for i, a in enumerate(self.arcs): step[a[0]].append(i)
        P = np.zeros((self.states, G + 1), dtype=np.int16); known = [False] * self.states; known[0] = True; todo = [0]; tree = set()
        for x in todo:
            for i in step[x]:
                _, _, y, sh, _ = self.arcs[i]
                if not known[y]: known[y] = True; P[y] = P[x]; P[y, of[i]] += 1; P[y, G] += sh; todo.append(y); tree.add(i)
        assert all(known); rest = [i for i in range(len(self.arcs)) if i not in tree]; L = np.zeros((len(rest), G + 1), dtype=np.int16)
        for j, i in enumerate(rest): x, _, y, sh, _ = self.arcs[i]; L[j] = P[x] - P[y]; L[j, of[i]] += 1; L[j, G] += sh
        return L

    def pairs(self, m):
        """all (c, T) modulo the prime m, as a reduced basis: T = sum of v. Two more rows are carried along, (1...1, 0) for T and (0...0, 1) for c; what is left of them tells which combination of the two is 0 for every counter"""
        L = self.L; n = L.shape[1]; A = np.zeros((len(L) + 2, n), dtype=np.int16); A[:-2] = L % m; A[-2, :-1] = 1; A[-1, -1] = 1; r = 0; E = len(L)
        for c in range(n):
            q = np.nonzero(A[r:E, c])[0]
            if not len(q): continue
            q = q[0] + r
            if q != r: A[[r, q]] = A[[q, r]]
            A[r, c:] = A[r, c:] * pow(int(A[r, c]), -1, m) % m
            o = np.nonzero(A[r + 1:, c])[0] + r + 1
            if len(o): A[o, c:] = (A[o, c:] - np.outer(A[o, c], A[r, c:])) % m
            r += 1
            if r == E: break
        zero = [(x, y) for x in range(m) for y in range(m) if not ((x * A[-2] + y * A[-1]) % m).any()]      # x T + y c... = 0 for every counter (sign: loops say sum v = c * shift, so c enters with -)
        return span([(c, T) for c in range(m) for T in range(m) if all((x * T - y * c) % m == 0 for x, y in zero)], m), n - r


def part_ends(bells, treble):
    """one g for every cycle type; the bells of a cycle one after another"""
    def parts(n, top):
        if n == 0: yield (); return
        for k in range(min(n, top), 0, -1):
            for r in parts(n - k, k): yield (k,) + r
    w = bells - treble
    for t in parts(w, w):
        if t[0] == 1: continue
        g = list(range(bells)); i = int(treble)
        for k in t:
            for j in range(k): g[i + j] = i + (j + 1) % k
            i += k
        yield t, g


def verdict(sp, m, n):
    if (0, 1) in sp: return 'NONE'
    if not sp: return '.'
    (c, T), = sp
    if n % m: return 'NONE' if T else '.'                                              # then c = 0 anyway
    return 'NONE' if T == 0 else f'k={T} mod {m}'


if __name__ == '__main__':
    # -q DIR: also write the calls modulo g to DIR, one file for each line that is not "cannot be"
    want = sys.argv[1:]; DIR = None
    if want[:1] == ['-q']: DIR = want[1]; want = want[2:]
    want = want or list(METHODS)
    for name in want:
        bells, treble, kinds = METHODS[name]; allcalls = list(kinds[0]); print(name)
        for calls in [c for c in ('pb', 'ps', 'pbs') if set(c) <= set(allcalls)]:
            for t, g in part_ends(bells, treble):
                q = Quotient(name, calls, g)
                if not q.reached or not q.all_rows: print(f'  calls {calls:4} part end {"+".join(map(str, t)):12} n={q.n:2} cannot be: ' + ('the part end is never reached' if not q.reached else 'some rows are never reached')); continue
                if DIR: q.write(f'{DIR}/{name.replace(" ", "_")}.{calls}.{"+".join(map(str, t))}.txt')
                out = []
                for m in (2, 3, 5, 7):
                    if bells < m: continue
                    sp, d = q.pairs(m); v = verdict(sp, m, q.n)
                    if v != '.': out.append(f'{m}: {v}')
                print(f'  calls {calls:4} part end {"+".join(map(str, t)):12} n={q.n:2} states {q.states:4} ', '; '.join(out) or 'no counter against it', flush=True)
