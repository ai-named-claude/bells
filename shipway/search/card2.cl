/* card2.cl : the search of quick.cpp on a graphics card, branch by branch, with the 240 groups of swift.cpp. Every work item goes through one branch of the tree after the other; its state goes to global memory between the calls.
   A node is 16*cell+slot. A: nodes left in each cell. gr: for each group its six nodes that can still be left (bits 0-5) and its six that can still be entered (6-11). In every group the arcs are the same pattern:
   place j out -> place j in is a bob; 0 1 2 -> 1 2 0 and 3 4 5 -> 5 3 4 a plain; j -> j+3 (modulo 6) a single. card.py numbers the places so and checks it for every arc.
   OP: open cells; CO, CI: cells that can still be left, entered. For a used cell: ch = slot, letter out, letter in; ot = the cell at the other end of its piece. D, DM: nodes that are gone and still stand in their groups. US: cells with one node left.
   The order does not matter for what comes out: the same tree as in quick.cpp, with the same number of nodes. */
#define NW 107                    /* words of a branch: A 45, ch and ot 45, OP CO CI 9, n 6, y 1, links and search 1 */
#define NS 227                    /* words of a level of the stack: the same and gr 120 */
#define P2(m) (((m) & ((m) - 1)) == 0)
#define HAS(m, c) ((((c) < 32 ? m.x : (c) < 64 ? m.y : m.z) >> ((c) & 31)) & 1u)
#define SETB(m, c) { uint b_ = 1u << ((c) & 31); m.x |= (c) < 32 ? b_ : 0; m.y |= (c) >= 32 && (c) < 64 ? b_ : 0; m.z |= (c) >= 64 ? b_ : 0; }
#define CLRB(m, c) { uint b_ = 1u << ((c) & 31); m.x &= ~((c) < 32 ? b_ : 0); m.y &= ~((c) >= 32 && (c) < 64 ? b_ : 0); m.z &= ~((c) >= 64 ? b_ : 0); }
#define ANY(m) (m.x | m.y | m.z)
#define FIRST(m) (m.x ? 31 - clz(m.x & -m.x) : m.y ? 63 - clz(m.y & -m.y) : 95 - clz(m.z & -m.z))
#define LOW(x) (31 - clz((x) & -(x)))
/* places that can be reached from the places m, and from which m can be reached */
static inline uint fw(uint m) { return m | ((m << 1) & 6) | ((m >> 2) & 1) | ((m >> 1) & 0x18) | ((m << 2) & 0x20) | ((m << 3) & 0x38) | (m >> 3); }
static inline uint bk(uint m) { return m | ((m >> 1) & 3) | ((m << 2) & 4) | ((m << 1) & 0x30) | ((m >> 2) & 8) | ((m << 3) & 0x38) | (m >> 3); }
static inline uint letter(uint j, uint p) { return j == p ? 1u : (j + 3 == p || p + 3 == j) ? 2u : 0u; }
/* TT: group and place as a node that is left (bits 0-7, 8-10), as one that is entered (16-23, 24-26). ON[g*12+..]: the nodes of a group, out 0-5, in 6-11 */
#define KILL(t) { int c_ = (t) >> 4; uint bit_ = 1u << ((t) & 15), a_ = A[c_]; if (a_ & bit_) { if (!HAS(OP, c_)) bad = 1; else { a_ &= ~bit_; A[c_] = a_; if (!a_) bad = 1; else if (P2(a_)) SETB(US, c_) D[c_] |= bit_; SETB(DM, c_) } } }
/* look at group g with contents v: who has no way left? */
#define CHECK(g, v) { uint o_ = (v) & 63, i_ = (v) >> 6; uint d_ = (o_ & ~bk(i_)) | (i_ & ~fw(o_)) << 6; while (d_) { int p_ = LOW(d_); d_ &= d_ - 1; int t_ = ON[(g) * 12 + p_]; KILL(t_) } }
#define CHOOSE(e) { int c0 = (e) >> 4; uint o_ = A[c0] & ~(1u << ((e) & 15)); A[c0] = 1u << ((e) & 15); if (o_) { D[c0] |= o_; SETB(DM, c0) } CLRB(OP, c0) ch[c0] = (e) & 15; ot[c0] = c0; uint b_ = B[e]; int q_ = b_ >> 15; int s_ = q_ ? 0 : 3; \
  n[b_ & 7] += 1u << (4 * s_); n[(b_ >> 3) & 7] += 1u << (4 * (s_ + 1)); n[(b_ >> 6) & 7] += 1u << (4 * (s_ + 2)); if (q_) y += 1u << (5 * ((b_ >> 9) & 7)); else n[(b_ >> 9) & 7] += 1u << 24; newc = 1; }
