"""gpu.py : random repair for weak solutions of Erin Triples on a graphics card (attempt 9). Host side in plain Python with ctypes and OpenCL, nothing to install.

    python3 gpu.py MAP SECONDS OUT [T_LOW T_HIGH LEVELS] [GROUPS]      search; OUT gets every solution as a line of 840 starts, at once; environment W: the weights, see weights()
    python3 gpu.py MAP test                                            the three checks

MAP: "row class" for the 2520 starts (a group of relabellings; one.map = none).
How. 32 work items x 32 bits = 1024 independent searches share one stream of places (which six is tried next) and have their own dice. The state is one word per class of starts: bit b says
whether search b uses this start. The cost is the number of wrong rings (three starts, three successors), counted by |out - in|, at least 1, as in local2.cpp. All arithmetic is bit-sliced.
Every step of the card is short (about 20 ms), because the screen hangs on it too."""
import array, ctypes as C, itertools, math, os, subprocess, sys, time

SRC = r"""
typedef struct { uint a, b, c, d; } R4;
static inline uint rnd(R4 *s) { uint t = s->d, x = s->a; s->d = s->c; s->c = s->b; s->b = x; t ^= t << 11; t ^= t >> 8; s->a = t ^ x ^ (x >> 19); return s->a; }
#ifndef BITS
#define BITS 16
#endif
static inline uint bern(R4 *s, uint p) { uint r = 0; for (int i = 16 - BITS; i < 16; i++) { uint w = rnd(s), m = 0u - ((p >> i) & 1u); r = (r & w) | (m & (r | w)); } return r; }   /* chance p / 65536 */
/* cost of a ring as a two-bit number; o0 has the successors i0 and i2, o1: i1 i0, o2: i2 i1; so the pairs that do not fit are o0 i1, o1 i2, o2 i0 */
#define COST(o0,o1,o2,i0,i1,i2,c0,c1) { uint a0=(o0)^(o1)^(o2), a1=((o0)&(o1))|((o2)&((o0)|(o1))), b0=(i0)^(i1)^(i2), b1=((i0)&(i1))|((i2)&((i0)|(i1))); uint x=a0^b0; \
  uint mis=a0&~a1&b0&~b1&(((o0)&(i1))|((o1)&(i2))|((o2)&(i0))), d3=x&(a1^b1)&~(a1^a0)&~(b1^b0), d2=~x&(a1^b1), d1=x&~d3; \
  c0=0; c1=0; if (E1&1) c0|=d1; if (E1&2) c1|=d1; if (E2&1) c0|=d2; if (E2&2) c1|=d2; if (E3&1) c0|=d3; if (E3&2) c1|=d3; if (EM&1) c0|=mis; if (EM&2) c1|=mis; }   /* costs for |out-in| = 1, 2, 3 and for one and one that do not fit */
#define BIT(v,ind) if ((v)&1) c0|=(ind); if ((v)&2) c1|=(ind); if ((v)&4) c2|=(ind); if ((v)&8) c3|=(ind);
/* what the search counts: an own weight 0..15 for each pattern by the numbers of starts and successors; one and one: plain, bob, or not fitting (WM); two and two: both plain, both bob, one of each */
#define EN(o0,o1,o2,i0,i1,i2,c0,c1,c2,c3) { uint a0=(o0)^(o1)^(o2), a1=((o0)&(o1))|((o2)&((o0)|(o1))), b0=(i0)^(i1)^(i2), b1=((i0)&(i1))|((i2)&((i0)|(i1))); uint x=a0^b0, y=a1^b1; \
  uint sam=~(((o0)^(i0))|((o1)^(i1))|((o2)^(i2))), shf=~(((o0)^(i1))|((o1)^(i2))|((o2)^(i0))), eq=~x&~y, e1=eq&~a1&a0, e2=eq&a1&~a0; c0=0; c1=0; c2=0; c3=0; \
  BIT(W00,eq&~a1&~a0) BIT(W1P,e1&sam) BIT(W1B,e1&~sam&~shf) BIT(WM,e1&shf) BIT(WPP,e2&sam) BIT(WBB,e2&~sam&~shf) BIT(WPB,e2&shf) BIT(W33,eq&a1&a0) \
  BIT(W01,x&~y&~a1) BIT(W23,x&~y&a1) BIT(W12,x&y&(a1^a0)) BIT(W03,x&y&~(a1^a0)) BIT(W02,~x&y&~a0) BIT(W13,~x&y&a0) }
#define ADD(s,c0,c1,c2,c3) { uint k=s[0]&c0; s[0]^=c0; uint u=s[1]^c1, k2=(s[1]&c1)|(k&u); s[1]=u^k; u=s[2]^c2; k=(s[2]&c2)|(k2&u); s[2]=u^k2; u=s[3]^c3; k2=(s[3]&c3)|(k&u); s[3]=u^k; k=s[4]&k2; s[4]^=k2; k2=s[5]&k; s[5]^=k; s[6]^=k2; }

/* six: 3 classes; ring tables: for class j of a six its out-ring turned so that the class is o0 (others: o1 o2 i0 i1 i2), and its in-ring turned so that it is i0 (others: o0 o1 o2 i1 i2) */
__kernel __attribute__((reqd_work_group_size(32,1,1))) void run(__global uint *S, __global uint4 *G, __global uint4 *P, __global const ushort *six, __global const ushort *tab, __global const uint *pr, uint moves, __global const ushort *gen) {
  uint g = get_group_id(0), l = get_local_id(0); __global uint *s = S + (size_t)g * K * 32 + l; uint4 q = G[g * 32 + l]; R4 r = {q.x, q.y, q.z, q.w}; q = P[g]; R4 h = {q.x, q.y, q.z, q.w};
  for (uint mv = 0; mv < moves; mv++) {
    uint z = mul_hi(rnd(&h), (uint)N); uint k0 = six[z * 3], k1 = six[z * 3 + 1], k2 = six[z * 3 + 2]; uint a[3], n[3]; a[0] = s[k0 * 32]; a[1] = s[k1 * 32]; a[2] = s[k2 * 32];
    uint w = rnd(&r); n[0] = (w & a[2]) | (~w & a[1]); n[1] = (w & a[0]) | (~w & a[2]); n[2] = (w & a[1]) | (~w & a[0]);
    uint O[7] = {0,0,0,0,0,0,0}, E[7] = {0,0,0,0,0,0,0}; __global const ushort *t = tab + z * 30;
    __global const ushort *gt = gen + z * 37;                    /* 0: the usual case; else number of rings, then six entries for each, 65532 + j = class j of this six */
    if (gt[0]) for (uint j = 0; j < gt[0]; j++) { uint X[6], Y[6], c0, c1, c2, c3; for (int i = 0; i < 6; i++) { uint u = gt[1 + j * 6 + i]; if (u >= 65532u) { X[i] = a[u - 65532u]; Y[i] = n[u - 65532u]; } else X[i] = Y[i] = s[u * 32]; }
      EN(X[0], X[1], X[2], X[3], X[4], X[5], c0, c1, c2, c3) ADD(O,c0,c1,c2,c3) EN(Y[0], Y[1], Y[2], Y[3], Y[4], Y[5], c0, c1, c2, c3) ADD(E,c0,c1,c2,c3) }
    else for (int j = 0; j < 3; j++) { uint x1 = s[t[0] * 32], x2 = s[t[1] * 32], x3 = s[t[2] * 32], x4 = s[t[3] * 32], x5 = s[t[4] * 32], c0, c1, c2, c3; t += 5;
      EN(a[j], x1, x2, x3, x4, x5, c0, c1, c2, c3) ADD(O,c0,c1,c2,c3) EN(n[j], x1, x2, x3, x4, x5, c0, c1, c2, c3) ADD(E,c0,c1,c2,c3)
      x1 = s[t[0] * 32]; x2 = s[t[1] * 32]; x3 = s[t[2] * 32]; x4 = s[t[3] * 32]; x5 = s[t[4] * 32]; t += 5;
      EN(x1, x2, x3, a[j], x4, x5, c0, c1, c2, c3) ADD(O,c0,c1,c2,c3) EN(x1, x2, x3, n[j], x4, x5, c0, c1, c2, c3) ADD(E,c0,c1,c2,c3) }
    uint k = ~0u, d[8]; for (int i = 0; i < 7; i++) { uint y = ~O[i]; d[i] = E[i] ^ y ^ k; k = (E[i] & y) | (k & (E[i] ^ y)); } d[7] = ~k;      /* new - old, two's complement */
    uint A = d[7] | (~d[6] & ~d[5]); for (int i = 0; i < 5; i++) A &= d[7] | ~d[i] | bern(&r, pr[g * 5 + i]);
    s[k0 * 32] = (A & n[0]) | (~A & a[0]); s[k1 * 32] = (A & n[1]) | (~A & a[1]); s[k2 * 32] = (A & n[2]) | (~A & a[2]); }
  G[g * 32 + l] = (uint4)(r.a, r.b, r.c, r.d); if (l == 0) P[g] = (uint4)(h.a, h.b, h.c, h.d); }

#ifdef PAR
/* the same, PAR moves at once in sixes that have no ring in common (table mates); only for maps without special sixes. All reading comes first, so that the card can wait for all of it together */
__kernel __attribute__((reqd_work_group_size(32,1,1))) void fast(__global uint *S, __global uint4 *G, __global uint4 *P, __global const ushort *six, __global const ushort *tab, __global const uint *pr, uint moves, __global const ushort *mates) {
  uint g = get_group_id(0), l = get_local_id(0); __global uint *s = S + (size_t)g * K * 32 + l; uint4 q = G[g * 32 + l]; R4 r = {q.x, q.y, q.z, q.w}; q = P[g]; R4 h = {q.x, q.y, q.z, q.w}; uint pp[5]; for (int i = 0; i < 5; i++) pp[i] = pr[g * 5 + i];
  for (uint mv = 0; mv < moves; mv++) {
    uint z0 = mul_hi(rnd(&h), (uint)N), row = rnd(&h) >> 27; uint kk[PAR][3], a[PAR][3], x[PAR][30];
    #pragma unroll
    for (int p = 0; p < PAR; p++) { uint z = p ? mates[(z0 * 32 + row) * (PAR - 1) + p - 1] : z0;
      #pragma unroll
      for (int j = 0; j < 3; j++) { kk[p][j] = six[z * 3 + j] * 32; a[p][j] = s[kk[p][j]]; }
      #pragma unroll
      for (int j = 0; j < 30; j++) x[p][j] = s[tab[z * 30 + j] * 32]; }
    #pragma unroll
    for (int p = 0; p < PAR; p++) {
      uint n[3], w = rnd(&r); n[0] = (w & a[p][2]) | (~w & a[p][1]); n[1] = (w & a[p][0]) | (~w & a[p][2]); n[2] = (w & a[p][1]) | (~w & a[p][0]);
      uint O[7] = {0,0,0,0,0,0,0}, E[7] = {0,0,0,0,0,0,0};
      #pragma unroll
      for (int j = 0; j < 3; j++) { uint c0, c1, c2, c3; uint *t = x[p] + j * 10;
        EN(a[p][j], t[0], t[1], t[2], t[3], t[4], c0, c1, c2, c3) ADD(O,c0,c1,c2,c3) EN(n[j], t[0], t[1], t[2], t[3], t[4], c0, c1, c2, c3) ADD(E,c0,c1,c2,c3)
        EN(t[5], t[6], t[7], a[p][j], t[8], t[9], c0, c1, c2, c3) ADD(O,c0,c1,c2,c3) EN(t[5], t[6], t[7], n[j], t[8], t[9], c0, c1, c2, c3) ADD(E,c0,c1,c2,c3) }
      uint k = ~0u, d[8];
      #pragma unroll
      for (int i = 0; i < 7; i++) { uint y = ~O[i]; d[i] = E[i] ^ y ^ k; k = (E[i] & y) | (k & (E[i] ^ y)); }
      d[7] = ~k; uint A = d[7] | (~d[6] & ~d[5]);
      #pragma unroll
      for (int i = 0; i < 5; i++) A &= d[7] | ~d[i] | bern(&r, pp[i]);
      #pragma unroll
      for (int j = 0; j < 3; j++) s[kk[p][j]] = (A & n[j]) | (~A & a[p][j]); } }
  G[g * 32 + l] = (uint4)(r.a, r.b, r.c, r.d); if (l == 0) P[g] = (uint4)(h.a, h.b, h.c, h.d); }
#endif

/* done: bit = every ring of this search is right. sum: total cost of the 32 searches of the item */
__kernel __attribute__((reqd_work_group_size(32,1,1))) void look(__global const uint *S, __global const ushort *ring, __global uint *done, __global uint *sum) {
  uint g = get_group_id(0), l = get_local_id(0); __global const uint *s = S + (size_t)g * K * 32 + l; uint any = 0, tot = 0;
  for (uint r = 0; r < NR; r++) { __global const ushort *t = ring + r * 6; uint c0, c1; uint x0 = s[t[0]*32], x1 = s[t[1]*32], x2 = s[t[2]*32], x3 = s[t[3]*32], x4 = s[t[4]*32], x5 = s[t[5]*32]; COST(x0, x1, x2, x3, x4, x5, c0, c1) any |= c0 | c1; tot += popcount(c0) + 2 * popcount(c1); }
  done[g * 32 + l] = ~any; sum[g * 32 + l] = tot; }

/* a fresh random choice for the searches in mask */
__kernel __attribute__((reqd_work_group_size(32,1,1))) void fresh(__global uint *S, __global uint4 *G, __global const ushort *six, __global const uint *mask) {
  uint g = get_group_id(0), l = get_local_id(0), m = mask[g * 32 + l]; if (!m) return; __global uint *s = S + (size_t)g * K * 32 + l; uint4 q = G[g * 32 + l]; R4 r = {q.x, q.y, q.z, q.w};
  for (uint z = 0; z < N; z++) { uint a = bern(&r, 21845), b = rnd(&r), v[3]; v[0] = a; v[1] = ~a & b; v[2] = ~a & ~b; for (int j = 0; j < 3; j++) { uint k = six[z * 3 + j] * 32; s[k] = (s[k] & ~m) | (v[j] & m); } }
  G[g * 32 + l] = (uint4)(r.a, r.b, r.c, r.d); }

__kernel void take(__global const uint *S, __global const uint *who, __global uint *out) { uint i = get_global_id(0), k = get_global_id(1); out[i * K + k] = S[(size_t)who[i * 2] * K * 32 + k * 32 + who[i * 2 + 1]]; }
"""


