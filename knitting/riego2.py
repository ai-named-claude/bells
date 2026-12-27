"""riego2.py TEXT FROM TO : Knitting, Crochet, and Netting (1846). Checks the sum in "cast on 73 stitches, or 8 for each pattern, and 1 over", every repeat against the row before, and the ends of the rows where the cast-on number is given."""
import re, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from rows import Odd, use, left
from lambert import clause_ops, plain
def norm(s):
    s = re.sub(r'\s+', ' ', s); s = s.replace('repeat from mark', 'repeat from *')
    s = re.sub(r'slip 1, knit 1, turn (?:the slipped stitch )?over(?: the knitted 1| it)?', 'knit 2 together', s, flags=re.I); s = re.sub(r'slip 1, knit 2, turn (?:the slipped stitch )?over(?: the 2 knitted)?', '[3:2]', s, flags=re.I)
    s = re.sub(r'((?:make 1, )?knit 2 together(?:, make 1)?),? (\d+) times', r'(\1, \2 times)', s, flags=re.I) if '(' not in s else s
    s = re.sub(r'\(([^()]*?),? (twice|\d+ times),?\.?\)', lambda m: '('+m[1]+', '+m[2]+')', s)
    s = re.sub(r'(?i)^(?:black and white|green|blue|scarlet|white|colou?red|shaded wool),? ', '', s); s = s.replace('twice)', '2 times)')
    return s
def sections(L):
    T = [i for i, l in enumerate(L) if re.match(r'\s*_?(?:Pins|Cast on|_Pins)|.*cast on \d+', l, re.I)]; k = 0
    heads = [i for i, l in enumerate(L) if l.strip() and not L[i-1].strip() and (l.strip().isupper() or (l.strip()[-1] == '.' and len(l.strip()) < 60 and not re.search(r'row|--|_', l) and l[0] != ' ')) and not L[i+1].strip()]
    for a, b in zip(heads, heads[1:]+[len(L)]): yield L[a].strip(), ' '.join(L[a+1:b])
if __name__ == '__main__':
    L = open(sys.argv[1], encoding='utf-8').read().split('\n')[int(sys.argv[2])-1:int(sys.argv[3])]; v = '-v' in sys.argv; T = [0, 0, 0]; held = 0
    for title, t in sections(L):
        t = re.sub(r'\s+', ' ', t); m = list(re.finditer(r'((?:\d+(?:st|nd|rd|th)(?:, | and |, and )?)+) (?:rows?|rounds?)--', t))
        if len(m) < 2: continue
        if title in ('Point Lace Edging.', 'Scollop Edging.', 'Diamond Edging.', 'Treble Diamond Edging.'): continue        # these four row by row in edgings.py
        head = t[:m[0].start()]; print('==', title, '|', head[:140]); c = re.search(r'cast on (\d+) stitches,? or (\d+) for each pattern(?:, and (\d+)(?: over| at the end))?', head, re.I); n0 = None
        if c:
            n0, u, o = int(c[1]), int(c[2]), int(c[3] or 0); fits = (n0-o) % u == 0; print('   sum:', n0, '=', u, 'x', (n0-o)/u, '+', o, '' if fits else '** NO', f'| {u*((n0-o)//u)+o} or {u*((n0-o)//u+1)+o}' if not fits else '')
        prev = None; seen = {}; first = None
        for i, x in enumerate(m):
            s = norm(t[x.end(): m[i+1].start() if i+1 < len(m) else len(t)]); num = [int(q) for q in re.findall(r'\d+', x[1])]
            s = re.split(r'(?i)[;.,] *(?:repeat (?:the|these|this)|commence|finish|in all|work until|these|cast off)\b', s)[0].strip(' .;,')
            if re.fullmatch(r'(?i)(plain|purl)', s): T[0] += len(num); continue
            q = re.fullmatch(r'(?i)(?:the )?(?:same )?as (\d+)\w+(?: row)?', s)
            try:
                if q: c = seen[int(q[1])]
                else:
                    e = re.split(r'(?i)[,;]? *(?:repeat from \*|repeat)?[,;]? *at (?:the )?end of (?:the |every |these )?rows?,?|[,;] *repeat(?: from \*)?', s); body = plain(e[0]); pre, unit = body.split('*', 1) if '*' in body else ('', body); P, U = clause_ops(pre), clause_ops(unit); c = ((use(P), left(P)), (use(U), left(U)), ' '.join(e[1:]).strip(' ,;'))
            except (Odd, KeyError) as er: T[2] += 1; print('  ', num, 'NOT READ', str(er)[:60], '|', s[:120]); prev = None; continue
            for k in num: seen[k] = c
            held += prev is not None; bad = prev is not None and c[1][0] != prev and not (c[1][0] % prev == 0 or prev % c[1][0] == 0); T[bad] += 1; first = first or c[1][0]
            if v or bad: print('  ', num, 'before', c[0], 'unit', c[1], f'** the row before left {prev}' if bad else '', '| end:', c[2], '|', s[:200] if bad or v else '')
            prev = c[1][1]
        if first and prev and prev != first: print('   (ends with', prev, 'began with', first, ')')
    print('rows that fit', T[0], 'that do not', T[1], 'not read', T[2], '| held against the row before', held)
