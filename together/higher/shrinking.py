#!/usr/bin/env python3
"""The opponent whose block shrinks with every guess: 1.65 log2 n guesses for some order, against every plan without dice (worst-case.md).

    python3 shrinking.py            plays against six plans and checks every step of the proof
    python3 shrinking.py N [PLAN]   one game with about N numbers; prints the order
    python3 shrinking.py N PLAN R   the same with a block that shrinks by R instead of r: does the opponent still hold out?

Depth: numbers are counted from the middle outwards, 1, 2, 3, ... on the left and on the right.
Protected at guess t are the depths up to h(t) = floor(A r^t), r = 0.65729..., 2 r^3 + r^2 = 1."""
import random, sys

r = .65
for _ in range(60): r -= (2 * r ** 3 + r * r - 1) / (6 * r * r + 2 * r)
INF = 10 ** 9

def colours(E, p, q):
    """0 = left, 1 = right, for the places in E: among the first j in the order of p (and of q) never more than (j+1)/2 of one colour."""
    mate = [{}, {}]
    for k, key in enumerate((p, q)):
        s = sorted(E, key=lambda i: (key[i], i))
        for a, b in zip(s[::2], s[1::2]): mate[k][a] = b; mate[k][b] = a
    col = {}
    for i in E:
        todo = [(i, 0)] if i not in col else []
        while todo:
            a, c = todo.pop()
            if a in col: assert col[a] == c; continue
            col[a] = c; todo += [(m[a], 1 - c) for m in mate if a in m]
    return col

def match(numbers, places, can):
    """every number a place of its own, along alternating paths"""
    at, of = {}, {}
    for y0 in numbers:
        came, queue, end = {}, [y0], None
        for y in queue:
            for z in places:
                if z not in came and can(z, y):
                    came[z] = y
                    if z not in of: end = z; break
                    queue.append(of[z])
            if end is not None: break
        if end is None: return None
        while True:
            y = came[end]; before = at.get(y); at[y] = end; of[end] = y
            if y == y0: break
            end = before
    return at

class Opponent:
    def __init__(self, n, beyond=False):
        """beyond: go on after the last guess for which the proof holds, as long as it works"""
        self.beyond = beyond; A = n // 2 * r * r; self.h = lambda t: int(A * r ** t)
        while 2 * self.h(-2) > n: A *= .999999
        self.A = A; self.N = N = self.h(-2); self.n = n = 2 * N; self.t = 0; self.open = set(range(n)); self.p = [INF] * n; self.q = [INF] * n
        self.free = [set(range(1, N + 1)), set(range(1, N + 1))]; self.hidden = [None] * n; self.T = 0
        while A * r ** (self.T + 1) >= self.T + 3: self.T += 1
        self.voluntary = [set(), set()]; self.block = None; self.start = [None] * n
    def side(self, y): return (0, self.N + 1 - y) if y <= self.N else (1, y - self.N)
    def number(self, s, d): return self.N + 1 - d if s == 0 else self.N + d
    def can(self, i, y): s, d = y; return d < (self.p, self.q)[s][i]
    def give(self, i, y):
        s, d = y; assert self.can(i, y) and d in self.free[s] and i in self.open; self.free[s].discard(d); self.open.discard(i); self.hidden[i] = self.number(s, d)
    def answer(self, g):
        self.t += 1; t = self.t; h = self.h; ht = h(t); D = [self.side(y) for y in g]; E = [i for i in self.open if D[i][1] <= ht]; assert len(E) <= 2 * ht
        assert all(d <= h(t - 3) for f in self.free for d in f)                                       # what is deeper has been given away
        col = colours(E, self.p, self.q)
        for i in sorted(E, key=lambda i: self.start[i] or 0):                                         # A place that is hit takes the deepest free number on its side
            s = col[i]; lim = (self.p, self.q)[s][i]; d = max((d for d in self.free[s] if ht < d < lim), default=None)
            if d is None: assert self.beyond and t > self.T, 'no number left'; return None
            self.give(i, (s, d))
        last = t == self.T if not self.beyond else ht < 3; edge = ht if last else h(t - 2)            # Numbers deeper than the edge are given away
        F = [(s, d) for s in (0, 1) for d in sorted(self.free[s]) if d > edge]; m = match(F, sorted(self.open), self.can)
        if m is None: assert self.beyond and t > self.T, 'a number that nobody can take'; return None
        for y, i in m.items(): self.give(i, y)
        out = []
        for i in range(self.n):
            z = self.hidden[i]
            if z is None:
                s, d = D[i]; assert d > ht; out.append('>' if s == 0 else '<'); lim = (self.p, self.q)[s]; lim[i] = min(lim[i], d)
            else: out.append('=' if z == g[i] else '>' if z > g[i] else '<')
        assert len(self.open) == len(self.free[0]) + len(self.free[1]) and all(d in f for f in self.free for d in range(1, ht + 1)) and all(self.p[i] > ht and self.q[i] > ht for i in self.open)
        if last: assert len(self.open) == 2 * ht; self.block = 2 * ht
        return out
    def order(self, rng):
        """An order that fits all answers so far"""
        F = [(s, d) for s in (0, 1) for d in sorted(self.free[s], reverse=True)]; U = sorted(self.open); rng.shuffle(U); m = match(F, U, self.can); assert m is not None and len(m) == len(U)
        out = self.hidden[:]
        for y, i in m.items(): out[i] = self.number(*y)
        assert sorted(out) == list(range(1, self.n + 1)); return out

