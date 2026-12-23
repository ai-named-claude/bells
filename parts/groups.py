"""groups.py METHOD CALLS : for every plan of part ends (every group of relabellings, up to renaming the bells): which part ends can ONE COMPLETE part have?
A complete part has one row of every orbit of the group G. A counter belongs to a homomorphism x: G -> Z/m, f(g s) = f(s) + x(g); it fixes x(part end). Printed: the part ends that no counter (m = 2, 3, 5, 7) forbids. Needs numpy, and law.py beside it."""
import collections, itertools, math, sys
import numpy as np
from law import METHODS, change, pn


def mul(g, h): return tuple(g[x] for x in h)                                           # first h, then g (as relabellings)
def closure(gens, n):
    e = tuple(range(n)); G = {e}; todo = [e]
    for x in todo:
        for g in gens:
            y = mul(g, x)
            if y not in G: G.add(y); todo.append(y)
    return frozenset(G)
def ctype(g):
    seen = set(); t = []
    for i in range(len(g)):
        if i not in seen:
            k = 0
            while i not in seen: seen.add(i); i = g[i]; k += 1
            t.append(k)
    return '+'.join(str(k) for k in sorted(t, reverse=True) if k > 1) or 'rounds'


def homs(G, m, n):
    "all homomorphisms to Z/m, as dicts; found from a small set of generators"
    gens = []; H = closure([], n)
    for g in sorted(G):
        if g not in H: gens.append(g); H = closure(gens, n)
    out = []
    for v in itertools.product(range(m), repeat=len(gens)):
        e = tuple(range(n)); x = {e: 0}; todo = [e]; ok = True
        for a in todo:
            for g, c in zip(gens, v):
                y = mul(g, a); z = (x[a] + c) % m
                if y not in x: x[y] = z; todo.append(y)
                elif x[y] != z: ok = False
            if not ok: break
        if ok and any(v): out.append(x)
    return out


class Plan:
    def __init__(self, name, calls, G):
        n, treble, kinds = METHODS[name]; self.n = n; self.G = sorted(G); ch = [{c: pn(s) for c, s in k.items() if c in calls} for k in kinds]; self.orb = {}; self.arcs = []; reps = []; row = {}; todo = []; rows = 0
        def state(s):
            if s not in self.orb:
                i = len(reps); reps.append(s); todo.append(s)
                for g in self.G: self.orb[mul(g, s[0]), s[1]] = (i, g)
            return self.orb[s]
        state((tuple(range(n)), 0)); self.false = 0
        while todo:
            r, k = s = todo.pop()
            for c, seq in ch[k].items():
                x, p = r, []
                for q in seq:
                    if x not in row:
                        for g in self.G: row[mul(g, x)] = rows
                        rows += 1
                    p.append(row[x]); x = change(x, q)
                if len(set(p)) < len(p): self.false += 1; continue
                self.arcs.append((self.orb[s][0], *state((x, (k + 1) % len(kinds))), p))
        self.states = len(reps); self.full = len({r for a in self.arcs for r in a[3]}) * len(G) == math.factorial(n - treble) * (n if treble else 1)

    def fixed(self, homsm, m):
        """for each homomorphism x: ('free',) or ('is', value) or ('never',)"""
        by = collections.defaultdict(set)
        for i, a in enumerate(self.arcs):
            for r in a[3]: by[r].add(i)
        cl = {}; of = {r: cl.setdefault(frozenset(v), len(cl)) for r, v in by.items()}; C = len(cl); X = len(homsm); sets = [sorted({of[r] for r in a[3]}) for a in self.arcs]
        step = collections.defaultdict(list)
        for i, a in enumerate(self.arcs): step[a[0]].append(i)
        W = np.zeros((self.states, C + X), dtype=np.int16); known = [False] * self.states; known[0] = True; todo = [0]; tree = set(); sh = np.array([[x[a[2]] for x in homsm] for a in self.arcs], dtype=np.int16)
        for s in todo:
            for i in step[s]:
                y = self.arcs[i][1]
                if not known[y]: known[y] = True; W[y] = W[s]; W[y, sets[i]] += 1; W[y, C:] += sh[i]; todo.append(y); tree.add(i)
        rest = [i for i in range(len(self.arcs)) if i not in tree]; L = np.zeros((len(rest) + 1, C + X), dtype=np.int16)
        for j, i in enumerate(rest): L[j] = W[self.arcs[i][0]] - W[self.arcs[i][1]]; L[j, sets[i]] += 1; L[j, C:] += sh[i]
        L[-1, :C] = 1; A = L % m; E = len(rest); r = 0
        for c in range(C):
            o = np.nonzero(A[r:E, c])[0]
            if not len(o): continue
            o = o[0] + r
            if o != r: A[[r, o]] = A[[o, r]]
            A[r, c:] = A[r, c:] * pow(int(A[r, c]), -1, m) % m; o = np.nonzero(A[r + 1:, c])[0] + r + 1
            if len(o): A[o, c:] = (A[o, c:] - np.outer(A[o, c], A[r, c:])) % m
            r += 1
        if A[-1, :C].any(): return None
        return [None if A[r:E, C + j].any() else int(-A[-1, C + j] % m) for j in range(X)]

    def possible(self):
        ok = set(self.G)
        for m in (2, 3, 5, 7):
            if len(self.G) % m: continue
            H = homs(self.G, m, self.n)
            if not H: continue
            v = self.fixed(H, m)
            if v is None: return set()
            for x, val in zip(H, v):
                if val is not None: ok = {g for g in ok if x[g] == val}
        return ok


def subgroups(n, treble):
    "one group of every class (up to renaming), by adding one generator at a time"
    S = [tuple(([0] if treble else []) + list(p)) for p in itertools.permutations(range(int(treble), n))]; canon = {}
    def key(G): return min(tuple(sorted(tuple(u[g[ui[i]]] for i in range(n)) for g in G)) for u, ui in REL)
    REL = []
    for u in S:
        ui = [0] * n
        for i, x in enumerate(u): ui[x] = i
        REL.append((u, ui))
    e = closure([], n); seen = {key(e): e}; todo = [e]
    for G in todo:
        tried = set()
        for g in S:
            if g in G or g in tried: continue
            H = closure(list(G)[:0] + [x for x in G if x != tuple(range(n))][:6] + [g], n) if len(G) > 1 else closure([g], n)
            H = closure(list(H | G)[:12] + [g] + list(G)[:12], n); tried |= H - G
            if len(H) > 60: continue
            k = key(H) if len(H) > 1 else None
            if k not in seen: seen[k] = H; todo.append(H)
    return sorted(seen.values(), key=len)


if __name__ == '__main__':
    name, calls = sys.argv[1], sys.argv[2]; n, treble, _ = METHODS[name]
    for G in subgroups(n, treble):
        if len(G) == 1: continue
        p = Plan(name, calls, G); t = collections.Counter(map(ctype, G))
        if not p.full: continue
        ok = p.possible(); o = collections.Counter(map(ctype, ok)); print(f'{len(G):3} parts | part ends in the plan:', ', '.join(f'{k} x{v}' for k, v in sorted(t.items())), '| a complete part can end with:', ', '.join(f'{k} x{v}' for k, v in sorted(o.items())) or 'nothing: no complete part', '| states', p.states, flush=True)
