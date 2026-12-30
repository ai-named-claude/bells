// Times are in 48ths of a quarter note, pitches are MIDI numbers.
const $=q=>document.querySelector(q),U=48,NS='http://www.w3.org/2000/svg',FLAT=['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','Cb'],SHARP=['C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B'];
let P=null,mode='show',speed=1,shift=0,chordsOn=false,ctx=null,out=null,run=null,rows=[],marks=[],waves=null;
const el=(n,a={},t)=>{const e=document.createElementNS(NS,n);for(const k in a)e.setAttribute(k,a[k]);if(t!=null)e.textContent=t;return e};
const bar=p=>4*U*p.m[0]/p.m[1];
const lanes=p=>p.k=='pair'?p.v.length:p.n;
// every note of voice v that is seen in one turn: [on, dur, pitch, word]. A round is drawn as a circle: what runs over the end goes on at the beginning
function voice(p,v){const s=p.k=='pair'?p.v[v]:p.v[0],w=new Map(s.w),o=[];for(let i=0;i<s.n.length;i+=3){let t=s.n[i],d=s.n[i+1];const x=w.get(t)||'';
 if(p.k=='pair'){o.push([t,d,s.n[i+2],x,t]);continue}
 let q=(t+v*p.lag)%p.e;if(q+d>p.e){o.push([q,p.e-q,s.n[i+2],x,t],[0,d-(p.e-q),s.n[i+2],'',t])}else o.push([q,d,s.n[i+2],x,t])}return o}
const name=(p,v)=>p.k=='pair'?p.t[v]:p.n==2?['First voice','Second voice'][v]:['First','Second','Third','Fourth','Fifth','Sixth'][v]+' voice';

