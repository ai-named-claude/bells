"""Conway's lozenge squares, built as MathWorld describes them (the odd numbers along diagonals in a central diamond, the even ones of the same
diagonal on its continuation, wrapped round), and moved: do they hold the seed?   python3 lozenge.py"""
from rule import magic, odd, seed
from diamond import a, diamond
def lozenge(n):
    h = n//2; s = [[0]*n for _ in range(n)]; todo = list(range(1, n*n+1)); r, c = h, 0            # begins at the left corner of the diamond
    for d in range(n):
        group = todo[d*n:d*n+n]; odds = [v for v in group if v % 2]; evens = [v for v in group if v % 2 == 0]
        line = [((r-k) % n, (c+k) % n) for k in range(n)]                                          # up to the right
        for cell, v in zip(line, odds+evens): s[cell[0]][cell[1]] = v
        r, c = (r+1, c) if d % 2 else (r, c+1)                                                     # the next diagonal starts right of it or below, in turn
    return s
def back(sq):
    n = len(sq); h = n//2; to = lambda i: h + (1 if i >= h else -1)*a(abs(i-h), h); return [[sq[to(y)][to(x)] for x in range(n)] for y in range(n)]
if __name__ == '__main__':
    print('\n'.join(' '.join(f'{v:3}' for v in r) for r in lozenge(5)))
    N = range(3, 100, 2); print('orders 3 to 99: magic', sum(magic(lozenge(n)) for n in N), '| odd numbers in the diamond', sum(odd(lozenge(n)) == diamond(n) for n in N), '| moved: magic, odd numbers where the rule says', sum(magic(back(lozenge(n))) and odd(back(lozenge(n))) == seed(n) for n in N), 'of', len(N))
