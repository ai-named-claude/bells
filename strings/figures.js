'use strict';
/* figures.js: the small language in which the movements are written down, and the figures.
   Fingers: 1 thumb, 2 index, 3 middle, 4 ring, 5 little. A string: finger and side, 5n = near string of the little finger, 5f = far string;
   with two loops on a finger 5n_ is the lower one, 5n^ the upper one.
     1 takes 5f                   each thumb goes under everything in between, takes the far little finger string on its back and returns
     1 takes 5n over 2n 2f        the same, but the thumb passes over the two index strings
     L2 takes R...                one hand only
     R2 takes Lp                  the right index takes the string that lies in front of the left index (Lp4: in front of the ring finger)
     drop 1                       the loops of both thumbs slip off
     slip 1                       the lower loop is lifted over the upper one and off the finger
   Without L or R both hands do it. */
function doStep(fig, line, o) { return finish(moves(fig, line, o)); }
// The same as a generator: it stops after every small step, and says what a finger has just done: { hook: finger, info }, { slip: finger, info }, { drop: fingers }.
function* moves(fig, line, o = {}) {
  const held = line.match(/ held(\d+)$/), w = line.replace(/ held\d+$/, '').trim().split(/\s+/), log = [];
  const hands = x => { const l = /^[LRT]/.test(x) ? [x] : ['L' + x, 'R' + x]; for (const f of l) if (!/^([LR][1-5]|T)$/.test(f)) throw Error(`there is no finger “${x}”`); return l; };
  const number = (x, lo, hi) => { const v = Number(x); if (x === '' || x === undefined || !Number.isFinite(v)) throw Error(`“${x ?? ''}” is not a number`); return Math.min(hi, Math.max(lo, v)); };
  const put = x => { const [f, a, b] = x.split(','), u = number(a, -7, 7), v = number(b, -6, 6); for (const h of hands(f)) { if (!fig.pegs[h]) throw Error('the teeth hold nothing'); fig.pegs[h].tx = h[0] == 'L' ? u : -u; fig.pegs[h].ty = v; } };
  if (!fig.p.length && w[0] != 'loop' && w[0] != 'hang') throw Error('there is no string yet; begin with “loop”');
  const settle = function* () { log.push(yield* fig.relaxing(held ? Math.min(1500, +held[1]) : o.steps || 1500)); };
  if (w[0] == 'loop') { fig.set([[-5.3, 1.6, 0], [5.3, 1.6, 0], [5.3, 2.6, 0], [-5.3, 2.6, 0]]); yield* settle(); return log; }
  if (w[0] == 'hang') { for (const f in fig.pegs) if (f[0] == 'R') { fig.pegs[f].on = false; } const g = fig.pegs.R2; g.on = true; g.x = g.tx = 2.5; g.y = g.ty = 3.6; fig.set([[2.9, 3.2, 0], [2.9, 4.0, 0], [-4.8, 3.2, 0], [-5.9, 2.6, 0], [-5.9, -2.6, 0], [-4.7, -3.3, 0], [-3.9, -2.6, 0]]); yield* settle(); return log; }
  if (w[0] == 'catch') { // the string at the back of the hand comes through between two fingers, on the near side of the hanging string, is twisted and put on the finger
    const f = w[1]; if (!/^L[2-5]$/.test(f)) throw Error('“catch” is for the fingers L2 to L5'); const g = fig.pegs[f], prev = fig.pegs[f[0] + (+f[1] - 1)], y = (g.y + prev.y) / 2, all = Y => { const out = []; fig.p.forEach((a, i) => { const c = fig.p[(i + 1) % fig.p.length]; if ((a[1] - Y) * (c[1] - Y) >= 0) return; const s = (Y - a[1]) / (c[1] - a[1]); out.push({ i, s, x: a[0] + s * (c[0] - a[0]), z: a[2] + s * (c[2] - a[2]) }); }); return out; };
    const at = all(y).filter(q => q.x < g.x + 0.1).sort((a, b) => a.z - b.z)[0], px = Math.max(...all(g.y).map(q => q.x)); if (!at) throw Error('no string behind ' + f);
    fig.hook(f, at, { own: 1, rule: (nm, a, leg) => leg > 0, via: [[px + 0.7, g.y - 0.2]], twist: Math.round(number(w[2], -8, 8)) }); yield { hook: f, info: fig.last }; yield* settle(); return log; }
  if (w[0] == 'drop') { for (const x of w.slice(1)) for (const f of hands(x)) { fig.drop(f); yield { drop: f }; } yield* settle(); for (const x of w.slice(1)) for (const f of hands(x)) if (!fig.home(f)) log.push('something behind ' + f); yield* settle(); return log; }
  if (w[0] == 'slip') { for (const x of w.slice(1)) for (const f of hands(x.replace(/[\^_]$/, ''))) { fig.slip(f, /\^$/.test(x) ? -1 : 0); yield { slip: f, info: fig.last }; } yield* settle(); return log; }
  if (w[0] == 'spread') { for (const f in fig.pegs) if (!fig.loops(f).length && f != 'T') fig.pegs[f].on = false; for (const x of w.slice(1)) put(x); yield* settle(); return log; }
  if (w[0] == 'mark') { for (const h of ['L', 'R']) { const m = (w[2] || '').match(/^([1-5])([nf])([\^_]?)$/); if (!m) throw Error('mark which string?'); fig.mark(w[1] + h, fig.place(h + m[1], m[2], 0.6, m[3] == '^' ? -1 : 0)); } return ['marked']; }
  if (w[0] == 'open') { const lim = [[1, 1.4], [0, 0.08], [0.5, 4], [1, 1500], [0, 1]]; log.push(yield* fig.opening(...w.slice(1, 6).map((x, i) => number(x, ...lim[i])))); return log; }
  if (w[0] == 'stretch') { const strong = {}; for (const x of w.slice(1)) if (x.includes('=')) for (const f of hands(x.split('=')[0])) strong[f] = number(x.split('=')[1], 0.05, 60); const lim = [[0, 60], [0.1, 60], [0, 40], [0, 1]], q = w.slice(1).filter(x => !x.includes('=')).slice(0, 4).map((x, i) => number(x, ...lim[i])); log.push(yield* fig.stretching({ frame: q[0] ?? 3, clasp: q[1] ?? 6, even: q[2] ?? 12, power: q[3] ?? 0.5, strong })); return log; }
  if (w[0] == 'move') { for (const x of w.slice(1)) put(x); yield* settle(); return log; }
  if (w[1] == 'takes') {
    const over = w.indexOf('over') > 0 ? w.slice(w.indexOf('over') + 1).filter(x => !/^(twist|at|close|via|legs)/.test(x)) : [], num = (k, lo, hi) => { const x = w.slice(3).find(q => q.startsWith(k)); return x ? number(x.slice(k.length), lo, hi) : undefined; };
    for (const x of over) if (!/^(\*|[1-5][nf][\^_]?)$/.test(x)) throw Error(`over which string: “${x}”?`); if (!w[2]) throw Error('takes which string?');
    for (const f of hands(w[0])) {
      if (f == 'T' && !fig.pegs.T) fig.pegs.T = { x: 0, y: -5.2, tx: 0, ty: -5.2, on: false };
      const h = f[0], pm = w[2].match(/^([LR]?)p([1-5]?)$/), m = pm ? [0, pm[1], pm[2] || '2'] : w[2].match(/^([LR]?)([1-5])([nf])([\^_]?)$/); if (!m && !/^#\w+$|^[LR][1-5]-[LR][1-5]$/.test(w[2])) throw Error(`which string is “${w[2]}”?`); const g = m && (m[1] || h) + m[2], kk = m && m[4] == '^' ? -1 : 0, bt = w[2].split('-'), at = w[2][0] == '#' ? fig.marked(w[2].slice(1) + h) : bt[1] ? fig.between(bt[0], bt[1], num('at', 0, 1) ?? 0.5) : pm ? fig.palmar(g) : w.includes('close') ? fig.close(g, m[3], kk) : fig.place(g, m[3], num('at', 0.05, 9) ?? 0.6, kk);
      const via = w.filter(x => x.startsWith('via')).map(x => x.slice(3).split(',')).map(([a, b]) => [number(a, -7, 7), number(b, -6, 6)]).map(([a, b]) => [h == 'L' ? a : -a, b]), legs = (w.find(x => x.startsWith('legs')) || 'legs').slice(4);
      const rule = (nm, at, leg) => { if (legs[leg]) return legs[leg] == 'o'; const c = nm[0] && nm[0].f[0] == h ? nm[0] : nm[1] && nm[1].f[0] == h ? nm[1] : nm[0]; if (!c) return false; return over.some(x => x == '*' || x.replace(/[\^_]$/, '') == c.f[1] + c.side && (!/[\^_]$/.test(x) || (x.endsWith('_') ? c.k == 0 : c.k > 0))); };
      const i = fig.hook(f, at, { rule, via, twist: (Math.round(num('twist', -12, 12) || 0)) * (h == 'L' ? 1 : -1) }); yield { hook: f, info: i }; log.push(f + ':' + i.crossed.map(c => (c.over ? 'over ' : 'under ') + c.names.join('/')).join(', '));
    }
    yield* settle(); return log;
  }
  throw Error('not understood: ' + line);
}
function openingA(fig) { for (const s of OPEN_A) doStep(fig, s); }
const OPEN_A = ['loop', '1 takes 5n', 'R2 takes Lp', 'L2 takes Rp'];
/* Each figure: name, page in Jayne, steps [[what the book says (shortened), [movements]], ...], and how it is held at the end. */
const FIGURES = {
  osage: { name: 'Osage Diamonds', also: "Jacob's Ladder", page: 24, leaf: 59, fig: 50, figPage: 27, figLeaf: 64,
    from: "Shown to Jayne in St. Louis in September 1904 by Charles Michelle, an Osage from Pawhuska, Oklahoma. He had no name for it. Others call it Jacob’s Ladder, the Ladder or the Fence.", steps: [
    ['Opening A.', OPEN_A],
    ['Release the loops from the thumbs.', ['drop 1']],
    ['Pass each thumb under all the strings and take up the far little finger string.', ['1 takes 5f']],
    ['Pass each thumb over the near index string and take up the far index string.', ['1 takes 2f over 2n']],
    ['Release the loops from the little fingers.', ['drop 5']],
    ['Pass each little finger over the near index string and take up the far thumb string.', ['5 takes 1f_ over 2n']],
    ['Release the loops from the thumbs.', ['drop 1']],
    ['Pass each thumb over the index loop and take up the near little finger string.', ['1 takes 5n over 2n 2f']],
    ['Pick up the near index string close to the index and put it over the thumb.', ['1 takes 2n close']],
    ['Slip the lower near thumb string off the thumb.', ['slip 1']],
    ['Insert each index from above into the small triangle,', ['2 takes 5n', 'slip 2']],
    ['release the loop from the little fingers and turn the palms away from you.', ['drop 5']]],
    end: ['spread 2,-5,1.9 1,-5,-1.9', 'open 1.05 0.03 2 1200 0.3', 'stretch 1 6 12 0.5'] },
  ribs: { name: 'The Breastbone and Ribs', page: 308, leaf: 367, fig: 718, figPage: 314, figLeaf: 373,
    from: 'Learned from Chief Zaroff, who came from Alaska. Its name there is Grut, the breastbone and ribs.', steps: [
    ['Lace the string behind the thumb, the middle finger and the little finger.', ['loop', '1 takes 5n', '3 takes p']],
    ['Each index takes up the string in front of the other index.', ['R2 takes Lp2', 'L2 takes Rp2']],
    ['Each ring finger takes up the string in front of the other ring finger.', ['R4 takes Lp4', 'L4 takes Rp4']],
    ['Put each thumb from below into the index loop. Draw the lower thumb loop over the upper one and off.', ['1 takes 2n close', 'slip 1']],
    ['Pass each thumb over the index loop, take up the near middle finger string; draw the lower loop over it.', ['1 takes 3n over 2n 2f 1f', 'slip 1']],
    ['The same with the near ring finger string.', ['1 takes 4n over 1f 2n 2f 3n 3f', 'slip 1']],
    ['The same with the near little finger string.', ['1 takes 5n over 1f 2n 2f 3n 3f 4n 4f', 'slip 1']],
    ['The same with the far little finger string.', ['1 takes 5f over 1f 2n 2f 3n 3f 4n 4f 5n', 'slip 1']],
    ['Transfer the thumb loops to the little fingers.', ['5 takes 1n over 1f 2n 2f 3n 3f 4n 4f 5n 5f', 'drop 1']],
    ['Pick up with the teeth the middle of the nearest straight string which runs from hand to hand, and draw it toward you.', ['T takes L2-R2', 'move 5,-3.4,3.2 4,-4.2,2.0 3,-4.6,0.7 2,-4.5,-0.8 1,-6,-2.5']]],
    end: ['stretch 1 2 8 0.8 T=12 2=1 3=1 4=1 5=1'] },
  spear: { name: 'A Fish-Spear', page: 32, leaf: 69, fig: 63, figPage: 33, figLeaf: 70,
    from: 'From Murray Island in the Torres Straits, where it is called Baur, a fish-spear. The Salish of British Columbia make the same figure and call it Pitching a Tent.', steps: [
    ['First Position.', ['loop', '1 takes 5n']],
    ['The right index draws out the string on the left palm, twisting it several times.', ['R2 takes Lp2 twist6']],
    ['The left index takes up the string on the right palm, between the strings of the right index loop, near the finger where it is not twisted.', ['L2 takes Rp2 over *']],
    ['Release the loops from the right thumb and little finger.', ['drop R1 R5']]],
    end: ['stretch 1 6 0 0.5 R2=0.2'] },
  dogs: { name: "The Leashing of Lochiel's Dogs", also: "Crow's Feet", page: 116, leaf: 159, fig: 267, figPage: 120, figLeaf: 163,
    from: 'Well known in Scotland, Ireland and England. The Cherokee make the same figure and call it Crow’s Feet.', steps: [
    ['Opening A.', OPEN_A],
    ['Put the near thumb string around the fingers, and then on the middle finger only.', ['3 takes 1n over 1f 2n 2f', 'drop 1']],
    ['Transfer the index loops to the thumbs.', ['1 takes 2n', 'drop 2']],
    ['Bend each little finger over the far middle finger string and take up the near little finger string.', ['5 takes 5n at1.2 via-3.6,0.0 legsuo']],
    ['Draw the lower far little finger string over the tip of the little finger.', ['slip 5']],
    ['Release the loops from the thumbs.', ['drop 1']]],
    end: [] },
  stars: { name: 'Many Stars', page: 48, leaf: 87, fig: 106, figPage: 52, figLeaf: 91,
    from: 'Learned by Alfred Haddon in Chicago in 1901 from two old Navaho men, and shown to Jayne by him and by two Navaho girls.', steps: [
    ['Opening A.', OPEN_A],
    ['Pass each thumb over the far thumb string and both index strings, and pick up the near little finger string.', ['1 takes 5n over 1f 2n 2f']],
    ['Bend each middle finger over the index strings, and take up the far thumb string.', ['3 takes 1f_ over 2n 2f 1f^']],
    ['Release the loops from the thumbs.', ['drop 1']],
    ['Pass each thumb over the near index string, but under the far index string and all the others; take up the far little finger string.', ['1 takes 5f over 2n']],
    ['Release the loops from the little fingers.', ['drop 5']],
    ['With the tips of thumb and index together draw the far middle finger string toward you, under the near middle finger string and over the others;', ['1 takes 3f over 1f 2n 2f']],
    ['separate thumb and index, so that this loop passes around both, and let the middle finger go.', ['2 takes 1f^ close', 'drop 3']],
    ['Lift the lower loop of the thumb over the upper loop and off.', ['spread 2,-5,1.9 1,-5,-1.9', 'mark a 1n_', 'slip 1 held40']],
    ['The same with the lower loop of the index.', ['slip 2 held40']],
    ['Pull down with each thumb the lower near string of the four that hang on the string between thumb and index; the loop slips off the thumb.', ['1 takes #a held60', 'slip 1 held200']]],
    end: ['open 1.05 0.03 2 1200 0.3', 'stretch 1 6 12 0.5'] },
  mouse: { name: 'The Mouse', page: 340, leaf: 403, fig: 776, figPage: 343, figLeaf: 406,
    from: 'Jayne thought it the most widespread of all string figures. She saw it done by Batwa from Africa, by Negritos and Moros from the Philippines, and by Chippewa, Osage, Navaho and Apache.', trick: true, steps: [
    ['Hang the loop over the left thumb: one string over the palm, one over the back of the hand. (The right hand holds the end.)', ['hang']],
    ['Catch the string on the back of the hand and pull it through between thumb and index, on the near side of the hanging string. Give the loop one twist away from you and put it on the index.', ['catch L2 -2']],
    ['In the same way a loop on the middle finger,', ['catch L3 -2']],
    ['on the ring finger,', ['catch L4 -2']],
    ['and on the little finger.', ['catch L5 -2']],
    ['Take the loop off the thumb and pull at the string of the palm: the mouse escapes from the cat.', ['drop L1']]],
    end: [] },
};
