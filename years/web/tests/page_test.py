"""page_test.py TOUCHES : the page "Ring any number" in a headless browser. For a sample of numbers its rows must be those of ../../ring.py, the drawing must cross every bridge once and only between halls that touch,
every stroke must come once and in time, and the buttons must do what they say.   PAGE=file for another page"""
import html, json, os, re, shutil, sys, random
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path[:0] = [H + '..', H + '../../rounds']
from browser import real, tmp
from ring import ring
best = {}
for l in open(sys.argv[1]):
    w = l.split()
    if len(w) == 4 and w[0].isdigit(): c = w[3].count('b') + 10 * w[3].count('s'); n = int(w[0]); best[n] = min(best.get(n, (9e9,)), (c, w[1] == '1', int(w[2]), w[3]))
ks = sorted(best); some = sorted({ks[0], ks[1], ks[-1], 5004} | set(random.Random(5).sample(ks, 60)) & set(ks)); WANT = {}
for n in some: rows, _ = ring(n, *best[n][1:]); t = ['1234567'] + rows; WANT[n] = t if n < 400 else [t[i] for i in range(0, n + 1, 97)] + [t[-1]]
JS = r'''
const LOG=[];let BAD=0,K=0;const ok=(c,t)=>{K++;if(!c){BAD++;if(LOG.length<40)LOG.push('BAD '+t)}};addEventListener('error',e=>{BAD++;LOG.push('ERROR '+e.message)});addEventListener('unhandledrejection',e=>{BAD++;LOG.push('ERROR '+e.reason)});
const HOLD=document.createElement('iframe');document.documentElement.append(HOLD);HOLD.contentDocument.open();HOLD.contentDocument.write('<p>wait');const nap=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{try{
 const W=WANT,HAVE=HAVE_,IMP=[...NO];ok(DATA.length==5041&&!DATA[0],'numbers '+DATA.length);ok(IMP.every(n=>!DATA[n]),'impossible and yet there');for(let n=1;n<=5040;n++)ok(!!DATA[n]==!!HAVE.includes(n),'data for '+n);
 ok(ALL.length==420&&Object.keys(PLACE).length==70&&new Set(Object.values(PLACE)).size==70,'map');const PAIRS=new Set(ALL.map(([a,b])=>a<b?a+b:b+a));
 for(const k in W){const n=+k,q=touch(n),r=q.rows.map(x=>x.join(''));ok(r.length==n+1&&new Set(r.slice(1)).size==n,n+' rows '+r.length);const w=n<400?r:[...r.filter((_,i)=>i%97==0),r[n]];ok(w.join()==W[k].join(),n+' other rows than ring.py');
  // walk: each bridge lies between two halls that touch, begins where the last one ended, and no six is used twice
  const id=s=>r.slice(Math.max(1,s.from),s.to+1).sort()[0],sixes=new Set();let end=null;for(const s of q.sixes){ok(s.to-s.from<6&&(s.a==s.b||PAIRS.has(s.a<s.b?s.a+s.b:s.b+s.a)),n+' bridge '+JSON.stringify(s));const h0=hall(q.rows[Math.max(0,s.from)]),h1=hall(q.rows[s.to]);if(end)ok(h0==end,n+' jumps between halls');end=h1}
  ok(q.sixes[0].from<=0&&q.sixes.every((s,i)=>!i||s.from==q.sixes[i-1].to+1)&&q.sixes[q.sixes.length-1].to==n,n+' sixes don’t cover the touch');const c={};for(const s of q.sixes.slice(1,-1)){const e=s.a<s.b?s.a+s.b:s.b+s.a;c[e]=(c[e]||0)+1}ok(Object.values(c).every(x=>x<3),n+' a pair of halls more than twice');ok(q.used==q.calls.length,n+' calls left over');ok(q.own.reduce((a,x)=>a+x.to-Math.max(0,x.from-1),0)==n-(q.sixes[q.sixes.length-1].from==n?1:0)&&q.own.every(x=>x.to>0),n+' rows of the bridges '+q.own.length);
  ok(Object.keys(q.said).length==[...q.calls].filter(x=>x!='p').length,n+' words')}
 // every stroke, with a clock of my own
 const real={ctx,out,bells};let now=0,S=[];ctx={get currentTime(){return now},resume:async()=>{},createBufferSource:()=>({connect(){},start(t){S.push([t,this.buffer])},stop(){}})};out={input:0};bells=[1,2,3,4,5,6,7,8];
 for(const [n,from] of [[+Object.keys(W)[0],0],[+Object.keys(W)[1],0],[2006 in W?2006:+Object.keys(W)[9],0],[+Object.keys(W)[12],77]]){pick(n);P=from;S=[];now=5;await start();ok(run&&$('play').textContent=='Stop',n+' starts');let g=0;while(run&&g++<400000){now+=.13;plan()}
  const b=S.map(s=>s[1]),rows=[];for(let i=0;i<b.length;i+=8)rows.push(b.slice(i,i+8).join(''));const i0=from?from+LEAD-1-(from+LEAD-1)%2:0,want=[];for(let i=i0;i<n+LEAD+2;i++)want.push((i<LEAD?'1234567':Q.rows[Math.min(n,i-LEAD+1)].join(''))+'8');ok(rows.join()==want.join(),n+' strokes '+rows.length+' of '+want.length+' '+rows.slice(0,3)+' / '+want.slice(0,3));
  let bad=0;for(let i=1;i<S.length;i++){const d=S[i][0]-S[i-1][0],w=i%16==0?2*BLOW:BLOW;if(Math.abs(d-w)>1e-6)bad++}ok(!bad,n+' uneven '+bad);ok(!run&&P==n&&$('play').textContent=='Ring',n+' ends');ok(Math.abs((S[S.length-1][0]-S[0][0])/rows.length*28-60)<3,'pace')}
 ({ctx,out,bells}=real);
 // the words
 for(const [n,re] of [[5028,/can’t be rung: whichever/],[1,/can’t be rung. A search/],[5004,/^5004 changes, and no row twice. The conductor calls \d+ bobs and \d+ singles. At the usual pace it takes 2 h 59 min/]].concat([...Array(5040).keys()].map(i=>i+1).filter(n=>!DATA[n]&&!NO.has(n)).slice(-2).map(n=>[n,/don’t know/]))){pick(n);ok(re.test($('says').textContent),n+': '+$('says').textContent);ok($('play').disabled==!DATA[n],'button at '+n)}
 const links=[...document.querySelectorAll('.best')];ok(links.length>=12&&links.length==[...Array(40).keys()].filter(i=>DATA[5000+i]).length,'links '+links.length);for(const a of links){ok(DATA[+a.textContent]&&a.getAttribute('href')=='#'+a.textContent,'link '+a.textContent)}
 // the buttons
 const type0=v=>{$('n').value=v;$('n').dispatchEvent(new Event('input'))};pick(5004);type0('5041');ok(/^Numbers from 1 to 5040/.test($('says').textContent)&&N==5004,'5041: '+$('says').textContent);for(const v of ['5','50','504','5041']){type0(v);await nap(80)}await nap(600);ok(/^Numbers from/.test($('says').textContent),'typed quickly: '+$('says').textContent);type0('5004');type0('');$('n').dispatchEvent(new Event('change'));ok($('n').value=='5004'&&N==5004&&/^5004/.test($('says').textContent),'left empty: '+$('n').value+' '+$('says').textContent);type0('5');type0('50');await nap(500);ok(/^50 changes/.test($('says').textContent),'after typing: '+$('says').textContent);
 const type=v=>{$('n').value=v;$('n').dispatchEvent(new Event('input'))};pick(5022);type('');ok(N==5022,'empty field');type('5004');ok(N==5004,'typing');type('99999');$('n').dispatchEvent(new Event('change'));ok(N==5004&&$('n').value=='5004','too large');pick(5040);ok($('more').disabled&&$('more2').disabled,'end of the numbers');$('less').click();ok(N==5039&&!$('more').disabled,'one less');$('less2').click();ok(N==5038,'one less below');for(let i=0;i<30;i++){$('any').click();ok(DATA[N],'any number '+N)}
 pick(5004);$('play').click();await nap(900);ok(run&&P<5&&$('play').textContent=='Stop','ring '+P);$('t').value=3000;$('t').dispatchEvent(new Event('input'));await nap(700);ok(run&&Math.abs(P-3000)<3,'bar while ringing '+P);ok(/^Change \d+ of 5004, bridge \d+$/.test($('where').textContent),$('where').textContent);$('play').click();ok(!run&&Math.abs(P-3000)<3,'stop '+P);
 $('watch').click();await nap(1500);const p1=P;ok(grow&&p1>3050,'grows on from there '+p1);$('watch').click();await nap(300);ok(!grow&&Math.abs(P-p1)<200,'stops growing');pick(200 in W?200:+Object.keys(W)[0]);$('watch').click();ok(P<=N,'x');await nap(6000);ok(!grow&&P==N&&/^All of it/.test($('where').textContent),'grown '+P+' '+$('where').textContent);
 $('play').click();pick(5028);ok(!run,'another number stops the bells');pick(5004);bells=null;$('play').click();pick(500);await nap(2500);ok(!run&&$('play').textContent=='Ring','a new number while the bells are being cast');$('play').click();ok($('play').textContent=='Stop','Stop at once');await nap(300);ok(run,'runs');$('t').value=100;$('t').dispatchEvent(new Event('input'));ok(true,'');halt();
 for(const n of [1,777,5004,5040]){const b=C.field.getBoundingClientRect(),z=b.width/COLS(),x=b.left+((n-1)%COLS()+.5)*z,y=b.top+(Math.floor((n-1)/COLS())+.5)*z;C.field.dispatchEvent(new MouseEvent('click',{clientX:x,clientY:y}));ok(N==n,'square '+n+' gives '+N);const b2=C.field.getBoundingClientRect();ok(Math.abs(b2.top-b.top)<1,'the field moves by '+(b2.top-b.top)+' at '+n);ok($('up').hidden==!DATA[n],'way up')}
 for(const n of [5004,5028,5022,+Object.keys(W)[0]]){pick(n);for(let p=0;p<=(Q?Q.n:0);p+=Q&&Q.n>900?613:37){town(p);ladder(p)}}
 const d=document.documentElement;ok(d.scrollWidth<=innerWidth,'sticks out by '+(d.scrollWidth-innerWidth));ok(!/undefined|NaN|OPENTEXT|TOPTEXT|INTROOPEN|OPENKEY|MOREGREW|MIDDLE|TOUCHES/.test(document.querySelector('main').innerText),'leftover in the text');
}catch(e){BAD++;LOG.push('STOPPED '+e.stack)}
const o=document.createElement('pre');o.id='LOG';o.textContent=LOG.join('\n')+'\n'+K+' checks, '+(BAD?BAD+' BAD':'ALL GOOD')+'\nEND';document.body.replaceChildren(o);HOLD.contentDocument.close()})();
'''
def go(w):
    d = tmp(); s = open(os.environ.get('PAGE', H + 'index.html'), encoding='utf-8').read().replace('</body>', '<script>' + JS.replace('=WANT,', '=' + json.dumps(WANT) + ',').replace('HAVE_', json.dumps(ks)) + '</script></body>'); open(d + '/t.html', 'w', encoding='utf-8').write(s); r = real(d + '/t.html', w, 900); shutil.rmtree(d); return r
if __name__ == '__main__':
    bad = False; WIDTHS = (1280, 380)
    with ThreadPoolExecutor(2) as ex:
        for w, out in zip(WIDTHS, ex.map(go, WIDTHS)):
            m = re.search(r'<pre id="LOG">(.*?)</pre>', out, re.S); t = html.unescape(m[1]) if m else 'no answer: ' + out[-300:]; print('--', w, 'wide'); print(t); bad |= not t.strip().endswith('ALL GOOD\nEND')
    sys.exit(bad)
