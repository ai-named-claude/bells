#!/usr/bin/env python3
"""page_test.py : "Bells, from the beginning" in a headless browser, at two widths, in four parts side by side. Rows, puzzles and solutions are compared with a second program in Python that shares nothing with the page; every stroke must come once and in time;
the buttons must do what they say.   PAGE=file for another page, PLANT=1 puts ten mistakes into the page, one after another, and each must be noticed"""
import html, itertools, json, os, re, shutil, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path.insert(0, H + '../rounds')
from browser import real, tmp
# ---- the second program: a row is a string, a change is written as the new order of the places
def do(r, places): return ''.join(r[i] for i in places)
X6, H6 = (1, 0, 3, 2, 5, 4), (0, 2, 1, 4, 3, 5); hunt = ['123456']
for i in range(12): hunt.append(do(hunt[-1], H6 if i % 2 else X6))
A5, B5 = (1, 0, 3, 2, 4), (0, 2, 1, 4, 3); PL, BO = (0, 1, 3, 2, 4), (0, 2, 1, 3, 4)
def lead(r, c):
    out = []
    for i in range(10): r = do(r, (A5 if i % 2 == 0 else B5) if i < 9 else PL if c == 'p' else BO); out.append(r)
    return out
def doubles(c):
    r = '12345'; seen = {r}; n = 1
    for x in c:
        for q in lead(r, x):
            if q == '12345': return ['home', n]
            if q in seen: return ['bad', n]
            seen.add(q); n += 1; r = q
    for q in lead(r, 'p')[:9]:
        if q == '12345': return ['home', n]
        if q in seen: return ['bad', n]
        seen.add(q); n += 1
    return ['open', n]
table = {''.join(c): doubles(c) for k in range(0, 7) for c in itertools.product('pb', repeat=k)}; good = [''.join(c) for c in itertools.product('pb', repeat=12) if doubles(c) == ['home', 120]]; assert len(good) == 4, good
E3, E1, PP, BB = (1, 0, 2, 4, 3, 6, 5), (0, 2, 1, 4, 3, 6, 5), (1, 0, 3, 2, 5, 4, 6), (1, 0, 3, 2, 4, 6, 5); calls = re.sub(r'\s', '', ''.join(open(H + '../erin/longwalk.txt').read().splitlines(True)[1:])); r = '1234567'; walk = []
for i in range(840):
    walk.append(r)
    for m in (E3, E1, E3, E1, E3): r = do(r, m); walk.append(r)
    if i < 839: r = do(r, PP if calls[i] == 'p' else BB)
assert len(set(walk)) == 5040
def rows5(c):
    out = ['12345']
    for x in c: out += lead(out[-1], x)
    return out
# four bells: can this beginning still be completed? Asked here with a memory of (row, set of rows rung), not by trying one way after another as the page does
import functools, random
P4 = [''.join(x) for x in itertools.permutations('1234')]; ID = {x: i for i, x in enumerate(P4)}; TO = [[ID[do(x, m)] for m in ((1, 0, 2, 3), (0, 2, 1, 3), (0, 1, 3, 2), (1, 0, 3, 2))] for x in P4]
@functools.lru_cache(None)
def can(at, used): return 0 in TO[at] if used == 2 ** 24 - 1 else any(can(t, used | 1 << t) for t in TO[at] if not used >> t & 1)
rnd = random.Random(3); four = []
while len(four) < 120:
    way = [0]; used = 1
    for _ in range(rnd.randrange(8, 21)):
        t = [t for t in TO[way[-1]] if not used >> t & 1]
        if not t: break
        way.append(rnd.choice(t)); used |= 1 << way[-1]
    if len(way) > 7 and sum(f[1] == can(way[-1], used) for f in four) < 60: four.append(([P4[i] for i in way], can(way[-1], used)))
