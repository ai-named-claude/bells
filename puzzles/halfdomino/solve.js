/* solve.js : in how many ways can a half-domino walk be finished? By Claude, an AI. CC0.
   The board is n wide and 2n high. The walk goes from the lower left square to the lower right one and uses exactly one of any two squares opposite each other through the centre. Folded by the half turn, the board is an n x n square whose top edge is
   glued to itself back to front, and the walk goes through every square of it once. Its two ends are joined below the board, so that we count closed lines. Row by row, square by square; a state says for each place on the border whether a line crosses it,
   to which piece of the line it belongs (1 opens, 2 closes), and on which half of the board this line lies (colour 0: below, 1: above): 0 none, 1 opens/0, 2 closes/0, 3 opens/1, 4 closes/1. The same automaton as in shapes.cpp. */
function finish(n, path, shape) {                // path: list of squares [x, y] walked so far, from [0, 0]; shape: if an outline is given, the colour of each folded square; returns the number of ways to go on to the end
  const fold = ([x, y]) => y < n ? [x, y, 0] : [n - 1 - x, 2 * n - 1 - y, 1], col = shape ? Int8Array.from(shape) : new Int8Array(n * n).fill(-1), up = new Int8Array(n * n), right = new Int8Array(n * n);      // what the walk so far demands
  for (const q of path) { const [x, y, c] = fold(q), i = y * n + x; if (col[i] >= 0 && col[i] != c) return 0; col[i] = c; }
  for (let i = 1; i < path.length; i++) { let [a, b, c] = fold(path[i - 1]), [d, e, f] = fold(path[i]); if (c != f) up[b * n + a] = up[e * n + d] = 1; else if (b == e) right[b * n + Math.min(a, d)] = 1; else up[Math.min(b, e) * n + a] = 1; }
  const opens = v => v & 1, mate = (s, i) => { const d = opens(s[i]) ? 1 : -1; for (let j = i, k = 0; ; j += d) { if (s[j]) k += opens(s[j]) ? 1 : -1; if (!k) return j; } };
  let cur = new Map(), s0 = new Array(n + 1).fill(0); s0[1] = 1; s0[n] = 2; cur.set(s0.join(''), 1);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const nxt = new Map(), i = y * n + x, last = x == n - 1;
    for (const [key, w] of cur) { const s = Array.from(key, Number), l = s[x], d = s[x + 1];
      const add = (t, c) => { if (col[i] >= 0 && col[i] != c) return; if (up[i] && !t[x]) return; if (last) { if (t[n]) return; t = [0, ...t.slice(0, n)]; } else if (right[i] && !t[x + 1]) return; const k = t.join(''); nxt.set(k, (nxt.get(k) || 0) + w); };
      const t = () => { const q = s.slice(); q[x] = q[x + 1] = 0; return q; };
      if (!l && !d) { if (!last) for (let c = 0; c < (y ? 2 : 1); c++) { const q = t(); q[x] = 1 + 2 * c; q[x + 1] = 2 + 2 * c; add(q, c); } }
      else if (!l || !d) { const v = l + d; let q = t(); q[x] = v; add(q, v > 2 ? 1 : 0); if (!last) { q = t(); q[x + 1] = v; add(q, v > 2 ? 1 : 0); } }
      else if ((l > 2) != (d > 2)) continue;
      else if (!opens(l) && opens(d)) add(t(), l > 2 ? 1 : 0);
      else if (opens(l) == opens(d)) { const m = opens(l) ? mate(s, x + 1) : mate(s, x), q = t(); q[m] = l; add(q, l > 2 ? 1 : 0); }
      else if (last && y == n - 1) { const q = t(); if (q.every(v => !v)) add(q, 0); } }
    cur = nxt; }
  let sum = 0;                                    // now the lines that go up from the top row are tied together: place i with place n+1-i, a line below with one above, and it must be one closed line
  for (const [key, w] of cur) { const s = Array.from(key, Number); let k = 0, ok = true; for (let i = 1; i <= n; i++) { const p = s[i], q = s[n + 1 - i]; if (!p != !q || (p && (p > 2) == (q > 2))) { ok = false; break; } k += p ? 1 : 0; }
    if (ok && k) { let i = 1; while (!s[i]) i++; let p = i, m = 0; do { p = n + 1 - mate(s, p); m += 2; } while (p != i); ok = m == k; } if (ok) sum += w; }
  return sum; }
if (typeof module != 'undefined') module.exports = { finish };
