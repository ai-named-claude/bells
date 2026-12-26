"""Goal positions for the prisoners: python3 targets.py knights | knightsany | magic"""
import sys, itertools
def knight(w, h):
    c = [(y, x) for y in range(h) for x in range(w)]
    return {i: [j for j, b in enumerate(c) if {abs(a[0]-b[0]), abs(a[1]-b[1])} == {1, 2}] for i, a in enumerate(c)}
def paths(adj, n, cells):
    out = []
    def go(p, used):
        if len(p) == n: out.append(tuple(p)); return
        for j in adj[p[-1]]:
            if j in cells and not used >> j & 1: p.append(j); go(p, used | 1 << j); p.pop()
    for s in sorted(cells): go([s], 1 << s)
    return out
def magic():
    out = []
    s = [None]*16; S = 30
    def go(k, used):
        order = [0, 1, 2, 3, 4, 8, 12, 5, 9, 6, 7, 10, 11, 13, 14, 15]
        if k == 16: out.append(tuple(s)); return
        i = order[k]
        forced = None
        def need(*c): return S - sum(s[j] for j in c)
        if i == 3: forced = need(0, 1, 2)
        elif i == 12: forced = need(0, 4, 8)
        elif i == 6: forced = need(3, 9, 12)
        elif i == 7: forced = need(4, 5, 6)
        elif i == 11: forced = need(8, 9, 10)
        elif i == 13: forced = need(1, 5, 9)
        elif i == 14: forced = need(2, 6, 10)
        elif i == 15: forced = need(0, 5, 10)
        for v in ([forced] if forced is not None else range(16)):
            if 0 <= v < 16 and not used >> v & 1:
                s[i] = v
                if i == 15 and (sum(s[12:16]) != S or s[3]+s[7]+s[11]+s[15] != S): continue
                go(k+1, used | 1 << v)
        s[i] = None
    go(0, 0)
    return out
if __name__ == '__main__':
    a = knight(4, 4)
    if sys.argv[1] == 'magic':
        m = magic(); assert len(m) == 7040, len(m)
        for q in m: print(*q)
    else:
        n = 0
        for hole in ([15] if sys.argv[1] == 'knights' else range(16)):
            for p in paths(a, 15, set(range(16)) - {hole}):
                q = [0]*16
                for i, c in enumerate(p): q[c] = i+1
                print(*q); n += 1
        print(n, 'paths', file=sys.stderr)
