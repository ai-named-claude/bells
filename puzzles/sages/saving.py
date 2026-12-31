"""How much can a rule save that uses only two of the three names? The steps of the section
"Many sages" in README.md, tested on small examples:
1. the plan with (S - 1)(S - 2) / 2 colours: every round trip has its own bag (S = 7, 8, 9: all trips)
2. the lemma: for two bijections P, N from T to H that differ by an even permutation there is a bijection
   back from H to T that makes one closed trip with each of them
3. for each of the four sorts of twos: from the twos to two seatings that one sage can't tell apart, for the
   rules (left, own), (own, right) and (left, right), on a circle and in a row, checked with the words of
   the puzzle. The sages at the ends of a row write what they like.
"""
import itertools, random
from collections import Counter

def pair(a, b): return (a, b) if a < b else (b, a)

# 1 ------------------------------------------------------------------------------------------------
def trips(S):
    for p in itertools.permutations(range(1, S)):
        if p[0] < p[-1]: yield (0,) + p

def saving_plan(S):
    "every pair its own colour, but for i = 0 .. S-2 the pairs {i, i+3} and {i+1, i+3} (mod S) share one"
    colour = {e: e for e in itertools.combinations(range(S), 2)}; used = set()
    for i in range(S - 1):
        e, f = pair(i, (i + 3) % S), pair(i + 1, (i + 3) % S)
        assert e not in used and f not in used and e != f, (S, i)
        used |= {e, f}; colour[f] = colour[e]
    return colour

def bag(trip, colour): return tuple(sorted(colour[pair(trip[i - 1], trip[i])] for i in range(len(trip))))

# 2 ------------------------------------------------------------------------------------------------
def closed_trip(P, R):
    "P: T -> H, R: H -> T. One closed trip? Then the list t, P(t), R(P(t)), ..."
    t = start = min(P); walk = []
    while True:
        walk += [t, P[t]]; t = R[P[t]]
        if t == start: break
    return walk if len(walk) == 2 * len(P) else None

def even(P, N):
    "is P^-1 N an even permutation?"
    back = {h: t for t, h in P.items()}; seen = set(); sign = 1
    for t in P:
        n = 0
        while t not in seen: seen.add(t); t = back[N[t]]; n += 1
        if n and n % 2 == 0: sign = -sign
    return sign == 1

def the_way_back(P, N):
    "the lemma, by the way of its proof"
    T = sorted(P); assert T == sorted(N) and sorted(P.values()) == sorted(N.values()) and len(T) >= 2
    if len(T) == 2:
        assert P == N; a, b = T; return {P[a]: b, P[b]: a}
    t = T[0]; h = next(h for h in sorted(P.values()) if h not in (P[t], N[t]))
    def shorter(M): return {u: (M[t] if M[u] == h else M[u]) for u in M if u != t}
    R = the_way_back(shorter(P), shorter(N)); R[h] = t; return R

# 3 ------------------------------------------------------------------------------------------------
def twos_of_sort(sort, S, rng):
    "twos {x -> a, x -> b} or {a -> x, b -> x} by chance; each arrow in one two at most"
    n = list(range(S)); rng.shuffle(n); used = set(); out = []
    tries = 0
    while len(out) < 12 * S and tries < 200000:
        tries += 1; x, a, b = rng.sample(n, 3)
        e, f = ((x, a), (x, b)) if sort == "from" else ((a, x), (b, x))
        if e in used or f in used: continue
        used |= {e, f}; out.append((e, f))
    return out