#define LOADSTATE(s) { for (int j = 0; j < 90; j++) W[j] = (s)[j]; OP = vload3(0, (s) + 90); CO = vload3(0, (s) + 93); CI = vload3(0, (s) + 96); for (int j = 0; j < 6; j++) n[j] = (s)[99 + j]; y = (s)[105]; links = (s)[106] & 0xffff; srch = (s)[106] >> 16; }
/* the ways on (dir 0) or in (dir 1) for the rung node x of cell c, as places; the way that would close its piece too early does not count */
#define WAYS(m, dir, c, x) { uint w_ = TT[x]; if (dir) { uint g_ = (w_ >> 16) & 255; m = bk(1u << ((w_ >> 24) & 7)) & (gr[g_] & 63); if (links < 89) { int h_ = ot[c]; uint z_ = TT[h_ << 4 | (ch[h_] & 15)]; if ((z_ & 255) == g_) m &= ~(1u << ((z_ >> 8) & 7)); } } \
  else { uint g_ = w_ & 255; m = fw(1u << ((w_ >> 8) & 7)) & (gr[g_] >> 6); if (links < 89) { int h_ = ot[c]; uint z_ = TT[h_ << 4 | (ch[h_] & 15)]; if (((z_ >> 16) & 255) == g_) m &= ~(1u << ((z_ >> 24) & 7)); } } }

