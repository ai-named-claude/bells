"""gpu_stedman.py : the search of gpu.py for Stedman Triples, bobs only (attempt 10; a control for Erin, where the answer is known).

    python3 gpu_stedman.py GENERATORS SECONDS OUT T_LOW T_HIGH LEVELS GROUPS        W as in gpu.py, 14 numbers, each at most 10

GENERATORS: relabellings that must leave the solution as it is, as images of 1234567, with commas (2345167,...); none = no symmetry.
A start is a row and a kind of six: s (slow, 3.1.3.1.3) or q (quick, 1.3.1.3.1), written like 1234567q. Every six has six possible starts: three turns, two kinds. OUT gets lines of 840 starts."""
import itertools, re, sys
import gpu

RUN6 = r"""
#define ADD8(s,c0,c1,c2,c3) { uint k=s[0]&c0; s[0]^=c0; uint u=s[1]^c1, k2=(s[1]&c1)|(k&u); s[1]=u^k; u=s[2]^c2; k=(s[2]&c2)|(k2&u); s[2]=u^k2; u=s[3]^c3; k2=(s[3]&c3)|(k&u); s[3]=u^k; k=s[4]&k2; s[4]^=k2; k2=s[5]&k; s[5]^=k; k=s[6]&k2; s[6]^=k2; s[7]^=k; }
/* six choices; the turn to the next choice is the same for all 1024 searches of the group (1 to 5 places, d and 6 - d equally likely, so the rule stays fair) */
__kernel __attribute__((reqd_work_group_size(32,1,1))) void run(__global uint *S, __global uint4 *G, __global uint4 *P, __global const ushort *six, __global const ushort *tab, __global const uint *pr, uint moves, __global const ushort *gen) {
  uint g = get_group_id(0), l = get_local_id(0); __global uint *s = S + (size_t)g * K * 32 + l; uint4 q = G[g * 32 + l]; R4 r = {q.x, q.y, q.z, q.w}; q = P[g]; R4 h = {q.x, q.y, q.z, q.w};
  for (uint mv = 0; mv < moves; mv++) {
    uint z = mul_hi(rnd(&h), (uint)N), d1 = 1 + mul_hi(rnd(&h), 5u); uint a[6], n[6]; for (int j = 0; j < 6; j++) a[j] = s[six[z * 6 + j] * 32]; for (int j = 0; j < 6; j++) n[j] = a[(j + d1) % 6];
    uint O[8] = {0,0,0,0,0,0,0,0}, E[8] = {0,0,0,0,0,0,0,0}; __global const ushort *t = tab + z * 60; __global const ushort *gt = gen + z * 73;
    if (gt[0]) for (uint j = 0; j < gt[0]; j++) { uint X[6], Y[6], c0, c1, c2, c3; for (int i = 0; i < 6; i++) { uint u = gt[1 + j * 6 + i]; if (u >= 65500u) { X[i] = a[u - 65500u]; Y[i] = n[u - 65500u]; } else X[i] = Y[i] = s[u * 32]; }
      EN(X[0], X[1], X[2], X[3], X[4], X[5], c0, c1, c2, c3) ADD8(O,c0,c1,c2,c3) EN(Y[0], Y[1], Y[2], Y[3], Y[4], Y[5], c0, c1, c2, c3) ADD8(E,c0,c1,c2,c3) }
    else for (int j = 0; j < 6; j++) for (int side = 0; side < 2; side++) { uint x1 = s[t[0] * 32], x2 = s[t[1] * 32], x3 = s[t[2] * 32], x4 = s[t[3] * 32], x5 = s[t[4] * 32], c0, c1, c2, c3; t += 5;
      EN(a[j], x1, x2, x3, x4, x5, c0, c1, c2, c3) ADD8(O,c0,c1,c2,c3) EN(n[j], x1, x2, x3, x4, x5, c0, c1, c2, c3) ADD8(E,c0,c1,c2,c3) }
    uint k = ~0u, d[9]; for (int i = 0; i < 8; i++) { uint y = ~O[i]; d[i] = E[i] ^ y ^ k; k = (E[i] & y) | (k & (E[i] ^ y)); } d[8] = ~k;
    uint A = d[8] | (~d[7] & ~d[6] & ~d[5]); for (int i = 0; i < 5; i++) A &= d[8] | ~d[i] | bern(&r, pr[g * 5 + i]);
    for (int j = 0; j < 6; j++) s[six[z * 6 + j] * 32] = (A & n[j]) | (~A & a[j]); }
  G[g * 32 + l] = (uint4)(r.a, r.b, r.c, r.d); if (l == 0) P[g] = (uint4)(h.a, h.b, h.c, h.d); }
"""
FRESH6 = r"""
__kernel __attribute__((reqd_work_group_size(32,1,1))) void fresh(__global uint *S, __global uint4 *G, __global const ushort *six, __global const uint *mask) {
  uint g = get_group_id(0), l = get_local_id(0), m = mask[g * 32 + l]; if (!m) return; __global uint *s = S + (size_t)g * K * 32 + l; uint4 q = G[g * 32 + l]; R4 r = {q.x, q.y, q.z, q.w};
  for (uint z = 0; z < N; z++) { uint a = bern(&r, 21845), b = rnd(&r), c = rnd(&r), v[3]; v[0] = a; v[1] = ~a & b; v[2] = ~a & ~b; for (int j = 0; j < 6; j++) { uint k = six[z * 6 + j] * 32; s[k] = (s[k] & ~m) | (v[j % 3] & (j < 3 ? c : ~c) & m); } }
  G[g * 32 + l] = (uint4)(r.a, r.b, r.c, r.d); }
"""


