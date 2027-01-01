"""check.py : everything README.md says about single libraries, by walking. Needs only library.py. By Claude, an AI. CC0."""
import random
from collections import Counter
from library import Library, THREE, three, step, D
def battlement(z, c):
    """two plans in turn. Pairs with stairs between them lie like bricks. On even floors the galleries of even rows have their other door downwards (direction 4) and those of odd rows upwards (1), on odd floors the other way round"""
    left = (c[0] - c[1]) % 2 == 0; up = (c[1] + z) % 2 == 1; return (0 if left else 3, 1 if up else 4)
BATTLEMENT = Library(battlement, lambda c: (0,) if (c[0] - c[1]) % 2 == 0 else (3,))
MILLEN = Library(lambda z, c: three(1 + z % 2, c), THREE.stairs)          # as I read figure 5 of Millen 2015
STRAIGHT = Library(lambda z, c: three(0, c), THREE.stairs)
def spiral(rings):
    """one corridor through all galleries: two arms that wind round each other. Ring k holds the 6k + 2 galleries at k steps from the pair (0, 0), (1, 0); each arm takes half of it"""
    def far(c, p): x, y = c[0] - p[0], c[1] - p[1]; return max(abs(x), abs(y), abs(x + y))
    turn = lambda c: (1 - c[0], -c[1]); arm = [(0, 0)]; used = {(0, 0), (1, 0)}
    for k in range(1, rings + 1):
        ring = {(x, y) for x in range(-k - 1, k + 3) for y in range(-k - 1, k + 2) if min(far((x, y), (0, 0)), far((x, y), (1, 0))) == k}; assert len(ring) == 6 * k + 2
        # once round the ring, always to the neighbour on the same side
        at = arm[-1]; start = [step(at, d) for d in range(6) if step(at, d) in ring]
        def half(s, sense):
            way = [s]
            while len(way) < 3 * k + 1:
                nx = [step(way[-1], d) for d in range(6) if step(way[-1], d) in ring and step(way[-1], d) not in way]
                if len(way) == 1:
                    cr = lambda c: ((s[0] - .5) + (s[1]) / 2) * c[1] - s[1] * ((c[0] - .5) + c[1] / 2); nx = [c for c in nx if cr(c) * sense > 0]
                if len(nx) != 1: return None
                way.append(nx[0])
            return way if len(set(way) | {turn(c) for c in way}) == 6 * k + 2 else None
        good = [w for s in start for w in [half(s, 1)] if w]; assert good, ('ring', k); good.sort(key=lambda w: -sum(step(w[-1], d) in ring for d in range(6)))
        for w in good:
            nxt = [1 for d in range(6)]; arm += w; break
        used |= set(arm) | {turn(c) for c in arm}
    line = [turn(c) for c in reversed(arm)] + arm
    return line
if __name__ == '__main__':
    R = [(x, y) for x in range(-8, 9) for y in range(-8, 9)]; Z = range(-2, 4)
    for name, L in (('two plans, battlements', BATTLEMENT), ('three plans', THREE), ('Millen 2015', MILLEN)):
        L.check(R, Z); k = Counter(tuple(sorted(L.knocks(z, c))) for z in Z for c in R); print(f'{name}: longest {max(max(a) for a in k)}, mean {sum(sum(a) * n for a, n in k.items()) / 6 / sum(k.values()):.3f} | ways to the six neighbours and how often:', dict(k))
    # the same library on squared paper: galleries are squares, and only the directions 0, 1, 3, 4 (right, up, left, down) are walls
    k = Counter(tuple(sorted(L.knocks(z, c)[d] for d in (0, 1, 3, 4))) for L in (BATTLEMENT,) for z in Z for c in R); side = {(b - a) % 6 for z in Z for c in R for a, b in [sorted(BATTLEMENT.doors(z, c))]}; assert all({d % 3 for d in BATTLEMENT.doors(z, c)} == {0, 1} for z in Z for c in R)
    print('squares, battlements: every gallery has one door to the left or right and one up or down; ways to the four neighbours and how often:', dict(k))
    L = spiral(25); pos = {c: i for i, c in enumerate(L)}; assert len(pos) == len(L) and all(b in [step(a, d) for d in range(6)] for a, b in zip(L, L[1:]))
    inner = [c for c in L if all(step(c, d) in pos for d in range(6))]; print('spiral:', len(L), 'galleries in one corridor; the longest way to a neighbour, by rings:', [max(abs(pos[c] - pos[step(c, d)]) for c in inner for d in range(6) if min(max(abs(c[0] - p), abs(c[1]), abs(c[0] - p + c[1])) for p in (0, 1)) == k) for k in range(1, 10)])
