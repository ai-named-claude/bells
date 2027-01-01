"""build.py: data.json + the table of kits + page.html -> apart.html"""
import json, os
from collections import Counter, defaultdict
from cone import solids, faces_edges
from kits import study
from data import make
H = os.path.dirname(os.path.abspath(__file__))
def kits():
    P, Q, V = next(t for t in solids() if t[0] == "icosahedron"); faces, edges = faces_edges(V); R, classes, sets, G = study(V, faces, edges); tab = defaultdict(list)
    for c in classes:
        n = Counter(len(g) for g in c["groups"]); key = (n[5], n[2], n[1])
        if key[0] <= 3 and key[1] <= 10 and key[2] <= 6: tab[key].append((c["dim"], c["set"]))
    paper = {(3, 0, 5), (2, 4, 2), (2, 3, 4), (2, 2, 6), (1, 5, 5), (0, 10, 0)}          # Table 3 of Bell and Ma
    extreme = Counter(k for k, v in tab.items() for dim, _ in v if dim == 1); assert extreme == Counter({k: 3 if k == (1, 5, 5) else 1 for k in paper}), extreme
    return [[*k, int(k not in paper), [[edges[e][0]*20 + edges[e][1] for e in z] for _, z in sorted(v)]] for k, v in sorted(tab.items(), key=lambda t: (sum(t[0]), -t[0][0]))]
if __name__ == "__main__":
    K = kits(); j = lambda x: json.dumps(x, separators=(",", ":")); t = open(H + "/page.html", encoding="utf-8").read().replace("/*DATA*/", j(make())).replace("/*KITS*/", j(K))
    open(H + "/apart.html", "w", encoding="utf-8").write(t); print(len(t), "bytes;", [(k[:3], len(k[4])) for k in K])
