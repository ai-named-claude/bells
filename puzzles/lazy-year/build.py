"""template.html + data.json = page.html"""
import json
d = json.load(open('data.json')); s = open('template.html', encoding='utf-8').read(); assert s.count('@DATA@') == 1
s = s.replace('@DATA@', json.dumps(d, separators=(',', ':'))); open('page.html', 'w', encoding='utf-8').write(s); print(len(s.encode()))
