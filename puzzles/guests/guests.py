"""guests.py : how far one gets with seven guests and three chairs. A state is x1..x7: x1 x2 x3 at the table (x2 has sat longest), x5 at the door, x4 x6 x7 waiting (x4 has just got up, x7 has waited longest).
One step: x5 sits down in the place of x2, who joins the waiting; then x4 (b, the bob) or x7 (p, the plain) goes to the door. A scene is (x4, x5, x6, x7).
Checks that this is Erin Triples, and plays: coin tosses, fixed habits, a look ahead."""
import os, random, statistics, sys, itertools
def step(s, c): a = s[2] + s[0] + s[4] + s[1]; return a + (s[6] + s[3] + s[5] if c == 'p' else s[3] + s[5] + s[6] if c == 'b' else s[5] + s[6] + s[3])
def change(r, p):
    l = list(r); i = 0
    while i < 7:
        if i + 1 == p: i += 1
        else: l[i], l[i + 1] = l[i + 1], l[i]; i += 2
    return ''.join(l)
def erin(s, c):
    for p in (3, 1, 3, 1, 3, 7 if c == 'p' else 5): s = change(s, p)
    return s
assert all(step(''.join(s), c) == erin(''.join(s), c) for s in itertools.permutations('1234567') for c in 'pb')
def play(choose, g):
    s = '1234567'; seen = {s[3:]}
    while True:
        o = [c for c in 'pb' if step(s, c)[3:] not in seen]
        if not o: return len(seen)
        s = step(s, choose(s, o, seen, g)); seen.add(s[3:])
def ways(s, seen): return sum(step(s, c)[3:] not in seen for c in 'pb')
def careful(s, o, seen, g):                      # the choice after which there are fewer ways on, but not none
    k = []
    for c in o:
        t = step(s, c); w = ways(t, seen | {t[3:]}); k.append((w == 0, w, g.random(), c))
    return min(k)[3]
def few_entries(s, o, seen, g):                 # rather go where few other scenes still lead to
    pre = lambda t: sum(step(u, c)[3:] == t[3:] and u[3:] not in seen for x in (t[3:],) for u in back(t) for c in 'pb')
    return min((pre(step(s, c)), ways(step(s, c), seen), g.random(), c) for c in o)[3]
def back(t):
    """all states that lead to the scene of t"""
    r = []
    for q in (t, t[1] + t[2] + t[0] + t[3:], t[2] + t[0] + t[1] + t[3:]):
        for c in 'pb':
            a = {0: q[1], 1: q[3], 2: q[0], 4: q[2]}
            if c == 'p': a.update({6: q[4], 3: q[5], 5: q[6]})
            else: a.update({3: q[4], 5: q[5], 6: q[6]})
            r.append(''.join(a[i] for i in range(7)))
    return r
if __name__ == '__main__':
    g = random.Random(1)
    for name, f, n in (('coin toss', lambda s, o, seen, g: g.choice(o), 2000), ('the newest whenever possible', lambda s, o, seen, g: 'b' if 'b' in o else 'p', 1), ('the longest whenever possible', lambda s, o, seen, g: 'p' if 'p' in o else 'b', 1), ('fewest ways on', careful, 1000), ('fewest other ways in', few_entries, 1000)):
        k = sorted(play(f, g) for _ in range(n)); print(f'{name:32} scenes: median {k[len(k)//2]}, best {k[-1]}, worst {k[0]} of {n}')
