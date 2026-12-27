'use strict';
/* string.js: a loop of string on ten fingers, seen from above the finger tips.
   The string is a closed polygon in space. A finger is an upright line (a "peg"); its tip is above everything until a string is lifted over it.
   Two things change the string: relax() pulls it tight and never lets it pass through itself or a finger,
   and hook(), slip(), drop() do what fingers do. */
const D = 0.20,          // how far apart two strands want to stay
      SEE = 0.26,        // strands nearer than this are always noticed
      H = 0.30,          // length of a piece of string
      R = 0.34,          // radius of a finger
      HOME = { L1: [-4.7, -2.5], L2: [-5.0, -0.9], L3: [-5.1, 0.0], L4: [-5.0, 0.9], L5: [-4.8, 2.1] };
for (const f of ['L1', 'L2', 'L3', 'L4', 'L5']) HOME['R' + f[1]] = [-HOME[f][0], HOME[f][1]];
const inward = f => f[0] == 'L' ? 1 : -1;

class Figure {
  constructor() {
    this.p = []; this.v = [];
    this.pegs = {};
    for (const f in HOME) this.pegs[f] = { x: HOME[f][0], y: HOME[f][1], tx: HOME[f][0], ty: HOME[f][1], on: true };
  }
  copy() { const g = new Figure(); g.p = this.p.map(twin); g.v = this.v.map(a => a.slice()); for (const f in this.pegs) g.pegs[f] = { ...this.pegs[f] }; return g; }
  set(points) { this.p = points.map(a => a.slice()); this.v = this.p.map(() => [0, 0, 0]); this.remesh(true); }

