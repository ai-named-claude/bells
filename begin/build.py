#!/usr/bin/env python3
"""build.py : page.html + begin.js + the long walk of Erin (../erin/longwalk.txt) -> index.html"""
import os, re
H = os.path.dirname(os.path.abspath(__file__)) + '/'; read = lambda f: open(H + f, encoding='utf-8').read()
def put(s, a, b): assert s.count(a) == 1, (a, s.count(a)); return s.replace(a, b)
body = ''.join(l for l in read('../erin/longwalk.txt').splitlines(True)[1:]); calls = re.sub(r'\s', '', body); assert len(calls) == 839 and set(calls) == set('pb'), (len(calls), set(calls))
t = put(read('page.html'), 'SCRIPT\n', put(read('begin.js'), 'LONGWALK', calls)); open(H + 'index.html', 'w', encoding='utf-8').write(t); print('index.html', len(t) // 1000, 'kB')
