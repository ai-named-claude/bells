#!/usr/bin/env python3
"""build.py : page.html + curves.txt -> knight.html (the curves are written into the page, so that it is one file)."""
import os
H = os.path.dirname(os.path.abspath(__file__)) + '/'; c = open(H + 'curves.txt').read().split(); p = open(H + 'page.html', encoding='utf-8').read(); assert p.count('/*CURVES*/') == 1 and all(set(x) <= set('abcdefgh') for x in c)
open(H + 'knight.html', 'w', encoding='utf-8').write(p.replace('/*CURVES*/', ' '.join(c))); print(len(c), 'curves,', os.path.getsize(H + 'knight.html'), 'bytes')
