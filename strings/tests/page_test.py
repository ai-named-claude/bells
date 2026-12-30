"""page_test.py : works the finished page in the headless browser as a visitor would, wide and on a phone, and with garbage."""
import html, os, re, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; sys.path.insert(0, H)
from browser import dom, tmp
TOOLS = open(H+'tests/tools.js', encoding='utf-8').read().replace("'use strict';", '')
HEAD = r'''const LOG=[];let BAD=0,N=0;const ok=(c,t)=>{N++;if(!c){BAD++;LOG.push('BAD '+t)}},say=t=>LOG.push(t);addEventListener('error',e=>{BAD++;LOG.push('ERROR '+e.message+' '+e.lineno)});'''
BODY = r'''
const run=(n=99999)=>{for(let i=0;i<n&&(job||anim);i++)hurry()};
const all=()=>{for(let i=0;i<60&&!over;i++)$('#next').click();run()};
const WANT={osage:[24,30],stars:[38,42],ribs:[60,76],dogs:[10,20],spear:[10,16],mouse:[0,0]};
const ev=(t,q)=>{const r=$('#c').getBoundingClientRect(),x=r.left+W/2+view.k*(q[0]-view.cx),y=r.top+Hi/2-view.k*(q[1]-view.cy);$('#c').dispatchEvent(new PointerEvent(t,{clientX:x,clientY:y,bubbles:true,pointerId:1}))};
const dragTo=(f,to,via=[])=>{const g=fig.pegs[f],a=[g.x,g.y];ev('pointerdown',a);let c=a;for(const b of[...via,to]){for(let i=1;i<=12;i++)ev('pointermove',[c[0]+(b[0]-c[0])*i/12,c[1]+(b[1]-c[1])*i/12]);c=b}ev('pointerup',to)};
const tap=f=>{const g=fig.pegs[f];ev('pointerdown',[g.x,g.y]);ev('pointerup',[g.x,g.y])};
const settle=()=>{then=0;for(let i=0;i<60;i++)ease(59)};
const button=t=>[...document.querySelectorAll('#hand button')].find(b=>b.textContent==t);
try{
 PART
}catch(e){BAD++;LOG.push('STOPPED '+e.stack)}
const o=document.createElement('pre');o.id='LOG';o.textContent=LOG.join('\n')+'\n'+N+' checks, '+(BAD?BAD+' BAD':'ALL GOOD')+'\nEND';document.body.replaceChildren(o);'''
FIG = r'''const k=KEY;choose(k);ok($('#name').textContent==FIGURES[k].name,'name');all();const c=fig.crossings().length;ok(over,'not finished');ok(c>=WANT[k][0]&&c<=WANT[k][1],k+' crossings '+c);ok(alexander(fig).plain||c<3,k+' no plain loop');say(k+' '+c+' crossings');
 ok($('#pic a').href.includes('/page/n'+FIGURES[k].leaf+'/'),'link');ok($('#next').disabled,'next is still on');ok(document.documentElement.scrollWidth<=innerWidth,'page wider than the screen '+document.documentElement.scrollWidth);
 $('#back').click();ok(!over&&step==steps.length-1&&phase=='before','back '+step);$('#back').click();ok(step==steps.length-2,'back twice');$('#next').click();run();ok(!over&&phase=='after','one on');$('#next').click();run();ok(over&&fig.crossings().length==c,'again '+fig.crossings().length+' '+c);
 const mid=steps.length>>1;document.querySelectorAll('#steps button')[mid].click();ok(step==mid&&going,'jump');run(1);$('#play').click();ok(!going,'pause');
 choose(k);document.querySelectorAll('#steps button')[mid].click();for(let i=0;i<400&&(rush>=0);i++)tick(then+16);ok(step==mid&&going,'jump ahead '+step);all();ok(over&&fig.crossings().length==c,'after the jump '+fig.crossings().length);
 choose(k);ok(!fig.p.length&&$('#lap').disabled,'nothing to let go of before the string is there');$('#next').click();run();ok(fig.p.length>0&&step==0&&!$('#lap').disabled,'the first movement done: can let go '+$('#lap').disabled);
 if(!FIGURES[k].trick){choose(k);all();$('#lap').click();run();ok(/plain loop again/.test($('#hand').textContent),k+' let go: '+$('#hand').textContent);$('#back').click();ok(fig.crossings().length==c,'undo of letting go')}
 choose(k);$('#make').click();run();ok(fig.crossings().length==c,'from the box '+fig.crossings().length);ok(/^Made/.test($('#hand').textContent),'said '+$('#hand').textContent);
 if(k=='mouse'){$('#wrong').click();run();ok(/Caught/.test($('#hand').textContent)&&fig.crossings().length>9,'wrong twist '+fig.crossings().length)}
 // played by the clock, as a visitor sees it
 choose(k);let t=then,frames=0;pace=2.6;while(!over&&frames<9000){t+=16;tick(t);frames++}ok(over,'by the clock '+step);ok(fig.crossings().length==c,'by the clock '+fig.crossings().length+' '+c);say('played in '+(frames*16/1000).toFixed(0)+' s at the fast pace')'''
