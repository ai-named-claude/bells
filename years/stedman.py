"""The 10080 ways to be in a six of Stedman Triples (its first row and its kind), the 840 sixes, and where each call leads."""
IN = ((3, 1, 3, 1, 3), (1, 3, 1, 3, 1)); CALLS = 'pbs'
SWAPS = {1: (1, 3, 5), 3: (0, 3, 5), 7: (0, 2, 4), 5: (0, 2, 5), 0: (0, 2)}; OF = (7, 5, 0)
HOME = (1, 2, 3, 4, 5, 6, 7)
def ch(r, c):
    r = list(r)
    for i in SWAPS[c]: r[i], r[i+1] = r[i+1], r[i]
    return tuple(r)
def rows(r, k):
    out = [r]
    for c in IN[k]: r = ch(r, c); out.append(r)
    return out
num, S = {}, []
def add(r, k):
    if (r, k) not in num: num[r, k] = len(S); S.append((r, k))
    return num[r, k]
add(HOME, 1); nx = []; ROWS = []
for r, k in S: q = rows(r, k); ROWS.append(q); nx.append(tuple(add(ch(q[5], c), 1 - k) for c in OF))   # S grows while it is walked through
sixno, six = {}, []
for q in ROWS: six.append(sixno.setdefault(frozenset(q), len(sixno)))
assert len(S) == 10080 and len(sixno) == 840
pv = [[-1] * 3 for _ in S]
for v, a in enumerate(nx):
    for c, w in enumerate(a): pv[w][c] = v
def at(i, k):                 # the six of kind k in which rounds is row number i
    return next(num[q[0], k] for v, q in enumerate(ROWS) if S[v][1] == k and q[i] == HOME)
def ways(n):
    """(k, i, k2, j, calls): start in a six of kind k at its row i, end at row j of the last six (the same six, of kind k2), 'calls' calls. Rows of this six may not come twice."""
    out = []
    for k in (1, 0):
        for i in range(6):
            for j in range(6):
                w = n - (5 - i) - (j + 1)
                if w < 0 or w % 6: continue
                m = w // 6 + 1; k2 = 1 - k if m % 2 else k; a = ROWS[at(i, k)][i+1:] + ROWS[at(j, k2)][:j]
                if len(set(a)) == len(a): out.append((k, i, k2, j, m))
    return out
def text(n, k, i, calls): return f'{n} {k} {i} {calls}'
def ring(line):
    """from the calls alone: (number of changes, true?, back in rounds?)"""
    n, k, i, calls = line.split(); n, k, i = int(n), int(k), int(i); r, seen, at_, c = HOME, set(), i, 0
    for t in range(n):
        if at_ < 5: r = ch(r, IN[k][at_]); at_ += 1
        else: r = ch(r, OF[CALLS.index(calls[c])]); c += 1; k = 1 - k; at_ = 0
        if r in seen: return n, False, False
        seen.add(r)
    return n, True, r == HOME and c == len(calls)