WANT = dict(four=four, rows5={c: rows5(c) for c in ('pb', 'bpp', good[0])}, hunt=hunt, table=table, good=sorted(good), walk=walk[::53] + [walk[-1]])
JS = r'''
const LOG=[];let BAD=0,K=0;const ok=(c,t)=>{K++;if(!c){BAD++;if(LOG.length<40)LOG.push('BAD '+t)}};addEventListener('error',e=>{BAD++;LOG.push('ERROR '+e.message)});addEventListener('unhandledrejection',e=>{BAD++;LOG.push('ERROR '+e.reason)});
const HOLD=document.createElement('iframe');document.documentElement.append(HOLD);HOLD.contentDocument.open();HOLD.contentDocument.write('<p>wait');const nap=ms=>new Promise(r=>setTimeout(r,ms)),until=async(f,ms=5000)=>{const t=performance.now();while(!f()&&performance.now()-t<ms)await nap(50);return f()},T1=(id,re)=>ok(re.test((id.textContent||'')),re+' but: '+id.textContent);
(async()=>{try{
 const W=WANT_;
 const gap=(id,i)=>$(id).querySelectorAll('.gap')[i].click(),tool=(id,i)=>$(id).querySelectorAll('.do button')[i];
 if(PART==0){// rows
 ok(HUNT.map(r=>r.join('')).join()==W.hunt.join(),'hunting');const w=walk(),rs=w.rows.map(r=>r.join(''));ok(rs.length==5040&&new Set(rs).size==5040,'long walk');ok([...rs.filter((_,i)=>i%53==0),rs[5039]].join()==W.walk.join(),'long walk is another one');ok(new Set(w.way).size==840&&Math.min(...w.way)==0&&Math.max(...w.way)==839,'squares');
 ok(CELL.size==840,'cells '+CELL.size);for(let i=0;i<200;i++){const c=chance();ok(new Set(c.way).size==c.way.length&&c.way.includes(c.hit)&&c.way.length<400,'chance')}
 for(const c in W.table){const d=doubles(c),[k,n]=W.table[c],m=d.end!=null?'home':d.bad?'bad':'open';ok(m==k&&d.count==n,`calls ${c}: ${m} ${d.count}, should be ${k} ${n}`)}ok([...SOLVED].sort().join()==W.good.join(),'solutions '+SOLVED);
 for(const c in W.rows5){const a=['12345'];for(const L of doubles(c).leads)if(L.call)a.push(...L.rows.slice(1).map(x=>x.join('')));ok(a.join()==W.rows5[c].join(),'rows of '+c)}
 {let y=0;for(const [a,can] of W.four){y+=can;ok(!!finish(a.map(x=>[...x].map(Number)),B3.moves,24)==can,'can it still work: '+a.join(' ')+' '+can)}ok(y==60&&W.four.length==120,'beginnings '+y)}
 }if(PART==1){// every stroke, with a clock of my own
 const real={ctx,out};let now=0,S=[],NEAR=null;const cs=ctx,os=out;const fake=()=>{ctx={get currentTime(){return now},sampleRate:8000,outputLatency:0,resume:async()=>{},createBuffer:(a,n)=>({n,getChannelData:()=>new Float32Array(n)}),createBufferSource:()=>({connect(){},start(t){const k=Object.keys(cast).find(k=>cast[k]==this.buffer);S.push([t,SCALE.indexOf(+k)+1])},stop(){}})};out={input:0};for(const k in cast)delete cast[k]};
 const run=async f=>{S=[];now+=5;f();await nap(80);let g=0;while(P&&g++<90000){now+=.05;if(NEAR)NEAR();plan();if(P&&P.draw)P.draw(now-P.zero,P)}ok(!P,'ends');return S.slice().sort((a,b)=>a[0]-b[0])};fake();
 const even=(s,width,blow,name)=>{let bad=0;for(let i=1;i<s.length;i++){const d=s[i][0]-s[i-1][0],w=i%(2*width)==0?2*blow:blow;if(Math.abs(d-w)>1e-6)bad++}ok(!bad,name+': uneven '+bad)};
 let s=await run(()=>$('ringall').click());ok(s.map(x=>x[1]).join('')=='123456123456'+W.hunt.slice(1).join('').repeat(3),'hunting: strokes '+s.length);even(s,6,.3,'hunting');
 call('p');call('b');s=await run(()=>$('ring5').click());ok(s.length==6*30&&s.filter((_,i)=>i%6==5).every(x=>x[1]==6),'five and a deep one '+s.length);even(s,6,.2,'five');ok(s.slice(0,36).filter((_,i)=>i%6<5).map(x=>x[1]).join('')=='12345'+'21435'+'24153'+'42513'+'45231'+'54321','five: rows '+s.slice(0,36).map(x=>x[1]).join(''));$('new5').click();
 s=await run(()=>$('w3').querySelectorAll('.do button')[4].click());const q=[];for(let i=0;i<s.length;i+=4)q.push(s.slice(i,i+4).map(x=>x[1]-2).join(''));ok(q.length==25&&q[0]=='1234'&&q[24]=='1234'&&new Set(q).size==24,'extent on four '+q.length);for(let i=1;i<25;i++)ok([...q[i]].every((b,j)=>Math.abs(q[i-1].indexOf(b)-j)<2),'jump in '+q[i-1]+' '+q[i]);T1(B3.say,/^This is one way/);
 // ringing one bell: exactly, 30 ms late, much too late, not at all
 for(const [off,re] of [[0,/^You rang 38 of 38 strokes, on average 0 thou.*good striking/],[.03,/38 of 38 strokes, on average 30 thou.*good striking/],[.14,/on average 140 thou.*all came too late by the same/],[null,/silent the whole time/]]){let i=0;NEAR=()=>{if(off==null||!P||!T)return;while(i<38&&P.zero+timeOf(P,i,T.want[i])+off<=now){const keep=now;now=P.zero+timeOf(P,i,T.want[i])+off;pressed({timeStamp:performance.now()});now=keep;i++}};
  s=await run(()=>$('ringme').click());NEAR=null;T1($('huntsay'),re);ok($('dots').children.length==(off==null?0:38),'dots '+$('dots').children.length);ok(s.length==38*(off==null?5:6),'strokes with one of my own '+s.length)}
 ok($('ringme').textContent=='I ring it'&&$('mine').disabled,'after ringing');T=null;({ctx,out}=real);for(const k in cast)delete cast[k];
 }if(PART==2){// step 1 to 3 by the buttons
 T1(B1.say,/^Press one/);for(const i of [4,3,2,1])gap('w1',i);T1(B1.say,/^Row 4: .*place 2/);gap('w1',0);T1(B1.say,/^Five rows/);gap('w1',4);T1(B1.say,/since row 5/);tool('w1',0).click();T1(B1.say,/^Five rows/);tool('w1',1).click();T1(B1.say,/^Press one/);gap('w1',0);for(const i of [4,3,2,1,0])gap('w1',i);T1(B1.say,/^There it is, after 6 rows/);
 for(const i of [0,0]){gap('w2',i)}T1(B2.say,/^That would be home already, and only 2 of the 6/);gap('w2',1);gap('w2',1);T1(B2.say,/^2.1.3 has been rung already/);for(const i of [0,1,0])gap('w2',i);T1(B2.say,/^All six are there/);gap('w2',1);T1(B2.say,/^All six orders, and home/);ok(B2.closed&&$('w2').querySelectorAll('.on').length==6&&[...$('w2').querySelectorAll('.gap')].every(b=>b.disabled),'closed');tool('w2',0).click();T1(B2.say,/^All six are there/);tool('w2',1).click();T1(B2.say,/^1 of 6/);
 tool('w3',1).click();T1(B3.say,/^1 of 24/);let slow1=0,yes=0,no=0,rnd=1;const rand=()=>(rnd=rnd*48271%2147483647)/2147483647;
 for(let g=0;g<300;g++){B3.again();for(let i=0;i<4+g%17;i++){const r=B3.rows[B3.rows.length-1],u=new Set(B3.rows.map(String)),c=B3.moves.filter(m=>!u.has(String(swap(r,m))));if(!c.length)break;B3.press(c[Math.floor(rand()*c.length)])}const r=B3.rows,t0=performance.now(),f=finish(r,B3.moves,24);slow1=Math.max(slow1,performance.now()-t0);if(f){yes++;const a=[...r,...f];ok(a.length==24&&new Set(a.map(String)).size==24&&B3.moves.some(m=>same(swap(a[23],m),home(4))),'a way that is none')}else no++}
 ok(yes>30&&no>30,'both answers '+yes+' '+no);LOG.push(`finish: ${yes} times yes, ${no} times no, at most ${slow1.toFixed(0)} ms`);ok(slow1<1500,'slow '+slow1);quiet();
 B3.again();for(const m of [[0],[1],[0],[1],[0]])B3.press(m);tool('w3',3).click();T1(B3.say,/^(Yes|No)/);B3.both.click();const won=finish(B3.rows,B3.moves,24);if(won){for(const g of won)B3.press(B3.moves.find(m=>same(swap(B3.rows[B3.rows.length-1],m),g)));T1(B3.say,/^All 24 are there/);B3.press(B3.moves.find(m=>same(swap(B3.rows[23],m),home(4))));T1(B3.say,/^All 24, and home/)}quiet();
 }if(PART==3){// step 4 and 5
 for(const g of [...$('hunt').querySelectorAll('[role=button]')].keys()){$('hunt').querySelectorAll('[role=button]')[g].dispatchEvent(new MouseEvent('click'));ok(mine==g+1&&/^Bell \d starts/.test($('huntsay').textContent),'bell '+mine)}$('slow').click();ok(slow&&$('slow').textContent=='Faster','slow');$('slow').click();
 for(const c of 'pppp')(c=='p'?$('plain'):$('bob')).click();T1($('say5'),/^Home after 40 rows. The other 80/);ok($('plain').disabled&&$('bob').disabled,'no more calls');$('back5').click();ok(!$('bob').disabled,'back');$('bob').click();for(const c of 'pppbpppb')(c=='p'?$('plain'):$('bob')).click();T1($('say5'),/^All 120 rows and home/);$('new5').click();T1($('say5'),/^The first nine/);for(const c of 'bp')(c=='p'?$('plain'):$('bob')).click();for(const c of 'bbpp')(c=='p'?$('plain'):$('bob')).click();T1($('say5'),/^The row .* box \d+\./);$('show5').click();T1($('say5'),/^All 120/);
 // step 6 and 7
 for(const [n,t] of [[3,'6 rows, 13 seconds'],[4,'24 rows, 51 seconds'],[5,'120 rows, 4 minutes'],[6,'720 rows, 26 minutes'],[7,'5,040 rows, 3 hours'],[8,'40,320 rows, 24 hours'],[9,'362,880 rows, 9 days'],[10,'3,628,800 rows, 90 days'],[11,'39,916,800 rows, 2.7 years'],[12,'479,001,600 rows, 33 years']]){$('many').value=n;$('many').dispatchEvent(new Event('input'));ok($('long').textContent==t,n+': '+$('long').textContent)}
 const till=async re=>{for(let i=0;i<240&&!re.test($('say7').textContent);i++)await nap(50)};$('thousand').click();await till(/^The best/);T1($('say7'),/^The best of these thousand lit \d+ squares of 840\. The best of 1,000 goes: \d+\. /);$('chance').click();await till(/^After/);T1($('say7'),/^After \d+ squares .* The best of 1,001 goes: \d+\.$/);$('miss').click();await till(/^All 840/);T1($('say7'),/^All 840 squares.*last row is [1-7\u2009]{13}, .* bell \d( and bell \d would each| would) have to jump over another/);LOG.push($('say7').textContent);ok(lit.every(x=>x),'all lit');
 }if(PART==2){// with real sound
 $('ringall').click();await until(()=>P);ok(P&&$('ringall').textContent=='Stop','rings');$('ringme').click();await until(()=>P&&P.mute==mine);ok(P&&P.mute==mine&&$('ringme').textContent=='Stop'&&$('ringall').textContent=='Let me hear it first'&&!$('mine').disabled,'now I ring');gap('w1',2);await nap(400);ok(P&&P.key==B1&&$('mine').disabled&&$('ringme').textContent=='I ring it','another step takes over');quiet();
 }const d=document.documentElement;ok(d.scrollWidth<=innerWidth,'sticks out by '+(d.scrollWidth-innerWidth));ok(!/undefined|NaN|LONGWALK|SCRIPT/.test(document.querySelector('main').innerText),'leftover in the text');
}catch(e){BAD++;LOG.push('STOPPED '+e.stack)}
const o=document.createElement('pre');o.id='LOG';o.textContent=LOG.join('\n')+'\n'+K+' checks, '+(BAD?BAD+' BAD':'ALL GOOD')+'\nEND';document.body.replaceChildren(o);HOLD.contentDocument.close()})();
'''
PLANTS = [('b: [1, 4, 5] }', 'b: [1, 2, 3] }'), ('i % 2 ? [1, 6] : []', 'i % 2 ? [1, 6] : [1, 2]'), ('b: [5] }, WALK', 'b: [3] }, WALK'), ('+ (i & 1) * p.width) * p.blow', '+ (i & 1) * p.width) * p.blow + (i == 9) * .02'), ('b === p.mute', 'false'),
          ("rows.length == list.length) { closed", "rows.length >= 2) { closed"), ('const PACE = 28', 'const PACE = 30'), ('timeOf(P, i, z); if', 'timeOf(P, i, z) - .01; if'), ('for (const m of moves) { const q = swap(r, m), k = String(q);', 'for (const m of moves.slice(1)) { const q = swap(r, m), k = String(q);'), ('.slice(6 - n)', '.slice(0, n)')]
