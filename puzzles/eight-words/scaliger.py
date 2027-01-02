"""The line with which Scaliger introduced Proteus verses in 1561: Perfide sperasti divos te fallere Proteu.  Which of its 720 orders are hexameters with a dactyl in the fifth foot?"""
import itertools
W = {'P': ('Perfide', 'LSS'), 's': ('sperasti', 'LLL'), 'd': ('divos', 'LL'), 't': ('te', 'L'), 'f': ('fallere', 'LSS'), 'p': ('Proteu', 'LL')}
def verse(x):
    s = ''.join(W[c][1] for c in x); i = 0
    for foot in range(1, 6):
        if s[i:i+3] == 'LSS': i += 3
        elif s[i:i+2] == 'LL' and foot < 5: i += 2
        else: return False
    return s[i:] == 'LL'
V = [x for x in map(''.join, itertools.permutations(W)) if verse(x)]; S = set(V); seen = set(); sizes = []
for a in V:
    if a in seen: continue
    seen.add(a); q = [a]; n = 0
    while q:
        u = q.pop(); n += 1
        for i in range(5):
            v = u[:i] + u[i+1] + u[i] + u[i+2:]
            if v in S and v not in seen: seen.add(v); q.append(v)
    sizes.append(n)
print('verses:', len(V), ' pieces under exchanges of neighbours:', sorted(sizes, reverse=True))
