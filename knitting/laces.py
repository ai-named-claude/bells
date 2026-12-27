"""laces.py KNITDIR OUT.json : takes the words of the chosen laces out of the online texts, row by row, unchanged except for the ends of sentences that are not stitches. Writes them as JSON."""
import json, re, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from book import section, rows
D = sys.argv[1]; T = {k: open(f'{D}/{k}.txt', encoding='utf-8').read().split('\n') for k in ('58335', '36669', '58180', '33502')}
def words(book, a, b, top=99, pat=None):
    d = {}
    if pat is None: it = rows(section(T[book], a, b))
    else:
        t = re.sub(r'\s+', ' ', ' '.join(T[book][a-1:b])); m = list(re.finditer(pat, t)); it = [(int(n), t[x.end(): m[i+1].start() if i+1 < len(m) else len(t)].strip()) for i, x in enumerate(m) for n in re.findall(r'\d+', x[1])]
    for k, t in it:
        if k <= top and k not in d: d[k] = re.sub(r'\s+', ' ', t).strip()
    return d
R46 = r'((?:\d+(?:st|nd|rd|th)(?:, | and |, and )?)+) (?:rows?|rounds?)--'
ORDW = {w: i+1 for i, w in enumerate('First Second Third Fourth Fifth Sixth Seventh Eighth Ninth Tenth Eleventh Twelfth'.split())}
def lambert(book, title, top):
    """Miss Lambert's rows: "_First and second rows_--plain knitting." """
    L = T[book]; a = max(i for i, l in enumerate(L) if l.strip() == title+'.'); t = re.sub(r'\s+', ' ', ' '.join(L[a:a+90])); m = list(re.finditer(r'_((?:[A-Z][a-z]+)(?: and [a-z]+)?) rows?_--', t)); d = {}
    for i, x in enumerate(m):
        s = t[x.end(): m[i+1].start() if i+1 < len(m) else len(t)]
        for w in x[1].split(' and '):
            k = ORDW.get(w.capitalize())
            if k and k <= top and k not in d: d[k] = s
        if k == top: break
    assert sorted(d) == list(range(1, top+1)), (title, sorted(d)); return d
