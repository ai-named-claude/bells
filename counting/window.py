"""window.py N : for which n and i does the simple reason for equal chances fail, that is, no number among n, n-1, ..., n-i+1 is coprime to all the others?
Only windows above the largest prime p <= n are looked at: p > n/2 is coprime to every other number up to n."""
import sys
N = int(sys.argv[1]); s = list(range(N + 1))
for p in range(2, int(N ** .5) + 1):
    if s[p] == p:
        for x in range(p * p, N + 1, p):
            if s[x] == x: s[x] = p
def primes(x):
    r = set()
    while x > 1: r.add(s[x]); x //= s[x]
    return r
p = 2; bad = []; longest = 0
for n in range(2, N + 1):
    if s[n] == n: p = n; seen = {}; run = []; continue
    if n < 4: continue
    run.append((n, primes(n))); longest = max(longest, len(run)); count = {}
    for i, (m, q) in enumerate(reversed(run), 1):                       # window m..n, i numbers
        for r in q: count[r] = count.get(r, 0) + 1
        if i > 1 and not any(all(count[r] == 1 for r in q2) for m2, q2 in run[-i:]): bad.append((n, i, m))
print(f'n up to {N}: {len(bad)} windows without a number coprime to the rest, for {len(set(b[0] for b in bad))} different n; longest run without a prime {longest}; the first (n, i, n-i+1):', bad[:14])
