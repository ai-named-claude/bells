"""mee.py TEXT : Cornelia Mee, Exercises in Knitting. Same check as lambert.py, with her words (seam, thread forward, pass the slipped stitch over)."""
import re, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import lambert
from lambert import ORD, clause_ops, digits
from rows import Odd, use, left
def plain(s):
    s = digits(re.sub(r'\s+', ' ', s.lower())).replace('--', ', ')
    s = re.sub(r'\b(?:seam|purl)(ed|ing)?\b', 'pearl', s); s = re.sub(r'pearl (\d+) stitch(?:es)? together', r'pearl \1 together', s); s = re.sub(r'(knit|pearl) (\d+) stitch(?:es)?', r'\1 \2', s)
    over = r'(?:and )?(?:pass|put|pull|draw|slip) the slipped (?:stitch |one )?over(?: (?:the (?:knit(?:ted)?|pearl(?:ed)?)?(?: ?(?:one|stitch|2|3))?|it|them))?'
    s = re.sub(rf'slip 1,? (?:and )?(knit|pearl) 2 together,? {over}', r'\1 3 together', s); s = re.sub(rf'slip 1,? (?:and )?(knit|pearl) 1,? {over}', r'\1 2 together', s); s = re.sub(rf'slip 1,? (?:and )?knit 2,? {over}', '[3:2]', s)
    s = re.sub(r'(?:bring the )?(?:thread|wool|cotton|silk) forward,? (?:and )?', 'make 1, ', s); s = re.sub(r'\bslip (\d+)', r'knit \1', s); s = re.sub(r'(together),? (?:at|from) the back', r'\1', s)
    s = re.sub(r'\(([^()]*?),? (?:and )?(twice|\d+ times)\)', lambda m: '('+re.sub(r' and ', ', ', m[1])+', '+m[2]+')', s); return s
if __name__ == '__main__':
    t = open(sys.argv[1], encoding='utf-8').read(); L = t.split('\n'); v = '-v' in sys.argv; T = [0, 0, 0]; compared = 0
    paras = re.split(r'\n\s*\n', t); sec = '?'; prev = None; first = None; seen = {}; lastk = 0
    for p in paras:
        q = re.sub(r'\s+', ' ', p).strip(); m = re.match(r'([A-Z][a-z]+(?:-[a-z]+)?)(?:, (?:and )?[a-z]+(?:-[a-z]+)?)* (?:row|round)s?:?(?:--|—)', q)
        if not m or m[1].lower() not in ORD:
            if len(q) < 90 and q.endswith('.') and not re.search(r'[Rr]epeat|row', q): sec = q; prev = None; seen = {}; first = None
            elif re.match(r'(No\. \d|Cast on|For |Repeat)', q): prev = None; seen = {}; first = None; sec = sec.split(' / ')[0]+' / '+q[:80]
            continue
        k = ORD[m[1].lower()]
        if k <= lastk: prev = None
        lastk = k; s = plain(q[m.end():]).strip(' .;,'); s = re.split(r'[;,.] *(?:and )?(?:commence|begin again|these|this|then)\b', s)[0].strip(' .;,')
        if re.fullmatch(r'(plain|pearl)(?: row| knitting)?', s) or re.fullmatch(r'knit plain|knit 1 plain row', s): T[0] += 1; seen[k] = None; continue
        try:
            x = re.fullmatch(r'(?:the )?same as (?:the )?(\S+)(?: row)?', s)
            if x: c = seen[ORD[x[1]]]
            else:
                e = re.split(r',? *(?:and )?repeat\b', s); c = (use(clause_ops(e[0])), left(clause_ops(e[0])))
        except (Odd, KeyError, TypeError) as er: T[2] += 1; prev = None; (print('      not read', sec[:50], k, str(er)[:50], '|', s[:100]) if v else None); continue
        if c is None: T[0] += 1; continue
        seen[k] = c; compared += prev is not None; bad = prev is not None and c[0] != prev and c[0] % prev and prev % c[0]; T[bool(bad)] += 1
        if bad: print(sec[:90], '| row', k, c, '** the row before left', prev, '|', s[:260])
        prev = c[1]
    print('rows that fit', T[0], 'that do not', T[1], 'not read', T[2], '| rows held against the row before', compared)
