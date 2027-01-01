"""Control: which of the 60 known sets stay complete when the places are rearranged by k?   python3 known_two.py ../kinds60.txt WORKERS"""
import both as B, sys
from multiprocessing import Pool
IP = B.inv(B.PLAIN); IB = B.inv(B.BOB)
def complete(rows):
    X = set(rows)
    for r in rows:
        if B.mul(r, B.PLAIN) not in X and B.mul(r, B.BOB) not in X: return False
        if B.mul(r, IP) not in X and B.mul(r, IB) not in X: return False
    for r in rows:                                                   # as many starts as followers at each joint
        so = [r, B.mul(B.mul(r, B.BOB), IP)]; so.append(B.mul(B.mul(so[1], B.BOB), IP))
        if sum(s in X for s in so) != sum(B.mul(s, B.PLAIN) in X for s in so): return False
    return True
def ask(job):
    n, s = job; out = []; six = 0
    for k in B.ALL:
        if k == B.ONE: continue
        seen = set(); a, b, c, d = k[3:]
        for r in s:
            f = (r[a], r[b], r[c], r[d])
            if f in seen: break
            seen.add(f)
        else:
            six += 1
            if complete([B.mul(r, k) for r in s]): out.append(B.word(k))
    return n, six, out
if __name__ == "__main__":
    sets = [[tuple(int(c) - 1 for c in w[:7]) for w in l.split()] for l in open(sys.argv[1]) if len(l.split()) == 840]; assert len(sets) == 60 and all(complete(s) for s in sets)
    with Pool(int(sys.argv[2])) as P:
        for n, six, out in P.imap(ask, list(enumerate(sets, 1)), chunksize=1): print(n, "sixes right for", six, "| complete for", len(out), " ".join(out[:40]), flush=True)
