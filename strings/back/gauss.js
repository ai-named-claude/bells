/* gauss.js: reads off a figure of string.js what tangle.hpp needs: the way along the string, crossing by crossing and finger by finger. One line: passes "u12+" "o3-" (under or over at crossing 12, its sign), "e NEAR-SLOT FAR-SLOT" at a finger. */
function gauss(fig) {
  const p = fig.p, n = p.length, ev = []; let k = 0;
  for (const c of fig.crossings()) { const u = [p[(c.i + 1) % n][0] - p[c.i][0], p[(c.i + 1) % n][1] - p[c.i][1]], v = [p[(c.j + 1) % n][0] - p[c.j][0], p[(c.j + 1) % n][1] - p[c.j][1]], uv = u[0] * v[1] - u[1] * v[0], s = (c.over ? uv : -uv) > 0 ? '+' : '-'; ev.push([c.i + c.s, (c.over ? 'o' : 'u') + k + s], [c.j + c.t, (c.over ? 'u' : 'o') + k + s]); k++; }
  for (const f in fig.pegs) if (fig.pegs[f].on && /^[LR]/.test(f)) fig.loops(f).forEach((l, lv) => { const s = 256 + (f[0] == 'R' ? 20 : 0) + (+f[1] - 1) * 4 + lv * 2; ev.push([l.i + l.s, l.up ? `e${s}>${s + 1}` : `e${s + 1}>${s}`]); });
  // Two loops on one finger: tangle.hpp wants the upper one outside. Where it lies inside behind the finger, it crosses over the lower one on both sides.
  for (const f in fig.pegs) if (fig.pegs[f].on && /^[LR]/.test(f)) { const g = fig.pegs[f], ls = fig.loops(f), out = l => Math.abs(p[l.i][0] + l.s * (p[(l.i + 1) % n][0] - p[l.i][0]) - g.x); for (let a = 0; a < ls.length; a++) for (let b = a + 1; b < ls.length; b++) if (out(ls[b]) < out(ls[a])) for (const side of ['n', 'f']) {
    const lo = ls[a], up = ls[b], d = l => (l.up ? 1 : -1) * (side == 'f' ? 1 : -1), s = (f[0] == 'L' ? -1 : 1) * (side == 'n' ? 1 : -1) * d(lo) * d(up) > 0 ? '+' : '-'; ev.push([lo.i + lo.s + d(lo) * 1e-7 * (b + 1), 'u' + k + s], [up.i + up.s + d(up) * 1e-7 * (a + 1), 'o' + k + s]); k++; } }
  ev.sort((a, b) => a[0] - b[0]); const e = ev.map(x => x[1]), i = e.findIndex(x => x[0] == 'e'); return [...e.slice(i + 1), ...e.slice(0, i + 1)].join(' ');
}
