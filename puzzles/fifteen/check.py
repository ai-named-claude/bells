"""Fifteen people, seven rounds, tables of three, everybody meets everybody exactly once - from seven dots.
Every person has a badge: a plane (seven threes of the dots 1 to 7, any two dots in exactly one of them). The 15 badges are one class of planes.
A round is a line L of one plane, the 'timetable'. The five tables of that round: the three L itself, and the four threes of dots outside L.
python3 check.py"""
import itertools
from collections import Counter
T = [frozenset(t) for t in itertools.combinations(range(1, 8), 3)]
even = lambda p: sum(p[i] > p[j] for i in range(7) for j in range(i + 1, 7)) % 2 == 0
base = [frozenset(map(int, t)) for t in "124 235 346 457 156 267 137".split()]
img = lambda p: frozenset(frozenset(p[x - 1] for x in l) for l in base)
A = {img(p) for p in itertools.permutations(range(1, 8)) if even(p)}; B = {img(p) for p in itertools.permutations(range(1, 8)) if not even(p)}
assert len(A) == len(B) == 15 and not A & B
show = lambda l: "".join(map(str, sorted(l)))
def rounds(table):
    """for each line L of the plane `table` the five threes of that round"""
    return {L: [L] + [t for t in T if not t & L] for L in sorted(table, key=sorted)}
def good(people, table):
    met = Counter()
    for L, tables in rounds(table).items():
        if len(tables) != 5: return False
        seat = {}
        for p in people:
            own = [t for t in tables if t in p]
            if len(own) != 1: return False                                        # everybody finds exactly one of the five threes on the own badge
            seat.setdefault(own[0], []).append(p)
        if sorted(map(len, seat.values())) != [3]*5: return False
        for s in seat.values(): met.update(frozenset(x) for x in itertools.combinations(s, 2))
    return len(met) == 105 and set(met.values()) == {1}
if __name__ == "__main__":
    print("badges of one class, timetable of the same class: ", sum(good(A, t) for t in A), "of 15 timetables work")
    print("badges of one class, timetable of the other class:", sum(good(A, t) for t in B), "of 15 timetables work")
    mixed = [p for i, p in enumerate(sorted(A, key=lambda q: sorted(map(show, q)))) if i < 14] + [next(iter(B))]
    print("control, one badge from the wrong class:", any(good(mixed, t) for t in A | B))
