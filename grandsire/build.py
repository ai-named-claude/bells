"""build.py FILE : takes "FOUND ... Q-sets: ..." of two_sat, looks for all places where two singles join the two round blocks, prints the calls (one letter for each lead)."""
import re, sys
from cover2 import change, structure
rows, P, B, q, Q, b, even = structure(); ix = {r: i for i, r in enumerate(rows)}
def single(r):
    for p in [{3}, {1}] + [{7}, {1}] * 5 + [{3}, {1, 2, 3}]: r = change(r, p)
    return r
S = [ix[single(r)] for r in rows]
for line in open(sys.argv[1]) if __name__ == "__main__" else []:
    m = re.match(r'FOUND.*Q-sets:([ \d]+)', line)
    if not m: continue
    on = set(map(int, m[1].split())); out = {b[x] for k in on for x in Q[k] if not even[x]}; rung = [x for x in range(720) if (b[x] in out) != even[x]]
    if not out: untouched = set(range(120)) - {b[x] for k in on for x in Q[k]}; out = untouched; rung = [x for x in range(720) if (b[x] in out) != even[x]]
    n = 0; done = set()
    for x in rung:
        if not even[x] or q[x] in on or S[x] not in rung: continue
        y = S[x]; calls = 's'; sing = 1; seen = {x}
        while y != x and y not in seen and len(calls) < 361:
            seen.add(y)
            if sing == 1 and q[y] not in on and S[y] == B[x]: calls += 's'; sing = 2; y = B[x]
            elif q[y] in on: calls += 'p'; y = P[y]
            else: calls += 'b'; y = B[y]
        if y == x and len(calls) == 360 and sing == 2:
            n += 1
            if n <= int(sys.argv[2] if len(sys.argv) > 2 else 3): print(calls)
    print('Q-sets plained', len(on), '| blocks out of course', len(out), '| places for the two singles', n)
