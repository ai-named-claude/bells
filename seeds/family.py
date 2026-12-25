"""A whole class of magic squares that give the seed, for every order n = 4k+1.  python3 family.py
Planetary square = n*q + s + 1, where q and s (each 0..n-1) belong to the cell. Rename the q's and the s's, each as you like, but keep even
numbers even, odd numbers odd and the middle one in its place: the square stays magic and the odd numbers stay where they are."""
import random, itertools, math
from rule import planetary, magic, odd, seed
def rename(n, pi, si): a = planetary(n); return [[n*pi[(v-1)//n] + si[(v-1) % n] + 1 for v in r] for r in a]
def keep(n):
    """all renamings allowed, as a generator (or a random one)"""
    h = n//2; ev = [i for i in range(0, n, 2) if i != h]; od = [i for i in range(1, n, 2) if i != h]
    def make(pe, po): d = {h: h}; d.update(zip(ev, pe)); d.update(zip(od, po)); return d
    return ev, od, make
def draw(n): ev, od, make = keep(n); f = lambda: make(random.sample(ev, len(ev)), random.sample(od, len(od))); return rename(n, f(), f())
def turn(a): return [list(r) for r in zip(*a[::-1])]
def eight(a): o = []; [(o.append(a), o.append([r[::-1] for r in a]), a := turn(a)) for _ in range(4)]; return o
if __name__ == '__main__':
    n = 5; ev, od, make = keep(n); R = [make(p, q) for p in itertools.permutations(ev) for q in itertools.permutations(od)]
    all5 = {str(rename(n, p, s)) for p in R for s in R}; kinds = {min(map(str, eight(eval(t)))) for t in all5}
    print('order 5:', len(all5), 'squares,', len(kinds), 'different up to turning and mirroring; all magic with the seed:', all(magic(eval(t)) and odd(eval(t)) == seed(5) for t in all5))
    for n in (9, 13, 17, 21, 25): h = n//2; bad = sum(not (magic(a := draw(n)) and odd(a) == seed(n)) for _ in range(300)); print(f'order {n}: 300 drawn, bad {bad}; different squares of the class, up to turning and mirroring: {math.factorial(h)**4//4:,}')