OWN = r'''$('#cup').click();run();ok(fig.crossings().length==7&&/^Made/.test($('#hand').textContent)&&$('#name').textContent=='The Cup and Saucer'&&$('#box').value.split('\n').length==10,'cup and saucer '+fig.crossings().length+' '+$('#hand').textContent);choose('own');settle();ok(free&&fig.crossings().length==2,'opening A');ok(location.hash=='#own','hash');
 // Osage Diamonds, second to fourth movement, by dragging with both hands
 $('#both').click();ok(both,'both');tap('L1');ok(pick=='L1'&&/one loop/.test($('#hand').textContent),'picked '+$('#hand').textContent);button('Let go').click();run();ok(!fig.loops('L1').length&&!fig.loops('R1').length,'thumbs dropped');
 const far=(f,s)=>{const a=fig.place(f,s,1.2),p=fig.p;return mix(p[a.i],p[(a.i+1)%p.length],a.s)};
 dragTo('L1',far('L5','f'));run();ok(fig.loops('L1').length==1&&fig.loops('R1').length==1,'thumbs fetched');ok(last&&last.cross.length==3,'met '+(last&&last.cross.length));ok(document.querySelectorAll('.chip').length==3,'chips');
 const w0=winding(fig),x0=JSON.stringify(fig.crossings().map(c=>c.over)),n0=undo.length;document.querySelectorAll('.chip')[0].click();run();ok(last.cross[0]&&!last.cross[1],'chip');ok(undo.length==n0,'undo grew '+undo.length+' '+n0);ok(alexander(fig).plain,'plain');
 document.querySelectorAll('.chip')[0].click();run();const same=new Figure();for(const s of[...OPEN_A,'drop 1','1 takes 5f'])doStep(same,s);ok(winding(fig)==winding(same)&&fig.crossings().length==same.crossings().length,'not what the book’s words give: '+winding(fig)+' | '+winding(same)+' '+fig.crossings().length+' '+same.crossings().length);
 while(undo.length>0)$('#back').click();ok(fig.crossings().length==2,'undone');ok($('#back').disabled,'undo still on');
 // two loops on a finger, one lifted over the other
 dragTo('L1',far('L2','n'));run();ok(fig.loops('L1').length==2,'two loops');tap('L1');ok(button('Lift the lower loop over'),'no lifting '+$('#hand').textContent);button('Lift the lower loop over').click();run();ok(fig.loops('L1').length==1&&fig.loops('R1').length==1,'lifted');ok(alexander(fig).plain,'plain 2');
 // into nothing, and onto its own string
 const n=undo.length;dragTo('L3',[0,3.9]);ok(undo.length==n,'fetched nothing');
 // a link: every figure goes into an address and comes back the same
 for(const k in FIGURES){choose(k);const L=written();history.replaceState(null,'',toLink(L));ok(JSON.stringify(fromLink(location.hash))==JSON.stringify(L),'link '+k);if(k=='spear'){visit();run();ok(fig.crossings().length>=10&&/^Made/.test($('#hand').textContent),'visited '+$('#hand').textContent)}}
 history.replaceState(null,'','#made=%E0%A4;loop;<b>x</b>');visit();run();ok(/line 1/.test($('#hand').textContent)&&!$('#said b'),'bad link '+$('#said').textContent);
 // from inside a figure, and back
 choose('stars');for(let i=0;i<5;i++)$('#next').click();run();const s=step;dragTo('L4',far('L2','n'));run();ok(free,'took over');ok(button('Back to the figure'),'no way back');button('Back to the figure').click();ok(!free&&step==s,'back at '+step+' '+s);all();ok(fig.crossings().length==40,'stars after a visit '+fig.crossings().length)'''
