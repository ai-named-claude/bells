"""python3 kinds_lines.py ../kinds60.txt > kinds.txt : the 60 solutions, 840 starts in a line, without the calls. For sortkinds, tune.py and wide.py."""
import sys
row = []
for l in open(sys.argv[1]):
    if l.startswith('#') or not l.strip(): continue
    for w in l.split():
        s = w.rstrip('pb')
        if len(s) == 7 and s.isdigit(): row.append(s)
        if len(row) == 840: print(' '.join(row)); row = []
assert not row
