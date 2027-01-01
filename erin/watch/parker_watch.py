"""Joseph W. Parker's peal (Erin no. 1 in Philip Saddleton's collection of 1999): at which calls does each bell notice something?
A call changes the row at a six end. p = 7, b = 5, s = 567. A bell notices a call when it lands in another place than a plain would have brought it to.
python3 parker_watch.py"""
import re, os
T = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "parker.py")).read(); CALLS = "".join(re.search(r'CALLS = """(.*?)"""', T, re.S)[1].split()); assert len(CALLS) == 840 and set(CALLS) == set("pbs")
SW = {'3': (0, 3, 5), '1': (1, 3, 5), 'p': (0, 2, 4), 'b': (0, 2, 5), 's': (0, 2)}
def go(r, c):
    r = list(r)
    for a in SW[c]: r[a], r[a + 1] = r[a + 1], r[a]
    return "".join(r)
row = "1234567"; rows = []; hit = {(x, c): 0 for x in row for c in "bs"}; where = {(x, c): set() for x in row for c in "bs"}
for c in CALLS:
    pl = go(row, "p"); new = go(row, c)
    if c != "p":
        for x in row:
            if pl.index(x) != new.index(x): hit[x, c] += 1
            where[x, c].add(row.index(x) + 1)
    row = new; rows.append(row)
    for x in "31313": row = go(row, x); rows.append(row)
assert row == "1234567" and len(set(rows)) == 5040
print("calls:", {c: CALLS.count(c) for c in "pbs"})
for x in "1234567": print("bell", x, "notices", hit[x, "b"], "bobs and", hit[x, "s"], "singles; places in the row before a bob", sorted(where[x, "b"]), "before a single", sorted(where[x, "s"]))
