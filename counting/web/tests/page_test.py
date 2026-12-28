"""page_test.py [PAGE] : the page in a headless browser at three widths. Who goes out must agree with ../../out.py, the games must be won by every play that wins and lost by one that doesn't, every word must be said once and to the right child."""
import json, os, re, sys
from itertools import product
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path[:0] = [H + '..', H + '../../rounds']
from browser import real, tmp
from out import order
import importlib.util
page = open(sys.argv[1] if len(sys.argv) > 1 else H + 'index.html', encoding='utf-8').read()
R = json.loads(re.search(r'RHYMES=(\[.*?\]),LEVELS=', page)[1]); G = json.loads(re.search(r'LEVELS=(\[.*?\]);\n', page)[1])
K = [sum(len(w.split('|')) for l in r['lines'] for w in l.split(' ')) for r in R]
WHO = {f'{n},{k}': [[c - 1 for c in order(n, k)[0]], order(n, k)[1] - 1] for n in range(2, 13) for k in set(K)}
def end(n, ks):
    ring = list(range(1, n + 1)); at = 0
    for k in ks: at = (at + k - 1) % len(ring); ring.pop(at); at %= len(ring)
    return ring
WINS = [[p for p in product(range(len(g['rhymes'])), repeat=g['n'] - len(g['last'])) if end(g['n'], [K[g['rhymes'][j]] for j in p]) == g['last']] for g in G]
LOSE = [next(p for p in product(range(len(g['rhymes'])), repeat=g['n'] - len(g['last'])) if end(g['n'], [K[g['rhymes'][j]] for j in p]) != g['last']) for g in G]
assert all(WINS), 'a game that nobody can win'
JS = r'''
const LOG=[];let BAD=0,CHECKS=0;const ok=(c,t)=>{CHECKS++;if(!c){BAD++;if(LOG.length<40)LOG.push('BAD '+t)}};addEventListener('error',e=>{BAD++;LOG.push('ERROR '+e.message)});addEventListener('unhandledrejection',e=>{BAD++;LOG.push('ERROR '+e.reason)});
const HOLD=document.createElement('iframe');document.documentElement.append(HOLD);HOLD.contentDocument.open();HOLD.contentDocument.write('<p>wait');
(async()=>{try{
 const WHO=WHO_,WINS=WINS_,LOSE=LOSE_,KS=KS_;FAST=0;ok(RHYMES.map(r=>r.words.length).join()==KS.join(),'numbers of words');
 for(const k in WHO){const [n,w]=k.split(',').map(Number),q=whole(n,w);ok(q.out.join()==WHO[k][0].join()&&q.it==WHO[k][1],'who is it '+k)}
 // the table
 const cells=[...document.querySelectorAll('#table td')];ok(cells.length==11*new Set(KS).size,'cells '+cells.length);for(const c of cells)ok(+c.textContent==WHO[c.dataset.n+','+KS[c.dataset.r]][1]+1&&c.classList.contains('one')==(c.textContent=='1'),'cell '+c.dataset.n+' '+c.dataset.r);
 // the whole count, word by word: who gets which word
 const said=[],old=say;let heard=0;const note0=note;note=(...a)=>{heard++;return note0(...a)};say=(i,w)=>{if(i>=0)said.push([i,w]);return old(i,w)};
 for(const [r,n] of [[0,2],[3,7],[9,6],[11,12],[4,5]]){choose(r,n);pickMe(n-1);said.length=0;heard=0;$('go').click();ok(busy&&$('go').textContent=='Stop','runs');let g=0;while(busy&&g++<3000)await new Promise(q=>setTimeout(q,3));
  const ring2=[...Array(n).keys()],want=[];let a=0;while(ring2.length>1){for(let i=0;i<KS[r];i++)want.push(ring2[(a+i)%ring2.length]);a=(a+KS[r]-1)%ring2.length;ring2.splice(a,1);a%=ring2.length}
  ok(said.map(x=>x[0]).join()==want.join(),`words to the wrong child ${r} ${n}`);ok(said.slice(0,KS[r]).map(x=>x[1]).join(' ')==RHYMES[r].words.map(w=>w.replace(/[-,.;:!?]+$/,'')).join(' '),'words '+r);ok(heard==(n-1)*(KS[r]+2)+3,'notes '+heard);
  const W2=WHO[n+','+KS[r]];ok(out.join()==W2[0].join()&&ring[0]==W2[1],'end '+r+' '+n);ok($('says').textContent.startsWith(NAMES[W2[1]]+' is it'),'says '+$('says').textContent);ok(document.querySelectorAll('.kid[role]').length==1&&!document.querySelector('.kid.gone[tabindex]'),'who is out can still be reached');ok(document.querySelectorAll('.kid.it').length==1&&document.querySelectorAll('.kid.gone').length==n-1,'picture');ok($('says').textContent.includes(W2[1]==n-1?'That’s you':'You went out '+ORD[W2[0].indexOf(n-1)+1]),'you '+$('says').textContent)}
 // stop in the middle, start again, change while running
 FAST=.05;choose(9,6);$('go').click();await new Promise(q=>setTimeout(q,60));ok(busy,'running');$('go').click();ok(!busy&&ring.length==6&&$('go').textContent=='Count'&&!document.querySelector('.w.on,.w.last'),'stops');$('go').click();await new Promise(q=>setTimeout(q,60));$('more').click();ok(!busy&&N==7&&ring.length==7,'one more while running');await new Promise(q=>setTimeout(q,300));ok(ring.length==7&&bubble.getAttribute('display')=='none','a stopped count goes on');FAST=0;
 atOnce();ok(ring.length==1,'at once');pickMe(2);ok(ring.length==7&&me==2,'new after the end');K[4].focus();K[4].dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}));ok(me==4&&document.activeElement==K[4]&&K[4].getAttribute('aria-pressed')=='true','by keyboard');$('show').click();const T1=()=>`${RHYMES[R].words.length} words, ${NUM[N]} children. ${whole(N,RHYMES[R].words.length).it==me?'You':NAMES[whole(N,RHYMES[R].words.length).it]} will be it.`;ok($('says').textContent==T1(),'told');$('less').click();ok($('says').textContent==T1(),'told after one less');$('more').click();pickMe(whole(7,20).it);ok($('says').textContent=='20 words, seven children. You will be it.','told you');pickMe(4);ok(shown&&cross.getAttribute('display')=='inline','mark');const q=spot(whole(7,20).it,7);ok(cross.getAttribute('transform').startsWith(`translate(${q.x} `),'mark at the right child');$('show').click();ok(cross.getAttribute('display')=='none','mark off');
 for(let i=0;i<14;i++)$('more').click();ok(N==12&&spot(11,12).x>400,'at most twelve');for(let i=0;i<14;i++)$('less').click();ok(N==2,'at least two');
 // the games: every winning play wins, a losing one doesn't, one back, begin again
 const done=async()=>{let g=0;while(busy&&g++<2000)await new Promise(q=>setTimeout(q,2))};$('mGame').click();ok($('byCount').hidden&&!$('byGame').hidden,'game shown');
 for(let l=0;l<LEVELS.length;l++){for(const p of WINS[l]){$('levels').children[l].click();ok(document.querySelectorAll('.wanted').length==LEVELS[l].last.length,'wanted '+l);for(const j of p){$('cards').children[j].click();await done()}ok(document.querySelectorAll('.kid[aria-hidden]').length==out.length&&out.length==LEVELS[l].n-LEVELS[l].last.length,'who is out is still read aloud');ok(won()&&solved.has(l)&&/you\.$|count\.$/.test($('says').textContent),'win '+l+' '+$('says').textContent)}
  $('levels').children[l].click();for(const j of LOSE[l]){const n0=ring.length;$('cards').children[j].click();await done();if(lost())break}ok(lost()&&/Take it back/.test($('says').textContent),'loss '+l+' '+$('says').textContent);const n1=ring.length;$('cards').children[0].click();await done();ok(ring.length==n1,'plays on after the loss');$('back').click();ok(ring.length==n1+1&&!lost(),'one back '+l);$('anew').click();ok(ring.length==LEVELS[l].n&&!out.length&&$('back').getAttribute('aria-disabled')=='true','again '+l)}
 ok(solved.size==LEVELS.length&&document.querySelectorAll('#levels .done').length==LEVELS.length,'all solved');
 FAST=.05;openLevel(3);$('cards').children[0].click();await new Promise(q=>setTimeout(q,40));$('mCount').click();ok(mode=='count'&&!busy&&!document.querySelector('.w.on'),'leaves the game');await new Promise(q=>setTimeout(q,300));ok(ring.length==N&&!out.length,'a round of the game goes on in the other part');FAST=0;
 cells[30].querySelector('button').click();ok(N==+cells[30].dataset.n&&R==+cells[30].dataset.r&&shown&&$('says').textContent==`${RHYMES[R].words.length} words, ${NUM[N]} children. ${NAMES[whole(N,RHYMES[R].words.length).it]} will be it.`,'tap in the table '+$('says').textContent);
 // nothing sticks out, in the picture or on the page
 ok(document.documentElement.scrollWidth<=innerWidth,'too wide '+document.documentElement.scrollWidth+' '+innerWidth);const box=$('stage').getBoundingClientRect();
 for(const n of [2,5,9,12]){choose(11,n);for(let i=0;i<n;i++){for(const t of K[i].querySelectorAll('.name,circle')){const b=t.getBoundingClientRect();if(b.width)ok(b.left>=box.left&&b.right<=box.right&&b.top>=box.top&&b.bottom<=box.bottom,`child ${i} of ${n} sticks out`)}say(i,'Hackabacker');const b=bubble.getBoundingClientRect();ok(b.left>=box.left-1&&b.right<=box.right+1&&b.top>=box.top,`word at ${i} of ${n} sticks out ${b.left-box.left} ${box.right-b.right}`)}
  const T=[...document.querySelectorAll('.kid .name')].map(t=>t.getBoundingClientRect());for(let a=0;a<T.length;a++)for(let b=0;b<a;b++)ok(T[a].right<=T[b].left||T[b].right<=T[a].left||T[a].bottom<=T[b].top+2||T[b].bottom<=T[a].top+2,`names ${b} and ${a} of ${n} overlap`)}
 for(const b of document.querySelectorAll('button:not(#table button)')){const r=b.getBoundingClientRect();if(r.width)ok(r.height>=43.5,'small button '+b.textContent)}
}catch(e){BAD++;LOG.push('ERROR '+e.stack)}
document.body.innerHTML='';const P=document.createElement('pre');P.textContent=LOG.join('\n')+`\n${CHECKS} checks, ${BAD?BAD+' BAD':'ALL GOOD'}\nEND`;document.body.append(P);HOLD.contentDocument.close()})()
'''
js = JS.replace('WHO_', json.dumps(WHO)).replace('WINS_', json.dumps(WINS)).replace('LOSE_', json.dumps(LOSE)).replace('KS_', json.dumps(K))
import html
bad = 0
for w in (1280, 760, 380):
    d = tmp(); f = d + '/page.html'; assert page.count('</script></body>') == 1; open(f, 'w', encoding='utf-8').write(page.replace('</script></body>', js + '</script></body>'))
    o = real(f, w, 900); o = getattr(o, 'stdout', o); m = re.search(r'<pre>(.*?)END</pre>', o, re.S); print('--', w, 'wide', html.unescape(m[1]).strip() if m else 'NO RESULT ' + o[-400:]); bad += not (m and 'ALL GOOD' in m[1])
sys.exit(bad)
