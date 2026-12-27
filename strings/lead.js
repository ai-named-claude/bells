'use strict';
/* lead.js: leads the string of a finished figure into the curve of a drawing (back/shape.py), without ever letting it pass through itself or through a finger: step() keeps every point from moving more than 0.45 times the distance to the next piece of string.
   If it arrives, with every crossing as in the drawing (back/same.py), the figure made by the movements is the drawn one: here is a movement from the one to the other.
   S: corners: for every finger loop its place in the drawing, B bottom, M middle, T top, and L or R; ways: the string from each loop to the next, in space. */
function* leading(fig, S, o = {}) {
  const held = [1, 2, 3, 4, 5].filter(k => fig.loops('L' + k).length), rows = held.length == 3 ? 'BMT' : 'BT', C = S.corners, m = C.length, spot = {};
  const finger = c => c[1] + held[rows.indexOf(c[0])], ends = C.map((c, i) => [S.ways[(i + m - 1) % m].at(-1), S.ways[i][0]]);
  C.forEach((c, i) => { const [a, b] = ends[i], f = finger(c), x = (a[0] + b[0]) / 2 + (c[1] == 'L' ? 0.1 : -0.1); spot[f] = [x, (a[1] + b[1]) / 2]; });
  for (const f in fig.pegs) if (!(f in spot)) fig.pegs[f].on = false; for (const f in spot) [fig.pegs[f].tx, fig.pegs[f].ty] = spot[f];
  for (let k = 0; k < 900; k++) { yield; fig.step({ pull: 0.6, flat: 0.03 }); if (k % 5 == 4) fig.remesh(); if (k > 200 && Object.keys(spot).every(f => Math.hypot(fig.pegs[f].x - spot[f][0], fig.pegs[f].y - spot[f][1]) < 0.02)) break; }
  // the loops in the order of the string, and the same in the drawing: up = the string runs from near to far there
  const back = C.map((c, i) => { const f = finger(c), g = spot[f]; return [g[0] + (c[1] == 'L' ? -0.5 : 0.5), g[1], 0]; });
  const D = S.ways.map((w, i) => { const L = [back[i], ...w, back[(i + 1) % m]], at = [0]; for (let k = 1; k < L.length; k++) at.push(at[k - 1] + Math.hypot(L[k][0] - L[k - 1][0], L[k][1] - L[k - 1][1])); return { L, at }; });
  const point = (d, u) => { const s = u * d.at.at(-1); let k = 1; while (k < d.at.length - 1 && d.at[k] < s) k++; const v = (s - d.at[k - 1]) / Math.max(1e-9, d.at[k] - d.at[k - 1]); return [0, 1, 2].map(j => d.L[k - 1][j] + v * (d.L[k][j] - d.L[k - 1][j])); };
  let worst = 0, dir = 0, first = 0, tries = [], held0 = null; const TAU = 2 * Math.PI;
  // which loop of a finger is meant, if another string happens to lie behind it as well: every point remembers how far along the drawing it was (as an angle)
  const loopsNow = () => { fig._t = null; const t = fig.table(), names = C.map(finger); if (!held0) { const A = t.all.slice().sort((a, b) => a.pos - b.pos); if (A.length != m) throw Error('too many loops at the start: ' + A.map(a => a.f)); return { t, A }; }
    const A = names.map((f, i) => { let best = null, bd = 9; for (const c of t.all) { if (c.f != f) continue; const j = c.l.i, q = fig.q[j], r = fig.q[(j + 1) % fig.p.length], x = q[3] + c.l.s * (r[3] - q[3]), y = q[4] + c.l.s * (r[4] - q[4]); let d = Math.abs(Math.atan2(y, x) / TAU * m - i); d = Math.min(d % m, m - d % m); if (d < bd) { bd = d; best = c; } } if (!best) throw Error('finger ' + f + ' has lost its loop'); return best; });
    return { t, A }; };
  const aim = () => {
    const { t, A } = loopsNow(), names = C.map(finger), cum = t.cum, L = t.L; let P;
    if (!held0) { for (const s of [1, -1]) for (let k = 0; k < m; k++) if (names.every((f, i) => A[((k + s * i) % m + m) % m].f == f)) tries.push([s, k]); if (!tries.length) throw Error('another order of the fingers: ' + A.map(a => a.f) + ' / ' + names); [dir, first] = tries[0]; P = names.map((f, i) => A[((first + dir * i) % m + m) % m].pos); held0 = true; } else P = A.map(c => c.pos);
    const Q = []; worst = 0; const seg = D.map((d, i) => { const a = P[i], b = P[(i + 1) % m]; return dir > 0 ? { a, len: ((b - a) % L + L) % L || L, d, i } : { a: b, len: ((a - b) % L + L) % L || L, d, i, rev: true }; });
    for (let i = 0; i < fig.p.length; i++) { const s = cum[i]; let q = null; for (const g of seg) { const r = ((s - g.a) % L + L) % L; if (r <= g.len + 1e-9) { let u = r / g.len; if (g.rev) u = 1 - u; q = point(g.d, u); const w = (g.i + u) / m * TAU; q.push(Math.cos(w), Math.sin(w)); break; } } if (!q) throw Error('a point without a place'); Q.push(q);
      let near = false; for (const f in spot) if (Math.hypot(fig.p[i][0] - spot[f][0], fig.p[i][1] - spot[f][1]) < 0.75) near = true; if (!near) worst = Math.max(worst, Math.hypot(q[0] - fig.p[i][0], q[1] - fig.p[i][1])); }
    return Q; };
  const len0 = fig.length(), log = [], N = o.steps ?? 4500, soft = o.soft ?? 3300; let k = 0;
  for (; k < N; k++) { yield; const u = Math.min(1, k / soft);
    if (k % 5 == 0) { if (k) fig.remesh(); fig.q = aim(); }
    fig.step({ pull: (o.p0 ?? 0.6) * (1 - u) + 0.12 * u, to: (o.t0 ?? 0.002) * (1 - u) + 0.12 * u, tz: 0.12 * u, flat: 0.02 * (1 - u), beta: 0.85, alpha: 0.25 }); if (k % 250 == 0) { log.push(+worst.toFixed(2)); if (fig.length() > 1.8 * len0 + 20) { fig.q = null; throw Error('the string does not find its way into the drawing'); } } if (worst < (o.near ?? 0.12) && k > 50) break; }
  fig.q = null; fig._t = null; return { k, worst: +worst.toFixed(3), log, n: fig.crossings().length, ways: tries.length };
}
const lead = (...a) => finish(leading(...a));
