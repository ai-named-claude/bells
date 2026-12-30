"""filt.py : those of methods.py with rows of both kinds, in course and out of course, in every dodging position"""
import collections, methods as M
f=M.main()
def par(c): return 1 if c=='x' else 0
def bal(ch):
    # every section holds each place of the treble once in and once out of course
    ok=True
    for s in (0,4,8):
        a,b,c=[par(x) for x in ch[s:s+3]]
        # rows p, p+a, p+a+b, p+a+b+c ; treble places alternate
        if (a+b)%2!=1 or (b+c)%2!=1: ok=False
    return ok
g=[m for m in f if bal(m[0])]
print(len(g))
k=collections.Counter((m[0][3]=='14',m[0][7]=='36') for m in g); print(k)
k=collections.Counter((m[0][3]=='14',m[0][7]=='36',m[0][4:7]) for m in g)
for a,b in sorted(k.items()): print(a,b)
print(collections.Counter(m[0][:3] for m in g)); print(collections.Counter(m[0][8:]for m in g))
