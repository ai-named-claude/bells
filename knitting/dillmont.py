"""dillmont.py ENGLISH : the knitting patterns in Thérèse de Dillmont's Encyclopedia of Needlework, every row held against the row before, as printed and mended.
ENGLISH = the text at Project Gutenberg (20776.txt), which follows the English edition of 1890 or so. dillmont_fr.py holds the mends against a later French edition.
Her words: over = a new loop; an intake or "knit 2 together" = 2 into 1; "from behind" = into the back of the loop; "1 chain" = the edge stitch; a chain of n at the beginning of a row = n cast off, and the loop left over counts by itself."""
import re, sys
def count(s):
    """the words of a row -> (used, left); ValueError at words it doesn't know"""
    L = stitches(s); return sum(x[1] for x in L), sum(x[2] for x in L)
def stitches(s):
    """the words of a row -> [(name, used, left)], one for each stitch: k knit, p purl, b = into the back, o over, k2 p2 two together, s2 slipped stitch pulled over, 3 = three into one, x crossed pair, sl slipped, e edge, c cast off"""
    s = re.sub(r'\s+', ' ', s.lower()).replace(' *', '').strip(' .;,'); s = re.sub(r'\(that is.*?\)', '', s).replace('knit 1, from behind', 'knit 1 from behind'); s = re.sub(r'\bover knit', 'over, knit', s)
    s = re.sub(r'slip 1,? knit 1,? pull (?:the )?slipped stitch over', '[2/1]', s); s = re.sub(r'slip 2,? knit 1,? pull (?:the )?slipped stitches over', '[3/1]', s)
    s = re.sub(r'(?:make a chain of 2 stitches|slip 2 stitches over for a chain)', '2 chain', s); s = re.sub(r'^(?:with (?:the )?(?:coarse|fine) thread|8 times): ?', '', s); L = []
    for w in re.split(r'[,;:]', s):
        for p, f in ((r'\[(\d)/(\d)\]', lambda m: [('s2' if m[1] == '2' else '3', int(m[1]), int(m[2]))]), (r'(?:1 )?over', lambda m: [('o', 0, 1)]), (r'(\d) overs', lambda m: [('o', 0, 1)]*int(m[1])), (r'(knit|purl) (\d+) together', lambda m: [('3' if m[2] == '3' else m[1][0]+m[2], int(m[2]), 1)]),
                     (r'1 intake', lambda m: [('k2', 2, 1)]), (r'(knit|purl|slip) (\d+)( from behind)?', lambda m: [({'slip': 'sl'}.get(m[1], m[1][0])+('b' if m[3] else ''), 1, 1)]*int(m[2])), (r'1 chain(?: stitch)?', lambda m: [('e', 1, 1)]), (r'(\d+) chain', lambda m: [('c', 1, 0)]*int(m[1])+[('e', 1, 1)]),
                     (r'cross (2)(?: stitches)?', lambda m: [('x', 2, 2)])):
            m = re.fullmatch(p, w.strip())
            if m: L += f(m); break
        else: raise ValueError(w)
    return L
def rows(t):
    t = re.sub(r'\s+', ' ', t)
    m = list(re.finditer(r'(?<!like the )(?<!\d)((?:\d+(?:st|nd|rd|th)(?:, | and |, and )?)+)(?: row)? (?:needle|row|round)(?:—(?:on the )?(?:right|wrong) side)?(?:[—:,]| like)', t)); d = {}
    for i, x in enumerate(m):
        s = t[x.end(): m[i+1].start() if i+1 < len(m) else len(t)]; s = re.split(r'(?:Repeat|Finish|Join|The$|The |Five plain|Each row|This (?:row|needle)|Materials)', s)[0]
        for n in re.findall(r'\d+', x[1]): d[int(n)] = ('like ' if x[0].endswith('like') else '')+re.sub(r'\s+', ' ', s).strip()
    return d
