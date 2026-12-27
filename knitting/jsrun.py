"""jsrun.py SCRIPT.js [DATA.json] : runs reader.js and a script in the headless browser without network and prints what the script gives to say(...)."""
import html, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from browser import dom, tmp
def run(script, data='null', extra=()):
    p = tmp()+'/t.html'
    open(p, 'w').write('<!DOCTYPE html><meta charset=utf-8><pre id=o></pre><script>const OUT=[];const say=(...a)=>OUT.push(a.map(x=>typeof x=="string"?x:JSON.stringify(x)).join(" "));const DATA='+data.replace('</', '<\\/')+';</script>'
        + ''.join('<script>'+open(f, encoding='utf-8').read()+'</script>' for f in (H+'/reader.js', *extra)) + '<script>try{'+script+'\n}catch(e){say("ERROR",e.stack||String(e))}document.getElementById("o").textContent=OUT.join("\\n")+"\\nEND"</script>')
    r = dom(p)
    m = re.search(r'<pre id="?o"?>(.*?)</pre>', r, re.S); s = html.unescape(m[1]) if m else ''
    if not s.endswith('END'): raise SystemExit('the script did not run to its end: '+(s or r)[:600])
    return s[:-4]
if __name__ == '__main__': print(run(open(sys.argv[1], encoding='utf-8').read(), open(sys.argv[2]).read() if len(sys.argv) > 2 else 'null'))