// ---- the picture
const pen=document.createElement('canvas').getContext('2d');
function draw(){const p=P,box=$('#roll');box.replaceChildren();rows=[];marks=[];const W=Math.max(280,box.clientWidth-20),small=W<560,B=bar(p),len0=B/U;
 const fs=small?13:15,lh=fs+2;pen.font=fs+'px Optima,Candara,"Noto Sans",Ubuntu,"DejaVu Sans",sans-serif';
 const all=[];for(let v=0;v<lanes(p);v++)all.push(voice(p,v));const ps=all.flat().map(n=>n[2]),lo=Math.min(...ps),hi=Math.max(...ps),h=small?7:8;
 // how the words lie when a line holds that many bars: each goes under its note, or a little to the right, or down to a second line
 // a last piece that is shorter than a bar (where a song begins before the first bar line) goes at the end of the line before
 const lines=per=>{const len=per*B,rest=p.e%len;return Math.max(1,rest&&rest<B?Math.floor(p.e/len):Math.ceil(p.e/len))},line=(per,r)=>{const len=per*B,a=r*len,b=r==lines(per)-1?p.e:a+len;return {a,b,px:W/Math.max(len,b-a)}};
 const lay=(per,r)=>{const {a,b,px}=line(per,r);let slip=0;const said=all.map((ns,v)=>{if(p.k!='pair'&&v)return {o:[],n:0};const free=[-9,-9],o=[];let n=0;
   ns.forEach(([t,,,w])=>{if(!w||t<a||t>=b)return;const x0=(t-a)*px,ww=pen.measureText(w).width+(small?3:4);let k=0,x=x0;if(free[0]>x0+2){k=free[1]<=free[0]?1:0;x=Math.max(x0,free[k])}const z=Math.max(0,Math.min(x,W-ww+3));slip=Math.max(slip,x-x0,z<free[k]?99:0);free[k]=z+ww;n=Math.max(n,k+1);o.push([z,k,w])});return {o,n}});return {said,slip}};
 const cand=(small?[4,2,1]:[8,4,2,1]).filter(k=>k*len0>=3&&(small?k*len0<=8.5:k*len0<=16.5)),fits=k=>{for(let r=0;r<lines(k);r++)if(lay(k,r).slip>(small?9:12))return false;return true},per=cand.find(fits)||cand[cand.length-1]||1,n=lines(per);
 for(let r=0;r<n;r++){const {a,b,px}=line(per,r),{said}=lay(per,r);
  const top=20,up=said[0].n*lh+4,y0=top+up,low=y0+(hi-lo+1)*h,under=said.map((x,v)=>said.slice(1,v).reduce((n,q)=>n+q.n*lh+(q.n?3:0),0)),dn=p.k=='pair'?said.slice(1).reduce((n,q)=>n+q.n*lh+(q.n?3:0),0)+3:4,mk=p.r.some(([t])=>t>=a&&t<b)?11:0,H=low+mk+dn+4,y=m=>y0+(hi-m)*h;
  const d=document.createElement('div');d.className='row';const s=el('svg',{viewBox:`0 0 ${W} ${H}`,height:H,role:'img','aria-label':`Bars ${r*per+1} to ${Math.ceil(b/B)}`});d.append(s);box.append(d);
  for(let t=p.p%B;t<=b;t+=B)if(t>=a&&t<=b)s.append(el('line',{x1:Math.min(W-1,(t-a)*px),x2:Math.min(W-1,(t-a)*px),y1:y0-1,y2:low+1,stroke:'var(--line)','stroke-width':1.5}));
  p.c.forEach(([t,c])=>{if(t>=a&&t<b)s.append(el('text',{x:(t-a)*px+1,y:14,class:'chord'},chord(c)))});
  p.r.forEach(([t])=>{if(t>=a&&t<b)s.append(el('path',{d:`M${Math.max(0,(t-a)*px-1)} ${low+mk-1}l4 -7 4 7z`,fill:'var(--rough)'}))});
  all.forEach((ns,v)=>{const g=el('g',{'data-v':v});s.append(g);
   ns.forEach(([t,dur,m])=>{const x=Math.max(t,a),e=Math.min(t+dur,b);if(e<=x)return;
    // where an earlier voice holds the same pitch, this one is drawn as a thin line inside it
    const cut=new Set([x,e]);const same=[];for(let u=0;u<v;u++)all[u].forEach(q=>{if(q[2]==m&&q[0]<e&&q[0]+q[1]>x){same.push(q);cut.add(Math.max(x,q[0]));cut.add(Math.min(e,q[0]+q[1]))}});const c=[...cut].sort((i,j)=>i-j);
    for(let i=0;i+1<c.length;i++){const f=c[i],z=c[i+1],thin=same.some(q=>q[0]<=f&&q[0]+q[1]>=z),x0=(f-a)*px+(f==x?.75:0),x1=(z-a)*px-(z==e?.75:0);
     const q=el('rect',{x:x0,width:Math.max(1,x1-x0),y:y(m)+(thin?h*.32:.5),height:thin?h*.36:h-1,rx:thin?0:c.length>2?1:3,fill:`var(--v${v%4})`});g.append(q);marks.push({v,t:x,e,q})}});
   said[v].o.forEach(([x,k,w])=>g.append(el('text',{x,y:v?low+mk+under[v]+lh*(k+1)-1:top+lh*(k+1)-1,fill:`var(--v${v})`},w)))});
  const pl=el('line',{y1:top-2,y2:H-2,stroke:'var(--now)','stroke-width':2,visibility:'hidden'});s.append(pl);rows.push({a,b,px,pl,s});
  s.addEventListener('click',ev=>{const r=s.getBoundingClientRect(),t=a+(ev.clientX-r.left)/r.width*W/px;seek(Math.max(0,Math.min(t,p.e-1)))})}
 paint(null)}
