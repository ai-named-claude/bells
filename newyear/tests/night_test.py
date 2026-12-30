"""night_test.py : the night itself, in real time. The browser's clock is set to some moment of 31 December 2026, "Go by my clock" is pressed once,
and for the next 50 seconds every stroke that the page hands to the sound card is written down with the time at which it will be heard.
It must be the strokes of the program, each once, none late, by the clock and not only by the page's own counting (which begins 0.12 s late, on purpose).
Scenes: the bells begin by themselves / midnight / midnight in a tab that goes to the back, where timers run once a second / the end.
PAGE=file for another page.   PLANT=1: five mistakes, each must be noticed"""
import html, os, re, shutil, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path[:0] = [H + '../rounds']
from browser import real, tmp
# before the page's own program: a clock that is set to START seconds from midnight, timers that slow down in the back, and a pen at the sound card
BEFORE = r'''<script>
const START=%s,BACK=%s,RealDate=Date,SHIFT=new RealDate(2027,0,1).getTime()+START*1000-RealDate.now();Date=class extends RealDate{constructor(...a){a.length?super(...a):super(RealDate.now()+SHIFT)}static now(){return RealDate.now()+SHIFT}};
let back=false;Object.defineProperty(document,'hidden',{get:()=>back});
{const I=window.setInterval.bind(window);window.setInterval=(f,ms)=>{let last=0;return I(()=>{const n=performance.now();if(back&&n-last<1000)return;last=n;f()},Math.max(ms,20))}}
const PEN=[],nightNow=()=>(Date.now()-new RealDate(2027,0,1).getTime())/1000;
{const s=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(t){PEN.push([nightNow()+(t-this.context.currentTime),this.buffer,t<=this.context.currentTime+1e-6,this]);return s.call(this,t)}}
{const s=AudioBufferSourceNode.prototype.stop;AudioBufferSourceNode.prototype.stop=function(...a){const p=PEN.find(p=>p[3]===this);if(p&&nightNow()<p[0])p[4]=true;return s.apply(this,a)}}
</script>'''
AFTER = r'''<script>
const LOG=[];let BAD=0,N=0;const ok=(c,t)=>{N++;if(!c){BAD++;if(LOG.length<30)LOG.push('BAD '+t)}};addEventListener('error',e=>{BAD++;LOG.push('ERROR '+e.message)});addEventListener('unhandledrejection',e=>{BAD++;LOG.push('REJECTED '+e.reason)});
const HOLD=document.createElement('iframe');document.documentElement.append(HOLD);HOLD.contentDocument.open();HOLD.contentDocument.write('<p>wait');const nap=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{try{
 await nap(300);$('live').click();await nap(1500);const from=Math.max(nightNow()+.5,FIRST+2);
 if(BACK){await nap(9037);back=true;document.dispatchEvent(new Event('visibilitychange'));await nap(25000);back=false;document.dispatchEvent(new Event('visibilitychange'));await nap(13000)}else await nap(47000);
 const to=Math.min(nightNow()-.1,LAST),heard=PEN.filter(p=>!p[4]&&p[0]>=from&&p[0]<to).sort((a,b)=>a[0]-b[0]),want=strokes(from,to);
 // the two lists can differ at the edges, so each stroke looks for its partner a little outside as well
 const all=PEN.filter(p=>!p[4]).map(p=>[p[0],p[1],p[2]]);let worst=0;
 for(const [t,n,m] of want){const b=(m?soft:bells)[n-1],q=all.filter(p=>p[1]===b&&Math.abs(p[0]-t)<.3);ok(q.length==1,'bell '+n+' at '+t.toFixed(2)+' comes '+q.length+' times');if(q.length){worst=Math.max(worst,Math.abs(q[0][0]-t));ok(!q[0][2],'bell '+n+' at '+t.toFixed(2)+' too late for the sound card')}}
 ok(Math.abs(heard.length-want.length)<=2,'strokes '+heard.length+' of '+want.length);ok(want.length>=EXPECT,'only '+want.length+' strokes to look at');ok(worst<.2,'by the clock '+worst.toFixed(3)+' s off');
 LOG.push('from '+from.toFixed(1)+' to '+to.toFixed(1)+' s: '+want.length+' strokes, at most '+worst.toFixed(3)+' s beside the clock; the page says: '+$('what').textContent+' / '+$('note').textContent);
}catch(e){BAD++;LOG.push('STOPPED '+e.stack)}
const o=document.createElement('pre');o.id='LOG';o.textContent=LOG.join('\n')+'\n'+N+' checks, '+(BAD?BAD+' BAD':'ALL GOOD')+'\nEND';document.body.replaceChildren(o);HOLD.contentDocument.close()})();
</script>'''
SCENES = [('the bells begin by themselves', 'FIRST0', 'false', 90), ('midnight', '-31', 'false', 30), ('midnight in the back', '-41', 'true', 60), ('the end', 'END0', 'false', 60)]


def go(job):
    (name, start, back, expect), page = job
    first = -20 - (10 + 2026 + 6) * 60 / 28 - 5; end = 48 + (10 + 2027 + 5) * 60 / 28      # as in tower.js
    start = {'FIRST0': f'{first - 12:.2f}', 'END0': f'{end - 35:.2f}'}.get(start, start)
    s = page.replace('<script>', BEFORE % (start, back) + '<script>', 1).replace('</body>', AFTER.replace('EXPECT', str(expect)) + '</body>')
    d = tmp(); open(d + '/t.html', 'w', encoding='utf-8').write(s); r = real(d + '/t.html', 1280, 900); shutil.rmtree(d)
    m = re.search(r'<pre id="LOG">(.*?)</pre>', r, re.S); return html.unescape(m[1]) if m else 'no answer: ' + r[-300:]


PLANTS = [  # what is changed, in which scene it must be noticed
    ('strokes(run.done, to)', 'strokes(run.done - .1, to)', 1), ('new Date(2027, 0, 1)) / 1000', 'new Date(2027, 0, 1)) / 1000 + .5', 0), ('document.hidden ? 2.6 : .5', '.5', 2),
    ('{ T = s; start(); }', '{ T = s - .8; start(); }', 3), ("document.addEventListener('visibilitychange', () => { plan();", "document.addEventListener('visibilitychange', () => {", 2)]
if __name__ == '__main__':
    page = open(os.environ.get('PAGE', H + 'index.html'), encoding='utf-8').read(); bad = False
    if os.environ.get('PLANT'):
        jobs = []
        for a, b, k in PLANTS: assert page.count(a) == 1, a; jobs.append((SCENES[k], page.replace(a, b)))
        with ThreadPoolExecutor(5) as ex:
            for (a, b, k), out in zip(PLANTS, ex.map(go, jobs)): got = not out.endswith('ALL GOOD\nEND'); bad |= not got; print('noticed ' if got else 'NOT NOTICED', b, '|', out.split('\n')[0][:150])
    else:
        with ThreadPoolExecutor(4) as ex:
            for (name, *_), out in zip(SCENES, ex.map(go, [(s, page) for s in SCENES])): print('--', name); print(out); bad |= not out.endswith('ALL GOOD\nEND')
    sys.exit(bad)
