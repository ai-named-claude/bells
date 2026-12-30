"""page_test.py : works the finished page in a headless browser like a visitor, at two widths, and listens: the sound is computed
offline and the right pitches must be in it at the right times."""
import html, os, re, shutil, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path.insert(0, H)
from browser import real, tmp
JS = r'''
const LOG=[];let BAD=0,N=0,fleets=0,LEAST=9;const ok=(c,t)=>{N++;if(!c){BAD++;if(LOG.length<40)LOG.push('BAD '+t)}};addEventListener('error',e=>{BAD++;LOG.push('ERROR '+e.message)});
// how strong is the tone f in the samples x from i to j (Goertzel)
const strength=(x,rate,f,i,j)=>{const w=2*Math.cos(2*Math.PI*f/rate);let a=0,b=0;for(let k=i;k<j;k++){const c=x[k]+w*a-b;b=a;a=c}return Math.sqrt(a*a+b*b-w*a*b)/(j-i)};
const HOLD=document.createElement('iframe');document.documentElement.append(HOLD);HOLD.contentDocument.open();HOLD.contentDocument.write('<p>wait');
(async()=>{try{
 ok(ITEMS.length>1&&GAME.length>1,'nothing to play');
 for(const p of ITEMS){pick(p.id);ok(location.hash=='#'+p.id,'hash');const all=[];for(let v=0;v<lanes(p);v++)all.push(voice(p,v));
  // the picture: every note is there, inside the frame, words inside the frame and not on top of each other
  const svgs=[...document.querySelectorAll('#roll svg')];ok(svgs.length>0,p.id+' no rows');ok(marks.length>=all.flat().length,p.id+' notes '+marks.length+' of '+all.flat().length);
  const W=svgs[0].viewBox.baseVal.width;let words=0;for(const s of svgs){const H=s.viewBox.baseVal.height;s.querySelectorAll('rect').forEach(q=>{const x=+q.getAttribute('x'),w=+q.getAttribute('width'),y=+q.getAttribute('y'),h=+q.getAttribute('height');ok(x>=-1&&x+w<=W+1.5&&y>=0&&y+h<=H,p.id+' note outside '+[x,w,y,h,W,H])});
   const by={};s.querySelectorAll('text').forEach(t=>{const b=t.getBBox();ok(b.x>=-2&&b.x+b.width<=W+6&&b.y+b.height<=H+4,p.id+' word outside '+t.textContent+' '+[b.x,b.width,W].map(Math.round));if(!t.classList.contains('chord'))words++;const k=t.getAttribute('y')+(t.getAttribute('fill')||'c');(by[k]=by[k]||[]).push([b.x,b.x+b.width,t.textContent])});
   for(const k in by){by[k].sort((a,b)=>a[0]-b[0]);for(let i=1;i<by[k].length;i++)ok(by[k][i][0]>by[k][i-1][1]-2.5,p.id+' words on top of each other: '+by[k][i-1][2]+' '+by[k][i][2])}}
  const want=p.v.reduce((n,v)=>n+v.w.length,0);ok(words==want,p.id+' words '+words+' of '+want);
  // the plan: each voice sings each of its notes as often as it should, spans cover the whole length without a gap
  for(const md of p.k=='pair'?['show',...p.v.map((_,v)=>''+v),'all']:['show','0']){const q=plan(p,md),per=p.k=='pair'?p.v.map(v=>v.n.length/3):[p.v[0].n.length/3];
   const sum=per.reduce((a,b)=>a+b,0),times=p.k=='pair'?(md=='show'?2*sum:md=='all'?sum:per[+md]):2*per[0]*(md=='0'?1:p.n);ok(q.ev.length==times,p.id+md+' events '+q.ev.length+' of '+times);
   let at=0;q.spans.forEach(s=>{ok(s[0]==at,p.id+' gap');at=s[1]});ok(at==q.len,p.id+' length');q.ev.forEach(e=>{const s=q.spans.find(s=>e[0]>=s[0]&&e[0]<s[1]);ok(s&&s[2].has(e[3]),p.id+md+' a voice sings outside its turn')})}
  if(p.k!='pair'){const q=plan(p,'show').ev.map(e=>e.join()).sort().join(' '),w=[];for(let v=0;v<p.n;v++)for(let k=0;k<2;k++)for(let i=0;i<p.v[0].n.length;i+=3)w.push([p.v[0].n[i]+v*p.lag+k*p.e,p.v[0].n[i+1],p.v[0].n[i+2],v].join());ok(q==w.sort().join(' '),p.id+' the voices don’t come in where they should')}
 else for(const v of p.v.keys()){const q=plan(p,'show').ev.filter(e=>e[3]==v&&e[0]>=p.v.length*p.e).map(e=>[e[0]-p.v.length*p.e,e[1],e[2]].join()).join(' '),w=[];for(let i=0;i<p.v[v].n.length;i+=3)w.push(p.v[v].n.slice(i,i+3).join());ok(q==w.join(' '),p.id+' together they are not the songs')}
 if(p.k!='pair')ok(p.n*p.lag<=p.e+1,p.id+' more voices than room');
  if(p.f){fleets++;const [n,lag,own,off,cyc]=p.f,q=plan(p,'many'),w=[];ok(p.k=='pair'&&cyc%own==0&&cyc<=p.e&&p.e-cyc<bar(p)&&n>1&&n*lag<=own&&lag%bar(p)==0,p.id+' fleet '+p.f);for(let k=0;k<2;k++)for(let i=0;i<p.v[0].n.length;i+=3)w.push([p.v[0].n[i]+k*cyc,p.v[0].n[i+1],p.v[0].n[i+2],0].join());
   // the second song, one time through, taken from its second turn in the picture, not from the first
   const one=[];for(let i=0;i<p.v[1].n.length;i+=3)if(p.v[1].n[i]>=off+cyc-own)one.push([p.v[1].n[i]-(cyc-own),p.v[1].n[i+1],p.v[1].n[i+2]]);for(let v=1;v<=n;v++)for(let at=(v-1)*lag;at+own<=2*cyc;at+=own)for(const [t,d,m] of one)w.push([at+t,d,m,v].join());
   ok(q.ev.map(e=>e.join()).sort().join(' ')==w.sort().join(' '),p.id+' the round over the other song is not right');let at=0;q.spans.forEach(s=>{ok(s[0]==at,'fleet gap');at=s[1]});ok(at==q.len&&at==2*cyc+off,'fleet length');q.ev.forEach(e=>{const s=q.spans.find(s=>e[0]>=s[0]&&e[0]<s[1]);ok(s&&s[2].has(e[3]),p.id+' fleet: a voice sings outside its turn')});ok(Math.max(...q.spans.map(s=>s[2].size))==n+1,p.id+' never all together')}
  // buttons
  for(const b of document.querySelectorAll('#who button')){b.click();ok(b.getAttribute('aria-pressed')=='true','who')}document.querySelector('#who button').click();
  $('#play').click();ok(run&&$('#play').textContent=='Stop',p.id+' play');rows[rows.length-1].s.dispatchEvent(new MouseEvent('click',{clientX:rows[rows.length-1].s.getBoundingClientRect().left+20}));ok(run,p.id+' seek');{const B=bar(P),n=Math.ceil(P.e/B),at=()=>(run.now()-run.t0+.16)/tick()%P.e/B;stop();$('#bon').click();ok(run&&Math.abs(at())<.6,p.id+' first bar '+at());const w=[];for(let i=0;i<n+1;i++){const x=Math.floor(at()+1e-6);$('#bon').click();const y=Math.floor(at()+1e-6);w.push(y);ok(run&&(y===Math.min(n-1,x+1)||x>=n-1),p.id+' bar on '+x+' '+y+' of '+n)}ok(w[w.length-1]===n-1,p.id+' last bar '+w);$('#bback').click();ok(Math.floor(at()+1e-6)===Math.max(0,n-2),p.id+' bar back '+at()+' of '+n)}for(const q of rows){const r=q.s.getBoundingClientRect(),x=r.left+(q.b-q.a)*q.px/W*r.width*.6;q.s.dispatchEvent(new MouseEvent('click',{clientX:x}));const t=(run.now()-run.t0)/tick(),E=mode=='many'?p.f[4]:p.e,want=q.a+(q.b-q.a)*.6;ok(Math.abs(((t-want)%E+E+E/2)%E-E/2)<20,p.id+' a click leads to '+t+', not '+want)}
  ok(rows[0].a==0&&rows[rows.length-1].b==p.e&&rows.every((q,i)=>(!i||rows[i-1].b==q.a)&&(q.b-q.a>=bar(p))),p.id+' rows '+rows.map(q=>[q.a,q.b]));$('#up').click();$('#down').click();$('#chords').click();$('#chords').click();$('#play').click();ok(!run,p.id+' stop');
  const k=$('#key').textContent;ok((p.ks?/^The first song is in [A-G][♭♯]? (major|minor|dorian)(, the second is in [A-G][♭♯]? (major|minor|dorian))? and the (second|third) is in [A-G][♭♯]? (major|minor|dorian)\. /:/^[A-G][♭♯]? (major|minor)\. /).test(k)&&!/undefined|NaN|null/.test(k),p.id+' key: '+k)}
 // listening: the first 6 seconds of "both" of every item, rendered offline
 const A=OfflineAudioContext;let heard=0,weak=0;ok(fleets>=FLEETS,'no round over another song');
 for(const p of ITEMS){pick(p.id);mode=p.k=='pair'?'all':'show';chordsOn=false;const rate=22050,sec=6;ctx=new A(2,rate*sec,rate);out=ctx.createGain();out.connect(ctx.destination);const wave=a=>ctx.createPeriodicWave(new Float32Array(a.length),new Float32Array(a));waves=[wave([0,1]),wave([0,1]),wave([0,1]),wave([0,1])];
  const c0=ctx,real=ctx.resume;Object.defineProperty(c0,'resume',{value:()=>{}});start(0);clearInterval(run.timer);const off=run.t0;const T=tick();run.now=()=>sec;feed();const ev=run.pl.ev.slice(),r=run;run=null;const b=await c0.startRendering();const l=b.getChannelData(0),r2=b.getChannelData(1),mono=l.map((y,k)=>y+r2[k]);cancelAnimationFrame(r.frame);
  let top=0;for(const y of mono)top=Math.max(top,Math.abs(y));ok(top>.05&&top<.3*Math.max(2,lanes(p)),p.id+' largest sample '+top.toFixed(2)+': a click?'); // until 2026-12-28 every note began with a burst of 1
  for(const [t,d,m,v] of ev){const i=Math.round((off+t*T+.03)*rate),j=Math.round((off+(t+d)*T-.03)*rate);if(j>rate*(sec-.1)||j-i<rate*.12)continue;const f=440*2**((m-69)/12),x=mono,s=strength(x,rate,f,i,j);
   const other=ev.filter(e=>e[0]<t+d&&e[0]+e[1]>t).map(e=>e[2]);let wrong=0;for(const z of [m-5,m+6])if(!other.some(o=>Math.abs(o-z)<2))wrong=Math.max(wrong,strength(x,rate,440*2**((z-69)/12),i,j));heard++;LEAST=Math.min(LEAST,s);if(!(s>.03&&s>3*wrong)){weak++;if(weak<4)LOG.push(p.id+' weak: note '+m+' voice '+v+' at '+t+' '+s.toFixed(3)+' against '+wrong.toFixed(3))}}}
 ok(heard>20*ITEMS.length*.4,'heard only '+heard);ok(weak==0,weak+' of '+heard+' notes not heard');LOG.push('listened to '+heard+' notes, the weakest '+LEAST.toFixed(3));ctx=null;run=null;mode='show';
 // the blind test: a full game, always choosing the right one, then always the wrong one
 pick(ITEMS[0].id);for(const right of [1,0]){deal();for(let i=0;i<GAME.length;i++){ok($('#fa').disabled,'may judge before listening');$('#ga').click();ok(run&&run.game,'game sound');ok(P==ITEMS[0],'the game changed the song');$('#gb').click();ok(!$('#fa').disabled,'may not judge');const a=!G.flip==!!right;$(a?'#fa':'#fb').click();ok(!run,'still sounding');const t=$('#verdict').textContent;ok(/thinks so, too/.test(t)==!!right,'verdict '+t);
   const g=GAME[G.o[i]];for(const [k,b] of [[0,'#ga'],[1,'#gb'],[0,'#ga']]){$(b).click();ok(run&&run.game&&run.p2===g&&$('#fa').disabled&&$('#fb').disabled&&$('#verdict').textContent==t,'after the verdict the same two again '+i);const own=(k==0)!=G.flip;ok(run&&run.pl.ev.length>0&&G.o[G.i]==G.o[i]&&own==(k==0?!G.flip:G.flip),'the right one of the two '+i)}stop();ok(t.includes('“'+g.t[1]+'”')&&t.includes('“'+g.t[2]+'”'),'names '+t);if(i==GAME.length-1)ok(t.includes(` ${right?GAME.length:0} times out of ${GAME.length}`),'count '+t);else $('#gnext').click()}}
 for(const g of GAME)for(const k of 'abx'){ok(g[k].length%3==0&&g[k].length>30,'game notes');for(let i=0;i<g[k].length;i+=3)ok(g[k][i]>=0&&g[k][i]+g[k][i+1]<=g.e+1&&g[k][i+2]>40&&g[k][i+2]<90,'game note out of place '+g.t+k+[g[k][i],g[k][i+1],g[k][i+2],g.e])}
 // notes drawn by the library
 $('#notes').click();await new Promise(r=>setTimeout(r,1500));ok(window.ABCJS,'no library');for(const p of ITEMS){pick(p.id);const s=$('#sheet svg');ok(s&&s.querySelectorAll('.abcjs-note').length>=p.v.reduce((n,v)=>n+v.n.length/3,0),p.id+' sheet '+(s?s.querySelectorAll('.abcjs-note').length:'none'));if(s){const v=s.viewBox.baseVal.width,w=$('#sheet').clientWidth;ok(v>w*.8,p.id+' notes too big: '+Math.round(v)+' drawn in '+w);const n=s.querySelectorAll('.abcjs-staff').length/lanes(p),bars=p.e/bar(p);ok(n<=Math.ceil(bars)/(w<560?1:2)+2,p.id+' '+n+' lines for '+bars+' bars');ok(P.abc.includes('T:'+p.t.join(' + ')),'title')}}
 // rubbish in the address
 location.hash='#nothing-such';await new Promise(r=>setTimeout(r,50));ok(P,'lost the song');
}catch(e){BAD++;LOG.push('STOPPED '+e.stack)}
const o=document.createElement('pre');o.id='LOG';o.textContent=LOG.join('\n')+'\n'+N+' checks, '+(BAD?BAD+' BAD':'ALL GOOD')+'\nEND';document.body.replaceChildren(o);HOLD.contentDocument.close()})();
'''


def go(w):
    d = tmp(); lib = open(H + 'abcjs-basic-min.js', encoding='utf-8').read()
    # look.sh carries only one file into the container: the library goes into the page
    js = JS.replace('FLEETS', os.environ.get('FLEETS', '1'))
    s = open(os.environ.get('PAGE', H + 'index.html'), encoding='utf-8').read().replace('</main>', '</main><script>' + lib.replace('</script', '<\\/script') + '</script>', 1).replace('</body>', '<script>' + js + '</script></body>')
    open(d + '/t.html', 'w', encoding='utf-8').write(s); r = real(d + '/t.html', w, 900); shutil.rmtree(d); return r


if __name__ == '__main__':
    bad = False; W = (1280, 380)
    with ThreadPoolExecutor(2) as ex: pages = list(ex.map(go, W))
    for w, out in zip(W, pages):
        m = re.search(r'<pre id="LOG">(.*?)</pre>', out, re.S); t = html.unescape(m[1]) if m else 'no answer: ' + out[-300:]
        print('--', w, 'wide'); print(t); bad |= not t.endswith('ALL GOOD\nEND')
    sys.exit(bad)