  /* ---- pulling tight ---- */
  // One step. Returns the largest distance a node has moved.
  step(o = {}) {
    const p = this.p, v = this.v, n = p.length, F = [], md = new Float64Array(n).fill(1e9);
    const pull = o.pull ?? 1, flat = o.flat ?? 0.03, hard = o.hard ?? 0.4, beta = o.beta ?? 0.95, alpha = o.alpha ?? 0.13;
    let hmax = 0;
    for (let i = 0; i < n; i++) {
      const a = p[(i + n - 1) % n], b = p[i], c = p[(i + 1) % n];
      if (o.rest) { // a string of fixed length: pieces longer than `rest` pull, shorter ones push a little, and it is a little stiff
        const da = Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) || 1e-9, dc = Math.hypot(c[0] - b[0], c[1] - b[1], c[2] - b[2]) || 1e-9, ka = 1.5 * (da - o.rest) / da, kc = 1.5 * (dc - o.rest) / dc, e = pull;
        F.push([0, 1, 2].map(m => ka * (a[m] - b[m]) + kc * (c[m] - b[m]) + e * (a[m] + c[m] - 2 * b[m]) - (m == 2 ? flat * b[2] : 0)));
      } else
      F.push([pull * (a[0] + c[0] - 2 * b[0]), pull * (a[1] + c[1] - 2 * b[1]), pull * (a[2] + c[2] - 2 * b[2]) - flat * b[2]]);
      hmax = Math.max(hmax, Math.hypot(c[0] - b[0], c[1] - b[1], c[2] - b[2]));
    }
    // all pairs of pieces that may be nearer than SEE
    const C = hmax + SEE, grid = new Map(), key = (i, j) => i * 100003 + j, cell = [], mx = new Float64Array(n), my = new Float64Array(n), mz = new Float64Array(n), ml = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      const b = p[i], c = p[(i + 1) % n], gx = Math.floor((b[0] + c[0]) / 2 / C), gy = Math.floor((b[1] + c[1]) / 2 / C), k = key(gx, gy);
      cell.push([gx, gy]); mx[i] = (b[0] + c[0]) / 2; my[i] = (b[1] + c[1]) / 2; mz[i] = (b[2] + c[2]) / 2; ml[i] = Math.hypot(c[0] - b[0], c[1] - b[1], c[2] - b[2]) / 2; const l = grid.get(k); l ? l.push(i) : grid.set(k, [i]);
    }
    const skip = Math.ceil(2.2 * D / H) + 1;
    const between = (a, b) => { let l = 0; for (let k = a; k != b; k = (k + 1) % n) l += 2 * ml[k]; return l; };
    for (let i = 0; i < n; i++) for (let dx = -1; dx < 2; dx++) for (let dy = -1; dy < 2; dy++) {
      const l = grid.get(key(cell[i][0] + dx, cell[i][1] + dy)); if (!l) continue;
      for (const j of l) {
        if (j <= i) continue;
        const ex = mx[i] - mx[j], ey = my[i] - my[j], ez = mz[i] - mz[j], er = ml[i] + ml[j] + SEE + 1e-9; if (ex * ex + ey * ey + ez * ez > er * er) continue; // their middles are too far apart
        const apart = Math.min(j - i, n - j + i); if (apart < 2) continue;
        const i1 = (i + 1) % n, j1 = (j + 1) % n, q = near(p[i], p[i1], p[j], p[j1]), d = q[0];
        if (d > SEE) continue;
        for (const m of [i, i1, j, j1]) if (d < md[m]) md[m] = d;
        const s = q[1], t = q[2];
        // neighbours along the string may be near each other, but not much nearer than the string between them is long: a tight turn round another strand must not close up
        const want = apart >= skip ? D : Math.min(D, 0.45 * (j - i == apart ? (1 - s) * 2 * ml[i] + t * 2 * ml[j] + between(i1, j) : (1 - t) * 2 * ml[j] + s * 2 * ml[i] + between(j1, i)));
        if (d < want) {
          const e = hard * (want / Math.max(d, 1e-6) - 1), g = Math.min(e, 3) / Math.max(d, 1e-9);
          for (let c = 0; c < 3; c++) {
            const w = g * (p[i][c] + s * (p[i1][c] - p[i][c]) - p[j][c] - t * (p[j1][c] - p[j][c]));
            F[i][c] += (1 - s) * w; F[i1][c] += s * w; F[j][c] -= (1 - t) * w; F[j1][c] -= t * w;
          }
        }
      }
    }
    if (this.q) for (let i = 0; i < n; i++) { F[i][0] += o.to * (this.q[i][0] - p[i][0]); F[i][1] += o.to * (this.q[i][1] - p[i][1]); if (o.tz) F[i][2] += o.tz * (this.q[i][2] - p[i][2]); }
    // opening the meshes: strands push each other away in the plane, over a longer distance (friction does this for a real string)
    if (o.bloom) { const B = o.reach ?? 1.8, BB = B * B, k = o.bloom, gap = Math.ceil(1.2 / H);
      for (let i = 0; i < n; i++) for (let j = i + gap; j < n; j++) { if (n - j + i < gap) continue; const x = p[i][0] - p[j][0], y = p[i][1] - p[j][1], r2 = x * x + y * y; if (r2 > BB || r2 < 1e-6) continue; const r = Math.sqrt(r2), w = k * (1 - r / B) ** 2 / Math.max(r, 0.15); F[i][0] += w * x; F[i][1] += w * y; F[j][0] -= w * x; F[j][1] -= w * y; } }
    // fingers
    for (const f in this.pegs) {
      const g = this.pegs[f]; if (!g.on) continue;
      let m = 1e9;
      for (let i = 0; i < n; i++) {
        const b = p[i], i1 = (i + 1) % n, c = p[i1];
        if (Math.min(b[0], c[0]) - g.x > 1.2 || g.x - Math.max(b[0], c[0]) > 1.2 || Math.min(b[1], c[1]) - g.y > 1.2 || g.y - Math.max(b[1], c[1]) > 1.2) continue;
        const ux = c[0] - b[0], uy = c[1] - b[1], uu = ux * ux + uy * uy, s = uu ? Math.max(0, Math.min(1, ((g.x - b[0]) * ux + (g.y - b[1]) * uy) / uu)) : 0;
        const wx = b[0] + s * ux - g.x, wy = b[1] + s * uy - g.y, d = Math.hypot(wx, wy);
        if (d < m) m = d;
        if (d < md[i]) md[i] = d; if (d < md[i1]) md[i1] = d;
        if (d < R) { const e = Math.min(hard * 2 * (R / Math.max(d, 1e-6) - 1), 3) / Math.max(d, 1e-9); F[i][0] += (1 - s) * e * wx; F[i][1] += (1 - s) * e * wy; F[i1][0] += s * e * wx; F[i1][1] += s * e * wy; }
      }
      const dx = g.tx - g.x, dy = g.ty - g.y, d = Math.hypot(dx, dy), q = Math.min(d, 0.06, 0.45 * m);
      if (d > 1e-9) { g.x += dx / d * q; g.y += dy / d * q; }
    }
    let big = 0;
    for (let i = 0; i < n; i++) {
      const w = v[i]; let s = 0;
      for (let c = 0; c < 3; c++) { w[c] = beta * w[c] + alpha * F[i][c]; s += w[c] * w[c]; }
      s = Math.sqrt(s);
      const cap = Math.min(0.45 * SEE, 0.45 * md[i]), q = s > cap ? cap / s : 1;
      for (let c = 0; c < 3; c++) { w[c] *= q; p[i][c] += w[c]; }
      if (s * q > big) big = s * q;
    }
    this.md = md;
    return big;
  }
  // Split long pieces, join short ones where nothing is near.
  remesh(first) {
    let p = this.p, v = this.v, md = this.md;
    if (!first && md && md.length == p.length) {
      const n = p.length, keep = new Array(n).fill(true); let left = n;
      for (let i = 0; i < n && left > 12; i++) {
        const a = (i + n - 1) % n, c = (i + 1) % n; if (!keep[a] || !keep[c]) continue;
        const l1 = dist(p[a], p[i]), l2 = dist(p[i], p[c]); if (l1 + l2 > 1.1 * H) continue;
        const h = away(p[i], p[a], p[c]);
        if (!p[i].mark && md[i] > 2.2 * h + 1e-9 && this.clear(a, i, c, h)) { keep[i] = false; left--; }
      }
      p = p.filter((_, i) => keep[i]); v = v.filter((_, i) => keep[i]); if (this.q) this.q = this.q.filter((_, i) => keep[i]);
    }
    const q = [], w = [], n = p.length, qq = this.q ? [] : null;
    for (let i = 0; i < n; i++) {
      const a = p[i], b = p[(i + 1) % n], va = v[i], vb = v[(i + 1) % n], k = Math.max(1, Math.ceil(dist(a, b) / (1.5 * H)));
      for (let j = 0; j < k; j++) { const s = j / k; q.push([0, 1, 2].map(c => a[c] + s * (b[c] - a[c]))); if (!j && a.mark) q[q.length - 1].mark = a.mark; w.push([0, 1, 2].map(c => va[c] + s * (vb[c] - va[c]))); if (qq) { const x = this.q[i], y = this.q[(i + 1) % n]; qq.push(x.map((u, c) => u + s * (y[c] - u))); } }
    }
    this.p = q; this.v = w; this.md = null; this.q = qq;
  }
  // nothing pierces the triangle a, i, c (fingers and other pieces)
  clear(a, i, c, h) {
    const p = this.p, n = p.length, reach = 2.2 * h + 1e-9;
    for (const f in this.pegs) { const g = this.pegs[f]; if (g.on && (planar(g, p[a], p[i]) < reach || planar(g, p[i], p[c]) < reach)) return false; }
    return true;
  }
  // relax, open and stretch exist twice: relaxing() and so on give control back after every step (yield), so that a page can show the string moving.
  *relaxing(steps = 3000, eps = 0.0015, o = {}) {
    let still = 0, k = 0;
    for (; k < steps; k++) { const b = this.step(o); if (k % 5 == 4) this.remesh(); still = b < eps ? still + 1 : 0; if (still > 20) break; yield; }
    return k;
  }
  relax(...a) { return finish(this.relaxing(...a)); }
  // Opens the meshes of a figure: the string gets `more` times its length and pushes itself apart.
  open(...a) { return finish(this.opening(...a)); }
  *opening(more = 1.06, bloom = 0.03, reach = 2, steps = 1500, stiff = 0.3) {
    const L = this.length() * more; let k = 0;
    // the same number of pieces everywhere
    for (; k < steps; k++) { const b = this.step({ rest: L / this.p.length, bloom, reach, pull: stiff, flat: 0.05 }); if (k % 25 == 24) this.remesh(); if (b < 0.001 && k > 100) break; yield; }
    return k;
  }
  // The figure as a flat net: crossings and finger holds in the order of the string. Every crossing goes to the average of its four neighbours.
  net(o = {}) {
    const t = this.table(), ev = [], cs = this.crossings();
    cs.forEach((c, k) => { ev.push({ pos: this.pos({ i: c.i, s: c.s }), v: k }); ev.push({ pos: this.pos({ i: c.j, s: c.t }), v: k }); });
    const xy = cs.map(c => [c.x, c.y]), fixed = cs.map(() => false);
    for (const c of t.all) { const g = this.pegs[c.f], r = R + 0.06 + 0.10 * c.k, w = -inward(c.f), up = c.l.up ? 1 : -1; // the three points where a loop lies on its finger
      [[0, -up * r, -0.55], [w * r, 0, 0], [0, up * r, 0.55]].forEach(q => { ev.push({ pos: ((c.pos + q[2]) % t.L + t.L) % t.L, v: xy.length }); xy.push([g.x + q[0], g.y + q[1]]); fixed.push(true); }); }
    ev.sort((a, b) => a.pos - b.pos); const m = ev.length, nb = xy.map(() => []);
    for (let k = 0; k < m; k++) { const a = ev[k].v, b = ev[(k + 1) % m].v; if (a == b) continue; nb[a].push([b, 1]); nb[b].push([a, 1]); }
    for (let a = 0; a < xy.length; a++) for (const e of nb[a]) { const twin = nb[a].filter(x => x[0] == e[0]).length; if (twin > 1 && !fixed[a] && !fixed[e[0]]) { e[1] = o.clasp ?? 6; e[2] = true; } }
    if (o.strong) for (const f in o.strong) for (const c of t.all) if (c.f == f) { const at = ev.findIndex(e => fixed[e.v] && Math.abs(((e.pos - c.pos) % t.L + t.L * 1.5) % t.L - t.L / 2) < 1e-6); for (const d of [1, -1]) { let k = at; while (fixed[ev[(k + d + m) % m].v]) k = (k + d + m) % m; const a = ev[k].v, b = ev[(k + d + m) % m].v; for (const [x, y] of [[a, b], [b, a]]) for (const e of nb[x]) if (e[0] == y) { e[1] = o.strong[f]; e[2] = true; } } }
    // the strings along the edge of the figure are drawn straighter: those that lie outermost
    if (o.frame) for (let k = 0; k < m; k++) { const a = ev[k], b = ev[(k + 1) % m], mid = ((a.pos + ((b.pos - a.pos + t.L) % t.L) / 2) % t.L), q = this.byPos(mid); if (this.outermost(q[0], q[1])) for (const [x, y] of [[a.v, b.v], [b.v, a.v]]) for (const e of nb[x]) if (e[0] == y) e[1] = Math.max(e[1], o.frame); }
    const solve = () => { for (let r = 0; r < 3000; r++) { let big = 0; for (let a = 0; a < xy.length; a++) { if (fixed[a]) continue; let x = 0, y = 0, w = 0; for (const [b, k] of nb[a]) { x += k * xy[b][0]; y += k * xy[b][1]; w += k; } x /= w; y /= w; const d = Math.abs(x - xy[a][0]) + Math.abs(y - xy[a][1]); xy[a][0] += 1.4 * (x - xy[a][0]); xy[a][1] += 1.4 * (y - xy[a][1]); if (d > big) big = d; } if (big < 1e-5) break; } };
    solve();
    // long pieces pull harder and short ones less, until the meshes are of a similar size
    for (let r = 0; r < (o.even ?? 12); r++) {
      const len = (a, b) => Math.hypot(xy[a][0] - xy[b][0], xy[a][1] - xy[b][1]); let sum = 0, cnt = 0;
      for (let a = 0; a < xy.length; a++) for (const e of nb[a]) if (!e[2] && !(fixed[a] && fixed[e[0]])) { sum += len(a, e[0]); cnt++; }
      const mean = sum / cnt; for (let a = 0; a < xy.length; a++) for (const e of nb[a]) if (!e[2]) e[1] = Math.min(60, Math.max(0.05, e[1] * Math.pow(Math.max(0.1, len(a, e[0]) / mean), o.power ?? 0.5)));
      solve();
    }
    // a target for every node
    const q = []; let k = 0; for (let i = 0; i < this.p.length; i++) { const s = t.cum[i]; while (k < m && ev[k].pos <= s) k++; const a = ev[(k + m - 1) % m], b = ev[k % m], len = ((b.pos - a.pos) % t.L + t.L) % t.L || 1, u = (((s - a.pos) % t.L + t.L) % t.L) / len, A = xy[a.v], B = xy[b.v]; q.push([A[0] + u * (B[0] - A[0]), A[1] + u * (B[1] - A[1])]); }
    return { q, xy, ev, cs };
  }
  byPos(s) { const c = this.table().cum; let i = 0; while (i < this.p.length - 1 && c[i + 1] <= s) i++; return mix(this.p[i], this.p[(i + 1) % this.p.length], (s - c[i]) / Math.max(1e-12, c[i + 1] - c[i])); }
  // nothing lies above, or nothing lies below this point (seen on the page)
  outermost(x, y) { let up = 0, down = 0; const p = this.p, n = p.length; for (let i = 0; i < n; i++) { const a = p[i], b = p[(i + 1) % n]; if ((a[0] - x) * (b[0] - x) >= 0) continue; const Y = a[1] + (x - a[0]) / (b[0] - a[0]) * (b[1] - a[1]); if (Y > y + 1e-6) up++; if (Y < y - 1e-6) down++; } return !up || !down; }
  stretch(o) { return finish(this.stretching(o)); }
  *stretching(o = {}) {
    let k = 0; const rounds = o.rounds ?? 3; let info;
    for (let r = 0; r < rounds; r++) { info = this.net(o); this.q = info.q; for (let j = 0; j < 260; j++, k++) { const b = this.step({ pull: 0.15, to: 0.25, flat: 0.05, beta: 0.8, alpha: 0.3 }); if (k % 10 == 9) this.remesh(); if (b < 0.002) break; yield; } }
    this.q = null; return k;
  }
  length() { let s = 0; const p = this.p, n = p.length; for (let i = 0; i < n; i++) s += dist(p[i], p[(i + 1) % n]); return s; }

  /* ---- reading the string ---- */
  // Loops on a finger, lowest first: where the string passes behind it. {i: piece, s: place on it, z}
  loops(f) {
    const g = this.pegs[f], out = [], p = this.p, n = p.length, dir = -inward(f);
    if (!g.on) return out;
    for (let i = 0; i < n; i++) {
      const a = p[i], b = p[(i + 1) % n]; if ((a[1] - g.y) * (b[1] - g.y) >= 0 && !(a[1] == g.y && b[1] != g.y)) continue;
      const s = (g.y - a[1]) / (b[1] - a[1]), x = a[0] + s * (b[0] - a[0]), r = (x - g.x) * dir;
      if (r > 0 && r < 0.95) out.push({ i, s, z: a[2] + s * (b[2] - a[2]), up: b[1] > a[1] });
    }
    return out.sort((a, b) => a.z - b.z);
  }
  // Walk from place (i, s) in direction d (+1/-1); calls f(point, i, s, way) at every node; stops when it returns true.
  walk(at, d, fn) {
    const p = this.p, n = p.length; let i = at.i, s = at.s, way = 0, here = mix(p[i], p[(i + 1) % n], s);
    for (let k = 0; k <= n; k++) {
      const next = d > 0 ? (i + 1) % n : i, q = p[next], l = dist(here, q);
      const r = fn(here, q, way, l, i); if (r !== undefined && r !== false) return r;
      way += l; here = q; if (d > 0) i = next; else i = (i + n - 1) % n;
    }
    return null;
  }
  // The place `way` along the near (n) or far (f) string of loop k of a finger, counted from where it leaves the finger.
  place(f, side, way = 1.0, k = 0) {
    const ls = this.loops(f); if (!ls.length) throw Error('no loop on ' + f);
    const l = ls[k < 0 ? ls.length + k : k]; if (!l) throw Error('no such loop on ' + f);
    const e = this.ends(f, l), near = l.up ? e[1] : e[0], c = side == 'n' ? near : near === e[0] ? e[1] : e[0];
    return this.along(l, c.d, c.w + way);
  }
  // The string that passes in front of a finger, across the palm (the lowest one, if there are several).
  palmar(f) { const g = this.pegs[f], p = this.p, n = p.length, w = inward(f); let best = null; for (let i = 0; i < n; i++) { const a = p[i], b = p[(i + 1) % n]; if ((a[1] - g.y) * (b[1] - g.y) > 0 || a[1] == b[1]) continue; const s = (g.y - a[1]) / (b[1] - a[1]), x = (a[0] + s * (b[0] - a[0]) - g.x) * w, z = a[2] + s * (b[2] - a[2]); if (x > 0 && x < 1 && (!best || z < best.z)) best = { i, s, z }; } if (!best) throw Error('no string in front of ' + f); return best; }
  // A mark on the string, which stays with it: mark(name, place), marked(name).
  mark(name, at) { const q = mix(this.p[at.i], this.p[(at.i + 1) % this.p.length], at.s); q.mark = name; for (const a of this.p) if (a.mark == name) delete a.mark; this.p.splice(at.i + 1, 0, q); this.v.splice(at.i + 1, 0, [0, 0, 0]); this.md = null; this._t = null; }
  marked(name) { const i = this.p.findIndex(a => a.mark == name); if (i < 0) throw Error('no mark ' + name); return { i, s: 0 }; }
  // The place between the lowest loops of two fingers that follow each other along the string, at the fraction v of the way.
  between(f, g, v = 0.5) {
    const t = this.table(), o = t.all.slice().sort((a, b) => a.pos - b.pos), n = o.length;
    for (let i = 0; i < n; i++) { const a = o[i], b = o[(i + 1) % n], len = ((b.pos - a.pos) % t.L + t.L) % t.L, fits = (x, y) => x.f == f && y.f == g; if (!fits(a, b) && !fits(b, a)) continue; const w = fits(a, b) ? v : 1 - v; return this.along(a.l, 1, len * w); }
    throw Error('no string from ' + f + ' to ' + g);
  }
  // The same string close to the finger, before any other string crosses it.
  close(f, side, k = 0) {
    const ls = this.loops(f), l = ls[k < 0 ? ls.length + k : k]; if (!l) throw Error('no such loop on ' + f);
    const e = this.ends(f, l), near = l.up ? e[1] : e[0], d = (side == 'n' ? near : near === e[0] ? e[1] : e[0]).d, p = this.p, n = p.length;
    let w1 = 9; this.walk(l, d, (a, b, w, len, i) => {
      if (w > 3) return true; if (w + len < 0.5) return false; const cs = [];
      for (let j = 0; j < n; j++) { if (j == i || (j + 1) % n == i || (i + 1) % n == j) continue; const c = cross(a, b, p[j], p[(j + 1) % n]); if (c && w + c.s * len > 0.45) cs.push(w + c.s * len); }
      if (cs.length) { w1 = Math.min(...cs); return true; } return false; });
    return this.along(l, d, Math.max(0.42, Math.min(w1 - 0.22, 1.3)));
  }
  along(at, d, way) {
    const n = this.p.length;
    return this.walk(at, d, (a, b, w, len, i) => {
      if (w + len < way) return false;
      const t = len ? (way - w) / len : 0, q = mix(a, b, t), A = this.p[i], B = this.p[(i + 1) % n], L = dist(A, B);
      return { i, s: L ? dist(A, q) / L : 0 };
    });
  }
  // The place of the string nearest to (x, y), seen from above.
  at(x, y) { let best = 1e9, r = null; const p = this.p, n = p.length; for (let i = 0; i < n; i++) { const [d, s] = planar2(x, y, p[i], p[(i + 1) % n]); if (d < best) { best = d; r = { i, s, d }; } } return r; }
  // All loops of all fingers with their places along the string, and which way out is the near string.
  table() {
    if (this._t && this._t.p === this.p) return this._t;
    const p = this.p, n = p.length, cum = [0]; for (let i = 0; i < n; i++) cum.push(cum[i] + dist(p[i], p[(i + 1) % n]));
    const t = { p, cum, L: cum[n], all: [] }; this._t = t;
    for (const f in this.pegs) if (this.pegs[f].on) this.loops(f).forEach((l, k) => { const e = this.ends(f, l); if (e) t.all.push({ f, k, l, pos: this.pos(l), near: l.up ? -1 : 1, out: { 1: e[0].w, '-1': e[1].w } }); });
    return t;
  }
  pos(at) { const c = this.table().cum; return c[at.i] + at.s * (c[at.i + 1] - c[at.i]); }
  // where the two strings of a loop leave the neighbourhood of the finger
  ends(f, l) { const g = this.pegs[f], e = [1, -1].map(d => { let out = null; this.walk(l, d, (a, b, w, len) => { if (Math.hypot(b[0] - g.x, b[1] - g.y) > 0.75) { out = { d, y: b[1], w: w + len }; return true; } }); return out; }); return e[0] && e[1] ? e : null; }
  // Which finger strings a place belongs to: the next finger loop on either way, nearer one first. E.g. L2f, R5n.
  names(at) {
    const t = this.table(), s = this.pos(at), out = [];
    for (const d of [1, -1]) {
      let best = null; for (const c of t.all) { const w = ((d * (c.pos - s)) % t.L + t.L) % t.L; if (!best || w < best.way) best = { f: c.f, k: c.k, side: c.near == -d ? 'n' : 'f', way: w }; }
      if (best) out.push(best);
    }
    return out.sort((a, b) => a.way - b.way);
  }
  len(i) { const p = this.p; return dist(p[i], p[(i + 1) % p.length]); }
  // All crossings seen from above: {i, s, j, t, x, y, over: 1 if piece i is above}
  crossings() {
    const p = this.p, n = p.length, out = [];
    for (let i = 0; i < n; i++) for (let j = i + 2; j < n; j++) {
      if (i == 0 && j == n - 1) continue;
      const c = cross(p[i], p[(i + 1) % n], p[j], p[(j + 1) % n]); if (!c) continue;
      const zi = p[i][2] + c.s * (p[(i + 1) % n][2] - p[i][2]), zj = p[j][2] + c.t * (p[(j + 1) % n][2] - p[j][2]);
      out.push({ i, j, s: c.s, t: c.t, x: c.x, y: c.y, zi, zj, over: zi > zj });
    }
    return out;
  }

  /* ---- what fingers do ---- */
  // A piece of string drawn along the line `line` (points in the plane), passing over or under what it crosses; z0 and z1 at the ends.
  drape(line, z0, z1, rule, leave) {
    const p = this.p, n = p.length, out = []; let T = 0; const seen = [], pts = [];
    for (let k = 0; k + 1 < line.length; k++) {
      const a = line[k], b = line[k + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]), here = [];
      pts.push({ T, x: a[0], y: a[1] });
      for (let i = 0; i < n; i++) {
        const c = cross([a[0], a[1]], [b[0], b[1]], p[i], p[(i + 1) % n]); if (!c) continue;
        const at = { i, s: c.t }; if (leave && leave(at, T + c.s * l)) continue;
        const z = p[i][2] + c.t * (p[(i + 1) % n][2] - p[i][2]), over = rule(at, T + c.s * l, c); here.push({ T: T + c.s * l, x: c.x, y: c.y, z: z + (over ? 1 : -1) * 0.6 * D, over, at });
      }
      here.sort((a, b) => a.T - b.T); seen.push(...here); pts.push(...here); T += l;
    }
    const e = line[line.length - 1]; pts.push({ T, x: e[0], y: e[1] });
    pts[0].z = z0; pts[pts.length - 1].z = z1;
    let last = 0; for (let k = 1; k < pts.length; k++) if (pts[k].z !== undefined) { for (let m = last + 1; m < k; m++) pts[m].z = pts[last].z + (pts[k].z - pts[last].z) * (pts[m].T - pts[last].T) / Math.max(1e-12, pts[k].T - pts[last].T); last = k; }
    return { pts: pts.map(q => [q.x, q.y, q.z]), seen };
  }
  // Finger f fetches the string at place `at` and brings it home on its back.
  //   rule(names, place): true = the finger passes over that string; via: points on the way (from the string to the finger); twist: half turns
  hook(f, at, o = {}) {
    const g = this.pegs[f], p = this.p, n = p.length, P = mix(p[at.i], p[(at.i + 1) % n], at.s), A = p[at.i], B = p[(at.i + 1) % n];
    const tl = Math.hypot(B[0] - A[0], B[1] - A[1]) || 1, t = [(B[0] - A[0]) / tl, (B[1] - A[1]) / tl];
    const fx = g.on ? g.x : g.tx, fy = g.on ? g.y : g.ty, own = 0.62;
    const line0 = [[P[0], P[1]], ...(o.via || []), [fx, fy]].map((q, k) => [q[0], q[1], k]); // third: which leg of the way starts here
    // the way goes round the other fingers, on the side of the palm
    for (let k = 0; k + 1 < line0.length && line0.length < 9; k++) for (const h in this.pegs) { const q = this.pegs[h]; if (h == f || !q.on) continue; if (planar2(q.x, q.y, line0[k], line0[k + 1])[0] < 0.5 && Math.hypot(q.x - line0[k][0], q.y - line0[k][1]) > 0.75) { line0.splice(k + 1, 0, [q.x + inward(h) * 0.9, q.y, line0[k][2]]); break; } }
    // end the line at the finger's front; if it runs just through a crossing of other strings, go a little beside it
    let line, u, nn, top, W = null, side;
    for (const beside of [0, 0.12, -0.12, 0.25, -0.25, 0.4, -0.4]) {
    line = line0.map(q => q.slice());
    if (beside) { let k = 0; for (let i = 1; i + 1 < line.length; i++) if (Math.hypot(line[i + 1][0] - line[i][0], line[i + 1][1] - line[i][1]) > Math.hypot(line[k + 1][0] - line[k][0], line[k + 1][1] - line[k][1])) k = i; const a = line[k], b = line[k + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]); line.splice(k + 1, 0, [(a[0] + b[0]) / 2 + beside * (b[1] - a[1]) / l, (a[1] + b[1]) / 2 - beside * (b[0] - a[0]) / l, a[2]]); }
    const q = line[line.length - 2], ql = Math.hypot(q[0] - fx, q[1] - fy); u = [(q[0] - fx) / ql, (q[1] - fy) / ql]; nn = [-u[1], u[0]];
    if (ql <= own) throw Error('string too near to ' + f); line[line.length - 1] = [fx + own * u[0], fy + own * u[1]];
    top = P[2]; for (let i = 0; i < n; i++) if (planar({ x: fx, y: fy }, p[i], p[(i + 1) % n]) < 1.1) top = Math.max(top, p[i][2], p[(i + 1) % n][2]); top += D;
    const legs = [0]; for (let i = 1; i < line.length; i++) legs.push(legs[i - 1] + Math.hypot(line[i][0] - line[i - 1][0], line[i][1] - line[i - 1][1]));
    const rule = (a, T, c) => { const nm = this.names(a); if (nm.length && nm[0].f == f && nm[0].way < 1.2 && !o.own) return true; let leg = 0; while (leg < line.length - 2 && T > legs[leg + 1]) leg++; return o.rule ? !!o.rule(nm, a, line[leg][2], T) : false; };
    // side of the first piece of the line: which end of the cut string goes to which side
    const d0 = [line[1][0] - line[0][0], line[1][1] - line[0][1]]; side = Math.sign(-(d0[1]) * t[0] + d0[0] * t[1]) || 1; // + : B lies to the left of the line
    for (const w of [0.10, 0.03, 0.008, 0.002]) {
      const mk = sgn => offset(line, sgn * w / 2), l1 = mk(1), l2 = mk(-1);
      const a1 = [P[0] + side * t[0] * w / 2, P[1] + side * t[1] * w / 2], a2 = [P[0] - side * t[0] * w / 2, P[1] - side * t[1] * w / 2];
      l1[0] = a1; l2[0] = a2;
      const leave = (a, T) => T < w * 3 && (a.i == at.i || Math.abs(a.i - at.i) <= 1 || Math.abs(a.i - at.i) == n - 1);
      const s1 = this.drape(l1, P[2], top, rule, leave), s2 = this.drape(l2, P[2], top, rule, leave);
      const same = s1.seen.length == s2.seen.length && s1.seen.every((c, k) => c.over == s2.seen[k].over && Math.min(Math.abs(c.at.i - s2.seen[k].at.i), n - Math.abs(c.at.i - s2.seen[k].at.i)) <= 2);
      if (same) { W = { s1, s2, w }; break; }
    }
    if (W) break;
    }
    if (!W) throw Error('no clean way for ' + f);
    // s1 is the left strand (seen along the line towards the finger). Round the finger with `twist` half turns.
    const tw = o.twist || 0, r = R + 0.02, cap = [], pre1 = [], pre2 = [], m = Math.max(4, 6 * Math.abs(tw));
    const E = line[line.length - 1];
    for (let k = 0; k <= m; k++) { const s = k / m, ph = Math.PI * tw * s, c = [E[0] - u[0] * 0.16 * s, E[1] - u[1] * 0.16 * s], w = W.w / 2 + (0.1 - W.w / 2) * Math.sin(Math.PI * s / 2);
      const L = [-nn[0], -nn[1]]; // left when looking towards the finger (direction -u)
      pre1.push([c[0] + L[0] * w * Math.cos(ph), c[1] + L[1] * w * Math.cos(ph), top + w * Math.sin(ph)]); pre2.push([c[0] - L[0] * w * Math.cos(ph), c[1] - L[1] * w * Math.cos(ph), top - w * Math.sin(ph)]); }
    const flip = Math.abs(tw) % 2 == 1; // after an odd number of half turns strand 1 is on the right
    for (let k = 0; k <= 10; k++) { const th = Math.PI * (1 / 3 + (4 / 3) * k / 10), sg = flip ? 1 : -1; cap.push([fx + r * (Math.cos(th) * u[0] + sg * Math.sin(th) * nn[0]), fy + r * (Math.cos(th) * u[1] + sg * Math.sin(th) * nn[1]), top]); }
    // order: strand 1 out, cap from its side, strand 2 back
    let go = [...W.s1.pts, ...pre1.slice(1), ...cap, ...pre2.slice(1).reverse(), ...W.s2.pts.slice().reverse()];
    if (side > 0) go.reverse(); // the string arrives at the end of the cut that is A's side
    const res = []; for (let i = 0; i <= at.i; i++) res.push(twin(p[i])); res.push(...go); for (let i = at.i + 1; i < n; i++) res.push(twin(p[i]));
    const info = { crossed: W.s1.seen.map(c => ({ over: c.over, T: c.T, x: c.x, y: c.y, own: (nm => !!nm.length && nm[0].f == f && nm[0].way < 1.2 && !o.own)(this.names(c.at)), names: this.names(c.at).map(x => x.f + x.side) })), line };
    // how the string looks while the finger is on its way back, u = 0..1
    const before = p.map(a => a.slice()), s1 = W.s1.pts, s2 = W.s2.pts, ai = at.i;
    info.partial = v => { const c1 = cut(s1, v), c2 = cut(s2, v); let gg = [...c1, ...c2.reverse()]; if (side > 0) gg.reverse(); return [...before.slice(0, ai + 1), ...gg, ...before.slice(ai + 1)]; };
    info.after = res; info.before = before; this.last = info;
    this.p = res; this.v = res.map(() => [0, 0, 0]); this.md = null; g.on = true; g.x = fx; g.y = fy;
    this.thin(); this.remesh(true);
    return info;
  }
  // remove nodes that sit on top of each other
  thin() { const q = [], w = [], n = this.p.length; for (let i = 0; i < n; i++) if (!q.length || dist(q[q.length - 1], this.p[i]) > 1e-7) { q.push(this.p[i]); w.push(this.v[i]); } this.p = q; this.v = w; }
  // All loops of a finger slip off its tip.
  drop(f) { this.pegs[f].on = false; this._t = null; }
  // Afterwards the finger stands at its place again, behind all strings. False if a string is still behind it.
  home(f) { const g = this.pegs[f]; if (g.on) return true; g.x = g.tx; g.y = g.ty; g.on = true; if (this.loops(f).length) { g.on = false; return false; } this._t = null; return true; }
  // All fingers let go; two others go into the figure, one below its topmost string and one above its lowest, and will draw them apart (Jayne, p. 52).
  lap(again) {
    const p = this.p, n = p.length; let xs = p.map(a => a[0]), lo = Math.min(...xs), hi = Math.max(...xs), U = null, V = null;
    for (let x = lo; x <= hi; x += 0.05) { const ys = []; for (let i = 0; i < n; i++) { const a = p[i], b = p[(i + 1) % n]; if ((a[0] > x) != (b[0] > x)) ys.push(a[1] + (x - a[0]) / (b[0] - a[0]) * (b[1] - a[1])); } if (ys.length < 2) continue; ys.sort((a, b) => b - a);
      const room = y => { let m = 9; for (let i = 0; i < n; i++) m = Math.min(m, planar({ x, y }, p[i], p[(i + 1) % n])); return m; }, mid = Math.abs(x - (lo + hi) / 2) * 0.15;
      for (const d of [0.2, 0.35, 0.5]) { const u = ys[0] - d, v = ys[ys.length - 1] + d, ru = Math.min(room(u), 0.35) - mid, rv = Math.min(room(v), 0.35) - mid; if (u > ys[1] && (!U || ru > U.r)) U = { x, y: u, r: ru }; if (v < ys[ys.length - 2] && (!V || rv > V.r)) V = { x, y: v, r: rv }; } }
    if (!again && (!U || !V || U.r < 0.1 || V.r < 0.1)) { this.open(1.08, 0.02, 1.8, 300, 0.3); return this.lap(true); } // the straight strings lie too close: loosen first
    for (const f in this.pegs) this.pegs[f].on = false; this._t = null; const cx = (lo + hi) / 2;
    this.pegs.U = { x: U.x, y: U.y, tx: cx, ty: 3.4, on: true }; this.pegs.V = { x: V.x, y: V.y, tx: cx, ty: -3.4, on: true };
  }
  // Loop k of a finger is lifted over the others and off the tip. The string follows its own way as far as the place right behind the finger; only there does it go outwards, at its own height, then up outside, over everything to the front, and back the same way on the other side.
  // (Until 27 December 2026 it took a short cut from in front of the finger to the outside, over or under others by their height there. Where a string dips close to the finger that was wrong, and tied a knot.)
  slip(f, k = 0) {
    const g = this.pegs[f], ls = this.loops(f), l = ls[k < 0 ? ls.length + k : k], p = this.p, n = p.length, w = inward(f); if (!l) throw Error('no such loop');
    const ends = [1, -1].map(d => this.walk(l, d, (a, b, way, len, i) => (b[0] - g.x) * w > -0.08 && { node: d > 0 ? (i + 1) % n : i }).node), [e2, e1] = ends;
    let top = -1e9; for (let i = 0; i < n; i++) if (planar(g, p[i], p[(i + 1) % n]) < 1.4) top = Math.max(top, p[i][2], p[(i + 1) % n][2]); top += D;
    const A0 = p[l.i], A1 = p[(l.i + 1) % n], C = mix(A0, A1, l.s), step = q => { const d = dist(C, q); return mix(C, q, d > 0.08 ? 0.04 / d : 0.5); }, B1 = step(A0), B2 = step(A1), y = l.up ? -1 : 1, X = (a, b) => [g.x + w * a, g.y + y * b];
    const zAt = c => p[c.i][2] + c.s * (p[(c.i + 1) % n][2] - p[c.i][2]), low = a => zAt(a) < l.z, own = a => a.i == l.i;
    const s1 = this.drape([[B1[0], B1[1]], X(-1.15, 0.12)], B1[2], top, low, own), s3 = this.drape([X(-1.15, -0.12), [B2[0], B2[1]]], top, B2[2], low, own);
    const s2 = this.drape([X(-1.15, 0.12), X(0, 0.42), X(0.75, 0), X(0, -0.42), X(-1.15, -0.12)], top, top, () => true);
    const way = (a, b) => { const r = []; for (let i = a; ; i = (i + 1) % n) { r.push(twin(p[i])); if (i == b) return r; } }, res = way(e2, e1);
    res.push(...way(e1, l.i).slice(1), ...s1.pts, ...s2.pts.slice(1, -1).map(q => [q[0], q[1], Math.max(q[2], top)]), ...s3.pts, ...way((l.i + 1) % n, e2).slice(0, -1));
    // how the loop looks while it is lifted over, u = 0..1
    const old = []; for (let i = e1; ; i = (i + 1) % n) { old.push(twin(p[i])); if (i == e2) break; } const rest = []; for (let i = e2; ; i = (i + 1) % n) { rest.push(twin(p[i])); if (i == e1) break; }
    const neu = [p[e1], ...res.slice(rest.length), p[e2]], along = (c, m) => { const L = [0]; for (let i = 1; i < c.length; i++) L.push(L[i - 1] + dist(c[i - 1], c[i])); const out = []; let j = 0; for (let i = 0; i <= m; i++) { const w = L[L.length - 1] * i / m; while (j < c.length - 2 && L[j + 1] < w) j++; out.push(mix(c[j], c[j + 1], L[j + 1] > L[j] ? (w - L[j]) / (L[j + 1] - L[j]) : 0)); } return out; }, A = along(old, 24), B = along(neu, 24);
    this.last = { partial: v => [...rest, ...A.map((a, i) => { const q = mix(a, B[i], v); q[2] = Math.max(q[2], top); return q; }).slice(1, -1)] };
    this.p = res; this.v = res.map(() => [0, 0, 0]); this.md = null; this.thin(); this.remesh(true);
  }
}

