"""rest.py : the chemisette, the cable collar and the first lace edging, where the text gives running totals."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from rows import *
o = lambda s: ops(clean(s)) if s else []
def row(name, n, pre, unit, k, last, end, say=None):
    P, U, E = o(pre), o(unit), o(end); A = o(last) if last is not None else None
    u = use(P)+k*use(U)+(use(A) if A else 0)+use(E); l = left(P)+k*left(U)+(left(A) if A else 0)+left(E)
    print(f'  {name:28} has {n:4} uses {u:4} leaves {l:4}', '' if u == n else '  ** DOES NOT FIT', '' if say in (None, l) else f'  ** the book says {say}'); return l
def cut(n, unit):
    """round of any length: whole repeats, and the last one worked as far as it goes"""
    U = o(unit); k, r = divmod(n, use(U)); l = k*left(U)
    for a, b, w in U:
        if a <= r and r > 0: l += b; r -= a
        elif r > 0 and a == b: l += r; r = 0
        elif r > 0: l += 1; r = 0
    return l
print("Baby's cap: the crown, last repeat worked as far as it goes"); n = 257
for k, s in [(4, 'knit 2 together, knit 8'), (5, 'make 1, knit 2 together'), (6, 'knit 2 together, knit 3'), (8, 'knit 2 together, knit 4'), (9, 'knit 2 together, knit 4')]: m = cut(n, s); print(f'  round {k}: {n} -> {m}'); n = m
print('  the book says 128')
print('Chemisette, after the point (23 stitches), with one repeat, then two ...'); n = 23
ED = 'make 1, knit 1, make 1, knit 2 together'
for m in range(1, 15):
    q = print if m in (1, 14) else (lambda *a: None)
    import builtins
    for name, P, U, E in [('row 1', 'knit 2 together, make 1, knit 1, make 1, knit 2, knit 2 together', 'make 1, knit 1, make 1, knit 2 together, knit 3, knit 2 together', 'make 1, knit 1, make 1, knit 2 together, knit 2, '+ED),
      ('row 3', 'knit 2 together, make 1, knit 1, make 1, knit 2, knit 2 together, make 1', 'knit 3, make 1, knit 2 together, knit 1, knit 2 together, make 1', 'knit 3, make 1, knit 2 together, knit 2, '+ED),
      ('row 5', 'knit 2 together, make 1, knit 1, make 1, knit 4, make 1, knit 2 together, knit 1, knit 2 together', 'make 1, knit 3, make 1, knit 2 together, knit 1, knit 2 together', 'make 1, knit 4, '+ED),
      ('row 7', 'knit 2 together, make 1, knit 1, make 1, knit 6, make 1, knit 3 together, make 1', 'knit 5, make 1, knit 3 together, make 1', 'knit 6, '+ED)]:
        u = use(o(P))+m*use(o(U))+use(o(E)); l = left(o(P))+m*left(o(U))+left(o(E)); assert u == n, (m, name, u, n); n = l
    if m in (1, 14, 22): print(f'  after {m} times these 8 rows: {n}')
print('  the book says 135 (all rows fit)'); assert n == 135
print('Chemisette, first side'); n = 61; B = 'knit 2 together, make 1, knit 1, make 1, knit 2 together'
def pearl(n): return n-1
n = row('row 1', n, B, 'knit 2 together, make 1, knit 1, make 1, knit 2 together, knit 3', 7, None, ''); n = pearl(n)
n = row('row 3', n, B+', knit 1', 'make 1, knit 3, make 1, knit 2 together, knit 1, knit 2 together', 6, 'make 1, knit 3, make 1, knit 2 together, knit 1', ''); n = pearl(n)
n = row('row 5', n, B, 'knit 1, make 1, knit 2 together, knit 1, knit 2 together, make 1, knit 2', 6, 'knit 1, make 1, knit 2 together, knit 1, knit 2 together, make 1, knit 1', ''); n = pearl(n)
n = row('row 7', n, B, 'knit 2, make 1, knit 3 together, make 1, knit 3', 6, 'knit 2, make 1, knit 3 together, make 1, knit 1', ''); n9 = n = pearl(n)
n = row('row 9 as printed', n, B, 'knit 2 together, knit 3, knit 2 together, make 1, knit 1', 6, None, 'knit 2 together, knit 3'); bad = pearl(n)
row('row 11 after that', bad, B+', knit 3', 'knit 2 together, make 1, knit 3, make 1, knit 2 together, knit 1', 6, None, '')
n = row('row 9 with one more make 1', n9, B, 'knit 2 together, knit 3, knit 2 together, make 1, knit 1, make 1', 6, None, 'knit 2 together, knit 3'); n = pearl(n)
n = row('row 11', n, B+', knit 3', 'knit 2 together, make 1, knit 3, make 1, knit 2 together, knit 1', 6, None, ''); n = pearl(n)
n = row('row 13', n, B+', knit 4', 'make 1, knit 2 together, knit 1, knit 2 together, make 1, knit 3', 5, 'make 1, knit 2 together, knit 1, knit 2 together, make 1, knit 1', ''); n = pearl(n)
n = row('row 15', n, B, 'knit 5, make 1, knit 3 together, make 1', 6, None, 'knit 1'); n = pearl(n); print('  then', n, '= 5 + 6 x 8:', n == 53)
print('Chemisette, other side'); n = 74-13; F = B
n = row('row 1', n, '', 'knit 3, knit 2 together, make 1, knit 1, make 1, knit 2 together', 7, None, F); n = pearl(n)
n = row('row 3', n, '', 'knit 1, knit 2 together, make 1, knit 3, make 1, knit 2 together', 6, 'knit 1, knit 2 together, make 1, knit 3, make 1, knit 1', F); n = pearl(n)
n = row('row 5', n, '', 'knit 1, make 1, knit 2 together, knit 1, knit 2 together, make 1, knit 2', 6, 'knit 1, make 1, knit 2 together, knit 1, knit 2 together, make 1, knit 1', F); n = pearl(n)
n = row('row 7', n, '', 'knit 1, make 1, knit 3 together, make 1, knit 4', 6, 'knit 1, make 1, knit 3 together, make 1, knit 2', F); n = pearl(n)
n = row('row 9', n, '', 'knit 3, knit 2 together, make 1, knit 1, make 1, knit 2 together', 6, None, 'knit 3, knit 2 together, '+F); n = pearl(n)
n = row('row 11', n, '', 'knit 1, knit 2 together, make 1, knit 3, make 1, knit 2 together', 6, None, 'knit 3, '+F); n = pearl(n)
n = row('row 13', n, '', 'knit 1, make 1, knit 2 together, knit 1, knit 2 together, make 1, knit 2', 6, None, 'knit 2, '+F); n = pearl(n)
n = row('row 15', n, '', 'knit 1, make 1, knit 3 together, make 1, knit 4', 6, None, 'knit 1, '+F); n = pearl(n); print('  then', n, n == 53)
print('Cable collar'); G = 'make 1, knit 2 together, knit 1, make 1, knit 2 together'; H = 'make 1, knit 2 together, knit 1'
row('row 1', 50, 'knit 7, make 1, knit 2 together, knit 8, '+G+', knit 10, '+G+', knit 10, '+H, '', 0, None, '')
row('row 2', 50, '', G+', pearl 9, knit 1', 2, None, G+', pearl 7, knit 1, make 1, knit 2 together, knit 5')
row('row 4, 12 left', 50-12, '', G+', pearl 9, knit 1', 2, None, G+', pearl 3')
row('row 5', 38, 'knit 5, '+G+', knit 10, '+G+', knit 10, '+H, '', 0, None, '')
row('row 6, 26 left', 50-26, G+', pearl 9, knit 1, '+G+', pearl 4', '', 0, None, '')
row('row 7', 24, 'knit 6, '+G+', knit 10, '+H, '', 0, None, ''); row('row 8, 41 left', 50-41, G+', pearl 4', '', 0, None, ''); row('row 9', 9, 'knit 6, '+H, '', 0, None, '')
row('row 11', 50, 'knit 7, make 1, knit 2 together, knit 6, knit 2, '+G+', knit 8, knit 2, '+G+', knit 8, knit 2, '+H, '', 0, None, '')
print('Manchette'); row('band, row 6, from 81', 81, '', 'make 4, knit 3 together, knit 3 together', 13, None, ''); n = row('band, row 12', 81, '', 'make 1, knit 2', 40, None, 'knit 1', 121); row('back to the band', 121, '', 'knit 1, knit 2 together', 40, None, 'knit 1', 84)
