/* check.js: LIST = recipes "a;b;c". Each is made once more exactly as the page makes it. Kept: still symmetric, a plain loop after every movement, the string never out of its frame. */
const plainly = fig => fig.crossings().length < 3 || [[0, 0], [0.013, 0.007], [-0.009, 0.017], [0.021, -0.011]].some(([a, b]) => alexander({ p: fig.p.map(q => [q[0] + a * q[2], q[1] + b * q[2], q[2]]), crossings: fig.crossings }).plain);
for (const L of LIST) { try {
  const fig = new Figure(), s = sayAll(L.split(';')); let plain = true; for (const [t, M] of s.steps) for (const m of M) { doStep(fig, m); plain = plain && plainly(fig); } const tight = fig.crossings().length; for (const m of endOf(s.held)) { doStep(fig, m); plain = plain && plainly(fig); }
  const l = look(fig.p), g = fig.copy(); g.lap(); g.relax(1500); if (g.crossings().length > 1) { g.lap(true); g.relax(1500); }
  say(JSON.stringify({ L, plain, tight, c: fig.crossings().length, n: l.fields.length, sym: l.sym.map(a => +a.toFixed(2)), slack: +slack(fig).toFixed(1), open: g.crossings().length < 2, held: s.held, steps: L.split(';'), wide: Math.max(...fig.p.map(a => Math.abs(a[1]))), p: fig.p.map(a => a.map(v => +v.toFixed(2))), pegs: Object.fromEntries(Object.entries(fig.pegs).filter(([k, g]) => g.on).map(([k, g]) => [k, [g.x, g.y]])) }));
} catch (e) { say(JSON.stringify({ L, error: e.message })); } }
