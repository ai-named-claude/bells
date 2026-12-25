"""Draw the labyrinth from a seed in an n x n square and walk it.   python3 walk.py
Wall cells on the rim are the points to be joined, the empty rim cells between them are the gaps. The classical way: join the two points next to
one gap (it becomes the goal), then the next two around them, and so on; the gap opposite is the entrance. Corridor i lies between arc i and i+1."""
from rule import planetary, odd, seed, show
def rim(n): h = n-1; return [(0, i) for i in range(h)]+[(i, h) for i in range(h)]+[(h, h-i) for i in range(h)]+[(h-i, 0) for i in range(h)]
def rooms(w):
    """the connected parts of the empty cells (side by side), as lists"""
    n = len(w); seen = {}; out = []
    for s in ((y, x) for y in range(n) for x in range(n) if not w[y][x]):
        if s in seen: continue
        part, todo = [], [s]; seen[s] = len(out)
        while todo:
            y, x = todo.pop(); part.append((y, x))
            for q in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
                if 0 <= q[0] < n and 0 <= q[1] < n and not w[q[0]][q[1]] and q not in seen: seen[q] = len(out); todo.append(q)
        out.append(part)
    return out
def walk(w, goal=None):
    n = len(w); R = rim(n); N = len(R); alt = all(w[a[0]][a[1]] != w[b[0]][b[1]] for a, b in zip(R, R[1:]+R[:1]))
    if not alt: return 'the rim does not go wall, gap, wall, gap'
    pos = {c: i for i, c in enumerate(R)}; g = pos[goal or (0, n//2+1)]; assert not w[R[g][0]][R[g][1]]
    other = {}
    for part in rooms(w):
        e = [pos[c] for c in part if c in pos]
        if len(e) != 2: return f'a room with {len(e)} doors ({len(part)} cells): the way branches there'
        other[e[0]] = e[1]; other[e[1]] = e[0]
    at = (g + N//2) % N; courses = []                              # start outside, in the gap opposite the goal
    while True:
        at = other[at]; d = min((at-g) % N, (g-at) % N)            # out of the seed at another gap; d = 0: the goal, d = 2, 4, ...: corridor d/2
        if d == 0: break
        if d == N//2: return 'comes out again without having met the goal', courses
        courses.append(N//4 - d//2); at = (2*g - at) % N           # courses numbered from outside
    return courses
if __name__ == '__main__':
    for n in (5, 9, 13, 17, 21): c = walk(odd(planetary(n))); print(n, len(c), 'courses, all used once:', sorted(c) == list(range(1, n-1)), c)
    for n in (3, 7, 11): print(n, 'odd numbers:', walk(odd(planetary(n)))); print(n, 'even numbers:', walk([[not v for v in r] for r in odd(planetary(n))], (0, n//2)))
    print(show([[not v for v in r] for r in odd(planetary(7))]))
