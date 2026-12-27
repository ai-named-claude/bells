"""lambert.py TEXT [title words] : Miss Lambert writes numbers in words and "bring the thread forward" for make 1. Turned into the plain form and counted with rows.py."""
import re, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from rows import ops, use, left, Odd, NUM
NUM.update({'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50})
UN = ('one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine')
W = lambda s: re.sub(r'\b(twenty|thirty|forty|fifty)-('+'|'.join(UN)+r')\b', lambda m: str(NUM[m[1]]+NUM[m[2]]), s)
ORD = {w: i+1 for i, w in enumerate('first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth twentieth'.split())}
for a, b in (('twenty', 20), ('thirty', 30), ('forty', 40), ('fifty', 50)):
    for w in list(ORD)[:9]: ORD[f'{a}-{w}'] = b+ORD[w]
ORD.update(thirtieth=30, fortieth=40, fiftieth=50)
def digits(s): return re.sub(r'\b('+'|'.join(sorted((k for k in NUM if k not in ('once', 'twice')), key=len, reverse=True))+r')\b', lambda m: str(NUM[m[1]]), W(s))
def plain(s):
    s = digits(re.sub(r'\s+', ' ', s.lower())); s = re.sub(r'\([a-z]\)', ' * ', s); s = s.replace('--', ', ').replace('—', ', ')
    f = r'(?:bring|pass|put|throw) the (?:thread|wool|silk|cotton) (?:forward|in front)'; r = r'turn(?:ing)? (?:it|the (?:thread|wool|silk|cotton)) (?:quite )?(?:round|over) the (?:needle|pin)'
    s = re.sub(rf'{f},? (?:and )?{r}', 'make 1', s); s = re.sub(rf'{f}', 'make 1', s); s = re.sub(r, 'make 1', s)
    s = re.sub(r'slip 1[,;]? knit 2 together[,;]? pass the slip(?:ped)?[- ]stitch over (?:them|it)', 'knit 3 together', s)
    s = re.sub(r'slip 1[,;]? knit 1[,;]? pass the slip(?:ped)?[- ]stitch over (?:them|it)', 'knit 2 together', s)
    s = re.sub(r'(?:turn|pass|bring|put) (?:the (?:thread|wool|silk|cotton) )?(?:over|(?:quite )?(?:once )?round the (?:needle|pin))', 'make 1', s)
    s = re.sub(r'turn the (?:thread|wool|silk|cotton) twice round the needle', 'make 2', s); s = re.sub(r'make 1[, ]+twice\b', 'make 2', s)
    s = re.sub(r'slip 1[,;]? knit 2[,;]? pass the slip(?:ped)?[- ]stitch over (?:them|it)', '[3:2]', s)
    s = re.sub(r'cast off (\d+)(?: stitches)?', r'[\1:0]', s); s = re.sub(r'(knit \d+) in 1\b', r'\1 together', s); s = re.sub(r',? ?\((?:by|as)\b[^)]*\)', '', s)
    s = re.sub(r'(together),? taken (?:in|at|from|together at) the (?:back|front)', r'\1', s); s = re.sub(r'\bslip (\d+)', r'knit \1', s); s = re.sub(r'\b(?:seam|purl)\b', 'pearl', s)
    return s
def clause_ops(s):
    """Between semicolons "knit two together, three times" repeats the whole clause."""
    out = []
    for c in re.split(r'[;.]', s):
        c = c.strip(' ,'); 
        if not c: continue
        m = re.match(r'(.*?),? (\d+) times$', c) or re.match(r'(.*?),? (twice)$', c)
        out += ops(m[1])*(int(m[2]) if m[2].isdigit() else 2) if m else ops(c)
    return out
NOT = re.compile(r'^(Cast on|N\.B|Repeat|Knit \w+ (?:rows|plain)|Commence|The |This |Two No|[IVXL]+\.$|\w+ rows?)')
def sections(text):
    """-> (title, words before the first row, {row: text})"""
    L = [re.sub(r'\[[A-Z]\]', '', l) for l in text.split('\n')]; T = [i for i, l in enumerate(L) if l.strip() and re.match(r'^\s{0,40}[A-Z]', l) and l.strip()[-1] in '.]' and len(l.strip()) < 70 and not L[i-1].strip() and (i+1 >= len(L) or not L[i+1].strip()) and not l.strip().startswith('_') and not NOT.match(l.strip())]
    for a, b in zip(T, T[1:]+[len(L)]):
        t = re.sub(r'\s+', ' ', ' '.join(L[a+1:b])); m = list(re.finditer(r'_([A-Z][a-z]+(?:-[a-z]+)?) row_\.?(?:--|—)?', t))
        if len(m) >= 3: yield L[a].strip(), t[:m[0].start()], [(ORD.get(x[1].lower(), x[1]), t[x.end(): m[k+1].start() if k+1 < len(m) else len(t)]) for k, x in enumerate(m)]
def count(x):
    """-> ('plain',) or (before the star, unit, words after) with (used, left)"""
    s = plain(x).strip(' .,;'); s = re.split(r'[;,.]? *(?:commence again|these|this|the pattern|n\.b)\b', s)[0].strip(' .,;')
    if re.fullmatch(r'(plain|pearl)(?: knitting| row| stitches)?', s): return ('plain',)
    if re.match(r'(plain|pearl) knitting\b', s) and not re.search(r'except|but', s): return ('plain',)
    m = re.match(r'(.*?)[ ,;.]*\brepeat\b(.*)$', s); body, tail = (m[1], m[2].strip(' .,;*')) if m else (s, None)
    pre, unit = body.split('*', 1) if '*' in body else ('', body)
    m = tail and re.match(r'as in (\w+) row', tail)
    if m: return ('as', use(clause_ops(body)), left(clause_ops(body)), ORD[m[1]])
    P, U = clause_ops(pre), clause_ops(unit)
    return (use(P), left(P)), (use(U), left(U)), (None if tail is None else re.sub(r'^from *', '', tail).strip(' .,;*'))
if __name__ == '__main__':
    t = open(sys.argv[1], encoding='utf-8').read(); want = ' '.join(a for a in sys.argv[2:] if a != '-v').lower(); v = '-v' in sys.argv; N = [0, 0, 0]; held = 0
    for title, head, R in sections(t):
        if want not in title.lower(): continue
        print('==', title, '|', head[:150]); prev = None; seen = {}
        first = None; again = bool(R) and 'ommence again' in R[-1][1]
        for k, x in R:
            m = re.search(r'same as (?:the )?(\w+(?:-\w+)?)(?: row)?', x)
            try:
                if m and ORD.get(m[1]) in seen and len(x) < 60: c = seen[ORD[m[1]]]
                else: c = count(x)
            except Odd as e: N[2] += 1; print('  ', k, 'NOT READ', e, '|', plain(x)[:90]); prev = None; continue
            if c[0] == 'as': c = ((c[1], c[2]), seen[c[3]][1], 'as before')
            seen[k] = c
            if c == ('plain',): N[0] += 1; (print('  ', k, 'plain') if v else None); continue
            bad = prev is not None and c[1][0] != prev; N[bad] += 1; held += prev is not None
            if v or bad: print('  ', k, 'before', c[0], 'unit', c[1], ('** the row before left '+str(prev)) if bad else '', '| then:', c[2], ('| '+plain(x)[:260]) if v else '')
            if first is None and k == 1: first = c[1][0]
            prev = c[1][1]
        if again and first is not None and prev is not None and prev != first: N[1] += 1; print('   ** ends with', prev, 'and begins again with', first)
    print('rows that fit', N[0], ' that do not', N[1], ' not read', N[2], '| rows held against the row before', held)