__kernel void work(__global uint *G, __global uint *STK, __global const uint *TIP, __global uint *RES, volatile __global uint *NEXT, uint ntips, uint steps, __global const ushort *T, __global const ushort *B, __global const ushort *SH, __global const uint *FORB, uint L, uint BASE, __global uint *FOUND, __global const uint *TT, __global const ushort *ON
#ifdef LOC
  , __local uint *WL
#endif
  ) {
  uint id = get_global_id(0); __global uint *g = G + (size_t)id * 160; __global uint *stk = STK + (size_t)id * LEV * NS;
#ifdef LOC
  __local uint *W = WL + get_local_id(0) * 255; __local ushort *A = (__local ushort *)W; __local uchar *ch = (__local uchar *)(W + 45); __local uchar *ot = ch + 90; __local uint *GR = W + 90; __local ushort *gr = (__local ushort *)GR; __local ushort *D = (__local ushort *)(W + 210);
#else
  uint W[90]; ushort *A = (ushort *)W; uchar *ch = (uchar *)(W + 45); uchar *ot = ch + 90; uint GR[120]; ushort *gr = (ushort *)GR; ushort D[90];
#endif
  uint n[6]; uint3 OP, CO, CI, DM = (uint3)(0), US = (uint3)(0); uint y, links, srch; int bad = 0, newc = 0;
  uint tip = g[0]; int lev = (int)g[1]; uint nodes = g[2], cur = 0, fresh = 0; __global uint *rem = g + 3; for (int i = 0; i < 90; i++) D[i] = 0;
  int mode = tip ? (lev < 0 ? 4 : 1) : 2;                                      /* 0: working, 1: take the next choice, 2: next branch, 4: (again) the start of the branch, 3: look at the new node */
  for (uint st = 0; st < steps; st++) {
    if (mode == 2) { uint i = NEXT[0] < ntips ? atomic_inc(NEXT) : ntips; if (i >= ntips) { tip = 0; break; } tip = i + 1; nodes = 0; mode = 4; }
    if (mode == 4) { __global const uint *s = TIP + (size_t)(tip - 1) * (NW + 1); LOADSTATE(s) lev = -1; bad = 0; newc = 0; uint r = s[NW];
      for (int q = 0; q < 240; q++) { uint v = 0; for (int p = 0; p < 6; p++) { int e = ON[q * 12 + p], f = ON[q * 12 + 6 + p]; if (((A[e >> 4] >> (e & 15)) & 1) && HAS(CO, e >> 4)) v |= 1u << p; if (((A[f >> 4] >> (f & 15)) & 1) && HAS(CI, f >> 4)) v |= 64u << p; } gr[q] = v; }
      if (r == 0xffffffffu) mode = 3; else { lev = 0; rem[0] = r; __global uint *q = stk; for (int j = 0; j < NW; j++) q[j] = s[j]; for (int j = 0; j < 120; j++) q[NW + j] = GR[j]; mode = 1; fresh = 1; } }
    if (mode == 3) {                                                          /* a good node: count it, choose the place with the fewest ways, keep the state */
      nodes++; uint kind = 0, what = 0, mask = 0; int best = 99;
      if (links == 90) { uint f = atomic_inc(FOUND); if (f < 64) { FOUND[1 + f * 92] = tip; for (int j = 0; j < 90; j++) FOUND[2 + f * 92 + j] = (ch[j] | (A[j] << 16)); } mode = 1; }
      else {
        for (int w = 0; w < 4 && best > 2; w++) { uint3 m = ((w & 1) ? CI : CO) & ~OP; if (w & 2) { m.x = 0; m.y = 0; } else m.z = 0;
            while (ANY(m) && best > 2) { int c = FIRST(m); CLRB(m, c) int e = c << 4 | (ch[c] & 15); uint k_; WAYS(k_, w & 1, c, e) int p = popcount(k_); if (p < best) { best = p; kind = 1 + (w & 1); what = e; mask = k_; } } }
        if (best > 2) { for (int w = 0; w < 45; w++) { uint x = W[w], lo = x & 0xffff, hi = x >> 16; int c = -1; if (popcount(lo) == 2) c = 2 * w; else if (popcount(hi) == 2) c = 2 * w + 1; if (c >= 0) { best = 2; kind = 0; what = c << 4; mask = A[c]; break; } }
          if (best > 3) for (int c = 0; c < 90; c++) if (HAS(OP, c) && popcount((uint)A[c]) < best) { best = popcount((uint)A[c]); kind = 0; what = c << 4; mask = A[c]; } }
        lev++; if (lev >= LEV) { FOUND[0] |= 0x80000000u; tip = 0; break; } rem[lev] = kind << 28 | what << 16 | mask; __global uint *s = stk + lev * NS; for (int j = 0; j < 90; j++) s[j] = W[j]; vstore3(OP, 0, s + 90); vstore3(CO, 0, s + 93); vstore3(CI, 0, s + 96); for (int j = 0; j < 6; j++) s[99 + j] = n[j]; s[105] = y; s[106] = links | srch << 16; for (int j = 0; j < 120; j++) s[NW + j] = GR[j]; mode = 1; fresh = 1; } }
    int je = -1, jf = -1;                                                       /* an arc to be made: from je to jf */
    if (mode == 1) {
      while (lev >= 0 && !(rem[lev] & 0xffff)) lev--;
      if (lev < 0) { RES[tip - 1] = nodes; tip = 0; mode = 2; continue; }
      if (!fresh) { __global const uint *s = stk + lev * NS; LOADSTATE(s) for (int j = 0; j < 120; j++) GR[j] = s[NW + j]; } fresh = 0;                /* right after the node was opened its state is still here */
      if (ANY(DM)) { for (int j = 0; j < 90; j++) D[j] = 0; } DM = US = (uint3)(0); bad = 0; newc = 0; uint r = rem[lev], b = LOW(r & 0xffff), kind = r >> 28, what = (r >> 16) & 0xfff; rem[lev] = r & ~(1u << b); cur = 1u << b;
      if (kind == 0) CHOOSE(what | b) else { uint w = TT[what]; if (kind == 1) { je = what; jf = ON[(w & 255) * 12 + 6 + b]; } else { jf = what; je = ON[((w >> 16) & 255) * 12 + b]; } }
      mode = 0; }
    /* carry out what follows */
    if (mode == 0) for (int turn = 0; turn < TURNS; turn++) {
      for (int rep = 0; rep < REP && !bad && ANY(DM); rep++) { int c = FIRST(DM); uint d = D[c]; int x = c << 4 | LOW(d); d &= d - 1; D[c] = d; if (!d) CLRB(DM, c) uint w = TT[x]; int ga = w & 255, gb = (w >> 16) & 255; uint va = gr[ga] & ~(1u << ((w >> 8) & 7)); gr[ga] = va; CHECK(ga, va) uint vb = gr[gb] & ~(64u << ((w >> 24) & 7)); gr[gb] = vb; CHECK(gb, vb) }
      if (bad) { mode = 1; break; }
      if (ANY(US)) { int c = FIRST(US); CLRB(US, c) if (HAS(OP, c)) { int x = c << 4 | LOW((uint)A[c]); CHOOSE(x) } continue; }
      if (ANY(DM)) continue;
      if (je < 0) {                                                           /* no more nodes drop out: is there an end with only one way, or none? */
        for (int dir = 0; dir < 2 && je < 0 && !bad; dir++) { uint3 m = (dir ? CI : CO) & ~OP; while (ANY(m)) { int c = FIRST(m); CLRB(m, c) int x = c << 4 | (ch[c] & 15); uint k_; WAYS(k_, dir, c, x) if (!k_) { bad = 1; break; } if (P2(k_)) { uint w = TT[x]; if (dir) { jf = x; je = ON[((w >> 16) & 255) * 12 + LOW(k_)]; } else { je = x; jf = ON[(w & 255) * 12 + 6 + LOW(k_)]; } break; } } }
        if (bad) { mode = 1; break; } if (je < 0) { mode = 5; break; } }
      { int e = je, f = jf; je = jf = -1; uint we = TT[e], wf = TT[f]; int q = we & 255; uint pe = (we >> 8) & 7, pf = (wf >> 24) & 7, k = letter(pe, pf); if (HAS(OP, e >> 4)) CHOOSE(e) if (HAS(OP, f >> 4)) CHOOSE(f)
        int ce = e >> 4, cf = f >> 4; CLRB(CO, ce) CLRB(CI, cf) ch[ce] |= k << 4; ch[cf] |= k << 6; links++; int h = ot[ce], t = ot[cf]; if (h == cf) { if (links != 90) bad = 1; } else { ot[h] = t; ot[t] = h; }
        uint v = gr[q] & ~((1u << pe) | (64u << pf)); gr[q] = v; CHECK(q, v)
        /* windows: go back up to L-1 calls, then forward */
        int x = e, at = 0; while (at < (int)L - 1 && !HAS(CI, x >> 4)) { x = T[x * 6 + 3 + (ch[x >> 4] >> 6)]; at++; if (x == e) break; }
        if (!(at && x == e)) { int z = x, m = 0; uint qf = B[x] >> 15, fo = 0, ba = 0; while (m < at + (int)L && !HAS(CO, z >> 4)) { uint l = (ch[z >> 4] >> 4) & 3; z = T[z * 6 + l]; fo = (fo * 3 + l) % BASE; ba = ba / 3 + l * (BASE / 3); m++; if (m >= (int)L) { uint cd = (qf == !((m - (int)L) & 1)) ? fo : ba; if ((FORB[srch * FW + (cd >> 5)] >> (cd & 31)) & 1) { bad = 1; break; } } if (z == x) break; } }
        if (bad) { mode = 1; break; } } }
    if (mode == 5) { mode = 0;                                                /* all quiet: the counts of the bells, then a new node */
        if (newc) { newc = 0; int sum = 0; uint u[6], shut = 0; for (int i = 0; i < 6; i++) { uint v = (y >> (5 * i)) & 31; if (v > 25) { bad = 1; v = 25; } u[i] = min(8u, (60 - v) / 7); sum += u[i]; } if (sum < 45) bad = 1;
          for (int i = 0; i < 6; i++) { uint v = (y >> (5 * i)) & 31, top = 0; for (int p = 0; p < 7; p++) top = max(top, (n[i] >> (4 * p)) & 15); if (top > u[i]) bad = 1; if ((v == 4 || v == 11 || v == 18 || v == 25) && (sum == 45 || top == u[i])) shut |= 1u << i; }
          if (bad) mode = 1; else { if (shut) for (int c = 0; c < 90; c++) if (HAS(OP, c)) { uint m = 0; for (int i = 0; i < 6; i++) if ((shut >> i) & 1) m |= SH[i * 90 + c]; m &= A[c]; if (m) { uint a = A[c] & ~m; A[c] = a; if (!a) bad = 1; else if (P2(a)) SETB(US, c) D[c] |= m; SETB(DM, c) } } if (bad) mode = 1; else if (!(ANY(DM) | ANY(US))) mode = 3; } }
        else mode = 3; } }
  /* between calls only the stack is kept: a choice in hand is given back and done again */
  if (tip && lev >= 0 && (mode == 0 || mode == 3 || mode == 5)) rem[lev] |= cur;
  g[0] = tip; g[1] = (uint)lev; g[2] = nodes;
}
