"""peal_check.py FILE stedman|erin : rings a peal from its calls alone and checks it. Uses only the calls (p/b), not the rows in the file, to ring;
then compares the rows. Stedman Triples: sixes 3.1.3.1.3 and 1.3.1.3.1 in turn, Erin: 3.1.3.1.3 always; after each six 7 (plain) or 5 (bob)."""
import sys
L = [l.split() for l in open(sys.argv[1])]; calls = [c for _, c in L]; method = sys.argv[2]
def change(r, place):
    r = list(r); free = [i for i in range(7) if i != place-1]
    for i, j in zip(free[::2], free[1::2]):
        assert j == i+1; r[i], r[j] = r[j], r[i]
    return "".join(r)
slow = (3, 1, 3, 1, 3); quick = (1, 3, 1, 3, 1)
row = "1234567"; rows = []; first = L[0][0]; kind = 0 if method == "erin" or first[7:] == "s" else 1
name = dict(zip(first[:7], "1234567"))                       # relabel the file's rows so that the peal starts from rounds
bad = 0
for (start, call) in L:
    if "".join(name[c] for c in start[:7]) != row or (method == "stedman" and start[7:] != "sq"[kind]): bad += 1
    for p in (slow if kind == 0 else quick): rows.append(row); row = change(row, p)
    rows.append(row); row = change(row, 7 if call == "p" else 5)
    if method == "stedman": kind = 1-kind
print("sixes", len(L), "rows", len(rows), "different", len(set(rows)), "ends in rounds", row == "1234567", "same kind of six again", kind == (0 if method == "erin" or first[7:] == "s" else 1), "bobs", calls.count("b"), "file rows that differ", bad)
s = "".join(calls)
for n in (2, 3, 4, 5, 6, 7, 10, 20):
    if len(s) % n == 0 and s == s[:len(s)//n]*n: print("  the calls repeat in", n, "equal parts")
print("TRUE PEAL" if len(rows) == len(set(rows)) == 5040 and row == "1234567" and not bad else "NOT A PEAL")
