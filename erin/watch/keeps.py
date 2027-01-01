"""Control: which one-bell rules with ONE place settled do the 60 known sets keep, as they stand in the file (exchanges not turned), for any of the seven bells, read either way?
python3 keeps.py ../kinds60.txt"""
import one as O, both as B, sys
from collections import defaultdict
def fits(S, bell, s, c):
    """can all sixes with this bell in place s be followed by the call c, in some setting?"""
    for so, ta in O.JT:
        h = [x in S for x in so]
        if not any(h): continue
        al = tuple(c if x.index(bell) == s else "pb" for x in so); v = tuple(map(int, h)) + tuple(int(t in S) for t in ta)
        if any(all(v[a] == b for a, b in q) for q in O.prime(al)): return False
    return True
if __name__ == "__main__":
    sets = [[tuple(int(c) - 1 for c in w[:7]) for w in l.split()] for l in open(sys.argv[1]) if len(l.split()) == 840]; assert len(sets) == 60
    good = defaultdict(list); SW = (1, 0, 2, 3, 4, 5, 6)
    for k, l in enumerate(sets, 1):
        for way, S in (("", set(l)), ("r", {tuple(SW[x] for x in B.mul(r, B.W)) for r in l})):
            B.check(S, B.ONE, B.ONE)
            for bell in range(7):
                for s in range(7):
                    for c in "pb":
                        if fits(S, bell, s, c): good[c, s + 1].append(f"{k}{way}:{bell + 1}")
    for s in range(1, 8):
        for c in "pb": print("7 in place", s, c, "|", O.backwards("." * (s - 1) + c + "." * (7 - s)), "| kinds", sorted({int(x.split(":")[0].rstrip("r")) for x in good[c, s]}), len(good[c, s]))
