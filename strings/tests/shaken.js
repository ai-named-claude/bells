// Other browsers round differently. So every step is shaken a little (SHAKE), and still every movement must wind the string round the fingers in the same way,
// and the finished figure must have the same crossings along the string (the over and under of the string, read off from its first finger on).
const F = FIGURES[KEY], step0 = Figure.prototype.step; let q = 12345; const rnd = () => (q = (q * 48271) % 2147483647) / 2147483647 - 0.5;
const go = shake => { Figure.prototype.step = function (o) { if (shake) for (const a of this.p) for (let c = 0; c < 3; c++) a[c] += shake * rnd(); return step0.call(this, o); }; const f = new Figure(), w = []; for (const [t, L] of [...F.steps, ['', F.end]]) for (const s of L) { doStep(f, s); w.push(winding(f)); } return { w, n: f.crossings().length, plain: alexander(f).plain || f.crossings().length < 3 }; };
const a = go(0), out = []; for (const s of [1e-10, 1e-7, 1e-4]) { q = 777; const b = go(s); const d = b.w.findIndex((x, i) => x != a.w[i]); out.push(`shaken by ${s}: ${d < 0 ? 'same winding' : 'BAD winding differs at ' + d}, ${b.n} crossings${b.plain ? '' : ' BAD not plain'}`); }
say(KEY, 'unshaken', a.n, 'crossings;', out.join('; '));