# Plans, as in opponent.py: past = all guesses and answers so far
from opponent import middle, possible, shifted, chance
def attack(n, past):
    """Knows the opponent. The places that are closed in most get the numbers of the protected block. The next ones get the numbers right beside it, on the side where they have more room."""
    o = attack.of; t = o.t + 1; ht = o.h(t); U = sorted(o.open, key=lambda i: (max(o.p[i], o.q[i]), min(o.p[i], o.q[i]), i)); want = {}
    B = [(s, d) for d in range(ht, 0, -1) for s in (0, 1)]
    for i, y in zip(U, B): want[i] = y
    out = [iter(range(ht + 1, o.N + 1)), iter(range(ht + 1, o.N + 1))]
    for i in U[len(B):]:
        s = 0 if (o.p[i], i & 1) > (o.q[i], 0) else 1
        for s in (s, 1 - s):
            d = next(out[s], None)
            if d is not None: want[i] = (s, d); break
    used = {o.number(*y) for y in want.values()}; spare = iter([y for y in range(1, n + 1) if y not in used]); return [o.number(*want[i]) if i in want else next(spare) for i in range(n)]
def noisy(n, past):
    """The attack with some of its numbers exchanged by chance"""
    g = attack(n, past); R = random.Random(n * 977 + len(past))
    for _ in range(n // R.choice((4, 20, 100))): i, j = R.randrange(n), R.randrange(n); g[i], g[j] = g[j], g[i]
    return g
PLANS = dict(middle=middle, possible=possible, shifted=shifted, chance=chance, attack=attack, noisy=noisy)

def game(n, plan, beyond=False):
    o = Opponent(n, beyond); attack.of = o; past = []; n = o.n
    while o.block is None:
        g = plan(n, past); assert sorted(g) == list(range(1, n + 1)); a = o.answer(g)
        if a is None: break
        past.append((g, a))
        if len(past) % 4 == 0 or o.block:
            z = o.order(random.Random(len(past)))
            for g, a in past: assert [('=' if u == v else '>' if v > u else '<') for u, v in zip(g, z)] == a       # one real order fits all answers
    return o, past

if __name__ == '__main__':
    if len(sys.argv) == 4:
        r = float(sys.argv[3]); PLAN = PLANS[sys.argv[2]]
        try: o, past = game(int(sys.argv[1]), PLAN); print(f'r = {r}: {o.n} numbers, holds out for all {o.T} guesses')
        except AssertionError as e: print(f'r = {r}: {attack.of.n} numbers, beaten at guess {attack.of.t} of {attack.of.T}: {e}')
        sys.exit()
    if len(sys.argv) > 1:
        plan = PLANS[sys.argv[2] if len(sys.argv) > 2 else 'middle']; o, past = game(int(sys.argv[1]), plan); print(*o.order(random.Random(0))); print(o.n, 'numbers,', len(past), 'guesses, then a block of', o.block, file=sys.stderr); sys.exit()
    for name, plan in PLANS.items():
        for n in (60, 250, 1000): o, past = game(n, plan); print(f'{name}: {o.n} numbers, protected {[2 * o.h(t) for t in range(1, o.T + 1)]}, after {len(past)} guesses a block of {o.block}', flush=True)
