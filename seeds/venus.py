"""Orders 3, 7, 11, ... : colour the EVEN numbers. The corners are dots now, but the middle is an empty cross: a crossing.
Walk straight ahead there: does one way go through everything?   python3 venus.py"""
from rule import planetary, odd
from walk import rim, rooms
def cross(n, g, straight=True):
    w = [[not v for v in r] for r in odd(planetary(n))]; R = rim(n); N = len(R); pos = {c: i for i, c in enumerate(R)}; h = n//2; other = {}
    for part in rooms(w):
        e = sorted(pos[c] for c in part if c in pos)
        if len(e) == 4: e1 = [pos[0, h], pos[h, n-1], pos[n-1, h], pos[h, 0]]; other.update({e1[0]: e1[2], e1[2]: e1[0], e1[1]: e1[3], e1[3]: e1[1]})
        else: a, b = e; other[a] = b; other[b] = a
    at = (g+N//2) % N; courses = []; times = 0; mid = {pos[0, h], pos[h, n-1], pos[n-1, h], pos[h, 0]}
    while True:
        times += at in mid; at = other[at]; d = min((at-g) % N, (g-at) % N)
        if d in (0, N//2): break
        courses.append(N//4 - d//2); at = (2*g-at) % N
    return ('goal' if d == 0 else 'out again', courses, sorted(courses) == list(range(1, n-1)), 'through the middle', times, 'times')
for n in (3, 7, 11, 15, 19):
    R = rim(n); w = odd(planetary(n)); print(n, *[f'goal at {R[g]}: {cross(n, g)}' for g in range(len(R)//8+2) if w[R[g][0]][R[g][1]]], sep='\n   ')
