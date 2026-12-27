// The Mouse in ten ways: the loop led under or over the hanging string first, and twisted by 0, 1 or 2 half turns either way. Which let the string come free?
const free = []; const base = new Figure(); doStep(base, 'hang');
for (const tw of [-2, -1, 0, 1, 2]) for (const first of ['under', 'over']) { const g = base.copy(), old = g.hook; g.hook = function (f, at, o) { const r = o.rule; return old.call(this, f, at, { ...o, rule: (n, a, leg) => first == 'under' ? r(n, a, leg) : !r(n, a, leg) }); };
  for (const F of ['L2', 'L3', 'L4', 'L5']) doStep(g, `catch ${F} ${tw}`); doStep(g, 'drop L1'); const left = ['L2', 'L3', 'L4', 'L5'].reduce((a, f) => a + g.loops(f).length, 0); if (!left && !g.crossings().length) free.push(first + ' first, twist ' + tw); }
say('the Mouse, ten ways; free in', free.length + ':', free.join('; '), free.join() == 'under first, twist -2,over first, twist 2' ? 'good' : 'BAD');