GARBAGE = r'''let q=SEED;const rnd=n=>(q=(q*48271)%2147483647)%n,F=['L1','L2','L3','L4','L5','R1','R2','R3','R4','R5'];let done=0,stopped=0,slow=0;both=false;choose('own');settle();
 // random dragging, tapping, lifting: nothing may break, the string stays a plain loop
 for(let i=0;i<MANY;i++){if(!(i%25)){choose('own')}const f=F[rnd(10)],r=rnd(10),t=performance.now();both=!rnd(3);if(r<7){const p=fig.p[rnd(fig.p.length)];dragTo(f,[p[0],p[1]],rnd(3)?[]:[[rnd(9)-4,rnd(5)-2]]);if(job){run();done++;const c=document.querySelectorAll('.chip');if(c.length&&!rnd(2)){c[rnd(c.length)].click();run()}}else stopped++}else if(r==7){tap(f);const b=button('Let go');if(b){b.click();run()}}else if(r==8){tap(f);const b=button('Lift the lower loop over');if(b){b.click();run()}}else $('#back').click();
  slow=Math.max(slow,performance.now()-t);const a=alexander(fig);ok(a.plain,'after '+i+': no plain loop, '+a.crossings+' crossings');ok(fig.p.every(x=>x.every(Number.isFinite)),'not a number');if(BAD>4)break}
 say('random play: '+done+' fetched, '+stopped+' not, slowest '+Math.round(slow)+' ms');
 const V=['1','2','takes','5f','5n','over','2n','2f','1f^','drop','slip','L2','R2','Lp','loop','open','stretch','spread','T','twist2','via1,1','at9','#a','mark','a','x','-','','held9','catch','hang','move','3','L','R9','6','1n_','*'];
 for(let i=0;i<60;i++){let s=rnd(2)?OPEN_A.join('\n')+'\n':'';for(let l=rnd(3);l>=0;l--){for(let k=1+rnd(5);k>0;k--)s+=V[rnd(V.length)]+' ';s+='\n'}choose('own');$('#box').value=s;$('#make').click();try{run()}catch(e){ok(false,JSON.stringify(s)+' '+e.message)}ok(!job,'still busy '+JSON.stringify(s));tick(then+16)}'''