B = 'knit 1 from behind'; P = 'purl 1 from behind'
# Row 8 of 379 and row 1 of 399 have the right number of stitches; only the comparison with the French edition shows them. In print (page 198) row 3 of 379 has 'purl 2' for the second 'purl 1' as well; the Gutenberg text has mended that.
# figure: (loops cast on for one repeat, {row: [(as printed, mended)]}, cast on after mending, in rounds, {row from which the round has another number of repeats: loops to one repeat})
MEND = {
 378: (28, {1: [('over, knit 3', 'over, knit 2')], 2: [(f'{B}, knit 2 together', f'{B}, {P}, {B}, purl 2 together')]}, 28),
 379: (2, {8: [('over, knit 2, over, knit 1', 'over, knit 1, over, knit 2')], 13: [('knit 8', 'knit 7')]*2, 14: [('knit 4', 'knit 3')]*2, 15: [('knit 6', 'knit 5')]*2, 22: [('knit 6, cross 2, knit 1, purl 2, ', ''), ('over, knit 1, cross 2', 'over, knit 1, over, knit 1, cross 2')], 23: [('purl 5, knit 3', 'purl 5, knit 5')], 25: [('knit 8', 'knit 7'), ('purl 5, knit 5, purl 3, knit 2', 'purl 5, knit 7, purl 3, knit 2')]}, 2),
 386: (4, {}, 4), 388: (18, {}, 18), 390: (4, {}, 4),
 393: (14, {8: [('knit 1.', 'knit 2.')]}, 14),
 394: (8, {}, 9),
 395: (10, {9: [('4 chain', '3 chain')]}, 10),
 396: (13, {}, 13),
 397: (11, {15: [('over, knit 2 together, over, knit 1', 'over, knit 2 together, over, knit 2 together, over, knit 1')]}, 11),
 398: (1, {6: [('knit 4', 'knit 5')], 38: [('over, knit 2, over, slip 2', 'over, slip 2')]}, 1),
 399: (43, {1: [('knit 2 together, knit 1 from behind, slip 1', 'knit 2 together, purl 1, slip 1')], 15: [(f'pull slipped stitches over, over, {B}, over, knit 2', f'pull slipped stitches over, over, knit 5, over, {B}, purl 1, {B}, over, knit 2')], 19: [('over, purl 1, slip 1', 'over, knit 2 together, purl 1, slip 1')], 24: [('knit 4', 'knit 1')]}, 43)}
def patterns(T):
    K = T[T.index('KNITTED SQUARE (fig. 379)')-6000:T.index('\nCrochet Work.\n')]; H = list(re.finditer(r'\n([A-Z][A-Z ,]+) \(figs?\. (\d+)', K)); D = {}
    for i, m in enumerate(H): D[int(m[2])] = rows(re.sub(r'\[Illustration.*?\]\]?', ' ', K[m.start(): H[i+1].start() if i+1 < len(H) else len(K)], flags=re.S))
    return D
def work(fig, d, cast, say=print):
    """goes through the rows; -> rows that don't fit, {row: (used, left)}, rows held, loops at the end"""
    n = cast; bad = []; C = {}; held = 0
    for k in sorted(d):
        s = d[k]; q = re.search(r'^(?:like)? ?(?:like )?the (\d+)\w\w', s) if s.startswith('like') else None
        if q: C[k] = C[int(q[1])]
        elif re.match(r'(?:with (?:the )?(?:coarse|fine) thread: )?(?:knit )?(?:plain|purled|purl)\b[ .]*(?:Then.*)?$', s): continue
        else: C[k] = count(s)
        u, l = C[k]; held += 1
        if u != n:
            if fig == 398 and n*4 == u*2 and k == 4: say('      (from round 4 on 4 repeats and not 8)')
            elif fig == 398 and n == 2*u and k == 10: say('      (from round 10 on 8 repeats)')
            elif fig == 386 and k == 12: l *= 2
            else: bad.append(k); say(f'      row {k}: there are {n}, it uses {u}')
        n = l
    return bad, C, held, n
def mended(fig, d):
    d = dict(d)
    for k, L in MEND[fig][1].items():
        for a, b in dict.fromkeys(L):
            assert d[k].count(a) == L.count((a, b)), (fig, k, a, d[k]); d[k] = d[k].replace(a, b)
    return d
if __name__ == '__main__':
    D = patterns(open(sys.argv[1], encoding='utf-8').read()); tot = 0; wrong = {}; M = {}
    for f, (cast, m, right, *_) in MEND.items():
        print(f'== fig. {f}, cast on {cast}, as printed'); b, C, h, n = work(f, D[f], cast); tot += h; wrong[f] = b
        if m or right != cast:
            b2, M[f], h, n = work(f, mended(f, D[f]), right, lambda *a: print(*a, '   <<< still')); print(f'   mended in row {", ".join(map(str, m)) or "0 (cast on "+str(right)+")"}: {h} rows,', 'ALL FIT' if not b2 else 'NO', '| ends with', n); assert not b2, f
        else: M[f] = C; print('  ', h, 'rows |', 'ends with', n)
    print('rows held', tot, '| do not fit', {k: v for k, v in wrong.items() if v})
