/* tools.js: for the tests. alexander(fig): is the closed string, without the fingers, a plain loop as far as its Alexander polynomial can tell?
   The polynomial of a plain loop is 1 (up to sign and powers of t). Checked modulo a prime at several values of t. */
const PRIME = 1000003, mul = (a, b) => Number(BigInt(a) * BigInt(b) % BigInt(PRIME)), pow = (a, e) => { let r = 1; a = ((a % PRIME) + PRIME) % PRIME; while (e) { if (e & 1) r = mul(r, a); a = mul(a, a); e >>= 1; } return r; }, inv = a => pow(a, PRIME - 2);
function detmod(M) { const n = M.length; let d = 1; for (let c = 0; c < n; c++) { let p = c; while (p < n && !M[p][c]) p++; if (p == n) return 0; if (p != c) { [M[p], M[c]] = [M[c], M[p]]; d = PRIME - d; } d = mul(d, M[c][c]); const iv = inv(M[c][c]); for (let r = c + 1; r < n; r++) if (M[r][c]) { const k = mul(M[r][c], iv); for (let j = c; j < n; j++) M[r][j] = (M[r][j] - mul(k, M[c][j]) + PRIME) % PRIME; } } return d; }
function alexander(fig, ts = [2, 5, 11, 1234, 98765, PRIME - 1]) {
  const p = fig.p, n = p.length, cs = fig.crossings(), ev = []; if (cs.length < 3) return { crossings: cs.length, plain: true };
  cs.forEach((c, k) => { ev.push({ at: c.i + c.s, k, over: c.over }); ev.push({ at: c.j + c.t, k, over: !c.over }); }); ev.sort((a, b) => a.at - b.at);
  // arcs run from one under-passage to the next
  let arc = 0; const N = cs.length, X = cs.map(() => ({})); for (const e of ev) { if (e.over) X[e.k].o = arc; else { X[e.k].a = arc; arc = (arc + 1) % N; X[e.k].b = arc; } }
  const dir = i => [p[(i + 1) % n][0] - p[i][0], p[(i + 1) % n][1] - p[i][1]], vals = ts.map(t => {
    const M = cs.map((c, k) => { const u = dir(c.i), v = dir(c.j), s = Math.sign(u[0] * v[1] - u[1] * v[0]) * (c.over ? 1 : -1), row = new Array(N).fill(0), add = (j, x) => { row[j] = ((row[j] + x) % PRIME + PRIME) % PRIME; }, x = X[k];
      add(x.o, 1 - t); if (s > 0) { add(x.a, t); add(x.b, -1); } else { add(x.a, -1); add(x.b, t); } return row; });
    return detmod(M.slice(1).map(r => r.slice(1))); });
  // plain: every value is +- a power of t, with the same power and sign for all t
  let plain = false; for (let k = -N; k <= N && !plain; k++) for (const s of [1, PRIME - 1]) if (ts.every((t, i) => mul(s, k < 0 ? inv(pow(t, -k)) : pow(t, k)) == vals[i])) plain = true;
  return { crossings: N, plain, atMinus1: Math.min(vals[ts.length - 1], PRIME - vals[ts.length - 1]) };
}
/* The way the string winds round the fingers: a word with a letter for every time it passes behind a finger, shortened. Pulling and loosening can't change it. */
function winding(fig) {
  const p = fig.p, n = p.length, ev = []; for (const f in fig.pegs) { const g = fig.pegs[f]; if (!g.on) continue; for (let i = 0; i < n; i++) { const a = p[i], b = p[(i + 1) % n]; if ((a[1] > g.y) == (b[1] > g.y)) continue; const s = (g.y - a[1]) / (b[1] - a[1]), x = a[0] + s * (b[0] - a[0]); if (f[0] == 'L' ? x < g.x : x > g.x) ev.push([i + s, f, b[1] > a[1] ? 1 : -1]); } }
  ev.sort((a, b) => a[0] - b[0]); const w = []; for (const [, f, d] of ev) { const l = w[w.length - 1]; if (l && l[0] == f && l[1] == -d) w.pop(); else w.push([f, d]); }
  while (w.length > 1 && w[0][0] == w[w.length - 1][0] && w[0][1] == -w[w.length - 1][1]) { w.pop(); w.shift(); }
  const s = w.map(([f, d]) => f + (d > 0 ? '+' : '-')); let best = null; for (let k = 0; k < s.length; k++) { const t = [...s.slice(k), ...s.slice(0, k)].join(' '); if (best === null || t < best) best = t; } return best || '';
}
