'use strict';
/* All labyrinths on an n x n board with at most `loss` squares out of step with their mirror images, counted and numbered. The board is folded twice, so that four squares that mirror each other lie together, and is built up
   from the outside in. A state says which crossings of the border belong to the same piece of path, and how much has been lost. The same as fold.cpp. */
async function family(n, loss, tick) { // tick: called after each step with the share that is done
  const H = n / 2, W = H, U = 1, D = 2, L = 4, R = 8, S = 4 * (W + 1), LAST = H * W - 1, END = [W - 1, LAST];           // both ends lie in layer 3, the lower left quarter: the entrance in the outermost row, the goal in the innermost
  const ring = (a, b, c, d) => (a != b) + (b != c) + (c != d) + (d != a), isEnd = (k, t) => k == 3 && (t == END[0] || t == END[1]);
  const up = new Uint8Array(40), find = a => { while (up[a] != a) a = up[a]; return a; };
  // what is certainly still to be lost. In every row there is at least one place where the four squares do not all agree (the reason stands on the page), and that costs 4
  function ahead(x, t0) {
    const row = Math.floor(t0 / W), stop = Math.min(LAST, t0 + W); let sum = 0, here = 0; for (let t = t0 + 1; t <= stop; t++) { const c = t % W, r = (t - c) / W; if (r > row && c == 0) { sum += here; here = 0; }
      let least = isEnd(3, t) ? 4 : 0; const m = 4 * c, w = 4 * W, side = t == t0 + 1 && c > 0, v = k => (r > 0 && x[m + k] ? 1 : 0) | (side && x[w + k] ? 2 : 0), z = 2 * ring(v(0), v(1), v(2), v(3)); here += z > least ? z : least; }
    if (stop > t0 && Math.floor(stop / W) > row) here = Math.max(here, 4); return sum + here + 4 * Math.max(0, H - 2 - row); }
  function expand(x, t, emit) {
    const i = Math.floor(t / W), j = t % W, last = t == LAST, opt = []; let rings; const join = (a, b) => { a = find(a); b = find(b); if (a == b) rings++; else up[a] = b; };
    for (let k = 0; k < 4; k++) { const a = (i > 0 && x[4 * j + k] ? U : 0) | (j > 0 && x[4 * W + k] ? L : 0); if (isEnd(k, t)) { if (a) return; opt.push([D]); } else opt.push(a == (U | L) ? [a] : a ? [a | D, a | R] : [D | R]); }
    for (const a of opt[0]) for (const b of opt[1]) for (const c of opt[2]) for (const d of opt[3]) {
      if (j == W - 1 && ((a ^ b) & R || (c ^ d) & R) || i == H - 1 && ((a ^ d) & D || (b ^ c) & D)) continue;
      const q = [a, b, c, d], lost = x[S] + 2 * ring(a, b, c, isEnd(3, t) ? 99 : d); if (lost > loss) continue;
      rings = 0; for (let k = 0; k < 40; k++) up[k] = k; for (let k = 0; k < 4; k++) { if (q[k] & U) join(32 + k, x[4 * j + k]); if (q[k] & L) join(32 + k, x[4 * W + k]); }
      if (j == W - 1) { if (a & R) join(32, 33); if (c & R) join(34, 35); } if (i == H - 1) { if (a & D) join(32, 35); if (b & D) join(33, 34); }
      if (rings) continue; const tiles = a | b << 4 | c << 8 | d << 12; if (last) { emit(null, tiles); continue; }
      const y = x.slice(); y[S] = lost; for (let k = 0; k < 4; k++) { y[4 * j + k] = q[k] & D && i < H - 1 ? 32 + k : 0; y[4 * W + k] = q[k] & R && j < W - 1 ? 32 + k : 0; }
      const name = new Uint8Array(40); let m = 0; for (let k = 0; k < S; k++) if (y[k]) { const r = find(y[k]); if (!name[r]) name[r] = ++m; y[k] = name[r]; }
      if (![32, 33, 34, 35].every(k => name[find(k)]) || lost + ahead(y, t) > loss) continue; emit(y, tiles);
    }
  }
  const steps = []; let now = [new Uint8Array(S + 1)], most = 1;
  for (let t = 0; t <= LAST; t++) { if (tick) await tick(t / LAST); const next = new Map(), then = [], step = now.map(x => { const e = []; expand(x, t, (y, q) => { let id = 0; if (y) { const key = String.fromCharCode.apply(null, y); id = next.get(key); if (id === undefined) { id = then.length; next.set(key, id); then.push(y); } } e.push([id, q]); }); return e; }); steps.push(step); now = then; most = Math.max(most, now.length); }
  const ways = []; for (let t = LAST; t >= 0; t--) ways[t] = steps[t].map(e => e.reduce((s, [id]) => s + (t == LAST ? 1 : ways[t + 1][id]), 0));
  function path(k) { // the squares of labyrinth number k (from 0) as [row, column], from the entrance to the goal
    let id = 0; const T = Array.from({ length: n }, () => new Array(n)); for (let t = 0; t <= LAST; t++) for (const [to, q] of steps[t][id]) { const w = t == LAST ? 1 : ways[t + 1][to]; if (k >= w) { k -= w; continue; }
      const i = Math.floor(t / W), j = t % W, v = z => z & 12 | (z & 1) << 1 | (z & 2) >> 1, h = z => z & 3 | (z & 4) << 1 | (z & 8) >> 1; T[i][j] = q & 15; T[i][n - 1 - j] = h(q >> 4 & 15); T[n - 1 - i][n - 1 - j] = v(h(q >> 8 & 15)); T[n - 1 - i][j] = v(q >> 12 & 15); id = to; break; }
    return follow(T, n);
  }
  return { n, total: ways[0][0], path, most };
}
const DR = [-1, 1, 0, 0], DC = [0, 0, -1, 1];
function follow(T, n) { let r = n - 1, c = n / 2 - 1, from = -1; const p = [[r, c]]; while (p.length < n * n) { let d = 0; while (d < 4 && (!(T[r][c] >> d & 1) || d == from)) d++; if (d == 4) break; r += DR[d]; c += DC[d]; from = d ^ 1; p.push([r, c]); } return p; }
function moves(s, n) { let r = n - 1, c = n / 2 - 1; const p = [[r, c]]; for (const m of s) { const d = 'udlr'.indexOf(m); r += DR[d]; c += DC[d]; p.push([r, c]); } return p; }
