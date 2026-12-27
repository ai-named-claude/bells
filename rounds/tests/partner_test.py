"""partner_test.py : the page puts two songs together itself (partner.js). Is it the same as what make.py does, for every pair in more.js, note by note, word by word,
and is the ABC text the same, also for the chosen items? Then the box is worked like a visitor would."""
import json, os, re, shutil, sys
from multiprocessing import Pool
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; sys.path.insert(0, H); os.chdir(H)
import html
from browser import real, tmp
import choice, make
from songs import T
MORE = json.loads(open(H + 'more.js', encoding='utf-8').read()[len('const MORE='):-2])
ID = {(t['lang'], t['title'], tuple(t['meter']), t['end'], t['pick'], tuple(x for n in t['notes'] for x in n[1:])): i for i, t in T.items() if t['src'] == 'wikipedia'}


for t in T.values():
    if t.get('lang') == 'hu': t['words'] = [[o, w.replace('ë', 'e').replace('Ë', 'E')] for o, w in t['words']]            # the usual spelling


def key(s): return (s['l'], s['u'], tuple(s['m']), s['e'], s['p'], tuple(x for k in range(0, len(s['n']), 3) for x in s['n'][k + 1:k + 3]))


def one(q):
    a, b = ID[key(MORE['songs'][q[0]])], ID[key(MORE['songs'][q[1]])]; it = make.several((a, 0, 0), (b, q[2], q[3]))
    return [it['pick'], it['end'], it['sharps'], it['tonic'], [[y for x in v['notes'] for y in x] for v in it['voices']], [[list(x) for x in v['words'] if x[1].strip()] for v in it['voices']], [list(x) for x in it['chords']], [t for t, _ in it['rough']], make.abc(dict(it, voices=[dict(v, words=[x for x in v['words'] if x[1].strip()]) for v in it['voices']]), MORE['songs'][q[0]]['t'] + ' + ' + MORE['songs'][q[1]]['t'])]


JS = r'''
const LOG=[];let BAD=0,N=0;const ok=(c,t)=>{N++;if(!c){BAD++;if(LOG.length<25)LOG.push('BAD '+t)}};addEventListener('error',e=>{BAD++;LOG.push('ERROR '+e.message)});
const HOLD=document.createElement('iframe');document.documentElement.append(HOLD);HOLD.contentDocument.open();HOLD.contentDocument.write('<p>wait');
(async()=>{try{
 for(const p of ITEMS)ok(abcText(p)==p.abc,p.id+' ABC differs');
 ok($('#song').hidden&&typeof MORE=='undefined'||PRELOADED,'loaded too early');$('#openmore').click();await new Promise(r=>setTimeout(r,250));ok(!$('#song').hidden&&$('#openmore').hidden,'the box did not open');
 ok(MORE.pairs.length==WANT.length&&WANT.length>300,'pairs '+WANT.length);
 MORE.pairs.forEach((q,i)=>{const p=together(q),w=WANT[i],same=(x,y,t)=>ok(JSON.stringify(x)==JSON.stringify(y),i+' '+p.t.join(' + ')+': '+t+' '+JSON.stringify(x).slice(0,90)+' instead of '+JSON.stringify(y).slice(0,90));
  same([p.p,p.e,p.sh,p.ton],w.slice(0,4),'frame');same(p.v.map(v=>v.n),w[4],'notes');same(p.v.map(v=>v.w),w[5],'words');same(p.c,w[6],'chords');same(p.r.map(x=>x[0]),w[7],'rough places');same(p.abc,w[8],'ABC')});
 // the link that names a pair
 pick(MORE.pairs[7]);const h=location.hash;ok(h.startsWith('#with='),'hash '+h);pick(ITEMS[0].id);location.hash=h;await new Promise(r=>setTimeout(r,250));ok(P.id==decodeURIComponent(h).slice(1),'link '+h+' leads to '+P.id);location.hash='#with=xx:%E0%A4%A|b';await new Promise(r=>setTimeout(r,250));ok(P,'lost the song');location.hash='#row';await new Promise(r=>setTimeout(r,250));ok(P.id=='row','back to the chosen ones');
 // like a visitor: every song in the list, every button under it once
 const sel=$('#song');ok(sel.querySelectorAll('option').length==MORE.songs.length,'songs in the list '+sel.querySelectorAll('option').length);let pushed=0;
 for(let i=0;i<MORE.songs.length;i++){sel.value=i;sel.onchange();const bs=[...document.querySelectorAll('#partners button')];ok(bs.length>0&&bs.length==MORE.songs[i].b.length,'partners of '+MORE.songs[i].t);ok(bs[0].getAttribute('aria-pressed')=='true','the first is chosen '+MORE.songs[i].t);ok(P.t.includes(MORE.songs[i].t),'the wrong song');
  if(i%6==0)for(const b of bs){b.click();pushed++;ok(b.getAttribute('aria-pressed')=='true'&&document.querySelectorAll('.list button[aria-pressed=true]').length==1,'button '+P.id+' pressed '+document.querySelectorAll('.list button[aria-pressed=true]').length);ok(marks.length>=P.v[0].n.length/3,'picture '+P.t);const svg=[...document.querySelectorAll('#roll svg')],W=svg[0].viewBox.baseVal.width;
   for(const s of svg){const H=s.viewBox.baseVal.height;s.querySelectorAll('rect').forEach(q=>{const x=+q.getAttribute('x'),w=+q.getAttribute('width');ok(x>=-1&&x+w<=W+1.5,'note outside '+P.t)});s.querySelectorAll('text').forEach(t=>{const b=t.getBBox();ok(b.x>=-2&&b.x+b.width<=W+8&&b.y+b.height<=H+4,'word outside '+P.t+' '+t.textContent)})}
   ok(/ (major|minor|dorian)/.test($('#key').textContent)&&!/undefined|NaN/.test($('#key').textContent+$('#about').textContent),'key');ok($('#about').querySelectorAll('a').length==2,'links');ok(plan(P,'show').ev.length>20,'plan')}}
 ok(pushed>50,'buttons pushed '+pushed);
 $('#play').click();ok(run,'plays');$('#play').click();
}catch(e){BAD++;LOG.push('STOPPED '+e.stack)}
const o=document.createElement('pre');o.id='LOG';o.textContent=LOG.join('\n')+'\n'+N+' checks, '+(BAD?BAD+' BAD':'ALL GOOD')+'\nEND';document.body.replaceChildren(o);HOLD.contentDocument.close()})();
'''
if __name__ == '__main__':
    with Pool(12) as p: want = p.map(one, MORE['pairs'], chunksize=20)
    for w in (1280, 380):
        d = tmp(); shutil.copy(H + 'more.js', d + '/more.js')
        s = open(os.environ.get('PAGE', H + 'index.html'), encoding='utf-8').read().replace('</body>', '<script>const PRELOADED=false,WANT=' + json.dumps(want, ensure_ascii=False).replace('</', '<\\/') + ';' + JS + '</script></body>')
        open(d + '/page.html', 'w', encoding='utf-8').write(s); r = html.unescape(real(d + '/page.html', w)); m = re.search(r'<pre id="LOG">(.*?)</pre>', r, re.S)
        print('--', w, 'wide'); print(m.group(1).strip() if m else 'NO ANSWER ' + r[-300:]); shutil.rmtree(d)
