"""read.py S n ANSWER : reads the solver's answer and checks the rule from scratch"""
import sys
from sages import *; from cnf import build
S, n = int(sys.argv[1]), int(sys.argv[2]); t = open(sys.argv[3]).read()
if 's UNSATISFIABLE' in t: print('no such rule'); sys.exit()
if 's SATISFIABLE' not in t: print('no answer'); sys.exit()
on = {int(a) for l in t.splitlines() if l.startswith('v') for a in l[1:].split() if int(a) > 0}; num, _, _ = build(S, n)
rule = {k[1]: k[2] for k, i in num.items() if k[0] == 'x' and i in on}; print('pairs that somebody cannot tell apart:', works(rule, S, n)); print(repr(rule))
