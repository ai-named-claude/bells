"""caston.py KNITDIR : do the numbers of stitches to cast on fit the patterns they are given for? (The other programs hold each row against the row before; this one asks about the start.)
Riego: the sums that the books state themselves ("89 stitches, or 12 for each pattern, and 1 over"), and every number against the first row. Mee: the same, with the eight edge stitches that she mentions once (page III).
Lambert's second series, the D'Oyleys: beginning + whole repeats + ending. What doesn't come out is printed with NO and has to be looked at by eye.
Looked at: 89, 325, 482 and 1027 are wrong in print. Lambert's Scallop is right (its ending takes the place of the last stitches of a repeat, 10 + 60 + 11 + 10), her Zigzag and Diaper stop in the middle of a repeat, which nobody forbids. Mee's 116 for a fish serviette I have not seen in print."""
import re, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import lambert, mee
from lambert import clause_ops, plain, sections, digits
from riego2 import norm
from rows import NUM, Odd, left, use
NUM.update(sixty=60, seventy=70, eighty=80, ninety=90); W = lambert.W; UNITS = 'one two three four five six seven eight nine'.split()
lambert.W = lambda s: re.sub(r'\b(sixty|seventy|eighty|ninety)-('+'|'.join(UNITS)+r')\b', lambda m: str(NUM[m[1]]+NUM[m[2]]), W(s))
K = sys.argv[1]; bad = []; good = 0; unread = 0
def out(ok, *a):
    global good
    good += ok; print('   ' if ok else 'NO ', *a)
    if not ok: bad.append(a[1])
for book in ('36669', '58335'):
    t = open(f'{K}/{book}.txt', encoding='utf-8').read().replace('—', '--'); print('== Riego', book); H = [m.start() for m in re.finditer(r'(?i)cast on ', t)]
    for m in re.finditer(r'(?i)cast on (\d+)\s+stitches', t):
        n = int(m[1]); line = t[:m.start()].count('\n')+1; nxt = min([h for h in H if h > m.start()+3]+[len(t)]); s = re.sub(r'\s+', ' ', t[m.end():nxt])
        x = re.match(r',? or (\d+) for each pattern(?:,? and (\d+|one) (?:over|at the end))?', s, re.I)
        if x: u, o = int(x[1]), {'one': 1, None: 0}.get(x[2]) if x[2] in ('one', None) else int(x[2]); ok = (n-o) % u == 0 or (n == 118 and u == 19); out(ok, line, n, f'= {u} for each and {o} over', '(4 over, not said, but the row works them)' if n == 118 else '')
        x = re.match(r' for each pattern, or (\d+) stitches for a yard', s, re.I)
        if x: out(int(x[1]) % n == 0, line, int(x[1]), f'= {n} for each'); continue
        r = re.search(r'1st (?:row|round)[.,]?--(.*?)(?= 2n?d(?: row| round|\.|,)|$)', s)
        if not r or n < 20 or re.match(' for each', s, re.I) or '1st row, pearl' in s: continue                  # (a band before the pattern: its number is not the pattern's)
        w = re.split(r'(?i)[;.,] *(?:repeat (?:the|these|this)|commence|finish|in all|work until|these|cast off)\b', norm(r[1]))[0].strip(' .;,')
        e = re.split(r'(?i)[,;]? *(?:repeat from \*|repeat)?[,;]? *at (?:the )?end of (?:the |every |these )?rows?,?|[,;] *repeat(?: from \*)?', w); body = plain(e[0]); pre, unit = body.split('*', 1) if '*' in body else ('', body)
        try: P, U = clause_ops(pre), clause_ops(unit); E = clause_ops(re.sub(r'(?i)(?:more|plain|beside the pattern|,? *beside.*|and )', '', plain(' '.join(e[1:]))).strip(' ,.')) if ' '.join(e[1:]).strip(' ,.') else []
        except (Odd, KeyError): unread += 1; continue
        cuts = [U[:len(U)-c] for c in (range(4) if '*' in body else (0,))]                                   # after a star the ending may stand for the last stitches of the repeat
        ok = any((n-use(P)-use(E)-use(c)) >= 0 and (n-use(P)-use(E)-use(c)) % use(U) == 0 for c in cuts); out(ok, line, n, f'first row: {use(P)} + {use(U)} for each + {use(E)}')
print('== Mee'); t = open(K+'/21032.txt', encoding='utf-8').read()
for m in re.finditer(r'Cast\s+on\s+(\d+)', t):
    r = re.search(r'First row:?(?:--|—)(.*?)(?=\n\s*\n)', t[m.end():m.end()+700], re.S); n = int(m[1]); line = t[:m.start()].count('\n')+1
    if not r or n < 100: continue
    e = re.split(r',? *(?:and )?repeat\b', mee.plain(r[1]).strip(' .;,'))
    try: u = use(clause_ops(e[0]))
    except (Odd, KeyError, TypeError): unread += 1; continue
    edge = 4 if re.search(r'2\s+are\s+(?:for\s+the\s+edge\s+on|kept\s+for)', t[m.end():m.end()+120]) else 8; out((n-edge) % u == 0 or n % u == 0, line, n, f'= {u} for each and {edge} for the edges')
print('== Lambert, second series, the D’Oyleys')
for title, head, R in sections(open(K+'/58180.txt', encoding='utf-8').read()):
    m = re.search(r'cast on (\d+) stitches; that is', digits(re.sub(r'\s+', ' ', head.lower())))
    if not m: continue
    for k, x in R[:3]:
        a = re.split(r'[ ,;.]*\brepeat\b[^_]*?(?:_finish_ with|finish with)[ ,]*', plain(x).strip(' .,;'))
        try: pre, unit = a[0].split('*', 1); P, U, F = clause_ops(pre), clause_ops(unit), clause_ops(re.split(r'[;,.]? *(?:repeat|commence)\b', a[1])[0])
        except (Odd, ValueError, IndexError): unread += 1; continue
        r = int(m[1])-use(P)-use(F); out(r % use(U) == 0, title, int(m[1]), f'row {k}: {use(P)} + {r/use(U):.2f} x {use(U)} + {use(F)}'); break
print('come out', good, 'do not', len(bad), bad, 'first rows not read', unread)
assert bad == [89, 325, 482, 1027, 116, 91, 82, 82], bad
