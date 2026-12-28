"""parts_check.py [N CALLS...]: rings Erin Triples from rounds, the calls (p, b, s) N times over, with bells 1 to 7 and place notation, and says whether all 5040 rows come once
and rounds at the end. Without arguments: the callings of Control.lean, Erin in five and in seven parts, and Andrew Johnson's Stedman in three (quick six first)."""
import os, re, sys
def ch(r, *fixed):
    r = list(r); i = 0
    while i < 7:
        if i+1 in fixed: i += 1
        else: r[i], r[i+1] = r[i+1], r[i]; i += 2
    return "".join(r)
def ring(n, w, stedman=False):
    r = "1234567"; rows = []; ends = []; quick = stedman
    for part in range(n):
        for c in w:
            for p in (1, 3, 1, 3, 1) if quick else (3, 1, 3, 1, 3): rows.append(r); r = ch(r, p)
            quick = stedman and not quick; rows.append(r); r = ch(r, *{"p": (7,), "b": (5,), "s": (5, 6, 7)}[c])
        ends.append(r)
    return rows, ends
if __name__ == "__main__":
    if len(sys.argv) > 1: jobs = [(int(sys.argv[1]), w, "Erin") for w in sys.argv[2:]]
    else:
        t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "Control.lean")).read()
        jobs = [(n, "".join(re.findall('"([pbs]+)"', re.split(r"\ndef |\n/--", t.split("def "+name+" : String :=")[1])[0])), method)
                for n, name, method in ((5, "five", "Erin"), (7, "seven", "Erin"), (3, "three", "Stedman"))]
    for n, w, method in jobs:
        rows, ends = ring(n, w, method == "Stedman"); ok = len(rows) == len(set(rows)) == 5040 and ends[-1] == "1234567"
        print(method+":", "exact extent" if ok else "NO extent", len(w), "sixes a part,", w.count("s"), "singles", w.count("b"), "bobs, part ends", *ends)
