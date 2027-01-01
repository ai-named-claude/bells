"""The whole extent of Erin Triples, in 48 round blocks, from one line: after a six comes a bob if the bells in places 1, 4 and 7 of its first row add up to nothing in binary without carrying (a ^ b ^ c == 0), else a plain.
python3 nim.py"""
from itertools import permutations
from collections import Counter

def change(r, stays):
    """One change: the bell in the place `stays` stays, the others swap in neighbouring pairs."""
    r = list(r); i = 0
    while i < 7:
        if i == stays - 1: i += 1
        else: r[i], r[i + 1] = r[i + 1], r[i]; i += 2
    return tuple(r)

def six(r):
    rows = [r]
    for stays in (3, 1, 3, 1, 3): rows.append(change(rows[-1], stays))
    return rows

def rule(r):
    return "bob" if r[0] ^ r[3] ^ r[6] == 0 else "plain"

def after(r):
    return change(six(r)[-1], 5 if rule(r) == "bob" else 7)

def block(r):
    """Ring from r until r comes again. The calls, or None if r never comes again."""
    calls, x, seen = "", r, set()
    while x not in seen: seen.add(x); calls += rule(x)[0]; x = after(x)
    return calls if x == r else None

CARDS = {"F": ("123 145 167 246 257 347 356", "plain", "G"), "G": ("124 137 156 236 257 345 467", "plain", "H"), "H": ("125 136 147 237 246 345 567", "bob", "I"),
         "I": ("126 135 147 234 257 367 456", "bob", "F"), "K": ("125 137 146 234 267 356 457", "plain", "K")}

def card(r):
    """For each of the seven lines the places where its bells stand."""
    return " ".join(sorted("".join(str(p + 1) for p in range(7) if r[p] in (a, b, a ^ b)) for a in range(1, 8) for b in range(a + 1, 8) if a ^ b > b))

if __name__ == "__main__":
    start = (1, 2, 3, 4, 5, 6, 7); print("from 1234567:", block(start))
    even = [r for r in permutations(start) if sum(a > b for i, a in enumerate(r) for b in r[i:]) % 2 == 0]; heads = {r for r in even if block(r)}; rows = Counter(x for r in heads for x in six(r))
    assert len(even) == 2520 and len(heads) == 840 and len(rows) == 5040 and set(rows.values()) == {1}; print("840 sixes, and each of the 5040 rows comes once")
    blocks = Counter(); left = set(heads)
    while left:
        r = min(left); c = block(r); blocks[min(c[i:] + c[:i] for i in range(len(c)))] += 1          # the same round block, wherever one begins
        while r in left: left.discard(r); r = after(r)
    for calls, n in sorted(blocks.items()): print(n, "blocks with", len(calls), "sixes:", calls)
    steps = Counter()
    for r in even:
        n = 0
        while r not in heads: r = after(r); n += 1
        steps[n] += 1
    print("from any even row: how many sixes until it goes round:", dict(sorted(steps.items())))
    odd = [r for r in permutations(start) if r not in set(even)]; g = {r for r in odd if block(r)}; print("from odd rows it goes wrong:", len(g), "six-heads,", len({x for r in g for x in six(r)}), "different rows")
    name = {lines: n for n, (lines, _, _) in CARDS.items()}; shown = Counter((name[card(r)], rule(r), name[card(after(r))]) for r in heads); assert set(shown) == {(n, call, to) for n, (_, call, to) in CARDS.items()} and {r for r in even if card(r) in name} == heads
    assert all(("147" in lines) == (call == "bob") for lines, call, _ in CARDS.values()) and sorted(m for lines, _, _ in CARDS.values() for m in lines.split() if m in ("123", "456", "457", "467", "567")) == ["123", "456", "457", "467", "567"]
    print("the five cards, as in README.md:", dict(shown))
