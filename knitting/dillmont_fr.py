"""dillmont_fr.py ENGLISH FRENCH : the rows of the later French edition against the mended English rows. FRENCH is the raw text layer of the scan krl00394827, in which a printed 1 may be i, I, x or r, and captions run into the lines; such places are put right by hand (PATCH, clean) after a look at the text round them."""
import re, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import dillmont as E
PATCH = [(r"1 jeté, I m\. à l.endroit prise par Fig\. 3gg.*?1 jeté, 3 m\. à l.endroit, i jeté", "1 jeté, 1 m. à l’endroit prise par derrière, 1 jeté, 1 m. à l’endroit prise par derrière, 1 jeté, 3 m. à l’endroit, 1 jeté"),       # fig. 399, row 3, beside the picture
         (r"3me aiguille — glisser i m\., 2 m\. à l.envers, 1 jeté, 1 dimi- 4ms aiguille — glisser 1 m\., 8 m\. à l.endroit, 1 jeté, 1 diminution à l.en- droit, 1 jeté, 2 m\. à l.endroit, 1 m\. à l.endroit prise par derrière, 1 m\. à .*?5me aiguille — .*?glisser I m\., 2 m\. à l.envers",
          "3me aiguille — glisser 1 m., 2 m. à l’envers, 1 jeté, 1 diminution à l’envers, 1 jeté, 9 m. à l’endroit. 4me aiguille — glisser 1 m., 8 m. à l’endroit, 1 jeté, 1 diminution à l’endroit, 1 jeté, 2 m. à l’endroit, 1 m. à l’endroit prise par derrière, 1 m. à l’endroit. 5me aiguille — glisser 1 m., 2 m. à l’envers"),   # fig. 396, rows 3 and 4
         (r"nution à l.envers, 1 jeté, 9 m\. à l.endroit\. r LE TRICOT 227 ", ""), (r"m\.\.à", "m. à"), (r"1 m\. à l.en- Fig\. 378\..*?\(\*\) vers", "1 m. à l’envers"), (r"iam\. à", "1 m. à"), (r"\bg m\. à", "9 m. à")]
PART = {378: ("Monter 28 mailles", "On raccorde"), 379: ("Carreau tricoté (fig. 379)", "Terminer le carreau"), 394: ("Monter 9 mailles.", "Dentelle au. tricot"), 396: ("Monter i3 mailles", "Dentelle au tricot (fig. 397)"), 397: ("Dentelle au tricot (fig. 397)", "Rosace pour tricot (fig. 398)"), 398: ("Rosace pour tricot (fig. 398)", "Pour terminer le fond"), 399: ("Dentelle au tricot (fig. 399)", "Reprendre depuis la première aiguille. Dentelle au crochet")}
def clean(t):
    t = re.sub(r'\s+', ' ', t); t = re.sub(r"[’'‘`]", '’', t)
    for a, b in PATCH: t, n = re.subn(a, b, t, flags=re.S); assert n, a[:50]
    t = re.sub(r'\(\*\) Voir, à la fin.*?D\.M\.C\.?', ' ', t); t = re.sub(r'(?:2 ?[0-3lI] ?[0-9oIl] )?LE TRICOT(?: (?:16 )?2 ?[0-3lI] ?[0-9oIl](?= ))?', ' ', t); t = re.sub(r'16 236 LE TRICOT|\(\*\)', ' ', t)
    t = re.sub(r'(?<=[a-zé]\.) (?:Fig\. 3|’en- Fig\. 378).*?(?:80|60|70)\. \(\*\)', ' ', t); t = re.sub(r'\s+', ' ', t).replace('à. l’', 'à l’').replace('jete’', 'jeté').replace('- ’ nution', '- nution').replace('18" m.', '18 m.')
    t = re.sub(r'(\w)- (?=[a-zé])', r'\1', t); t = re.sub(r'j été', 'jeté', t); t = re.sub(r"l’ ?en ?droit", 'l’endroit', t); return re.sub(r'\s+', ' ', t)
N = r'((?:[\dixIr|]\s?){1,2})'; num = lambda s: int(re.sub(r'[ixIr|]', '1', re.sub(r'\s', '', s)))
B = r'( prise par derrière)?'; ONE = lambda *x: lambda m: [x]
TOK = [(r'glisser '+N+r'm(?:aille)?\.?, ?'+N+r'diminution à l’endroit, rabattre la m\. glissée', ONE('3', 3, 1)), (N+r'diminution à l’endroit, rabattre la m\. suivante sur la diminution à l’endroit', ONE('3', 3, 1)),
       (r'rabattre 2 m\. pour une chaîne|faire une chaîne (?:avec|de) 2 m(?:ailles)?\.?', lambda m: [('c', 1, 0)]*2+[('e', 1, 1)]), (N+r'chaîne de (\d+) m\.', lambda m: [('c', 1, 0)]*int(m[2])+[('e', 1, 1)]), (N+r'jeté double', lambda m: [('o', 0, 1)]*2), (N+r'-? ?jeté', ONE('o', 0, 1)),
       (N+r'diminution à l’(endroit|envers)', lambda m: [({'endroit': 'k2', 'envers': 'p2'}[m[2]], 2, 1)]), (r'rabattre '+N+r'm\.', ONE('s2', 2, 1)), (r'croiser (2) m\.', ONE('x', 2, 2)), (r'glisser '+N+r'm(?:aille)?\.?', lambda m: [('sl', 1, 1)]*num(m[1])),
       (N+r'm\. ?à l’(endroit|envers)'+B, lambda m: [({'endroit': 'k', 'envers': 'p'}[m[2]]+('b' if m[3] else ''), 1, 1)]*num(m[1]))]
