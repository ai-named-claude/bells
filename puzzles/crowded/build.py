"""build.py : puts levels.json into page.html and writes full-board.html, one file that needs nothing else."""
import os
H = os.path.dirname(os.path.abspath(__file__)); page = open(H+'/page.html', encoding='utf-8').read(); assert page.count('/*LEVELS*/') == 1
open(H+'/full-board.html', 'w', encoding='utf-8').write(page.replace('/*LEVELS*/', open(H+'/levels.json').read()))
