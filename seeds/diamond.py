"""Labyrinth squares and diamond squares are the same squares with rows and columns moved.   python3 diamond.py
Count rows and columns from the middle, h = (n-1)/2. Send distance m to a(m) = m/2 if m is even, h - (m-1)/2 if m is odd, on both sides of the
middle, for rows and columns alike. Then: smaller of |x|,|y| even  <=>  a(|x|) + a(|y|) <= h  (the diamond)."""
from rule import planetary, magic, odd, seed, show
def a(m, h): return m//2 if m % 2 == 0 else h - (m-1)//2
def move(sq):
    n = len(sq); h = n//2; to = lambda i: h + (1 if i >= h else -1)*a(abs(i-h), h); out = [[0]*n for _ in range(n)]
    for y in range(n):
        for x in range(n): out[to(y)][to(x)] = sq[y][x]
    return out
def diamond(n): h = n//2; return [[abs(x)+abs(y) <= h for x in range(-h, h+1)] for y in range(-h, h+1)]
if __name__ == '__main__':
    N = range(3, 200, 2); print('rows and columns moved: the seed becomes the diamond in', sum(move(seed(n)) == diamond(n) for n in N), 'of', len(N), 'orders; the moved planetary square is magic in', sum(magic(move(planetary(n))) for n in N))
    for n in (5, 9): m = move(planetary(n)); print('\n'.join(' '.join(f'{v:3}' for v in r) for r in m)); print()
    import seed5; from multiprocessing import Pool
    with Pool() as pool: R = [x for y in pool.map(seed5.run, seed5.O, 1) for x in y]
    D = {str(move(q)) for q in R}
    print('order 5: labyrinth squares', len(R), '-> diamond squares', len(D), 'all magic, all diamond:', all(magic(s := eval(t)) and odd(s) == diamond(5) for t in D))
