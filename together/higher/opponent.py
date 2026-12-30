#!/usr/bin/env python3
"""An opponent for plans without dice: three guesses never bring a block of n numbers below about n/4.

    python3 opponent.py            plays against five plans and checks every step of the proof
    python3 opponent.py N          the order that it finds for the rule to remember, with N numbers

A block: some places and as many consecutive numbers, all orders of them still possible. In every stage the opponent
takes 8h numbers of the block and protects 2h in the middle of them (B). What a place is told is always true for a real order in the end."""
import random, sys

def matching(numbers, first, others, can):
    """Gives every number a place, and as many as possible of the places `first` a number. can(place, number): possible?
    Grows one matching along alternating paths, so what has a partner keeps one."""
    at, of = {}, {}                                                   # number -> place, place -> number
    def path_from_place(i):                                           # breadth first: i takes y, whoever had y takes another one
        came, queue = {}, [i]
        for p in queue:
            for y in numbers:
                if y not in came and can(p, y):
                    came[y] = p
                    if y not in at:
                        while True:
                            p2 = came[y]; before = of.get(p2); at[y] = p2; of[p2] = y
                            if p2 == i: return True
                            y = before
                    queue.append(at[y])
        return False
    def path_from_number(y0):
        came, queue = {}, [y0]
        for y in queue:
            for p in pool:
                if p not in came and can(p, y):
                    came[p] = y
                    if p not in of:
                        while True:
                            y2 = came[p]; before = at.get(y2); at[y2] = p; of[p] = y2
                            if y2 == y0: return True
                            p = before
                    queue.append(of[p])
        return False
    left = [i for i in first if not path_from_place(i)]
    pool = list(first) + list(others)
    for y in numbers:
        if y not in at: assert path_from_number(y), 'a number without a place'
    return of, [i for i in left if i not in of]

class Opponent:
    def __init__(self, n):
        self.n = n; self.hidden = [None] * n; self.lo = [0] * n; self.hi = [n + 1] * n; self.block = (1, n); self.free = list(range(n)); self.t = 0; self.sizes = [n]; self.lost = []; self.guesses = 0

    def fix(self, i, y):
        assert self.hidden[i] is None and self.lo[i] < y < self.hi[i]; self.hidden[i] = y

    def answer(self, g):
        """g[i]: the number guessed at place i. Gives '<' (hidden is smaller), '=' or '>' for every place, or None at the end, when only a small block is left."""
        self.guesses += 1; can = lambda i, y: self.lo[i] < y < self.hi[i]
        if self.t == 0:
            a, b = self.block; L = b - a + 1; h = L // 8
            if h < 2: return None
            for y in range(a + 8 * h, b + 1): self.fix(self.free.pop(), y)                                         # not a multiple of 8: a few places are given away
            self.h = h; self.B = (a + 3 * h, a + 5 * h - 1); self.zones = [(a, a + h - 1, a + 7 * h, a + 8 * h - 1), (a + h, a + 2 * h, a + 6 * h - 1, a + 7 * h - 1), (a + 2 * h + 1, a + 3 * h - 1, a + 5 * h, a + 6 * h - 2)]     # far, outer, inner
        x, y = self.B; p, q, r, s = self.zones[self.t]; zone = list(range(p, q + 1)) + list(range(r, s + 1)); assert len(zone) == (2 * self.h, 2 * self.h + 2, 2 * self.h - 2)[self.t]
        hit = [i for i in self.free if x <= g[i] <= y]; rest = [i for i in self.free if not x <= g[i] <= y]; assert len(hit) <= 2 * self.h
        of, left = matching(zone, hit, rest, can); assert len(left) <= (0, 0, 2)[self.t], (self.t, len(left))     # what the proof says
        for i, z in of.items(): self.fix(i, z)
        for i in left: self.fix(i, x); x += 1                                                                      # at most two places take the first numbers of B
        self.free = [i for i in self.free if self.hidden[i] is None]; self.B = (x, y); out = []
        for i in range(self.n):
            z = self.hidden[i] if self.hidden[i] is not None else x                                                # without a number yet: any number of B gives the same answer
            assert self.hidden[i] is not None or not x <= g[i] <= y
            if g[i] < z: out.append('>'); self.lo[i] = max(self.lo[i], g[i])
            elif g[i] > z: out.append('<'); self.hi[i] = min(self.hi[i], g[i])
            else: out.append('='); self.lo[i], self.hi[i] = z - 1, z + 1
        self.t += 1
        if self.t == 3:
            assert len(self.free) == y - x + 1 >= 2 * self.h - 2 and all(self.lo[i] < x and y < self.hi[i] for i in self.free)                     # a block again
            self.t = 0; self.block = (x, y); self.sizes.append(y - x + 1); self.lost.append(len(left))
        return out

    def order(self, rng):
        """An order that fits all answers, the last block by chance."""
        a, b = self.block; z = list(range(a, b + 1)); rng.shuffle(z); out = self.hidden[:]
        for i, y in zip(self.free, z): out[i] = y
        return out