def tables(path):
    rows = [''.join(p) for p in itertools.permutations('1234567') if not sum(p[i] > p[j] for i in range(7) for j in range(i + 1, 7)) % 2]
    ident = {r: i for i, r in enumerate(rows)}
    plain = [ident[s[2] + s[0] + s[4] + s[1] + s[6] + s[3] + s[5]] for s in rows]; bob = [ident[s[2] + s[0] + s[4] + s[1] + s[3] + s[5] + s[6]] for s in rows]
    back = {b: i for i, b in enumerate(bob)}                                            # whose bob leads here
    cl = [0] * 2520
    for l in open(path):
        r, k = l.split(); cl[ident[r]] = int(k)
    dead = max(cl) + 1; cl = [dead if k < 0 else k for k in cl]                             # -1: starts that this symmetry forbids; one class that is never used
    sixes = {}
    for i, r in enumerate(rows): sixes.setdefault(r[3:], []).append(i)
    six, fixed, seen = [], [], set()
    for v in sixes.values():
        k = [cl[i] for i in v]
        if (set(k) - {dead}) & seen: continue
        seen.update(set(k) - {dead})
        if len(set(k)) == 2: fixed.append(next(x for x in k if k.count(x) == 1)); continue   # read backwards the six is itself: two of its starts change places, so the third is forced
        assert len(set(k)) == 3, 'a six is turned in itself'
        six.append(k)
    swap = lambda r: [r[3], r[5], r[4], r[0], r[2], r[1]]                                 # starts and successors exchanged (read backwards); the pairs that do not fit stay the same
    ring, seen = [], set()
    for a in range(2520):
        b = back[plain[a]]; e = back[plain[b]]; assert back[plain[e]] == a and len({a, b, e}) == 3
        r = [cl[x] for x in (a, b, e, plain[a], plain[b], plain[e])]; key = (tuple(sorted(r[:3])), tuple(sorted(r[3:])))
        if key in seen or key[::-1] in seen: continue
        seen.add(key); ring.append(r)
    at = {}
    for r in ring:
        for i in range(3):
            o, n = r[i:3] + r[:i], r[3 + i:] + r[3:3 + i]                                 # turned by i: starts and successors go round together
            at.setdefault(r[i], []).append((r, o + n)); w = swap(r); at.setdefault(w[i], []).append((r, w[i:3] + w[:i] + w[3 + i:] + w[3:3 + i]))
    tab, gen = [], []
    for k in six:
        near = {id(r): r for x in k for r, _ in at[x]}; rs = list(near.values())
        plainly = len(rs) == 6 and all(len(at[x]) == 2 for x in k) and all(len(set(k) & set(r)) == 1 for r in rs) and all(sum(r.count(x) for x in k) == 1 for r in rs)
        for x in k:
            if plainly: p, q = [w for _, w in at[x]]; q = swap(q); tab += p[1:] + q[:3] + q[4:]        # p has the class as o0, q as i0
            else: tab += [0] * 10
        gen += [0] * 37 if plainly else ([len(rs)] + [65532 + k.index(x) if x in k else x for r in rs for x in r] + [0] * 36)[:37]
    return rows, cl, six, ring, tab, gen, fixed


