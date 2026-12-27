/* search.js: movements nobody asked for. After Opening A a few random movements, the same with both hands; then the figure is spread and looked at.
   Set before: SEED, SECONDS. Every figure that passes is given out as one line of JSON. */
function rng(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const R = rng(SEED * 7919 + 17), pick = a => a[Math.floor(R() * a.length)];
// the string as black cells; the fields in between are flood filled
function look(p, x0 = -4.7, x1 = 4.7, y0 = -3.2, y1 = 3.2, h = 0.05) {
  const W = Math.round((x1 - x0) / h), H = Math.round((y1 - y0) / h), g = new Uint8Array(W * H), n = p.length;
  for (let i = 0; i < n; i++) { const a = p[i], b = p[(i + 1) % n], l = Math.hypot(b[0] - a[0], b[1] - a[1]), m = Math.max(1, Math.ceil(l / h * 2)); for (let k = 0; k <= m; k++) { const x = Math.floor((a[0] + (b[0] - a[0]) * k / m - x0) / h), y = Math.floor((a[1] + (b[1] - a[1]) * k / m - y0) / h); if (x >= 0 && x < W && y >= 0 && y < H) { g[y * W + x] = 1; if (x + 1 < W) g[y * W + x + 1] = 1; if (y + 1 < H) g[(y + 1) * W + x] = 1; } } }
  const s = g.slice(), F = []; for (let c = 0; c < s.length; c++) if (!s[c]) { const q = [c]; s[c] = 2; let a = 0, edge = false, sx = 0, sy = 0; while (q.length) { const e = q.pop(), x = e % W, y = (e - x) / W; a++; sx += x; sy += y; if (!x || !y || x == W - 1 || y == H - 1) edge = true; if (x && !s[e - 1]) { s[e - 1] = 2; q.push(e - 1); } if (x < W - 1 && !s[e + 1]) { s[e + 1] = 2; q.push(e + 1); } if (y && !s[e - W]) { s[e - W] = 2; q.push(e - W); } if (y < H - 1 && !s[e + W]) { s[e + W] = 2; q.push(e + W); } } if (!edge) F.push([a * h * h, sx / a * h + x0, sy / a * h + y0]); }
  // how much of the picture is met again after turning it left to right, top to bottom, or by half a turn (one cell of play)
  const near = (x, y) => { for (let u = -2; u <= 2; u++) for (let v = -2; v <= 2; v++) { const a = x + u, b = y + v; if (a >= 0 && a < W && b >= 0 && b < H && g[b * W + a]) return 1; } return 0; };
  let all = 0, m = [0, 0, 0]; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (g[y * W + x]) { all++; m[0] += near(W - 1 - x, y); m[1] += near(x, H - 1 - y); m[2] += near(W - 1 - x, H - 1 - y); }
  return { fields: F.filter(f => f[0] > 0.05), sym: m.map(a => a / all) };
}
// how much the string bends where nothing holds it
function slack(fig) { const p = fig.p, n = p.length, cs = fig.crossings(), at = []; for (const c of cs) at.push(mix(p[c.i], p[(c.i + 1) % n], c.s)); let t = 0; for (let i = 0; i < n; i++) { const a = p[(i + n - 1) % n], b = p[i], c = p[(i + 1) % n]; if (Object.values(fig.pegs).some(g => Math.hypot(b[0] - g.x, b[1] - g.y) < 0.6) || at.some(q => Math.hypot(b[0] - q[0], b[1] - q[1]) < 0.35)) continue; let d = Math.atan2(c[1] - b[1], c[0] - b[0]) - Math.atan2(b[1] - a[1], b[0] - a[0]); d = Math.abs(Math.atan2(Math.sin(d), Math.cos(d))); t += d; } return t; }
const count = (fig, f) => fig.pegs[f].on ? fig.loops(f).length : 0;
function movement(fig, had) {
  const have = [1, 2, 3, 4, 5].filter(k => count(fig, 'L' + k) > 0), two = have.filter(k => count(fig, 'L' + k) == 2), r = R();
  if (two.length && r < 0.3) return 'slip ' + pick(two);
  if (have.length > 2 && r < 0.55 || have.length > 3) { const c = have.filter(k => k != had); return 'drop ' + pick(c); }
  const f = pick([1, 1, 2, 3, 5, 5].filter(k => count(fig, 'L' + k) < 2)), to = have.filter(k => k != f); if (!to.length) return null; const g = pick(to), side = pick(['n', 'f']), lay = count(fig, 'L' + g) == 2 ? pick(['^', '_']) : '';
  const between = []; for (const k of have) if (k != f && k != g && (k - f) * (k - g) < 0) between.push(k); const full = f < g ? ['n', 'f'] : ['f', 'n'];
  const over = []; for (const k of between) if (R() < 0.5) over.push(k + 'n', k + 'f'); if (count(fig, 'L' + f) && R() < 0.25) over.push(f + (f < g ? 'f' : 'n')); if (side == full[1] && R() < 0.4) over.push(g + full[0]);
  return `${f} takes ${g}${side}${lay}` + (over.length ? ' over ' + over.join(' ') : '');
}
const t0 = performance.now(), el = () => (performance.now() - t0) / 1000; let tried = 0, stuck = 0, dull = 0; const seen = new Set();
while (el() < SECONDS) {
  tried++; const fig = new Figure(), steps = []; let had = 0;
  try {
    openingA(fig); const len = 3 + Math.floor(R() * 6);
    for (let k = 0; k < len; k++) { const s = movement(fig, had); if (!s) break; had = +s[0] || 0; doStep(fig, s, { steps: 700 }); steps.push(s); }
    let have = [1, 2, 3, 4, 5].filter(k => count(fig, 'L' + k) > 0); while (have.length > (R() < 0.3 ? 3 : 2)) { const c = pick(have); doStep(fig, 'drop ' + c, { steps: 700 }); steps.push('drop ' + c); have = have.filter(k => k != c); }
    have = [1, 2, 3, 4, 5].filter(k => count(fig, 'L' + k) > 0); if (have.length < 2) { dull++; continue; }
    const tight = fig.crossings().length; if (tight < 7 || tight > 90) { dull++; continue; }
    const y = have.length == 2 ? [-1.9, 1.9] : [-2.2, 0, 2.2], end = ['spread ' + have.map((k, i) => `${k},-5,${y[i]}`).join(' '), 'open 1.05 0.03 2 1200 0.3', 'stretch 1 6 12 0.5'];
    for (const s of end) doStep(fig, s);
    const l = look(fig.p), sl = slack(fig), c = fig.crossings().length, key = [c, tight, l.fields.length, ...l.fields.map(f => Math.round(f[0] * 2)).sort((a, b) => a - b)].join(); if (seen.has(key)) continue; seen.add(key);
    if (l.fields.length >= 4) say(JSON.stringify({ steps, end, tight, c, n: l.fields.length, areas: l.fields.map(f => +f[0].toFixed(2)).sort((a, b) => b - a), sym: l.sym.map(a => +a.toFixed(2)), slack: +sl.toFixed(1), len: +fig.length().toFixed(1), p: fig.p.map(a => a.map(v => +v.toFixed(2))), pegs: Object.fromEntries(Object.entries(fig.pegs).filter(([k, g]) => g.on).map(([k, g]) => [k, [g.x, g.y]])) }));
    else dull++;
  } catch (e) { stuck++; if (!/clean way|which string|no string|something/.test(e.message)) say('# ' + e.message.slice(0, 120)); }
}
say('# seed', SEED, 'tried', tried, 'stuck', stuck, 'dull', dull, 'seconds', el().toFixed(0));
