"""build.py : juggling.html from page.html and the long walk (../../erin/longwalk.txt, or longwalk.txt beside it), which is played through once more here."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/../guests")
from guests import step
H = os.path.dirname(os.path.abspath(__file__)); f = next(p for p in (H + '/../../erin/longwalk.txt', H + '/longwalk.txt') if os.path.exists(p))
w = re.sub(r'[^pb]', '', open(f).read().split('\n', 1)[1]); s = '1234567'; seen = {s[3:]}
for c in w: s = step(s, c); seen.add(s[3:])
assert len(w) == 839 and len(seen) == 840 and step(s, 'm') == '1234567' and '1234567' not in (step(s, 'p'), step(s, 'b'))
t = open(H + '/page.html').read(); assert t.count('/*WALK*/') == 1
open(H + '/juggling.html', 'w').write(t.replace('/*WALK*/', w)); print('840 throws, one flaw')
