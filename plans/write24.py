"""write24.py BLOCK : writes the most regular peals of neat24.py out: which parts leave out the section, which repeat it (how often), and rings them with ../grandsire/ringout.py."""
import itertools, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'grandsire'))
from neat24 import *; import ringout
def peal(calls, i, j, pattern):
    "the calls of the peal: '-' = the call at lead i+1 changed and on at lead j+2; k times '+' = the call at j+1 changed and back to lead i+2, k times"
    alt = {'b': 's', 's': 'b'}; out = []
    for w in pattern:
        if w == '-': out.append(calls[:i] + alt[calls[i]].upper() + calls[j + 1:])
        else: out.append(calls[:j] + (alt[calls[j]].upper() + calls[i + 1:j]) * len(w) + calls[j:])
    return out
if __name__ == '__main__':
    want = sys.argv[1] if len(sys.argv) > 1 else 'sbspbbpsspbbppb'
    for calls, e, i, j, c, call in kinds():
        if calls != want or (i, j) != (2, 7): continue
        inv = inverse(c); block = {g: min(rename(g, x) for x in group([e])) for g in G}; edges = [(g, block[g], block[rename(g, c)]) for g in G]; seen = {}
        for T in itertools.combinations(edges, 7):
            if len({frozenset(t[1:]) for t in T}) < 7: continue
            w = walk(e, i, j, c, {g for g, _, _ in T}, inv)
            if w is None or any(set(x) == {'-', '+'} for x in w): continue
            w = ['.' if x == '' else x for x in w]; s = ' '.join(w); near = sum(w[k] == w[(k + 6) % 24] for k in range(24))
            if near >= 22: seen[s] = w
        print(calls, 'near four-parts:', len(seen))
        for s, w in sorted(seen.items(), key=lambda t: (t[1][-1] != '+++', t[1][0] != '+++', t[0]))[:6]:
            p = peal(calls, i, j, ['' if x == '.' else x for x in w]); full = ''.join(p).lower(); r = ringout.ring(full); k = 0; ends = []
            for x in p: k += len(x); ends.append(r[14 * k - 1][1:])
            print('\n' + s); print(ringout.report(full)); print(' '.join(ends))