# Plans. A plan is a function: all guesses and answers so far -> the next guess
def ranges(n, past):
    lo, hi = [1] * n, [n] * n
    for g, a in past:
        for i in range(n):
            if a[i] == '=': lo[i] = hi[i] = g[i]
            elif a[i] == '>': lo[i] = max(lo[i], g[i] + 1)
            else: hi[i] = min(hi[i], g[i] - 1)
    return lo, hi
def ranked(key):
    g = [0] * len(key)
    for k, i in enumerate(sorted(range(len(key)), key=lambda i: (key[i], i))): g[i] = k + 1
    return g
def middle(n, past): lo, hi = ranges(n, past); return ranked([a + b for a, b in zip(lo, hi)])
def possible(n, past):
    """An order that is still possible (the place that ends first gets the number)."""
    import heapq
    lo, hi = ranges(n, past); at = [[] for _ in range(n + 2)]; q = []; g = [0] * n
    for i in range(n): at[lo[i]].append(i)
    for y in range(1, n + 1):
        for i in at[y]: heapq.heappush(q, (hi[i], i))
        e, i = heapq.heappop(q); assert e >= y; g[i] = y
    return g
def chance(n, past): return random.Random(n * 1000 + len(past)).sample(range(1, n + 1), n)
def shifted(n, past):
    """A possible order, then the same a quarter further up or down, in turn."""
    k = len(past) % 3
    if k == 0: return possible(n, past)
    g = past[-k][0]; q = max(1, n >> (2 + 2 * (len(past) // 3))); return [(y - 1 + (q if k == 1 else -q)) % n + 1 for y in g]
def mirror(n, past):
    """Made against this opponent: it knows B. First any order, then the mirror image, then into B with all places that are closed in on both sides."""
    a, b = mirror.of.block; k = len(past) % 3; h = (b - a + 1) // 8; f = mirror.of.free; inside = set(f)
    def fill(want):
        used = set(want.values()); assert len(used) == len(want); spare = iter([y for y in range(1, n + 1) if y not in used]); return [want[i] if i in want else next(spare) for i in range(n)]
    if h < 1: return middle(n, past)
    if k == 0: mirror.first = {i: a + j for j, i in enumerate(f)}; return fill(mirror.first)
    a, b = mirror.start; x, y = mirror.of.B
    if k == 1: return fill({i: x + y - z for i, z in mirror.first.items() if i in inside and not x <= z <= y and 1 <= x + y - z <= n})
    near = sorted(f, key=lambda i: (max(x - mirror.first[i], mirror.first[i] - y), i))[:y - x + 1]; return fill({i: x + j for j, i in enumerate(near)})

def game(n, plan):
    """The opponent against a plan. Then the order it ends with is played once more, from the start and with a plain comparison: the same answers must come."""
    o = Opponent(n); mirror.of = o; past = []
    while True:
        if o.t == 0: mirror.start = o.block
        g = plan(n, past); assert sorted(g) == list(range(1, n + 1)); a = o.answer(g)
        if a is None: break
        past.append((g, a))
    for seed in range(3):
        h = o.order(random.Random(seed)); assert sorted(h) == list(range(1, n + 1))
        for g, a in past: assert [('=' if y == z else '>' if z > y else '<') for y, z in zip(g, h)] == a
    return o, past
def length(h, plan):
    n = len(h); past = []
    while True:
        g = plan(n, past); a = ['=' if y == z else '>' if z > y else '<' for y, z in zip(g, h)]; past.append((g, a))
        if g == h: return len(past)

if __name__ == '__main__':
    if len(sys.argv) > 1:
        o, past = game(int(sys.argv[1]), middle); h = o.order(random.Random(0)); print(*h); print('guesses with the rule to remember:', length(h, middle), file=sys.stderr); sys.exit()
    for name, plan in (('the rule to remember', middle), ('an order that is still possible', possible), ('shifted up and down', shifted), ('orders by chance', chance), ('made against this opponent', mirror)):
        for n in (16, 64, 100, 256, 500, 1024):
            o, past = game(n, plan); print(f'{name}: {n} numbers, blocks {o.sizes}, places lost {o.lost}, after {len(past)} guesses', end='')
            print(f', the whole game {max(length(o.order(random.Random(s)), plan) for s in range(5))}' if plan is middle else '', flush=True)
