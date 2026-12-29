"""tables.py MIDDLE : the folded tables of hunt.py for few.cpp. tables.py MIDDLE SETTING OUT : rings a setting (a line of 0 and 1 from few.cpp) into a word."""
import sys
mid=sys.argv[1]; setting=sys.argv[2:]; sys.argv=['hunt.py','1','1',mid]
import hunt as h
if not setting:
    print(h.n,h.ne)
    for v in range(h.n): print(*h.chain[v],*h.turn['a'][v],*h.turn['b'][v],h.eight[v],int(h.reps[v][0]==0))
else:
    s=[int(x) for x in open(setting[0]).read().strip()]; assert len(s)==h.ne and h.blocks(s)==1; w=h.word(s); assert len(w)==95040; open(setting[1],'w').write(w+'\n')
