"""unpack.py PROBLEM.txt RESULT OUT : the leads found, as plain text: half lead of the method, lead head (one line per lead, 150 per part)"""
import sys, json, setup as S, methods as M
opt=json.load(open(sys.argv[1])); w=next(l for l in open(sys.argv[2]) if l.startswith('FOUND')).split(':')[1].split(); L=[j for i in map(int,w) for j in opt[i]]
with open(sys.argv[3],'w') as f:
    for j in L: c,k,h=S.LEADS[j]; r=h[0]; e=M.rows(M.lead(c,'12'),r)[23]; print('.'.join(c),''.join(map(str,r)),''.join(map(str,e)),file=f)      # first and last row of the lead