/* ---- small geometry ---- */
const finish = g => { let r; do r = g.next(); while (!r.done); return r.value; };
const twin = a => { const b = a.slice(); if (a.mark) b.mark = a.mark; return b; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
const mix = (a, b, s) => [a[0] + s * (b[0] - a[0]), a[1] + s * (b[1] - a[1]), a[2] + s * (b[2] - a[2])];
function away(q, a, b) { const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], w = [q[0] - a[0], q[1] - a[1], q[2] - a[2]], uu = u[0] ** 2 + u[1] ** 2 + u[2] ** 2, s = uu ? Math.max(0, Math.min(1, (w[0] * u[0] + w[1] * u[1] + w[2] * u[2]) / uu)) : 0; return Math.hypot(w[0] - s * u[0], w[1] - s * u[1], w[2] - s * u[2]); }
function planar2(x, y, a, b) { const ux = b[0] - a[0], uy = b[1] - a[1], uu = ux * ux + uy * uy, s = uu ? Math.max(0, Math.min(1, ((x - a[0]) * ux + (y - a[1]) * uy) / uu)) : 0; return [Math.hypot(a[0] + s * ux - x, a[1] + s * uy - y), s]; }
const planar = (g, a, b) => planar2(g.x, g.y, a, b)[0];
function cross(a, b, c, d) {
  const ux = b[0] - a[0], uy = b[1] - a[1], vx = d[0] - c[0], vy = d[1] - c[1], w = ux * vy - uy * vx; if (!w) return null;
  const qx = c[0] - a[0], qy = c[1] - a[1], s = (qx * vy - qy * vx) / w, t = (qx * uy - qy * ux) / w;
  return s >= 0 && s < 1 && t >= 0 && t < 1 ? { s, t, x: a[0] + s * ux, y: a[1] + s * uy } : null;
}
// shortest distance of two pieces: [distance, place on the first, place on the second]
function near(a, b, c, d) {
  const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = d[0] - c[0], vy = d[1] - c[1], vz = d[2] - c[2], wx = a[0] - c[0], wy = a[1] - c[1], wz = a[2] - c[2];
  const A = ux * ux + uy * uy + uz * uz, E = vx * vx + vy * vy + vz * vz, f = vx * wx + vy * wy + vz * wz, cc = ux * wx + uy * wy + uz * wz, B = ux * vx + uy * vy + uz * vz;
  let s = 0, t = 0; const cl = x => x < 0 ? 0 : x > 1 ? 1 : x;
  if (A < 1e-18 && E < 1e-18) { } else if (A < 1e-18) t = cl(f / E); else if (E < 1e-18) s = cl(-cc / A);
  else { const den = A * E - B * B; s = den > 1e-14 * A * E ? cl((B * f - cc * E) / den) : 0; t = (B * s + f) / E; if (t < 0) { t = 0; s = cl(-cc / A); } else if (t > 1) { t = 1; s = cl((B - cc) / A); } }
  return [Math.hypot(wx + s * ux - t * vx, wy + s * uy - t * vy, wz + s * uz - t * vz), s, t];
}
// a line moved sideways by w (to its left)
function offset(line, w) {
  const m = line.length, out = [];
  for (let i = 0; i < m; i++) {
    const dirs = []; if (i > 0) dirs.push([line[i][0] - line[i - 1][0], line[i][1] - line[i - 1][1]]); if (i + 1 < m) dirs.push([line[i + 1][0] - line[i][0], line[i + 1][1] - line[i][1]]);
    const ns = dirs.map(d => { const l = Math.hypot(...d) || 1; return [-d[1] / l, d[0] / l]; }); let x = 0, y = 0; ns.forEach(a => { x += a[0]; y += a[1]; }); const l = Math.hypot(x, y) || 1, k = ns.length == 2 ? 1 / Math.max(0.5, (x * ns[0][0] + y * ns[0][1]) / l) : 1;
    out.push([line[i][0] + w * k * x / l, line[i][1] + w * k * y / l]);
  }
  return out;
}
// the first part (fraction v) of a chain of points
function cut(pts, v) { let L = 0; for (let i = 1; i < pts.length; i++) L += dist(pts[i - 1], pts[i]); let want = v * L; const out = [pts[0]]; for (let i = 1; i < pts.length; i++) { const l = dist(pts[i - 1], pts[i]); if (want >= l) { out.push(pts[i]); want -= l; } else { out.push(mix(pts[i - 1], pts[i], l ? want / l : 0)); break; } } return out; }