CUT = re.compile(r'(?:(?<=[.])|;) *(?:There will now|There should now|This finishes|Commence|commence|These \d+ rows|Repeat from the first|when the piece).*$')
RI46 = dict(book='Knitting, Crochet, and Netting', by='Mlle. Riego de la Branchardière', year=1846, scan='krl00376347', off=17); RI48 = dict(book='The Knitting Book', by='Mlle. Riego de la Branchardière', year=1848, scan='krl00402915', off=11)
LA43 = dict(book='My Knitting Book', by='Miss Lambert', year=1843, scan='krl00394035', off=3); LA47 = dict(book='My Knitting Book, second series', by='Miss Lambert', year=1847, scan='krl00394036', off=3)
def tidy(s): return re.sub(r'\s+', ' ', CUT.sub('', s.replace('_', '').replace('--', '—'))).strip()
def make():
    out = []
    def add(key, name, src, cast, d, page=None, mend={}, times=1, deg=0, over=None, **o):
        r = {k: tidy(v) for k, v in d.items()}; ks = sorted(r); assert ks == list(range(ks[0], ks[0]+len(ks))), (key, ks); o.setdefault('note', '')
        if over: r = {k: v if k == 1 or re.fullmatch(r'(?i)(pearl|plain)\.?', v) or re.match('(?i)same', v) or 'instead' in v else re.sub(r';? *(?:repeat)?\.?$', '', v)+f'; repeat [, end with {over}].' for k, v in r.items()}
        for k, (old, new) in mend.items(): assert r[k].count(old) == 1, (key, k, r[k]); 
        out.append(dict(key=key, name=name, cast=cast, first=ks[0], rows=[r[k] for k in ks], mend={k: r[k].replace(*v) for k, v in mend.items()}, times=times, deg=deg, page=page, **src, **o))
    add('chantilly', 'Chantilly lace edging', RI48, 21, words('58335', 698, 814), page=15, times=3, deg=-93, short='Chantilly')
    add('pen', 'Point lace edging, with the pen mark', RI46, 15, words('36669', 1218, 1285, pat=R46), 32, times=3, deg=-93, mend={11: ('Knit 2, (make 1, knit 2 together, make 1,', 'Knit 2, make 1, knit 2 together, (make 1,')}, note='In the 11th row the bracket opens too early. In the copy at the University of Southampton somebody has crossed it out in ink and written a new one where it belongs.', short='Point lace, 1846')
    add('point', 'Point lace edging of 1848', RI48, 12, words('58335', 870, 981), page=20, times=2, deg=-93, short='Point lace, 1848')
    add('border', 'A deep and handsome border', LA47, 38, lambert('58180', 'A deep and handsome Border', 4), page=121, times=8, deg=-93, short='Deep border')
    add('diamond', 'Diamond edging', RI46, 7, words('36669', 1351, 1380, pat=R46), 37, times=5, deg=-93, mend={1: ('knit 1, knit 2 together, knit 1', 'knit 1, make 1, knit 2 together, knit 1')}, note='The 1st row is one “make 1” short. The count can’t say where it is missing. The 11th row is the same but for that stitch, and there it stands after “knit 1”.', short='Diamond')
    up = lambda a, b: 'Knit 2, '+(a and 'make 1, knit 2 together, ' if a == 1 else f"(make 1, knit 2 together, {'twice' if a == 2 else '3 times'}), " if a else '')+f'make 1, knit {b}, make 1, knit 2 together, knit 1.'
    down = lambda a, b: 'Knit 2, knit 2 together, '+('make 1, knit 2 together, ' if a == 1 else f"(make 1, knit 2 together, {'twice' if a == 2 else '3 times'}), " if a else '')+f'knit {b}, make 1, knit 2 together, knit 1.'
    ODD = '[Knit 3, make 1, knit 2 together, the rest plain.]'; d = words('36669', 1286, 1349, pat=R46); d = {k: v if k % 2 == 0 else ODD for k, v in d.items()}; rnd = lambda x: tidy(x).replace(',)', '),').replace(',,', ',')
    even = [up(0, 3), up(1, 2), up(1, 3), up(2, 2), up(2, 3), up(3, 2), up(3, 3), '['+down(3, 2)+']', down(3, 1), down(2, 2), down(2, 1), down(1, 2), None, '['+down(0, 2)+']']
    assert [re.sub(r'[(),. ]', '', x) for x in even if x and x[0] != '['] == [re.sub(r'[(),. ]', '', tidy(d[k])) for k in range(2, 24, 2)], 'the printed rows are not what the rule says'
    even[12] = 'Knit 2, [knit 2 together,] make 1, knit 2 together, knit 1, make 1, knit 2 together, knit 1.'
    add('scollop', 'Scollop edging', RI46, 8, d, page=35, deg=-93, whole=[x for e in even for x in (ODD, e)], note='The book gives the first and third rows in full and afterwards only “same as 5th” and the like; as the count has it, all the odd rows are the one in [brackets]. In the mended text two pairs of rows and one “knit 2 together” are put in by me, also in [brackets], after the rule by which the first half grows. That is a guess.')
    add('treble', 'Treble diamond edging', RI46, 7, words('36669', 1381, 1416, pat=R46), 38, times=5, deg=-93, short='Treble diamond')
    add('edging', 'An edging', LA47, 8, lambert('58180', 'An Edging', 8), page=116, times=6, deg=-93, mend={8: ('slip three', 'cast off three')}, note='The 8th row says “slip three”. That way the loops never come down to eight again. With “cast off three” they do, and the points come out. (The loop left over from the casting off isn’t one of the “knit four”.)')
    add('another', 'Another edging', LA47, 7, lambert('58180', 'Another Edging', 4), page=118, times=10, deg=-93)
    add('vandyke', 'A Vandyke edging', LA47, 12, lambert('58180', 'A Vandyke Edging', 8), page=34, times=5, deg=-93, short='Vandyke edging')
    add('tidy', 'Vandyke border', LA43, 7, {k: v for k, v in lambert('33502', 'Vandyke Border', 12).items() if k > 2}, page=71, times=5, deg=-93, note='The pattern begins with the 3rd row. Before it come two plain rows that are knitted only once.')
    add('knitted', 'Knitted lace', LA43, 12, lambert('33502', 'Knitted Lace', 6), page=30, times=6, deg=-93)
    add('berthe', 'Berthe', RI48, 49, words('58335', 519, 670, 24), page=10, times=2, deg=-93, note='This is the first part of the Berthe, without its edging and its heading.')
    add('malines', 'Collar in Malines lace', RI48, 19*5+1, words('58335', 982, 1060, 24), page=23, times=1, wide=[19, 1, 476], note='Of all 476 loops 251 are left after these 24 rows, and the book says the same: “There will now be 251 stitches on the pin.” Then the collar goes on.', short='Malines collar')
    add('shetland', 'Centre for a Shetland shawl', RI48, 22*2+7, words('58335', 1316, 1407, 16), page=32, times=3, wide=[22, 7, 271], note='In the 7th row the book never closes its last bracket.', short='Shetland shawl')
    add('arabesque', 'Arabesque', RI48, 20*2+1, words('58335', 1811, 1945, 36), page=47, times=2, wide=[20, 1, None])
    add('venetian', 'Venetian anti-macassar', RI48, 12*4+1, words('58335', 1087, 1160, 22), page=26, times=2, over='knit 1', wide=[12, 1, 121], note='The book says only once, in its first row, how the rows end. Where a later row doesn’t say it for itself, it is added in [brackets]. The six edge stitches on either side are left out.', short='Venetian')
    add('cap', "Baby’s cap", RI48, 8*5+1, words('58335', 1698, 1740, 10), page=44, times=4, wide=[8, 1, 177], note='Only the ten rows of the pattern. The cap goes on with stitches cast on at the sides and a round crown.')
    import dillmont as E
    TD = dict(book='Encyclopedia of Needlework', by='Thérèse de Dillmont', year=1890, scan='encyclopediaofne00dill', off=7); K = E.patterns(open(f'{D}/20776.txt', encoding='utf-8').read())
    def dill(fig, name, page, times, note, short, cast=None, castm=None, first=1):
        d = {k: tidy(re.sub(r'\\[A\\]', '', v)) for k, v in K[fig].items() if k >= first}; m = {k: d[k] for k in d}; mend = {}
        for k, L in E.MEND[fig][1].items():
            assert len(L) == 1; mend[k] = L[0]
        add(key='d'+str(fig), name=name, src=TD, cast=cast or E.MEND[fig][0], d=d, page=page, times=times, deg=-93, mend=mend, note=note, short=short, **({'castm': castm} if castm else {}))
    dill(399, 'Knitted edging, fig. 399', 215, 2, 'In the English book four rows of this lace are wrong. The count finds three: the 15th has lost a group of stitches and the 19th a “knit 2 together”, and the 24th says “knit 4” for “knit 1”. The fourth it can’t see: in the 1st row a “knit 1 from behind” stands where the 9th, which has the same leaves, purls. A later French edition has all four right.', 'Dillmont 399')
    d = {k: tidy(K[388].get(k, 'Purl.')) for k in range(1, 15)}; W = dict(d)                                    # the mend: fig388.py
    for k, a, b in ((1, 'knit 4', 'knit 5'), (9, 'over, knit 2.', 'over, knit 3.'), (11, 'over, knit 2 together, over, knit 2 together, over, knit 2 together, over, knit 2 together', 'over, knit 2 together, over, knit 2 together, over, knit 2 together'), (13, 'knit 7, over, knit 2 together, over, purl 2 together', 'knit 6, over, knit 2 together, over, knit 2 together, over, knit 2 together')):
        assert W[k].count(a) == 1, (k, W[k]); W[k] = W[k].replace(a, b)
    add('d388', 'Knitting pattern, fig. 388', TD, 54, d, page=206, times=1, short='Dillmont 388', wide=[18, 0, None], widem=[19, 0, None], whole=[W[k] for k in range(1, 15)]+['Purl.' if k % 2 == 0 else f'Knit 7, * {W[k][0].lower()+W[k][1:-1]}; repeat from *, end with knit 12.' for k in range(1, 15)], note='Four of the rows are mended by me, and one repeat has 19 stitches, not 18. The book knits this in the round, with every second row plain; here it goes to and fro, so those rows are purled. The mended text has the rows twice, the second time seven stitches further on. Without that the lines of holes would break off, but the book doesn’t say it.')
    dill(397, 'Knitted lace, fig. 397', 212, 3, 'In the 15th row one “over, knit 2 together” is lost. A later French edition has it.', 'Dillmont 397')
    dill(396, 'Knitted lace, fig. 396', 211, 4, 'The only one of these five laces without a misprint.', 'Dillmont 396')
    dill(395, 'Knitted lace, fig. 395', 211, 4, 'The 1st row is knitted only once, so this begins with the 2nd, on the twelve loops that the 1st leaves. In the 9th row four loops are cast off, and then only eleven are left where the 2nd needs twelve. With three it comes out. This mend is mine alone: a later French edition gives other directions for this lace.', 'Dillmont 395', cast=12, first=2)
    dill(394, 'Knitted lace, fig. 394', 211, 8, 'The book casts on 8. The 1st row uses 9, and 9 is what the 4th row leaves. A later French edition says 9.', 'Dillmont 394', castm=9)
    return out
if __name__ == '__main__': json.dump(make(), open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