def ring_on(row, places):                                                             # one change: the bells in the named places stay, the others swap in pairs
    r, i = list(row), 0
    while i < 7:
        if str(i + 1) in places: i += 1
        else: r[i], r[i + 1] = r[i + 1], r[i]; i += 2
    return ''.join(r)


def follow(start, call):
    row, kind = start[:7], start[7]
    for p in ('31313' if kind == 's' else '13131') + ('5' if call else '7'): row = ring_on(row, p)
    return row + ('q' if kind == 's' else 's')


def tables(gens):
    even = [''.join(p) for p in itertools.permutations('1234567') if not sum(p[i] > p[j] for i in range(7) for j in range(i + 1, 7)) % 2]
    rows = [r + k for k in 'sq' for r in even]; ident = {r: i for i, r in enumerate(rows)}
    plain = [ident[follow(s, 0)] for s in rows]; bob = [ident[follow(s, 1)] for s in rows]; back = {b: i for i, b in enumerate(bob)}
    top = list(range(5040))                                                             # classes under the relabellings
    def root(x):
        while top[x] != x: x = top[x]
        return x
    for g in ([] if gens == 'none' else gens.split(',')):
        m = dict(zip('1234567', g))
        for i, r in enumerate(rows): a, b = root(i), root(ident[''.join(m[c] for c in r[:7]) + r[7]]); top[max(a, b)] = min(a, b)
    names = sorted({root(i) for i in range(5040)}); num = {x: i for i, x in enumerate(names)}; cl = [num[root(i)] for i in range(5040)]
    sixes, six, seen = {}, [], set()
    for i, r in enumerate(rows): sixes.setdefault(r[3:7], []).append(i)
    for v in sixes.values():
        k = [cl[i] for i in v]
        if set(k) & seen: continue
        seen.update(k); assert len(set(k)) == 6, 'a six is turned in itself'; six.append(k)
    swap = lambda r: [r[3], r[5], r[4], r[0], r[2], r[1]]; ring, seen = [], set()
    for a in range(5040):
        b = back[plain[a]]; e = back[plain[b]]; assert back[plain[e]] == a and len({a, b, e}) == 3
        r = [cl[x] for x in (a, b, e, plain[a], plain[b], plain[e])]; key = (tuple(sorted(r[:3])), tuple(sorted(r[3:])))
        if key not in seen: seen.add(key); ring.append(r)
    at = {}
    for r in ring:
        for w in (r, swap(r)):
            for i in range(3): at.setdefault(w[i], []).append((r, w[i:3] + w[:i] + w[3 + i:] + w[3:3 + i]))
    tab, gen = [], []
    for k in six:
        near = {id(r): r for x in k for r, _ in at[x]}; rs = list(near.values()); usual = len(rs) == 12 and all(len(at[x]) == 2 for x in k) and all(sum(r.count(x) for x in k) == 1 for r in rs)
        for x in k:
            if usual: tab += at[x][0][1][1:] + at[x][1][1][1:]
            else: tab += [0] * 10
        gen += [0] * 73 if usual else ([len(rs)] + [65500 + k.index(x) if x in k else x for r in rs for x in r] + [0] * 72)[:73]
    return rows, cl, six, ring, tab, gen, []


a = gpu.SRC.index('/* six: 3 classes'); b = gpu.SRC.index('/* done: bit'); c = gpu.SRC.index('/* a fresh random'); d = gpu.SRC.index('__kernel void take')
gpu.SRC = gpu.SRC[:a] + RUN6 + gpu.SRC[b:c] + FRESH6 + gpu.SRC[d:]; gpu.tables = tables
if __name__ == '__main__': assert all(int(x) <= 10 for x in gpu.weights().values()); gpu.main()
