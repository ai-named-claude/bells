"""rows.py : reads a row of an old knitting pattern and counts. Each stitch is (used, left): knit 1 = (1,1), knit 2 together = (2,1), make 1 = (0,1).
A row fits if the stitches it uses are exactly those that the row before left. Words that are not understood are an error, never skipped."""
import re
NUM = dict(one=1, two=2, three=3, four=4, five=5, six=6, seven=7, eight=8, nine=9, ten=10, eleven=11, twelve=12, once=1, twice=2)
N = r'(\d+|' + '|'.join(NUM) + r')'
num = lambda s: int(s) if s.isdigit() else NUM[s]
class Odd(Exception): pass

def clean(s):
    s = re.sub(r'\s+', ' ', s.lower().replace('_', ''))
    s = re.sub(r'\b(knit|pearl|make), (?=\d)', r'\1 ', s)                                    # "knit, 3" is a slip of the press
    s = s.replace('pearl half a stitch', 'pearl 1').replace('&c.', '').replace('&c', '')
    s = re.sub(r'[;,.] *(?:and )?commence (?:again )?at (?:the )?(?:1st|first) row.*$', '', s)
    return s.strip(' .;,')

OP = re.compile(rf'(?:(knit|pearl) {N}(?: plain)?(?: stitch(?:es)?)?( together)?|(make) {N}|()()()()\b{N} plain)')
def ops(s):
    """A list of (used, left, words). `( ... N times)` is a group."""
    s = s.strip(' ,;.:'); out = []
    while s:
        m = re.match(r'\[(\d+):(\d+)\]', s)
        if m:
            out.append((int(m[1]), int(m[2]), m[0])); s = re.sub(r'^(?:[ ,;.:]|and\b|then\b)+', '', s[m.end():]); continue
        m = re.match(rf'\((.*?),? {N}(?: times)?\)', s)
        if m: out += ops(m[1])*num(m[2]); s = s[m.end():]
        else:
            m = OP.match(s)
            if not m: raise Odd(s[:60])
            if m[4]: k = num(m[5]); out.append((0, k, m[0]))
            elif m[10]: k = num(m[10]); out.append((k, k, m[0]))
            else: k = num(m[2]); out.append((k, 1 if m[3] else k, m[0]))
            s = s[m.end():]
        s = re.sub(r'^(?:[ ,;.:]|and\b|then\b)+', '', s)
    return out
use = lambda o: sum(x[0] for x in o); left = lambda o: sum(x[1] for x in o)

def read(text):
    """-> dict(pre, unit, times, ends) : ends is a list of (how, unit of the last repeat or None, extra)."""
    t = clean(text)
    if re.fullmatch(r'(plain|pearl|knit)', t): return dict(kind='plain')
    m = re.match(r'(.*?)[ ,;.:]*\b(?:and )?repeat\b(.*)$', t); body, tail = (m[1], m[2]) if m else (t, None)
    if tail is None:
        body = body.replace('*', ' '); return dict(kind='row', pre=ops(body), unit=[], times=0, ends=[('no repeat', None, [])])
    pre, unit = ([ops(x) for x in body.split('*', 1)] if '*' in body else ([], ops(body)))
    tail = tail.replace('from *', ' ').strip(' ,;.:'); times = None
    m = re.match(rf'{N}(?: times)? more\b', tail)
    if m: times = num(m[1])+1; tail = tail[m.end():]
    tail = tail.strip(' ,;.:'); tail = re.sub(r'^(?:and )?(?:to|at|till)? ?the end(?: of (?:the|each) row)?', 'end with ', tail)
    m = re.fullmatch(r'(?:and )?end(?:ing)? with(.*)', tail)
    if tail and not m: raise Odd('tail: '+tail[:80])
    e = m[1].strip(' ,;.:') if m else ''
    if not e: return dict(kind='row', pre=pre, unit=unit, times=times, ends=[('full', None, [])])
    if ' instead of ' in e:
        a, b = e.split(' instead of ', 1); rest = []
        A = ops(a)
        m = re.match(rf'(?:knit |pearl )?{N}( together| plain)?', b)
        if not m: raise Odd('instead: '+b)
        rest = ops(b[m.end():]); word = unit[-1]
        if (word[0] != num(m[1])): raise Odd(f'"instead of {m[0]}", but the repeat ends with "{word[2]}"')
        return dict(kind='row', pre=pre, unit=unit, times=times, ends=[('instead', unit[:-1]+A+rest, [])])
    E = ops(e); return dict(kind='row', pre=pre, unit=unit, times=times, ends=[('after', None, E), ('for the last', unit[:-1]+E, [])])

def fit(r, n):
    """All ways to work the row r on n stitches: a list of (stitches left, repeats, how)."""
    if r['kind'] == 'plain': return [(n, 0, 'plain')]
    res = []
    for how, last, extra in r['ends']:
        base = use(r['pre'])+use(extra)+(use(last) if last is not None else 0); lb = left(r['pre'])+left(extra)+(left(last) if last is not None else 0); u = use(r['unit'])
        if u == 0:
            if base == n: res.append((lb, 0, how))
            continue
        k, rem = divmod(n-base, u)
        if rem or k < 0: continue
        total = k+(last is not None)
        if r['times'] and total != r['times']: continue
        res.append((lb+k*left(r['unit']), total, how))
    return res
