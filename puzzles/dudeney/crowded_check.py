"""Reads a solver's answer for the crowded chessboard (variables 1..64 queens, 65..128 rooks, 129..192 bishops, 193..256 knights)
or a drawing, and checks it with rules written anew: python3 crowded_check.py FILE..."""
import sys, collections
def attacks(p, a, b):
    dy, dx = abs(a[0]-b[0]), abs(a[1]-b[1])
    return {'Q': dy == 0 or dx == 0 or dy == dx, 'R': dy == 0 or dx == 0, 'B': dy == dx, 'N': (dy, dx) in ((1, 2), (2, 1))}[p]
def check(rows):
    pc = [(rows[y][x], (y, x)) for y in range(len(rows)) for x in range(len(rows)) if rows[y][x] != '.']
    bad = [(p, a, b) for i, (p, a) in enumerate(pc) for q, b in pc[:i] if p == q and attacks(p, a, b)]
    return dict(collections.Counter(p for p, _ in pc)), len(pc), bad
if __name__ == '__main__':
    for f in sys.argv[1:]:
        t = open(f).read(); v = [int(x) for l in t.splitlines() if l.startswith('v') for x in l.split()[1:]]
        if v:
            g = [['.']*8 for _ in range(8)]; n = 0
            # the program numbers the four kinds square by square: queens 1-64, then rooks, bishops, knights
            for x in v:
                if 0 < x <= 256:
                    k, s = divmod(x-1, 64); assert g[s//8][s%8] == '.'; g[s//8][s%8] = 'QRBN'[k]; n += 1
            rows = [''.join(r) for r in g]
        else: rows = [l for l in t.split() if len(l) == 8]
        print(f); print('\n'.join('  ' + ' '.join(r) for r in rows)); print('  ', *check(rows))
