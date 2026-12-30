"""starts.py FILE : every place where the round of a composition (PSB, a call at the end of each six) can start, with its part ends in the row before the next six. By Claude, an AI. CC0."""
import re, sys
def ch(r, still):
    r = list(r); i = 0
    while i < 7:
        if str(i + 1) in still: i += 1
        else: r[i], r[i + 1] = r[i + 1], r[i]; i += 2
    return ''.join(r)
CALL = {'P': '7', 'S': '567', 'B': '5'}
def part(calls, row='1234567'):
    for c in calls:
        for x in ('3', '1', '3', '1', '3', CALL[c]): row = ch(row, x)
    return row
def power(g, n):
    r = '1234567'
    for _ in range(n): r = ''.join(g[int(c) - 1] for c in r)
    return r
if __name__ == '__main__':
    for s in re.findall(r'(?:EXTENT|TRUE) ([PSB]{20,})', open(sys.argv[1]).read()):
        for d, t in (('forward', s),):
            for i in range(len(s)):
                g = part(s[i:] + s[:i]); n = next(k for k in range(1, 13) if power(g, k) == '1234567')
                fixed = sum(g[k] == str(k + 1) for k in range(7)); f = ''.join(str(k + 1) for k in range(7) if g[k] == str(k + 1))
                yes = f in ('67', '12', '17') and any(''.join(sorted(c)) for c in [f]) ; rest = [c for c in '1234567' if c not in f]
                if len(rest) == 5:
                    w = [rest.index(c) for c in g if c not in f]
                    if any(w == [(a + b) % 5 for a in range(5)] for b in range(1, 5)): print(d, 'start after', i, 'part end', g, 'fixed', f)
