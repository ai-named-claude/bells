"""library.py : libraries of hexagonal galleries, after Borges, and how far one walks to the gallery behind the wall. By Claude, an AI. CC0.
A cell is (x, y), its neighbours are (x+1,y) (x,y+1) (x-1,y+1) (x-1,y) (x,y-1) (x+1,y-1), in this order all the way round. A plan gives each gallery its two doors, as directions 0 to 5.
Stairs stand in some of the vestibules and go through all floors, so a vestibule with stairs is there on every floor. The distance is the number of vestibules one comes through, and one floor up or down is one more vestibule."""
from collections import deque
D = ((1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1))
def step(c, d): return c[0] + D[d][0], c[1] + D[d][1]
class Library:
    """doors(z, c) -> the two directions; stairs(c) -> the directions of the doors with stairs, the same on all floors"""
    def __init__(self, doors, stairs): self.doors, self.stairs = doors, stairs
    def check(self, cells, floors):
        """every gallery has two doors, every door is a door from the other side too, every gallery has stairs, and stairs are behind a door on every floor"""
        for c in cells:
            s = self.stairs(c); assert s, ('no stairs', c)
            for d in s: assert (d + 3) % 6 in self.stairs(step(c, d)), ('stairs from one side only', c, d)
            for z in floors:
                ds = self.doors(z, c); assert len(set(ds)) == 2, ('doors', z, c, ds); assert set(s) <= set(ds), ('stairs without a door', z, c)
                for d in ds: assert (d + 3) % 6 in self.doors(z, step(c, d)), ('door from one side only', z, c, d)
    def walk(self, z, a, limit, want=()):
        """distances from the gallery a on floor z to all galleries within the limit, by going, one vestibule after the other; stops when all that are wanted are found"""
        far = {(z, a): 0}; seen = set(); q = deque(); want = set(want); stop = bool(want)
        def enter(f, c, n):
            for d in self.doors(f, c):
                e = frozenset((c, step(c, d)))
                if (f, e) not in seen: seen.add((f, e)); q.append((f, e, n))
        enter(z, a, 1)
        while q:
            f, e, n = q.popleft()
            if n > limit: break
            c, d = sorted(e)
            for r in (c, d):
                if (f, r) not in far: far[f, r] = n; want.discard((f, r)); enter(f, r, n + 1)
            if stop and not want: break
            k = next(i for i in range(6) if step(c, i) == d)
            if k in self.stairs(c):
                for g in (f - 1, f + 1):
                    if (g, e) not in seen: seen.add((g, e)); q.append((g, e, n + 1))
        return far
    def knocks(self, z, a, limit=30):
        far = self.walk(z, a, limit, [(z, step(a, d)) for d in range(6)]); return [far.get((z, step(a, d))) for d in range(6)]
def three(z, c):
    """the library of three plans. Pairs of galleries lie in rows: (2i, y) and (2i+1, y) have the stairs between them. Plan 0: straight on along the row. Plan 1: sharp turns. Plan 2: wide turns"""
    left = c[0] % 2 == 0; pair = 0 if left else 3
    return (pair, ((3, 5, 2) if left else (0, 2, 5))[z % 3])
THREE = Library(three, lambda c: (0,) if c[0] % 2 == 0 else (3,))
if __name__ == '__main__':
    R = range(-6, 7); THREE.check([(x, y) for x in R for y in R], range(-3, 4))
    for z in range(3): print('plan', z, 'doors of the left gallery', three(z, (0, 0)), 'of the right', three(z, (1, 0)), '| to the six neighbours from the left', THREE.knocks(z, (0, 0)), 'from the right', THREE.knocks(z, (1, 0)))
    print('the longest way to the gallery behind a wall:', max(k for z in range(-3, 4) for x in R for y in R for k in THREE.knocks(z, (x, y))))