def mates(six, ring, par, rg):
    """for each six 32 rows of par - 1 others, so that no two of the par sixes have a ring in common"""
    of = {}
    for i, r in enumerate(ring):
        for x in r: of.setdefault(x, set()).add(i)
    near = [set().union(*(of[x] for x in k)) for k in six]; out = []
    for z in range(len(six)):
        for row in range(32):
            have, no = [], set(near[z])
            while len(have) < par - 1:
                y = rg.randrange(len(six))
                if y != z and y not in have and not near[y] & no: have.append(y); no |= near[y]
            out += have
    return out


def cost(t, used):
    o, i = [t[j] in used for j in range(3)], [t[3 + j] in used for j in range(3)]; d = abs(sum(o) - sum(i))
    if d: return d
    return int(sum(o) == 1 and (o.index(True), i.index(True)) in ((0, 1), (1, 2), (2, 0)))


class Card:
    def __init__(self, path, groups, temps, seed=0, par=int(os.environ.get('PAR', 0))):
        cl = self.cl = C.CDLL('libOpenCL.so.1'); V, U, Z = C.c_void_p, C.c_uint, C.c_size_t
        for f in ('clCreateContext', 'clCreateCommandQueue', 'clCreateBuffer', 'clCreateProgramWithSource', 'clCreateKernel'): getattr(cl, f).restype = V
        self.rows, self.cls, self.six, self.ring, tab, gen, self.fixed = tables(path); self.K, self.N, self.G = max(self.cls) + 1, len(self.six), groups
        pf, dv, e = V(), V(), C.c_int(); cl.clGetPlatformIDs(1, C.byref(pf), None); cl.clGetDeviceIDs(pf, C.c_ulong(4), 1, C.byref(dv), None)
        self.ctx = V(cl.clCreateContext(None, 1, C.byref(dv), None, None, C.byref(e))); assert e.value == 0, e.value
        self.q = V(cl.clCreateCommandQueue(self.ctx, dv, C.c_ulong(0), C.byref(e))); assert e.value == 0
        self.dv = dv; import random; self.par = par if len(self.six[0]) == 3 and not any(gen[::37]) else 0; self.build(weights())
        if self.par: self.mates = self.buf(0, array.array('H', mates(self.six, self.ring, self.par, random.Random(5))))
        import random; rg = random.Random(seed or time.time_ns()); I = 32 * groups
        ush = lambda x: array.array('H', x); uin = lambda x: array.array('I', x)
        self.S = self.buf(4 * I * self.K); self.R = self.buf(16 * I, uin(rg.getrandbits(32) | 1 for _ in range(4 * I))); self.P = self.buf(16 * groups, uin(rg.getrandbits(32) | 1 for _ in range(4 * groups)))
        self.T = [temps[g % len(temps)] for g in range(groups)]
        self.pr = self.buf(20 * groups); self.heat(self.T)
        self.b6 = self.buf(0, ush(x for k in self.six for x in k)); self.bt = self.buf(0, ush(tab)); self.br = self.buf(0, ush(x for t in self.ring for x in t)); self.gen = self.buf(0, ush(gen)); self.special = sum(gen[i] > 0 for i in range(0, len(gen), len(gen) // self.N))
        self.done, self.sum, self.mask = self.buf(4 * I), self.buf(4 * I), self.buf(4 * I); self.who, self.out = self.buf(8 * 256), self.buf(4 * 256 * self.K)
        z = array.array('I', [0]) * (32 * self.K)
        for k in self.fixed: z[k * 32:k * 32 + 32] = array.array('I', [0xFFFFFFFF]) * 32
        for g in range(groups): assert self.cl.clEnqueueWriteBuffer(self.q, self.S, 1, C.c_size_t(4 * 32 * self.K * g), C.c_size_t(4 * len(z)), C.c_void_p(z.buffer_info()[0]), 0, None, None) == 0
        self.renew(uin([0xFFFFFFFF]) * I)

    def build(self, w):                                                                # w: pattern -> weight, see weights(); may be called again with others
        cl, V, e = self.cl, C.c_void_p, C.c_int(); src = C.c_char_p(SRC.encode()); self.unbuild()
        pg = V(cl.clCreateProgramWithSource(self.ctx, 1, C.byref(src), None, C.byref(e)))
        if cl.clBuildProgram(pg, 0, None, ('-D E1=1 -D E2=2 -D E3=3 -D EM=1 ' + ' '.join('-D W%s=%s' % x for x in w.items()) + (f' -D PAR={self.par}' if self.par else '') + (' -D BITS=' + os.environ['BITS'] if 'BITS' in os.environ else '') + f' -D K={self.K} -D N={self.N} -D NR={len(self.ring)}').encode(), None, None):
            log = C.create_string_buffer(20000); cl.clGetProgramBuildInfo(pg, self.dv, 0x1183, C.c_size_t(20000), log, None); sys.exit(log.value.decode())
        self.pg = pg; self.kn = {k: V(cl.clCreateKernel(pg, k.encode(), C.byref(e))) for k in ('run', 'look', 'fresh', 'take') + (('fast',) if self.par else ())}

    def unbuild(self):
        for k in getattr(self, 'kn', {}).values(): self.cl.clReleaseKernel(k)
        if getattr(self, 'pg', None): self.cl.clReleaseProgram(self.pg)
        self.kn, self.pg = {}, None

    def close(self):                                                                   # give the memory of the card back; without this every new Card keeps some hundred MB
        self.unbuild()
        for b in self.bufs: self.cl.clReleaseMemObject(b)
        self.bufs = []; self.cl.clReleaseCommandQueue(self.q); self.cl.clReleaseContext(self.ctx)

    def heat(self, temps):                                                             # one temperature per group
        self.T = [temps[g % len(temps)] for g in range(self.G)]; self.write(self.pr, array.array('I', (round(65536 * math.exp(-d / T)) for T in self.T for d in (1, 2, 4, 8, 16))))

    def buf(self, size, data=None):
        e = C.c_int(); n = max(size, len(data) * data.itemsize if data else 0)
        b = C.c_void_p(self.cl.clCreateBuffer(self.ctx, C.c_ulong(1 | (32 if data else 0)), C.c_size_t(n), C.c_void_p(data.buffer_info()[0]) if data else None, C.byref(e))); assert e.value == 0, e.value
        self.bufs = getattr(self, 'bufs', []) + [b]; return b

    def call(self, name, size, args):
        k = self.kn[name]
        for i, a in enumerate(args): assert self.cl.clSetKernelArg(k, i, C.c_size_t(C.sizeof(a)), C.byref(a)) == 0, (name, i)
        g = (C.c_size_t * len(size))(*size); l = (C.c_size_t * 1)(32) if len(size) == 1 else None
        r = self.cl.clEnqueueNDRangeKernel(self.q, k, len(size), None, g, l, 0, None, None); assert r == 0, (name, r)
        r = self.cl.clFinish(self.q); assert r == 0, (name, r)

    def read(self, b, n):
        a = array.array('I', bytes(4 * n)); assert self.cl.clEnqueueReadBuffer(self.q, b, 1, C.c_size_t(0), C.c_size_t(4 * n), C.c_void_p(a.buffer_info()[0]), 0, None, None) == 0; return a

    def write(self, b, a): assert self.cl.clEnqueueWriteBuffer(self.q, b, 1, C.c_size_t(0), C.c_size_t(4 * len(a)), C.c_void_p(a.buffer_info()[0]), 0, None, None) == 0

    def run(self, moves):                                                              # moves for each search
        if self.par: self.call('fast', [32 * self.G], [self.S, self.R, self.P, self.b6, self.bt, self.pr, C.c_uint(max(1, moves // self.par)), self.mates])
        else: self.call('run', [32 * self.G], [self.S, self.R, self.P, self.b6, self.bt, self.pr, C.c_uint(moves), self.gen])

    def look(self):
        self.call('look', [32 * self.G], [self.S, self.br, self.done, self.sum]); return self.read(self.done, 32 * self.G)

    def renew(self, mask):
        self.write(self.mask, mask); self.call('fresh', [32 * self.G], [self.S, self.R, self.b6, self.mask])

    def take(self, items):                       # items: up to 256 (group, item); gives their class words
        self.write(self.who, array.array('I', [x for i in items for x in i])); self.call('take', [len(items), self.K], [self.S, self.who, self.out]); a = self.read(self.out, len(items) * self.K)
        return [a[i * self.K:(i + 1) * self.K] for i in range(len(items))]


def weights():
    """environment W: 11 numbers (00 11 22 33 01 12 23 02 13 03, one and one that do not fit) or 14 (00, 11 plain, 11 bob, 22 both plain, 22 both bob, 22 one of each, then 33 and so on)"""
    w = os.environ.get('W', '0 0 0 0 1 1 1 2 2 3 1').split()
    if len(w) == 11: w = [w[0], w[1], w[1], w[2], w[2], w[2]] + w[3:]
    assert len(w) == 14 and all(0 <= int(x) < 16 for x in w)
    return dict(zip('00 1P 1B PP BB PB 33 01 12 23 02 13 03 M'.split(), w))


def used(words, b): return {k for k, w in enumerate(words) if w >> b & 1}


def halt(): return False                                                             # a place for a reason to stop


def test(path):
    temps = [0.42, 0.5, 0.72, 1.08]; c = Card(path, 64, temps, 7); c.look(); s = c.read(c.sum, 2048)
    ws = c.take([(3, 5), (60, 31)]); bad = 0
    for (g, l), w in zip([(3, 5), (60, 31)], ws):
        tot = 0
        for b in range(32):
            u = used(w, b); bad += any(sum(x in u for x in k) != 1 for k in c.six); tot += sum(cost(t, u) for t in c.ring)
        bad += tot != s[g * 32 + l]; print('item', g, l, 'cost by the card', s[g * 32 + l], 'by Python', tot)
    for r in range(20): c.run(c.N * 20)
    acc = [0.0] * 4; k = 0
    for r in range(30):
        c.run(c.N); c.look(); s = c.read(c.sum, 2048); k += 1
        for g in range(64): acc[g % 4] += sum(s[g * 32:g * 32 + 32])
    print('mean cost per six:', ' '.join('T %.2f %.4f' % (T, a / (16 * 1024) / k / c.N) for T, a in zip(temps, acc)), '(therm.cpp, no symmetry: 0.105 0.186 0.355 0.517), special sixes', c.special)
    w = c.take([(1, 0)])[0]; bad += any(sum(x in used(w, b) for x in k) != 1 for b in range(32) for k in c.six); print('mistakes', bad)


def main():
    path = sys.argv[1]
    if sys.argv[2] == 'test': return test(path)
    secs, out = float(sys.argv[2]), sys.argv[3]; lo, hi, lev = (float(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (0.42, 0.42, 1); groups = int(sys.argv[7]) if len(sys.argv) > 7 else 512
    temps = [lo + (hi - lo) * i / max(1, lev - 1) for i in range(lev)]; c = Card(path, groups, temps); o = open(out, 'a'); t0 = time.time(); moves, total, hits = 200, 0, [0] * lev; last = chk = t0
    print(path, 'sixes', c.N, 'special', c.special, 'forced', len(c.fixed), 'classes', c.K, 'rings', len(c.ring), 'searches', groups * 1024, flush=True)
    while time.time() - t0 < secs:
        if time.time() - chk > 5:
            chk = time.time(); h = halt()
            if h: print('stopped:', h); break
        steps = 0; t1 = time.time()
        while time.time() - t1 < 0.5:                        # half a second in short steps, then a look
            t2 = time.time(); c.run(moves); d = time.time() - t2; steps += moves; moves = max(20, min(100000, int(moves * min(2, 0.02 / d))))
        total += steps; done = c.look(); it = [(i // 32, i % 32) for i, w in enumerate(done) if w]
        for a in range(0, len(it), 256):
            for (g, l), w in zip(it[a:a + 256], c.take(it[a:a + 256])):
                for b in range(32):
                    if done[g * 32 + l] >> b & 1: u = used(w, b); hits[g % lev] += 1; o.write(' '.join(r for r, k in zip(c.rows, c.cls) if k in u) + '\n')
        if it: o.flush(); c.renew(done)
        if time.time() - last > 20: last = time.time(); print('%6.0fs moves %.2e (%.2e a second) hits %d' % (last - t0, total * groups * 1024, total * groups * 1024 / (last - t0), sum(hits)), flush=True)
    s = time.time() - t0; m = total * groups * 1024; print('end %.0fs moves %.3e (%.2e a second) hits %d, moves per hit %s' % (s, m, m / s, sum(hits), '%.2e' % (m / sum(hits)) if sum(hits) else '-'))
    if lev > 1: print('   ' + ' | '.join('T %.3f: %d' % x for x in zip(temps, hits)))


if __name__ == '__main__': main()