def two_sets(sort, S, rng):
    """two different sets of j twos in which every name plays the same part, with the same sign. That there are
    such sets is a matter of counting; here they are planted: the second is the first one dealt anew"""
    j = rng.randint(2, 6)
    while True:
        n = rng.sample(range(S), (4 if sort == "apart" else 3) * j); part = [n[i * j:(i + 1) * j] for i in range(len(n) // j)]
        def deal():
            q = [rng.sample(p, j) for p in part]
            if sort == "apart": return [((a, b), (c, d)) for a, b, c, d in zip(*q)]
            return [((x, a), (b, x)) for x, a, b in zip(*q)]
        A, B = deal(), deal()
        if len({e for s in (A, B) for two in s for e in two}) == 4 * j and even(*P_and_N(sort, A, B)[:2]): return A, B

def P_and_N(sort, A, B):
    "as in the text; for 'through' the name x in the middle is taken out and kept in via"
    p = [e for e, f in A] + [f for e, f in B]; n = [e for e, f in B] + [f for e, f in A]
    if sort == "apart": return dict(p), dict(n), {}, {}
    out = []
    for M in (p, n):
        go = dict(M); xs = {e[0] for e, f in A}; assert len(go) == len(M)
        out.append(({u: go[go[u]] for u in go if u not in xs}, {u: go[u] for u in go if u not in xs}))
    return out[0][0], out[1][0], out[0][1], out[1][1]

def rings(twos):
    "sort 'from': two rings without common names, each of 2 or 4 twos {x -> a, x -> b}, as P and N"
    P, N, taken = {}, {}, set()
    for turn in range(2):
        next_to = {}
        for (x, a), (_, b) in twos:
            if not {x, a, b} & taken: next_to.setdefault(a, []).append((b, x)); next_to.setdefault(b, []).append((a, x))
        found = None
        for a in sorted(next_to):
            for b, x in next_to[a]:
                for c, y in next_to[b]:
                    if y == x: continue
                    if c == a: found = [(x, a, b), (y, b, a)]; break
                    for d, z in next_to[c]:
                        for g, w in next_to[d]:
                            if g == a and len({a, b, c, d, x, y, z, w}) == 8: found = [(x, a, b), (y, b, c), (z, c, d), (w, d, a)]
                    if found: break
                if found: break
            if found: break
        if not found: return None
        for x, a, b in found: P[x] = a; N[x] = b; taken |= {x, a, b}
    return P, N

def whole(P, R, spare, via):
    "the closed trip as a list that begins with the spare names, which stand in place of one arrow of R"
    walk = closed_trip(P, R); assert walk; out = []
    for i in range(0, len(walk), 2):
        out.append(walk[i]); 
        if walk[i] in via: out.append(via[walk[i]])
        out.append(walk[i + 1])
        if walk[i + 1] == min(R): out += spare
    i = out.index(spare[0]); return out[i:] + out[:i]

def slips(seating, circle, rule, f, end):
    S = len(seating); out = []
    for i, x in enumerate(seating):
        if not circle and i in (0, S - 1): out.append(end(i == 0, x, seating[1] if i == 0 else seating[-2])); continue
        l, r = seating[i - 1], seating[(i + 1) % S]
        out.append(f({"left, own": (l, x), "own, right": (x, r), "left, right": (l, r)}[rule]))
    return Counter(out)

def view(seating, circle, i):
    S = len(seating); return (seating[i], seating[i - 1] if circle or i else None, seating[(i + 1) % S] if circle or i < S - 1 else None)

def check(H, K, spare, f, rng):
    "H, K: closed trips that begin with the spare names; all six kinds of rule"
    S = len(H); salt = rng.random(); m = len(spare)
    end = lambda left, x, y: ("end", hash((salt, left, x, y)) % 5)                 # whatever they like
    assert H != K and sorted(H) == sorted(K) == list(range(S)) and H[:m] == K[:m] == spare
    for circle, rule in ((True, "left, own"), (True, "own, right"), (False, "left, own"), (False, "own, right"), (False, "left, right"), (True, "left, right")):
        if circle and rule != "left, right": h, k, i = H, K, 1
        elif circle and S % 2:
            h, k = [None] * S, [None] * S
            for seat, trip in ((h, H), (k, K)):
                for n, x in enumerate(trip): seat[2 * n % S] = x
            i = next(i for i in range(S) if {h[i - 1], h[i], h[(i + 1) % S]} <= set(spare))
        elif rule != "left, right": h, k, i = H[2:] + H[:2], K[2:] + K[:2], 0
        else:
            odd = spare[:(S + 1) // 2]; rest = spare[(S + 1) // 2:]; assert len(rest) >= 2          # half of the names, all spare, on seats 1, 3, 5
            h, k = [None] * S, [None] * S
            for seat, trip in ((h, H), (k, K)):
                seat[0::2] = odd; seat[1::2] = rest[1:] + trip[m:] + rest[:1]
            i = 0
        assert h != k and sorted(h) == sorted(k) == list(range(S)) and view(h, circle, i) == view(k, circle, i)
        assert slips(h, circle, rule, f, end) == slips(k, circle, rule, f, end), (circle, rule)

if __name__ == "__main__":
    for S in (7, 8, 9):
        c = saving_plan(S); k = len(set(c.values())); assert k == (S - 1) * (S - 2) // 2
        seen = set(); n = 0
        for t in trips(S): seen.add(bag(t, c)); n += 1
        assert len(seen) == n; print(f"{S} names, {k} colours: {n} trips, {n} different bags")
    for S in range(10, 60): saving_plan(S)
    c = saving_plan(8); c[(1, 7)] = c[(0, 7)]; c[(1, 5)] = c[(0, 5)]
    assert len({bag(t, c) for t in trips(8)}) < 2520; print("control: a plan with a mistake is noticed")

    for q in range(2, 8):
        n = m = 0; P = {i: 100 + i for i in range(q)}
        for p in itertools.permutations(range(q)):
            N = {i: 100 + p[i] for i in range(q)}
            if even(P, N): R = the_way_back(P, N); assert closed_trip(P, R) and closed_trip(N, R); n += 1
            elif q < 6: assert not any(closed_trip(P, R) and closed_trip(N, R) for r in itertools.permutations(range(q)) for R in [{100 + i: r[i] for i in range(q)}]); m += 1
        print(f"lemma, {q} arrows: {n} even cases have a way back" + (f", {m} odd ones have none" if q < 6 else ""))

    rng = random.Random(1)
    for sort in ("apart", "through", "from", "to"):
        n = 0
        for test in range(200):
            U = 26; S = 3 * U + 4 + test % 2; colour = {}
            if sort in ("apart", "through"): AB = two_sets(sort, U, rng); twos = AB[0] + AB[1]
            else: twos = twos_of_sort(sort, U, rng)
            for e, f in twos: colour[e] = colour[f] = ("two", e)
            f = lambda arrow: colour.get(arrow, arrow)
            if sort in ("apart", "through"): P, N, via, wia = P_and_N(sort, *AB)
            else:
                PN = rings(twos if sort == "from" else [((e[1], e[0]), (g[1], g[0])) for e, g in twos])
                if not PN: continue
                P, N = PN; via = wia = {}
                if sort == "to": P, N = {h: t for t, h in P.items()}, {h: t for t, h in N.items()}
            assert even(P, N); R = the_way_back(P, N)
            used = set(P) | set(P.values()) | set(via.values()); assert used == set(N) | set(N.values()) | set(wia.values())
            spare = [x for x in range(S) if x not in used]
            check(whole(P, R, spare, via), whole(N, R, spare, wia), spare, f, rng); n += 1
        print(f"sort {sort!r}: {n} of 200 colourings, two seatings that one sage can't tell apart, for six kinds of rule"); assert n >= 150
    print("ALL GOOD")
