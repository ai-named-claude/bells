"""run.py SCRIPT.js : runs string.js, figures.js and a script in a headless browser and prints what the script gives to say(...)."""
import html, os, re, sys
from browser import dom, tmp
H = os.path.dirname(os.path.abspath(__file__))+'/'
def run(script, files=('string.js', 'figures.js')):
    page = '<!DOCTYPE html><meta charset=utf-8><body><script>const OUT=[];const say=(...a)=>OUT.push(a.map(x=>typeof x=="string"?x:JSON.stringify(x)).join(" "));</script>'
    page += ''.join('<script>'+open(H+f, encoding='utf-8').read()+'</script>' for f in files)
    page += '<script>try{(()=>{'+script+'\n})()}catch(e){say("ERROR",e.stack||String(e))}const o=document.createElement("pre");o.id="o";o.textContent=OUT.join("\\n")+"\\nEND";document.body.append(o)</script>'
    d = tmp(); os.chmod(d, 0o755); open(d+'/t.html', 'w', encoding='utf-8').write(page); m = re.search(r'<pre id="o">(.*?)\nEND</pre>', dom(d+'/t.html'), re.S)
    if not m: raise SystemExit('the script did not run to its end')
    return html.unescape(m[1])
if __name__ == '__main__': print(run(open(sys.argv[1], encoding='utf-8').read()))
