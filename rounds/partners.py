"""Control for the pairs: songs that music teachers and quodlibets already sing together. Where does the true partner stand among all tunes?
Four tunes are typed from memory (before any score was looked at); the others are in the collection."""
import json, os, subprocess, sys
from tune import read_abc
from fit import U, steps
R = "data/"
TYPED = r"""
X:1
T:Three blind mice
M:6/8
L:1/8
K:C
E3 D3 | C6 | E3 D3 | C6 | G3 F2 F | E6 | G3 F2 F | E4 z G | c2 c B A B | c G G G2 G | c c c B A B | c G G G2 G | c c c B A B | c G G G2 F | E3 D3 | C6 |

X:2
T:The farmer in the dell
M:6/8
L:1/8
K:C
G, | C2 C C2 C | C3- C2 D | E2 E E2 E | E3- E3 | G3 G2 A | G2 E C2 D | E2 E D2 D | C3- C2 |

X:3
T:When the saints
M:4/4
L:1/4
K:C
z C E F | G4 | z C E F | G4 | z C E F | G2 E2 | C2 E2 | D4 | z E E D | C3 C | E2 G G | F4 | z E E F | G2 E2 | C2 D2 | C4 |

X:4
T:Skip to my Lou
M:2/4
L:1/8
K:C
E2 C2 | E E/E/ G2 | D2 B,2 | D D/D/ F2 | E2 C2 | E E/E/ G2 | D E/F/ E D | C2 C2 |
"""
KNOWN = [("t1", "wen:Row,_Row,_Row_Your_Boat", "Beth's Notes and others: Three Blind Mice + Row Row Row"), ("t2", "wen:Row,_Row,_Row_Your_Boat", "Farmer in the Dell + Row Row Row"),
         ("t3", "nreelsa-c:70", "When the Saints + She'll Be Coming Round the Mountain"), ("t4", "wde:Zehn_kleine_Negerlein", "Skip to My Lou + the ten-little tune")]
Q = ["wde:Heut’_kommt_der_Hans_zu_mir", "wde:Himmel_und_Erde_müssen_vergehn", "wde:Es_tönen_die_Lieder", "wde:C-a-f-f-e-e"]
KNOWN += [(a, b, "quodlibet of four German rounds") for i, a in enumerate(Q) for b in Q[:i]]
if __name__ == "__main__":
    s = open(R + "tunes.txt").read(); add = ""; ids = [l.split()[0] for l in s.splitlines()]
    for t in read_abc(TYPED, "t"):
        v = t["voices"]["1"]; m = t["meter"]; bar = 4 * U * m[0] // m[1]; pick = int(v["pickup"] * U); end = int(v["end"] * U); n = steps(v["notes"])
        if pick and (end - pick) % bar == 0: end += bar - pick
        if (end - pick) % bar and (bar - (end - pick) % bar) != pick: print("last bar", t["title"], end, pick)
        i = "t" + t["id"].split("#")[-1]; ids.append(i)
        add += " ".join(map(str, [i, *m, pick, end, len(n)] + ["%d %d %d" % x for x in n])) + "\n"
    open(R + "control.txt", "w").write(s + add); print(len(ids), "tunes;", add.count("\n"), "typed:", [i for i in ids if i.startswith("t")])
    subprocess.run("cd data && ../search pairs table.txt control.txt 12 -9 > control.tsv", shell=True, check=True)
    want = {x for k in KNOWN for x in k[:2]}; best = {}
    for l in open(R + "control.tsv"):
        x = l.rstrip("\n").split("\t"); a, b = x[6], x[7]
        if a in want or b in want:
            r = (float(x[0]), int(x[2]), int(x[3]) / int(x[4]), int(x[8]), int(x[9]))
            if int(x[4]) < .7 * int(x[5]): continue
            for p, q in ((a, b), (b, a)):
                if p in want and (q not in best.setdefault(p, {}) or best[p][q][0] < r[0]): best[p][q] = r
    for a, b, why in KNOWN:
        for p, q in ((a, b), (b, a)):
            c = best.get(p, {}); l = sorted(c, key=lambda z: -c[z][0])
            print("%-34s among %4d partners of %-34s place %4s  %s" % (q[-34:], len(l), p[-34:], l.index(q) + 1 if q in c else "none", "%.2f clash %d unison %.2f shift %d speed %d" % c[q] if q in c else ""), "|", why)