const chord=c=>{const m=c.match(/^([A-G][b#]?)(.*)$/),i=FLAT.indexOf(m[1])>=0?FLAT.indexOf(m[1]):SHARP.indexOf(m[1]),k=(P.ton+shift+120)%12,fl=(P.mi?[2,7,0,5,10,3]:[5,10,3,8,1]).includes(k);return ((fl?FLAT:SHARP)[(i+shift+120)%12]+m[2]).replace('b','♭').replace('#','♯')};
// light up what sounds; sing = set of voices singing now, or null when silent
function paint(t,sing,at){rows.forEach(r=>{const on=t!=null&&t>=r.a&&t<r.b;r.pl.setAttribute('visibility',on?'visible':'hidden');if(on){const x=(t-r.a)*r.px;r.pl.setAttribute('x1',x);r.pl.setAttribute('x2',x)}});
 marks.forEach(m=>{m.q.classList.toggle('hit',at?at.some(([v,x])=>v==m.v&&x>=m.t&&x<m.e):!!sing&&sing.has(m.v)&&t>=m.t&&t<m.e)});
 document.querySelectorAll('#roll g').forEach(g=>g.classList.toggle('off',sing?!sing.has(+g.dataset.v):mode!='show'&&mode!='all'&&mode!='many'&&+g.dataset.v!=+mode))}

// ---- the plan: turns in which some voices sing. A round lets one voice after the other come in, and each sings the song twice
function plan(p,md){const E=p.e,ev=[];const put=(v,at,from,to)=>{const s=p.k=='pair'?p.v[v]:p.v[0];for(let i=0;i<s.n.length;i+=3)if(s.n[i]>=from&&s.n[i]<to)ev.push([at+s.n[i],s.n[i+1],s.n[i+2],v])};
 const spans=[];let len=0;
 if(md=='many'){const [n,lag,own,off,cyc]=p.f,s=p.v[1].n,full=2*cyc;put(0,0,0,E);put(0,cyc,0,E);const ends=[];
  // voice 1 is the first singer of the second song, voice 2 the next ...; each sings it as often as fits into two turns of the first song
  for(let v=1;v<=n;v++){const at=(v-1)*lag,k=Math.floor((full-at)/own);for(let j=0;j<k;j++)for(let i=0;i<s.length;i+=3)if(s[i]<off+own)ev.push([at+j*own+s[i],s[i+1],s[i+2],v]);ends.push([at+off,at+off+k*own,v])}
  const cut=[...new Set([0,full+off,...ends.flatMap(x=>[x[0],x[1]])])].sort((a,b)=>a-b);for(let i=0;i+1<cut.length;i++)spans.push([cut[i],cut[i+1],new Set([0,...ends.filter(x=>x[0]<=cut[i]&&cut[i]<x[1]).map(x=>x[2])])]);len=full+off}
 else if(p.k=='pair'){const every=p.v.map((_,v)=>v),turns=md=='show'?[...every.map(v=>[v]),every]:md=='all'?[every]:[[+md]];turns.forEach((vs,k)=>{vs.forEach(v=>put(v,k*E,0,E));spans.push([k*E,(k+1)*E,new Set(vs)])});len=turns.length*E}
 else{const n=md=='0'?1:p.n;for(let v=0;v<n;v++)for(let k=0;k<2;k++)put(v,v*p.lag+k*E,0,E);len=(n-1)*p.lag+2*E;const cut=[...new Set(Array.from({length:n},(_,v)=>[v*p.lag,v*p.lag+2*E]).flat())].sort((a,b)=>a-b);
  for(let i=0;i+1<cut.length;i++)spans.push([cut[i],cut[i+1],new Set(Array.from({length:n},(_,v)=>v).filter(v=>v*p.lag<=cut[i]&&cut[i]<v*p.lag+2*E))])}
 ev.sort((a,b)=>a[0]-b[0]);return {ev,spans,len}}
const tick=()=>run&&run.tick||60/(P.q*speed)/U;               // seconds in a step
function sound(){if(!ctx){const A=window.AudioContext||window.webkitAudioContext;if(!A)return false;ctx=new A();out=ctx.createDynamicsCompressor();out.connect(ctx.destination);
  const wave=a=>ctx.createPeriodicWave(new Float32Array(a.length),new Float32Array(a));waves=[wave([0,1,.32,.12,.05,.02]),wave([0,1,.05,.42,.03,.2,.02,.08]),wave([0,1,.6,.3,.2,.1,.05]),wave([0,1,.1,.2,.02,.05])]}
 ctx.resume&&ctx.resume();return true}
const LEVEL=[.2,.17,.13,.16];
function tone(at,dur,m,v,quiet){const o=ctx.createOscillator(),g=ctx.createGain(),pan=ctx.createStereoPanner?ctx.createStereoPanner():null,f=440*2**((m+run.sh-69)/12),L=(quiet||LEVEL[v%4])/(run.n>2?1.25:1);
 if(v<4)o.setPeriodicWave(waves[v%4]);else o.type='triangle';o.frequency.value=f;g.gain.value=0;g.gain.setValueAtTime(0,at);g.gain.linearRampToValueAtTime(L,at+.02);
 if(v>=9){g.gain.exponentialRampToValueAtTime(.001,at+Math.max(.3,dur))}else{g.gain.linearRampToValueAtTime(L*.75,at+Math.min(.18,dur*.5));g.gain.setValueAtTime(L*.75,at+Math.max(.03,dur-.05));g.gain.linearRampToValueAtTime(0,at+dur+.02)}
 o.connect(g);if(pan){pan.pan.value=v>=9?0:run.n==2?[-.55,.55][v]:run.n==3?[-.6,.6,0][v]:-.7+1.4*v/Math.max(1,run.n-1);g.connect(pan);pan.connect(out)}else g.connect(out);
 // the tone starts a little before its time, so the volume must be 0 from the outset (a new gain stands at 1: that was a click before every note until 2026-12-28)
 // every tone begins on a whole wave counted from the same zero: otherwise two voices that meet on one note can cancel each other
 const w=Math.floor(at*f)/f;o.start(w<ctx.currentTime?w+1/f:w);o.stop(at+dur+(v>=9?.4:.06));run.src.add(o);o.onended=()=>run&&run.src.delete(o)}
function triad(c){const m=c.match(/^([A-G][b#]?)(m?)(7?)$/),r=(FLAT.indexOf(m[1])>=0?FLAT.indexOf(m[1]):SHARP.indexOf(m[1])),q=[0,m[2]?3:4,7].concat(m[3]?[10]:[]);const b=48+r-(r>7?12:0);return [b-0,...q.map(x=>{let y=b+x;while(y<55)y+=12;return y})]}
function start(from=0){stop();const loud=sound(),pl=plan(P,mode);run={pl,i:0,t0:0,from,src:new Set(),loud,chi:0,n:mode=='many'?P.f[0]+1:lanes(P),sh:shift,md:mode};run.now=loud?()=>ctx.currentTime:()=>performance.now()/1000;run.t0=run.now()+.15-from*tick();run.i=pl.ev.findIndex(e=>e[0]>=from);if(run.i<0)run.i=pl.ev.length;
 run.ch=[];const E=P.e;for(const [a,b,vs] of pl.spans){for(let base=Math.floor(a/E)*E;base<b;base+=E)P.c.forEach(([t,c],i)=>{const e=i+1<P.c.length?P.c[i+1][0]:E,x=base+t;if(x>=a&&x<b&&x>=from)run.ch.push([x,e-t,c])})}run.ch.sort((a,b)=>a[0]-b[0]);
 run.timer=setInterval(feed,50);feed();$('#play').textContent='Stop';run.frame=requestAnimationFrame(move)}
function feed(){if(!run||!run.loud)return;const T=tick(),until=run.now()+(document.hidden?2.6:.3);const ev=run.pl.ev;while(run.i<ev.length&&run.t0+ev[run.i][0]*T<until){const [t,d,m,v]=ev[run.i++];tone(Math.max(ctx.currentTime,run.t0+t*T),Math.max(.06,d*T*.97),m,v)}
 while(run.chi<run.ch.length&&run.t0+run.ch[run.chi][0]*T<until){const [t,d,c]=run.ch[run.chi++];if(chordsOn)triad(c).forEach((m,i)=>tone(Math.max(ctx.currentTime,run.t0+t*T)+i*.012,Math.min(2.2,d*T),m,9+i,.05))}}
document.addEventListener('visibilitychange',feed); // in a tab at the back the timers may run once a second only: plan further ahead at once
function move(){if(!run)return;if(run.game){if((run.now()-run.t0)/tick()>=run.pl.len)stop();else run.frame=requestAnimationFrame(move);return}const t=(run.now()-run.t0)/tick();if(t>=run.pl.len){stop();return}const s=run.pl.spans.find(s=>t>=s[0]&&t<s[1]);if(s&&t>=0){if(mode=='many'){const [,lag,own,off,cyc]=P.f;paint(t%cyc,new Set([0,1]),[...s[2]].map(v=>v?[1,(t-off-(v-1)*lag)%own+off]:[0,t%cyc]))}else paint(((t%P.e)+P.e)%P.e,s[2]);say(s[2])}run.frame=requestAnimationFrame(move)}
function say(vs){let t;if(mode=='many')t=vs.size==1?P.t[0]+'.':`${P.t[0]}, and ${['','one voice','two voices','three voices','four voices','five voices'][vs.size-1]} of ${P.t[1]}.`;else if(P.k=='pair')t=vs.size==3?'Now all three.':vs.size==2?'Now both.':P.t[[...vs][0]]+(mode=='show'?', alone.':'.');else t=vs.size==1?'One voice.':['','','Two','Three','Four','Five','Six'][vs.size]+' voices.';const e=$('#say');if(e.textContent!=t)e.textContent=t}
function stop(){if(run){clearInterval(run.timer);cancelAnimationFrame(run.frame);run.src.forEach(o=>{try{o.stop()}catch(e){}});run=null}$('#play').textContent='Play';$('#say').textContent='';paint(null)}
function seek(t){if(!live())return start(mode=='show'&&P.k=='pair'?P.v.length*P.e+t:t);const now=(run.now()-run.t0)/tick(),base=Math.floor(Math.max(0,now)/P.e)*P.e;start(base+t)}

// ---- choosing
function pick(id){const p=typeof id=='object'?together(id):ITEMS.find(x=>x.id==id)||ITEMS[0];stop();P=p;mode='show';shift=0;document.querySelectorAll('.list button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.id==p.id));
 const h=$('#name');h.replaceChildren();if(p.k=='pair')p.t.forEach((t,v)=>{if(v)h.append(v==p.t.length-1?' and ':', ');const s=document.createElement('span');s.className='c'+v;s.textContent=t;h.append(s)});else h.append(p.t[0]);
 if(p.a)$('#about').innerHTML=p.a;else aboutPair(id);const w=$('#who');w.replaceChildren();const bt=(m,t)=>{const b=document.createElement('button');b.textContent=t;b.dataset.m=m;b.onclick=()=>{mode=m;press();if(live())start(0);else paint(null)};w.append(b)};
 if(p.k=='pair'){const three=p.v.length>2;bt('show',three?'One by one, then all':'One by one, then both');['First','Second','Third'].slice(0,p.v.length).forEach((t,v)=>bt(''+v,t));bt('all',three?'All three':'Both');if(p.f)bt('many','The second as a round')}else{bt('show',p.n+' voices');bt('0','One voice')}
 press();draw();key();sheet();if(location.hash!='#'+encodeURI(p.id))try{history.replaceState(null,'','#'+encodeURI(p.id))}catch(e){/* opened as a file, or changed too often for Safari */}}
function press(){document.querySelectorAll('#who button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.m==mode));document.querySelectorAll('#pace button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.v==speed));$('#chords').setAttribute('aria-pressed',chordsOn)}
function key(){const p=P,k=chord((p.sh<0?FLAT:SHARP)[p.ton]),r=p.r.length;const start=p.k=='pair'?p.v.map(v=>v.n[2]):[p.v[0].n[2]];const nm=m=>{const x=chord((p.sh<0?FLAT:SHARP)[m%12]);return x};
 // songs with different keynotes: each gets its own
 const own=p.ks&&p.ks.map(([t,m],i)=>`${['The first song','the second','the third'][i]} is in ${nm(t)} ${m}`);
 $('#key').textContent=`${own?own.slice(0,-1).join(', ')+' and '+own[own.length-1]:p.mi?k+' minor':k+' major'}. ${p.k=='pair'?`${own?'The first':'The first song'} begins on ${nm(start[0])}, the second on ${nm(start[1])}${start.length>2?', the third on '+nm(start[2]):''}.`:`It begins on ${nm(start[0])}; each voice comes in ${count(p.lag/bar(p))} after the one before.`} `+(r?`Small red marks under the lines show where ${p.k=='pair'&&p.v.length==2?'the two':'voices'} rub in a way that hymns avoid (${r==1?'one place':r+' places'}).`:'Nowhere do the voices rub in a way that hymns avoid.')}
const count=n=>n==1?'one bar':(['','','two','three','four','five','six','seven','eight'][n]||n)+' bars';
const live=()=>run&&!run.game;
$('#play').onclick=()=>live()?stop():start(0);
// the same as a click into the notes, for the keyboard: from bar to bar; when it is silent, from the first bar on
const step=d=>{const B=bar(P),n=Math.ceil(P.e/B),t=live()?Math.max(0,(run.now()-run.t0+.16)/tick())%P.e:-B,k=d>0?Math.floor(t/B+1e-6)+1:Math.ceil(t/B-.35)-1;seek(Math.max(0,Math.min(n-1,k))*B)};$('#bback').onclick=()=>step(-1);$('#bon').onclick=()=>step(1);
document.querySelectorAll('#pace button').forEach(b=>b.onclick=()=>{const was=live()?(run.now()-run.t0)/tick():null;speed=+b.dataset.v;press();if(was!=null)start(Math.max(0,was))});
const turn=d=>{if(Math.abs(shift+d)>7)return;const was=live()?(run.now()-run.t0)/tick():null;shift+=d;draw();key();sheet();if(was!=null)start(Math.max(0,was))};$('#up').onclick=()=>turn(1);$('#down').onclick=()=>turn(-1);
$('#chords').onclick=()=>{chordsOn=!chordsOn;press()};
let lib=null;$('#notes').onclick=()=>{const b=$('#notes'),on=b.getAttribute('aria-pressed')!='true';b.setAttribute('aria-pressed',on);sheet()};
function sheet(){const on=$('#notes').getAttribute('aria-pressed')=='true',s=$('#sheet'),w=$('#roll').clientWidth;$('#abc').hidden=!on;if(!on){s.replaceChildren();return}$('#abc pre').textContent=P.abc;
 const go=()=>{try{ABCJS.renderAbc(s,P.abc.replace(/^T:.*\n/m,''),{responsive:'resize',staffwidth:Math.max(300,Math.min(900,w-20)),wrap:{minSpacing:1.5,maxSpacing:2.7,preferredMeasuresPerLine:w<560?2:4},visualTranspose:shift,add_classes:true})}catch(e){s.textContent='The notes can’t be drawn here. The text below has them all.'}};
 if(window.ABCJS)go();else if(!lib){lib=document.createElement('script');lib.src='abcjs-basic-min.js';lib.onload=go;lib.onerror=()=>{s.textContent='The notes can’t be drawn here. The text below has them all.'};document.head.append(lib)}else lib.addEventListener('load',go)}
for(const p of ITEMS){const b=document.createElement('button');b.dataset.id=p.id;if(p.k=='pair')b.innerHTML=p.t.map((_,v)=>`<span class="c${v}"></span>`).join(' + ')+'<small></small>';else b.innerHTML='<span></span><small></small>';const s=b.querySelectorAll('span');p.t.forEach((t,i)=>s[i].textContent=t);b.querySelector('small').textContent=p.s;b.onclick=()=>{pick(p.id);if(innerWidth<641)$('#player').scrollIntoView({behavior:'smooth'})};$(p.k=='pair'?'#pairs':'#rounds').append(b)}
let wide=innerWidth;addEventListener('resize',()=>{if(innerWidth!=wide){wide=innerWidth;draw();sheet()}});
addEventListener('hashchange',()=>{const id=location.hash.slice(1);if(id.startsWith('with=')){if(P&&id!=encodeURI(P.id))byName(id);return}if(P&&id!=P.id&&ITEMS.some(p=>p.id==id))pick(id)});
// ---- two at a time: which one belongs together?
let G=null;
function deal(){const o=GAME.map((_,i)=>i);for(let i=o.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[o[i],o[j]]=[o[j],o[i]]}G={o,i:0,right:0};ask()}
function ask(){stop();const g=GAME[G.o[G.i]];G.flip=Math.random()<.5;G.heard=new Set();G.told=false;$('#q').textContent=`${G.i+1} of ${GAME.length}. The same song twice, with two different partners. Which two belong together?`;$('#verdict').replaceChildren();$('#gnext').hidden=true;['ga','gb'].forEach(x=>$('#'+x).hidden=false);['fa','fb'].forEach(x=>{$('#'+x).hidden=false;$('#'+x).disabled=true})}
function hear(k){const g=GAME[G.o[G.i]],good=(k==0)!=G.flip;stop();const keep=[P,mode,shift,chordsOn];P={k:'pair',t:g.t,m:g.m,p:g.p,e:g.e,q:g.q,n:2,c:[],r:[],v:[{n:g.a,w:[]},{n:good?g.b:g.x,w:[]}]};mode='all';shift=0;chordsOn=false;const T=tick();start(0);[P,mode,shift,chordsOn]=keep;run.game=true;run.tick=T;run.p2=g;G.heard.add(k);$('#play').textContent='Play';if(G.heard.size==2&&!G.told)['fa','fb'].forEach(x=>$('#'+x).disabled=false)}
function judge(k){stop();const g=GAME[G.o[G.i]],good=(k==0)!=G.flip;G.right+=good;const v=$('#verdict');v.textContent=`${good?'The program thinks so, too.':'The program had chosen the other one.'} The song was “${g.t[0]}”. ${G.flip?'B':'A'} had the partner it found, “${g.t[1]}”; ${G.flip?'A':'B'} had one drawn by chance, “${g.t[2]}”.`;
 ['fa','fb'].forEach(x=>$('#'+x).disabled=true);G.told=true;/* the same two can be heard again until the next question */const b=$('#gnext');b.hidden=false;if(G.i+1==GAME.length){v.textContent+=` You and the program agreed ${G.right} times out of ${GAME.length}. Somebody who guesses gets ${GAME.length/2} on average.`;b.textContent='Again';b.onclick=deal}else{b.textContent='Next';b.onclick=()=>{G.i++;ask()}}}
if($('#game')){$('#ga').onclick=()=>hear(0);$('#gb').onclick=()=>hear(1);$('#fa').onclick=()=>judge(0);$('#fb').onclick=()=>judge(1);deal()}
$('#openmore').onclick=()=>more().then(()=>{const i=MORE.songs.findIndex(s=>s.u=='Frère Jacques (chanson)');partners(i<0?0:i)},()=>{$('#openmore').textContent='The songs can’t be loaded here'});
const first=location.hash.slice(1);pick(ITEMS.some(p=>p.id==first)?first:ITEMS[0].id);if(first.startsWith('with='))byName(first);