FOUND_T = r"""const ks=Object.keys(FOUND).filter((_,i)=>i%PARTS==PART_NO);ok(document.querySelectorAll('#found button').length==Object.keys(FOUND).length,'gallery');
 for(const k of ks){choose(k,false);const F=known(k);ok($('#name').textContent==FOUND[k][0],'name');ok(!$('#pic a'),'a page of the book for a found one');ok(location.hash=='#'+k,'hash '+location.hash);all();ok(over,'not finished '+k);const c=fig.crossings().length;ok(alexander(fig).plain,k+' no plain loop');
  // the figure is the one of the small picture
  const e=ENDS[k],far=e.reduce((m,q)=>Math.max(m,Math.min(...fig.p.map((a,i)=>planar2(q[0],q[1],a,fig.p[(i+1)%fig.p.length])[0]))),0);ok(far<0.25,k+' differs from its picture by '+far.toFixed(2));
  $('#lap').click();run();ok(/plain loop again|still caught/.test($('#hand').textContent),k+' let go: '+$('#hand').textContent);$('#back').click();ok(fig.crossings().length==c,'undo of letting go');
  document.querySelectorAll('#steps button').forEach(b=>ok(!/undefined|NaN|its own (near|far) string and its own/.test(b.textContent),k+': '+b.textContent))}
 say('found: '+ks.length+' figures')"""
WILD_T = r"""const n=WILD.length;let done=0,t0=performance.now();for(let i=PART_NO;i<n&&performance.now()-t0<38000;i+=PARTS){const k='w'+(i+1);location.hash='';choose(k,false);const F=known(k);all();ok(over,'not finished '+k);ok(alexander(fig).plain,k+' no plain loop');ok(F.steps.every(s=>!/undefined|NaN/.test(s[0])),k+' words');done++}
 const seen=new Set();for(let i=0;i<n;i++){$('#wild').click();seen.add(key);ok(/^w\d+$/.test(key),key)}ok(seen.size==n,'the button showed '+seen.size+' of '+n);
 for(const h of['constructor','w0','w99999','__proto__','w1x','toString']){history.replaceState(null,'','#'+h);visit();ok(key=='osage','#'+h+' gives '+key)}history.replaceState(null,'','#w1');visit();ok(key=='w1','#w1 gives '+key);
 say('without a name: '+done+' of '+n+' played')"""
ROTH_T = r"""const ks=Object.keys(ROTH).filter((_,i)=>i%PARTS==PART_NO);ok(document.querySelectorAll('#roth button').length==Object.keys(ROTH).length,'gallery of the drawings');
 for(const q of ks){const k='roth-'+q;choose(k,false);const F=known(k);ok($('#name').textContent==ROTH[q][0],'name');ok(location.hash=='#'+k,'hash '+location.hash);ok($('#pic img')&&$('#pic img').src.startsWith('data:image/png')&&/page\/n4(39|4[0-8])\//.test($('#pic a').href),k+' picture '+($('#pic a')||{}).href);
  all();ok(over&&onSheet()==q&&/as Roth drew it/.test($('#hand').textContent),'not laid '+k+' '+$('#hand').textContent);const c=fig.crossings().length;ok(alexander(fig).plain,k+' no plain loop');
  const e=ENDS[k],far=e.reduce((m,a)=>Math.max(m,Math.min(...fig.p.map((b,i)=>planar2(a[0],a[1],b,fig.p[(i+1)%fig.p.length])[0]))),0);ok(far<0.25,k+' differs from its picture by '+far.toFixed(2));
  // on the stage the drawing is there, the fingers are gone, and the whole drawing fits
  settle();for(let i=0;i<80;i++)ease(59);paint();ok(sheet.a==1&&sheet.k==q,'sheet '+sheet.a);const B=SHEETS[q].box;ok(B[2]*view.k<=W+1&&B[3]*view.k<=Hi+1,k+' too large');ok(Object.keys(fig.pegs).every(f=>!(shown[f]>0.01)),'fingers still there');ok(fig.p.every(a=>Math.abs(a[0])<B[2]/2+.2),k+' string beside the picture');
  const g=fig.pegs.L1;ok(!fingerAt([g.x,g.y]),'a finger can be taken');
  $('#lap').click();run();ok(!onSheet()&&/plain loop again|still caught/.test($('#hand').textContent),k+' let go: '+$('#hand').textContent);$('#back').click();ok(Object.values(fig.pegs).every(g=>Math.abs(g.x)<7)&&fig.crossings().length>7,k+' undone');
  choose(k);all();$('#back').click();ok(!over&&step==steps.length-1&&phase=='before'&&!onSheet(),'back');settle();ok(Math.abs(view.cy)<0.01&&sheet.a==0,'view back '+view.cy+' '+sheet.a);$('#next').click();run();ok(over&&fig.crossings().length==c,k+' again '+fig.crossings().length+' '+c);
  choose(k);$('#make').click();run();ok(/^Made/.test($('#hand').textContent),k+' from the box: '+$('#hand').textContent+$('#said').textContent);
  document.querySelectorAll('#steps button').forEach(b=>ok(!/undefined|NaN|null|its own (near|far) string and its own/.test(b.textContent),k+': '+b.textContent));ok(document.documentElement.scrollWidth<=innerWidth,'page wider than the screen')}
 // by the clock, and leaving in the middle of it
 if(ks.length){const k='roth-'+ks[0];choose(k);let frames=0;pace=1;while(!over&&frames<9000){tick(then+16);frames++}ok(over,'by the clock '+step);say('played in '+(frames*16/1000).toFixed(0)+' s');choose(k,false);$('#next').click();for(let i=0;i<30&&!onSheet();i++)$('#next').click();for(let i=0;i<40;i++)tick(then+16);ok(onSheet(),'on the sheet');choose('osage',false);for(let i=0;i<40;i++)tick(then+16);ok(!onSheet()&&key=='osage','left')}
 for(const h of['roth-','roth-constructor','roth-xyz','roth']){history.replaceState(null,'','#'+h);visit();ok(key=='osage','#'+h+' gives '+key)}
 say('drawn by Roth: '+ks.length+' figures')"""
