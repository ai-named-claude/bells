"""The planetary magic squares of odd order (Saturn 3, Mars 5, Venus 7, Moon 9, ...) and the seed of the classical labyrinth.
Rule to test: count rows and columns from the middle; the number in cell (x, y) is odd exactly when the smaller of |x|, |y| is even."""
def planetary(n):
    """As in the old books and in Gerofsky et al. (Bridges 2025): 1 just below the middle, then diagonally down to the right; blocked: two cells down."""
    a = [[0]*n for _ in range(n)]; r, c = n//2+1, n//2
    for k in range(1, n*n+1):
        a[r % n][c % n] = k
        if k % n: r, c = r+1, c+1
        else: r += 2
        assert k == n*n or not a[r % n][c % n]
    return a
def magic(a):
    n = len(a); s = n*(n*n+1)//2
    return sorted(sum(a, [])) == list(range(1, n*n+1)) and all(sum(r) == s for r in a) and all(sum(c) == s for c in zip(*a)) and sum(a[i][i] for i in range(n)) == s == sum(a[i][n-1-i] for i in range(n))
def seed(n):
    h = n//2; return [[min(abs(x), abs(y)) % 2 == 0 for x in range(-h, h+1)] for y in range(-h, h+1)]
odd = lambda a: [[v % 2 == 1 for v in r] for r in a]
show = lambda s: '\n'.join(''.join(' #'[v]*2 for v in r) for r in s)
# Mars and Moon as they stand in the old tables
MARS = [[11, 24, 7, 20, 3], [4, 12, 25, 8, 16], [17, 5, 13, 21, 9], [10, 18, 1, 14, 22], [23, 6, 19, 2, 15]]
MOON = [[37, 78, 29, 70, 21, 62, 13, 54, 5], [6, 38, 79, 30, 71, 22, 63, 14, 46], [47, 7, 39, 80, 31, 72, 23, 55, 15], [16, 48, 8, 40, 81, 32, 64, 24, 56], [57, 17, 49, 9, 41, 73, 33, 65, 25], [26, 58, 18, 50, 1, 42, 74, 34, 66], [67, 27, 59, 10, 51, 2, 43, 75, 35], [36, 68, 19, 60, 11, 52, 3, 44, 76], [77, 28, 69, 20, 61, 12, 53, 4, 45]]
if __name__ == '__main__':
    print('Mars as made', planetary(5) == MARS, '| Moon as made', planetary(9) == MOON)
    ok = [n for n in range(3, 200, 2) if magic(planetary(n)) and odd(planetary(n)) == seed(n)]; print('orders 3 to 199: rule holds in', len(ok), 'of', len(range(3, 200, 2)))
    for n in (3, 5, 7, 9): print(f'\norder {n}'); print(show(odd(planetary(n))))
