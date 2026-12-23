"""weak.py : for each game (i left or j right) the complete sets: one way of arriving for every town, so that the stops can be followed by one another in closed rounds that together have every town once. Counts sets and the numbers of rounds."""
import collections, itertools
from graphcheck import N, move
TOWNS = sorted(N); STATES = [(a, b) for b in TOWNS for a in N[b]]
def sets(p, b, limit=10**6):
    nx = {s: (move(s, p), move(s, b)) for s in STATES}; out = []; pre = collections.defaultdict(list)
    for s in STATES:
        for y in nx[s]: pre[y].append(s)
    # a permutation of the towns: choose for every used state a follower; search town by town: the state that is used there, and its follower, all followers different and used
    used, succ, taken = {}, {}, set()
    def put(todo):
        if len(out) >= limit: return
        if todo: s = todo[0]; opts = [(s, y) for y in dict.fromkeys(nx[s])]
        else:
            free = [t for t in TOWNS if t not in used]
            if not free: out.append(dict(succ)); return
            t = free[0]; opts = [((a, t), None) for a in N[t]]
        for s, y in opts:
            if y is None:
                used[s[1]] = s; put([s]); del used[s[1]]; continue
            if y in taken or (y[1] in used and used[y[1]] != y): continue
            new = y[1] not in used
            if new: used[y[1]] = y
            taken.add(y); succ[s] = y; put(todo[1:] + ([y] if new else [])); taken.discard(y); del succ[s]
            if new: del used[y[1]]
    put([]); return out
def rounds(m):
    seen, k = set(), 0
    for s in m:
        if s not in seen:
            k += 1
            while s not in seen: seen.add(s); s = m[s]
    return k
if __name__ == '__main__':
    for i in range(1, 5):
        for j in range(1, 5):
            S = sets('L' * i, 'R' * j); print(f'L{i} R{j}', 'walks (sets with calls)', len(S), 'sets', len({frozenset(m) for m in S}), 'rounds', dict(sorted(collections.Counter(map(rounds, S)).items())))
