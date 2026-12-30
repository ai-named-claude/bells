"""page_test.py : the New Year page in a headless browser. The rows it rings must be those of check.py, every stroke must come once and in time,
the sound (computed offline) must hold the right notes and be softer on muffled strokes, and the page must do the right thing at any date.   PAGE=file for another page"""
import html, json, os, re, shutil, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path[:0] = [H, H + '../rounds']
from browser import real, tmp
from check import ring
WANT = {}
for l in open(H + 'touches.txt'):
    w = l.split()
    if len(w) == 3 and w[0].isdigit(): WANT[w[0]] = ring(int(w[0]), int(w[1]), w[2])[1:]
JS = r'''
const LOG=[];let BAD=0,N=0;const ok=(c,t)=>{N++;if(!c){BAD++;if(LOG.length<40)LOG.push('BAD '+t)}};addEventListener('error',e=>{BAD++;LOG.push('ERROR '+e.message)});addEventListener('unhandledrejection',e=>{BAD++;LOG.push('REJECTED '+e.reason)});
const strength=(x,rate,f,i,j)=>{const w=2*Math.cos(2*Math.PI*f/rate);let a=0,b=0;for(let k=i;k<j;k++){const c=x[k]+w*a-b;b=a;a=c}return Math.sqrt(a*a+b*b-w*a*b)/(j-i)};
const HOLD=document.createElement('iframe');document.documentElement.append(HOLD);HOLD.contentDocument.open();HOLD.contentDocument.write('<p>wait');const nap=ms=>new Promise(r=>setTimeout(r,ms)),until=async(f,ms=5000)=>{const t=performance.now();while(!f()&&performance.now()-t<ms)await nap(50);return f()};
(async()=>{try{
 const W0=WANT;for(const p of PARTS){const r=p.rows.map(r=>r.join('')),y=p.year;ok(r.slice(0,10).every(x=>x=='1234567'),'rounds before');ok(r.slice(10,10+y).join()==W0[y].join(),y+' other rows than check.py');ok(r.slice(10+y).every(x=>x=='1234567')&&r.length%2==0,y+' after: '+r.length);
  ok(Object.keys(p.said).length==[...CALLS[y][1]].filter(c=>c!='p').length,'words of the conductor')}
 // the time: the old year ends before midnight, the new one starts after the last stroke of the clock, 28 rows a minute
 ok(Math.abs(OLD.end+QUIET)<1e-6&&NEW.start>STROKES[11]+3,'order of the night');ok(Math.abs((OLD.end-OLD.start)/OLD.rows.length*28-60)<1e-6,'speed');
 const all=strokes(FIRST,LAST),want=8*(OLD.rows.length+NEW.rows.length)+12;ok(all.length==want,'strokes '+all.length+' of '+want);let gap=9,mid=0;for(let i=1;i<all.length;i++){const d=all[i][0]-all[i-1][0];gap=Math.min(gap,d);ok(d>.2,'too close at '+all[i][0]+': '+d)}
 ok(all.filter(s=>s[2]).length==8*OLD.rows.length/2&&all.every(s=>!s[2]||s[0]<0),'muffled strokes');ok(all.filter(s=>s[0]>=0&&s[0]<40).every((s,i)=>s[1]==8&&Math.abs(s[0]-3*i)<1e-9&&!s[2])&&all.filter(s=>s[0]>=0&&s[0]<40).length==12,'twelve');
 // in pieces the same strokes come out as in one go: nothing twice, nothing lost
 let parts=[];for(let a=FIRST;a<LAST;){const b=a+.05+3*Math.abs(Math.sin(a));parts.push(...strokes(a,Math.min(b,LAST)));a=b}ok(JSON.stringify(parts)==JSON.stringify(all),'strokes in pieces '+parts.length);
 // the picture and the sound agree: at each stroke that bell has just struck, and it swings without jumps
 for(const [t,n,m] of [...all.slice(0,60),...all.filter((s,i)=>i%97==0),...all.slice(-60)]){const s=bellState(n,t+.01);ok(s.since<.03&&s.soft==m,'bell '+n+' at '+t+' since '+s.since)}
 for(let n=1;n<=8;n++)for(const a of [OLD.start-3,-90,-24,NEW.start-3,NEW.end-20]){let o=bellState(n,a).angle;for(let t=a;t<a+25;t+=.02){const b=bellState(n,t).angle;ok(Math.abs(b-o)<12,'bell '+n+' jumps from '+o.toFixed(0)+' to '+b.toFixed(0)+' at '+t.toFixed(2));o=b}}
 for(const [t,w] of [[OLD.start-2,/ropes/],[OLD.start+1,/Rounds: /],[when(OLD,10,0)+.1,/^Change 1 of 2026, half/],[when(OLD,2035,7)+.1,/^Change 2026 of 2026/],[OLD.end-1,/That’s all/],[-3,/muffles/],[.1,/strikes 1$/],[33.1,/strikes 12$/],[40,/Happy/],[when(NEW,10,0)+.1,/^Change 1 of 2027, open/],[when(NEW,2036,3),/^Change 2027 of 2027/],[NEW.end+2,/Stand/]])ok(w.test(saying(t)),'at '+t+': '+saying(t));
 ok(hm(-1,true)=='23:59:59'&&hm(0,true)=='00:00:00'&&hm(3661,true)=='01:01:01','clock '+hm(-1,true));
 // drawing at all kinds of moments
 for(let t=FIRST;t<=LAST;t+=37.3){size();scene(t);ladder(t)}
 // buttons, in real time
 T=-62;$('play').click();await until(()=>run);await nap(200);ok(run&&run.now()>-62&&run.now()<-59&&$('play').textContent=='Stop','play '+(run&&run.now()));for(const b of document.querySelectorAll('[data-t]')){b.click();await nap(250);const k=b.dataset.t,e=k=='begin'?OLD.start-3:k=='end'?NEW.end-60:+k;ok(run&&Math.abs(run.now()-e)<1.5,b.textContent+' leads to '+(run&&run.now()))}
 $('t').value=1000;$('t').dispatchEvent(new Event('input'));await nap(200);ok(run&&Math.abs(run.now()-1000)<1.5,'the bar while ringing');$('play').click();ok(!run&&Math.abs(T-1000)<2,'stop '+T);$('t').value=-2000;$('t').dispatchEvent(new Event('input'));ok(!run&&T==-2000,'the bar at rest');T=LAST-.5;start();await nap(50);ok(run&&run.now()<0,'at the end it begins again');stop();
 // the clock: every moment lies where it is drawn, lines have the colours of their bells, a touch leads there, and nothing happens beside the lines
 for(let t=OLD.start+1;t<NEW.end-4;t+=17.9)for(const place of [0,3,6]){const [x,y]=spot(t,place),u=timeAt(x,y);ok(u!==null&&Math.abs(u-t)<.01,'on the clock '+t+' at '+place+' is '+u)}
 ok(timeAt(DIAL.x,DIAL.y)===null&&timeAt(.02,.02)===null&&timeAt(.98,.98)===null&&timeAt(...spot(NEW.end+900,3))===null,'beside the lines');
 size();hour(-62);{const c=face.getContext('2d'),k=face.width,full=k==Math.round(spiral.clientWidth*D),near=(x,y,h)=>{const w=[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),d=c.getImageData(Math.round(x*k)-2,Math.round(y*k)-2,5,5).data;let m=999;for(let i=0;i<100;i+=4)if(d[i+3]>90)m=Math.min(m,Math.abs(d[i]-w[0])+Math.abs(d[i+1]-w[1])+Math.abs(d[i+2]-w[2]));return m};ok(full,'the clock has '+k+' pixels');
  for(let n=1;n<=7;n++){ok(near(...spot(NEW.start+4.5*ROW,n-1),WARM[n-1])<60,'colour of bell '+n+' new '+near(...spot(NEW.start+4.5*ROW,n-1),WARM[n-1]));ok(near(...spot(OLD.start+4.5*ROW,n-1),COLD[n-1])<60,'colour of bell '+n+' old')}ok(near(...spot(20,0),WARM[0])>200,'something is drawn in the gap')}
 {const press=(x,y)=>{const b=spiral.getBoundingClientRect();spiral.dispatchEvent(new MouseEvent('click',{clientX:b.left+x*b.width,clientY:b.top+y*b.height,bubbles:true}))};if(run)stop();for(const t of [OLD.start+30,-3000,-1200,600,3000,NEW.end-40]){press(...spot(t,3));await nap(200);ok(run&&Math.abs(run.now()-t)<6,'touched at '+t+', rings at '+(run&&run.now()))}const was=run.now();press(DIAL.x,DIAL.y);await nap(100);ok(run&&Math.abs(run.now()-was)<1,'a touch in the middle does nothing');stop();press(.02,.02);ok(!run,'a touch in the corner does nothing')
  const key=k=>spiral.dispatchEvent(new KeyboardEvent('keydown',{key:k,bubbles:true,cancelable:true}));T=-1000;key('ArrowRight');ok(T==-940&&!run,'arrow '+T);key('ArrowDown');key('PageUp');ok(T==-400,'page up '+T);key('End');ok(Math.abs(T-NEW.end+3)<1e-6,'end '+T);key('Home');ok(Math.abs(T-OLD.start+3)<1e-6,'home '+T);
  key('Enter');await until(()=>run);key('PageUp');await nap(200);ok(run&&Math.abs(run.now()-OLD.start-597)<1.5,'keys while ringing '+(run&&run.now()));key(' ');ok(!run,'space stops');hour(T);ok(spiral.getAttribute('aria-valuetext')==hm(T)&&Math.abs(spiral.getAttribute('aria-valuenow')-T)<1,'what a screen reader says')}
 // other days: the page asks for new Date()
 const Real=Date;let shift=0;const at=(...a)=>{shift=new Real(...a)-Real.now()};Date=class extends Real{constructor(...a){a.length?super(...a):super(Real.now()+shift)}};
 at(2026,11,27,12,0,0);T=-62;$('live').click();ok(!run&&live&&armed&&/in 4 days, 10 hours, 4\d min/.test($('note').textContent),'on the 27th: '+$('note').textContent);
 const spoken=()=>{const m=$('note').textContent.match(/in (?:(\d+) days?, )?(?:(\d+) hours?, )?(\d+) min/);return m?((+m[1]||0)*24+(+m[2]||0))*60+ +m[3]:-1};for(let s=30;s<4.6*86400;s+=1709){shift=new Real(2027,0,1).getTime()+(FIRST-s)*1000-Real.now();byClock();const m=spoken();ok(m*60>=s-1&&m*60<s+61,'countdown at '+s+' s: '+$('note').textContent)}
 at(2026,11,31,22,30,0);byClock();ok(!run&&/, in 1\d min\./.test($('note').textContent),'at half past ten: '+$('note').textContent);
 at(2026,11,31,23,30,0);byClock();await nap(150);ok(run&&Math.abs(run.now()+1800)<2,'at half past eleven '+(run&&run.now()));at(2026,11,31,23,59,50);byClock();await nap(150);ok(run&&Math.abs(run.now()+10)<2,'after the machine slept '+(run&&run.now()));
 at(2027,0,1,0,20,0);byClock();await nap(150);ok(run&&Math.abs(run.now()-1200)<2,'at twenty past '+(run&&run.now()));at(2027,0,1,1,20,0);byClock();ok(!run&&/over/.test($('note').textContent),'at twenty past one: '+$('note').textContent);at(2028,5,1,9,0,0);byClock();ok(!run&&/over/.test($('note').textContent),'much later');$('live').click();ok(!live&&!run,'off again');
 // opened in the night itself: silent until a button is pressed, and then at the right moment
 at(2026,11,31,23,30,0);live=true;armed=false;byClock();await nap(120);ok(!run&&Math.abs(T+1800)<2&&/Press/.test($('note').textContent),'opened at half past eleven: '+T+' '+$('note').textContent);$('play').click();await nap(200);ok(run&&live&&Math.abs(run.now()+1800)<2,'then pressed '+(run&&run.now()));$('play').click();ok(!run&&!live,'and stopped');Date=Real;
 // the conductor: each call at handstroke, two rows before the row it changes
 for(const p of PARTS){const heard=[];for(let i=-2;i<p.year+3;i++){const w=shout(p,i);if(/Bob|Single/.test(w)&&p.said[i+2])heard.push(i)}ok(heard.length==Object.keys(p.said).length&&heard.every(i=>(i+BEFORE)%2==0),p.year+' calls '+heard.length);ok(/all/.test(shout(p,p.year-2))&&!/all/.test(shout(p,p.year+1)),'that is all')}
 // the sound: rows computed offline, each stroke must bring its own nominal
 const rate=22050,A=OfflineAudioContext;let heard=0,weak=0;const loud=[0,0],count=[0,0];
 for(const a of [OLD.start-.5,-61,-1,NEW.start-.5,NEW.end-14]){const sec=12,save=ctx;ctx=new A(1,rate*sec,rate);const o=desk(ctx).input;bells=soft=null;ready();const list=strokes(a,a+sec-1);for(const [t,n,m] of list){const x=ctx.createBufferSource();x.buffer=(m?soft:bells)[n-1];x.connect(o);x.start(t-a)}
  const b=(await ctx.startRendering()).getChannelData(0);let top=0;for(const v of b)top=Math.max(top,Math.abs(v));ok(top>.2&&top<.98,'silent or overdriven '+top);LOG.push('from '+a.toFixed(0)+' s: '+list.length+' strokes, highest '+top.toFixed(2));
  for(const [t,n,m] of list){const F=TENOR*2**(SCALE[n-1]/12),i=Math.round((t-a+.02)*rate),j=i+Math.round(.18*rate),k=Math.max(0,Math.round((t-a-.2)*rate)),now=h=>strength(b,rate,F*h,i,j),was=h=>k?strength(b,rate,F*h,k,k+Math.round(.18*rate)):0,x=now(1.2),y=was(1.2);heard++;loud[+m]+=x;count[+m]++;if(![1,1.2,2].some(h=>now(h)>was(h)*1.05)){weak++;if(weak<6)LOG.push('weak: bell '+n+' at '+t.toFixed(2)+(m?' soft ':' open ')+x.toFixed(4)+' before '+y.toFixed(4))}}ctx=save}
 ok(weak<=heard*.02,weak+' of '+heard+' strokes can’t be heard');const e=loud[1]/count[1]/(loud[0]/count[0]);ok(e<.5&&e>.05,'soft against open '+e);LOG.push('heard '+heard+', weak '+weak+', a muffled stroke has '+e.toFixed(2)+' of an open one');bells=soft=null;
 const d=document.documentElement;ok(d.scrollWidth<=innerWidth,'sticks out by '+(d.scrollWidth-innerWidth));ok(!/undefined|NaN|KIND|CALLS?TEXT|FEW/.test(document.querySelector('main').innerText),'leftover in the text');
}catch(e){BAD++;LOG.push('STOPPED '+e.stack)}
const o=document.createElement('pre');o.id='LOG';o.textContent=LOG.join('\n')+'\n'+N+' checks, '+(BAD?BAD+' BAD':'ALL GOOD')+'\nEND';document.body.replaceChildren(o);HOLD.contentDocument.close()})();
'''


def go(w):
    d = tmp(); s = open(os.environ.get('PAGE', H + 'index.html'), encoding='utf-8').read().replace('</body>', '<script>' + JS.replace('=WANT;', '=' + json.dumps(WANT) + ';') + '</script></body>')
    open(d + '/t.html', 'w', encoding='utf-8').write(s); r = real(d + '/t.html', w, 900); shutil.rmtree(d); return r


if __name__ == '__main__':
    bad = False; WIDTHS = (1280, 380)
    with ThreadPoolExecutor(2) as ex:
        for w, out in zip(WIDTHS, ex.map(go, WIDTHS)):
            m = re.search(r'<pre id="LOG">(.*?)</pre>', out, re.S); t = html.unescape(m[1]) if m else 'no answer: ' + out[-300:]
            print('--', w, 'wide'); print(t); bad |= not t.endswith('ALL GOOD\nEND')
    sys.exit(bad)