ANY = '|'.join('(?:'+re.sub(r'\((?!\?)', '(?:', p)+')' for p, _ in TOK)
def stitches(s):
    L = []
    for w in re.finditer(ANY, s):
        for p, f in TOK:
            m = re.fullmatch(p, w[0])
            if m: L += f(m); break
    return L, re.sub(r'prise par derrière|[ ,.*]', '', re.sub(ANY, '', s))
def count(s): L, rest = stitches(s); return sum(x[1] for x in L), sum(x[2] for x in L), rest
def short(L):
    """k k k o p p -> k3 o p2"""
    out = []
    for x in L:
        if out and out[-1][0] == x and x not in ('k2', 'p2', 's2', '3'): out[-1][1] += 1
        else: out.append([x, 1])
    return ' '.join({'k2': '2k', 'p2': '2p', 's2': '2s', '3': '3'}.get(a, a)+(str(n) if n > 1 else '') for a, n in out)
def french(t):
    t = clean(t); D = {}
    for f, (a, b) in PART.items():
        i = t.index(a); s = t[i:t.index(b, i)]; s = re.sub(r'Fig\. 3\w+\.? .*?\(\*\)', '', s); m = list(re.finditer(r'(?:aiguille|tour|aigUiHe) *[-—~•»]+', s)); D[f] = [s[x.end(): m[k+1].start() if k+1 < len(m) else len(s)].strip() for k, x in enumerate(m)]
    return D
# the number a French row has in the English text; 0 = a plain row that the scan's numbering lists apart; fig. 398 begins one round earlier in French
ROWS = {397: [1, 0, 3, 5, 7, 9, 11, 13, 15], 398: [2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 0, 28, 30, 32, 34, 36, 38, 0, 40, 42, 44]}
def compare(M, D):
    """-> [(figure, row, French (used, left), English as printed, English mended)] for every row that both editions have"""
    L = []
    for f, R in D.items():
        A = E.work(f, M[f], E.MEND[f][0], lambda *a: None)[1]; C = E.work(f, E.mended(f, M[f]), E.MEND[f][2], lambda *a: None)[1]; F = {}
        nr = ROWS.get(f) or range(1, len(R)+1); assert len(nr) == len(R), (f, len(R))
        for k, s in zip(nr, R):
            if not k: continue
            q = re.match(r'pareille à la (\d+)me', s); u, l, rest = count(s); F[k] = F[int(q[1])] if q else (u, l)
            if k in C: L.append((f, k, F[k], A[k], C[k]))
            else: print('   fig.', f, 'row', k, 'not counted in the English:', M[f].get(k), '| French', F[k])
        for k in C:
            if k not in F: print('   fig.', f, 'row', k, 'not in the French, or listed with others')
    return L
if __name__ == '__main__':
    M = E.patterns(open(sys.argv[1], encoding='utf-8').read()); D = french(open(sys.argv[2], encoding='utf-8').read()); L = compare(M, D)
    print(len(L), 'rows in both |', sum(x[2] == x[4] for x in L), 'French = English mended |', sum(x[2] == x[3] for x in L), 'French = English as printed')
    for f, k, a, b, c in L:
        if a != c: print('  DIFFERENT fig.', f, 'row', k, 'French', a, 'English mended', c)
    print('the English as printed differs from the French in', [(f, k) for f, k, a, b, c in L if a != b])
    print('stitch by stitch (2k 2p = two together, 2s = slipped stitch pulled over, 3 = three into one, b = into the back, o over, x crossed, sl slipped, e edge, c cast off):')
    for f, R in D.items():
        m = E.mended(f, M[f]); nr = ROWS.get(f) or range(1, len(R)+1); same = 0
        for k, s in zip(nr, R):
            if not k or k not in m or 'like' in m[k] or 'pareille' in s: continue
            a = [x[0] for x in stitches(s)[0]]; plain = lambda q: ['k' if y in ('sl', 'e') else y for y in q]
            try: b = [x[0] for x in E.stitches(m[k])]
            except ValueError: continue
            a2, b2 = plain(a), plain(b); turn = f in (379, 398) and len(a) == len(b)        # a round may begin at another stitch; an edge stitch may be slipped or knitted
            if a2 == b2 or turn and any(a2[i:]+a2[:i] == b2 for i in range(len(a2))): same += 1
            else: print(f'  fig. {f} row {k}\n     French  {short(a)}\n     English {short(b)}')
        print('  fig.', f, 'rows the same, stitch by stitch (edge stitches slipped or knitted, rounds begun at any stitch):', same)