def go(w, part, page=None):
    d = tmp(); s = (page or open(os.environ.get('PAGE', H + 'index.html'), encoding='utf-8').read()).replace('</body>', '<script>' + JS.replace('WANT_', json.dumps(WANT)).replace('PART==', f'{part}==') + '</script></body>'); open(d + '/t.html', 'w', encoding='utf-8').write(s); r = real(d + '/t.html', w, 900); shutil.rmtree(d)
    m = re.search(r'<pre id="LOG">(.*?)</pre>', r, re.S); return html.unescape(m[1]) if m else 'no answer: ' + r[-300:]
if __name__ == '__main__':
    bad = False; end = 'ALL GOOD\nEND'
    with ThreadPoolExecutor(20) as ex:
        if os.environ.get('PLANT'):
            src = open(H + 'index.html', encoding='utf-8').read(); jobs = []
            for a, b in PLANTS: assert src.count(a) == 1, (a, src.count(a)); jobs.append([ex.submit(go, 1000, k, src.replace(a, b)) for k in range(4)])
            for (a, b), js in zip(PLANTS, jobs): t = [j.result() for j in js]; hit = [(k, x) for k, x in enumerate(t) if not x.strip().endswith(end)]; bad |= not hit; print('noticed by parts' if hit else 'MISSED', *[k for k, _ in hit], '|', b, '|', (re.findall(r'(?:BAD|STOPPED) [^\n]*', hit[0][1]) or ['no answer'])[0][:130] if hit else '')
        else:
            jobs = [(w, k, ex.submit(go, w, k)) for w in (1200, 360) for k in range(4)]
            for w, k, j in jobs: t = j.result(); print('--', w, 'wide, part', k); print(t.replace('\nEND', '')); bad |= not t.strip().endswith(end)
    sys.exit(bad)