JOBS = [('figure '+k, FIG.replace('KEY', repr(k)), w) for k in ('osage', 'stars', 'ribs', 'dogs', 'spear', 'mouse') for w in (1280, 380)]+[('own hands', OWN, 1280), ('own hands', OWN, 380)]+[('garbage %d' % s, GARBAGE.replace('SEED', str(s)).replace('MANY', '40'), 1000) for s in range(1, 7)]+[('found %d' % i, FOUND_T.replace('PARTS', '6').replace('PART_NO', str(i)), (1280, 380)[i % 2]) for i in range(6)]+[('wild %d' % i, WILD_T.replace('PARTS', '6').replace('PART_NO', str(i)), 1280) for i in range(6)]+[('roth %d' % i, ROTH_T.replace('PARTS', '6').replace('PART_NO', str(i)), (1280, 380)[i % 2]) for i in range(6)]
def go(j):
    d = tmp(); s = open(H+'index.html', encoding='utf-8').read().replace('<script>', '<script>'+HEAD+'</script><script>', 1).replace('requestAnimationFrame(t => { then = t; tick(t); });', 'const requestAnimationFrame=()=>{};then=1;', 1).replace("  requestAnimationFrame(tick);\n", '', 1)
    s = s.replace('</body>', '<script>'+TOOLS+BODY.replace('PART', j[1])+'</script></body>'); open(d+'/t.html', 'w', encoding='utf-8').write(s); os.chmod(d, 0o755)
    out = dom(d+'/t.html', j[2], 900); m = re.search(r'<pre id="LOG">(.*?)</pre>', out, re.S); return html.unescape(m[1]) if m else 'no answer: '+out[-300:]
if __name__ == '__main__':
    want = sys.argv[1:]; J = [j for j in JOBS if not want or any(w in j[0] for w in want)]; bad = False
    with ThreadPoolExecutor(max(8, min(24, len(os.sched_getaffinity(0)) * 3 // 4))) as ex:
        for j, t in zip(J, ex.map(go, J)): print('--', j[0], j[2], '|', t.replace('\n', ' | ')); bad |= not t.endswith('ALL GOOD\nEND')
    sys.exit(bad)
