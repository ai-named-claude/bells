'use strict';
/* stage.js: draws the string and the ten fingers. The reader looks at the palms of two hands that point at each other; thumbs are below.
   What passes behind a finger is hidden by it, as on the plates of the old books. */
const BASE = { 1: [-8.1, -4.4], 2: [-8.4, -1.35], 3: [-8.6, -0.1], 4: [-8.4, 1.05], 5: [-8.1, 2.75] };
function drawStage(ctx, o) { // o: {w, h, view: {cx, cy, k}, p, tips: {f: [x, y, shown]}, colours, pick, target, thin, under: draws something that lies below the string}
  const { w: W, h: H, view, p, tips, col } = o, k = view.k, X = x => W / 2 + k * (x - view.cx), Y = y => H / 2 - k * (y - view.cy);
  ctx.clearRect(0, 0, W, H); if (o.under) o.under(ctx); ctx.lineJoin = 'round';
  const n = p.length, w = (o.width || 0.15) * k, edge = Math.max(1.4, 0.035 * k), gap = Math.max(2.2, 0.085 * k);
  if (n) {
    const all = () => { ctx.beginPath(); for (let i = 0; i <= n; i++) { const a = p[i % n], b = p[(i + 1) % n], x = X((a[0] + b[0]) / 2), y = Y((a[1] + b[1]) / 2); if (i) ctx.quadraticCurveTo(X(a[0]), Y(a[1]), x, y); else ctx.moveTo(x, y); } ctx.closePath(); };
    ctx.lineCap = 'round'; all(); ctx.strokeStyle = col.edge; ctx.lineWidth = w + edge; ctx.stroke(); all(); ctx.strokeStyle = col.string; ctx.lineWidth = w; ctx.stroke();
    // crossings from below upwards: the upper string once more, with a gap on both sides
    const cs = Figure.prototype.crossings.call({ p }).sort((a, b) => Math.max(a.zi, a.zj) - Math.max(b.zi, b.zj)), pt = (i, s) => [p[i][0] + s * (p[(i + 1) % n][0] - p[i][0]), p[i][1] + s * (p[(i + 1) % n][1] - p[i][1])];
    const bit = (i, s, len) => { const go = d => { const out = []; let j = i, here = pt(i, s), left = len; for (let m = 0; m < 60; m++) { const q = p[d > 0 ? (j + 1) % n : j], l = Math.hypot(q[0] - here[0], q[1] - here[1]); if (l >= left) { const u = l ? left / l : 0; out.push([here[0] + (q[0] - here[0]) * u, here[1] + (q[1] - here[1]) * u]); break; } out.push(q); left -= l; here = q; j = d > 0 ? (j + 1) % n : (j + n - 1) % n; } return out; }; return [...go(-1).reverse(), pt(i, s), ...go(1)]; };
    const run = c => { ctx.beginPath(); ctx.moveTo(X(c[0][0]), Y(c[0][1])); for (let i = 1; i + 1 < c.length; i++) ctx.quadraticCurveTo(X(c[i][0]), Y(c[i][1]), X((c[i][0] + c[i + 1][0]) / 2), Y((c[i][1] + c[i + 1][1]) / 2)); const e = c[c.length - 1]; ctx.lineTo(X(e[0]), Y(e[1])); }, reach = (w / 2 + gap) / k;
    ctx.lineCap = 'butt';
    for (const c of cs) { const [i, s] = c.over ? [c.i, c.s] : [c.j, c.t]; run(bit(i, s, reach)); ctx.strokeStyle = col.stage; ctx.lineWidth = w + edge + 2 * gap; ctx.stroke(); run(bit(i, s, reach + 0.03)); ctx.strokeStyle = col.edge; ctx.lineWidth = w + edge; ctx.stroke(); run(bit(i, s, reach + 0.05)); ctx.strokeStyle = col.string; ctx.lineWidth = w; ctx.stroke(); }
  }
  // fingers: from the hand at the edge of the picture to the tip
  ctx.lineCap = 'round';
  for (const f of Object.keys(tips).sort((a, b) => tips[a][2] - tips[b][2])) { // folded fingers first, below the others
    const [x, y, shown] = tips[f]; if (shown <= 0.01) continue;
    const m = f[0] == 'L' ? 1 : -1, b = f == 'T' ? [x, y - 0.01] : f == 'U' ? [x, y + 6] : f == 'V' ? [x, y - 6] : [m * BASE[f[1]][0], BASE[f[1]][1]];
    const thick = f[1] == '1' ? 0.58 : f[1] == '5' ? 0.46 : 0.52, a = [X(b[0]), Y(b[1])], e = [X(x), Y(y)], path = () => { ctx.beginPath(); ctx.moveTo(...a); ctx.lineTo(...e); };
    path(); ctx.strokeStyle = o.pick == f ? col.now : shown < 0.5 && f.length > 1 ? col.line : col.ink; ctx.lineWidth = thick * k + (o.pick == f ? 5 : 2.4); ctx.stroke(); path(); ctx.strokeStyle = col.hand; ctx.lineWidth = thick * k; ctx.stroke();
    if (f == 'T') { ctx.fillStyle = col.dim; ctx.font = `${Math.max(12, 0.42 * k)}px ${o.font}`; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText('teeth', X(x + 0.55), Y(y)); }
  }
  if (o.target) { ctx.beginPath(); ctx.arc(X(o.target[0]), Y(o.target[1]), Math.max(8, 0.3 * k), 0, 7); ctx.strokeStyle = col.now; ctx.lineWidth = 3; ctx.stroke(); }
}
