"""neat24.py : the 24-part peals of Grandsire Triples that use only ONE kind of join, looked through completely for the most regular ones.
A join exchanges lead i of part g with lead j of part g c. Ringing on, one part leaves out the leads i+1..j and another one repeats them. '.' = part as it stands, '-' = leaves the section out, '+' = repeats it, 'x' = both in turn."""
import collections, itertools, sys
from blocks24 import *
def kinds(start='1234567'):
    into = {lead(h, 'b')[-1]: h for h in heads}
    for calls, end in search(start):
        hs = [start]
        for c in calls: hs.append(lead(hs[-1], c)[-1])
        place = {orbit[h]: i for i, h in enumerate(hs[:-1])}; e = between(start, end); seen = set()
        for i, c in enumerate(calls):
            if c == 'p': continue
            z = into[lead(hs[i], 's')[-1]]; j = place.get(orbit[z])
            if j is None or calls[j] != c or j <= i: continue
            yield calls, e, i, j, between(hs[j], z), c
def walk(e, i, j, c, links, inv):
    "links: set of g whose lead i is exchanged with lead j of g c. The pattern of the parts, or None if it is not one round block"
    g = '1234567'; pos = 0; out = []; cur = ''; steps = 0
    while True:
        # from pos (0: start of the part) on: next marks are i and j
        if pos <= i and g in links: g = rename(g, c); pos = j + 1; cur += '-'; steps += 1
        elif pos <= j and rename(g, inv) in links: g = rename(g, inv); pos = i + 1; cur += '+'; steps += 1
        else:
            out.append(cur); cur = ''; g = rename(g, e); pos = 0
            if g == '1234567': return out if steps == 2 * len(links) and len(out) == 24 else None
        if steps > 60: return None
if __name__ == '__main__':
    for calls, e, i, j, c, call in kinds():
        n = len(group([e, c])); print(calls, 'part end', e, f'leads {i + 1} and {j + 1} ({call})', 'section', calls[i + 1:j + 1], 'c', c, 'reach', n)
        if n < 24: continue
        inv = inverse(c); need = 24 // len(group([e])) - 1; block = {}
        for g in G: block[g] = min(rename(g, x) for x in group([e]))
        edges = [(g, block[g], block[rename(g, c)]) for g in G if block[g] != block[rename(g, c)]]; best = collections.Counter(); trees = 0
        if need > 7: print('   too many trees'); continue
        for T in itertools.combinations(edges, need):
            up = {}
            def f(x):
                while x in up: x = up[x]
                return x
            ok = True
            for _, a, b in T:
                a, b = f(a), f(b)
                if a == b: ok = False; break
                up[a] = b
            if not ok: continue
            trees += 1; w = walk(e, i, j, c, {g for g, _, _ in T}, inv)
            if w is None: continue
            s = [{'': '.', '-': '-', '+': '+'}.get(x, 'x') for x in w]; s = ''.join(s); per = max((sum(s[k] == s[(k + p) % 24] for k in range(24)), -p) for p in (3, 4, 6, 8, 12)); best[per + (s.count('.'), s)] += 1
        print('   ways to join', trees, '; most regular:'); [print('    ', k) for k in sorted(best, reverse=True)[:4]]
