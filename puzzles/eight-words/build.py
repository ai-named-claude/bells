"""template.html + the data = page.html"""
import json
from data import DATA
s=open('template.html',encoding='utf-8').read()
for k,v in DATA.items():
    assert s.count('@'+k+'@')==1,k; s=s.replace('@'+k+'@',v if isinstance(v,str) else json.dumps(v))
open('page.html','w',encoding='utf-8').write(s); print(len(s.encode()))
