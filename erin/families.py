#!/usr/bin/env python3
"""families.py KINDS : thirty of the 60 kinds of weak solutions of Erin Triples are four families. KINDS is kinds60.txt, switches.txt lies beside this program.
In each family one kind is taken, and its switches are turned in every combination (the small ones of four sixes, the exchanges, change no kind and are left alone). For each combination: do the round blocks still close?
Then every kind of the list is laid on these sets, with all names of the bells and read forwards and backwards. By Claude, an AI. CC0."""
import os, sys
from collections import Counter, defaultdict
from itertools import permutations, product
P1, P3, P5, P7 = (0,2,1,4,3,6,5), (1,0,2,4,3,6,5), (1,0,3,2,4,6,5), (1,0,3,2,5,4,6)      # bells in place 1, 3, 5, 7 stay, the others change in pairs
go = lambda r, p: ''.join(r[i] for i in p)
def end(r):
    for p in (P3, P1, P3, P1, P3): r = go(r, p)
    return r
def joint(e): a = go(go(e, P7), P5); return min(e, a, go(go(a, P7), P5))                    # the three ends from which plain and bob lead to the same three starts
ROWS = [''.join(p) for p in permutations('1234567')]; END = {r: end(r) for r in ROWS}; OUT = {r: joint(END[r]) for r in ROWS}; INN = {r: joint(go(r, P7)) for r in ROWS}; NEXT = {r: (go(END[r], P7), go(END[r], P5)) for r in ROWS}
six = lambda r: (''.join(sorted(r[:3])), r[3:])
odd = lambda r: sum(r[i] > r[j] for i in range(7) for j in range(i + 1, 7)) % 2
def closes(S, only=None):
    """plain and bob can close these sixes to round blocks: at every joint (or at the joints ONLY)"""
    if only is not None: return closes_at(S, only)
    E = defaultdict(list); T = defaultdict(list)
    for r in S: E[OUT[r]].append(r); T[INN[r]].append(r)
    return E.keys() == T.keys() and all(len(E[j]) == len(T[j]) and any(all(t in NEXT[e] for e, t in zip(E[j], q)) for q in permutations(T[j])) for j in E)
def closes_at(S, only):
    E = defaultdict(list); T = defaultdict(list)
    for r in S: E[OUT[r]].append(r); T[INN[r]].append(r)
    return all(len(E[j]) == len(T[j]) and any(all(t in NEXT[e] for e, t in zip(E[j], q)) for q in permutations(T[j])) for j in only)
if __name__ == '__main__':
    kinds = [[w[:7] for w in l.split()] for l in open(sys.argv[1]) if l.strip() and l[0] != '#']; assert len(kinds) == 60 and all(len({six(r) for r in k}) == len(k) == 840 and closes(k) for k in kinds)
    sw = defaultdict(list)
    for l in open(os.path.dirname(os.path.abspath(__file__)) + '/switches.txt'):
        if l[0] != '#': k, *w = l.split(); sw[int(k)].append([x.split('>') for x in w])
    placed = Counter()
    for k, L in sw.items():
        base = {six(r): r for r in kinds[k - 1]}; small = [s for s in L if len(s) == 4]; big = [s for s in L if len(s) > 4]
        for s in L: assert all(base[six(a)] == a and six(a) == six(b) and a != b for a, b in s)
        for s in small: assert closes({**base, **{six(b): b for _, b in s}}.values())
        table = Counter(INN[r] for r in base.values()); loose = {six(a) for s in small for a, _ in s}; firm = [x for x in base if x not in loose and x not in {six(a) for s in big for a, _ in s}]; sets = {}
        near = {j for s in big for p in s for r in p for j in (OUT[r], INN[r])}; still = [r for x, r in base.items() if (OUT[r] in near or INN[r] in near) and not any(x == six(a) for s in big for a, _ in s)]     # only these joints can change
        for on in product((0, 1), repeat=len(big)):
            if closes(still + [p[o] for s, o in zip(big, on) for p in s], near): S = {**base, **{six(p[1]): p[1] for s, o in zip(big, on) if o for p in s}}; assert closes(S.values()) and Counter(INN[r] for r in S.values()) == table; sets[on] = S
        find = defaultdict(set); other = {six(b): b for s in big for _, b in s}
        for n, K in enumerate(kinds, 1):
            for back in (0, 1):
                R = [END[r] for r in K] if back else K
                for g in ROWS:
                    if odd(g) != back: continue
                    t = str.maketrans('1234567', g); H = {}
                    for r in R:
                        r = r.translate(t); x = six(r); H[x] = r
                        if x not in loose and r != base[x] and r != other.get(x): break
                    else:
                        if any(H[x] != base[x] for x in firm): continue
                        on = tuple(int(H[six(s[0][1])] == s[0][1]) for s in big)
                        if on in sets and all(H[x] == r for x, r in sets[on].items() if x not in loose): find[n].add(on)
        assert sorted(o for v in find.values() for o in v) == sorted(sets), 'a set of no kind, or of two'; placed.update(find.keys())
        print(f'from kind {k}:', len(big), 'big', 'switch' if len(big) == 1 else 'switches', 'of', len(big[0]), 'sixes and', len(small), 'of 4 |', 2 ** len(big), 'combinations,', len(sets), 'close to round blocks | kinds:', ', '.join(f'{n} ({len(v)})' for n, v in sorted(find.items())), flush=True)
    assert max(placed.values()) == 1; print(len(placed), 'kinds in', len(sw), 'families, with the other', 60 - len(placed), 'that makes', 60 - len(placed) + len(sw))
