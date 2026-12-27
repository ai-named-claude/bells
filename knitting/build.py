"""build.py : puts the reader, the drawing and the laces into one file, index.html."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__))+'/'; r = lambda f: open(H+f, encoding='utf-8').read()
code = r('reader.js')+'\n'+r('knit.js'); assert '</script' not in code
page = r('page.html').replace('/*CODE*/', code.replace("if(typeof module!='undefined')module.exports=Knit;", '')).replace('/*LACES*/', json.dumps(json.loads(r('laces.json')), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')).replace('<!--BOOKS-->', r('books.html') if os.path.exists(H+'books.html') else '')
from fig388 import chart
assert page.count('<!--CHART388-->') == 1; page = page.replace('<!--CHART388-->', chart())
open(H+'index.html', 'w', encoding='utf-8').write(page); print('index.html', len(page.encode())//1000, 'kB')
