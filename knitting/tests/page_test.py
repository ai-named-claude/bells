"""page_test.py : works the finished page in the headless browser, as a visitor would, and with garbage."""
import html, os, re, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; sys.path.insert(0, H)
from browser import dom, tmp
JS = r'''
const LOG=[];let BAD=0,N=0;const ok=(c,t)=>{N++;if(!c){BAD++;LOG.push('BAD '+t)}};addEventListener('error',e=>{BAD++;LOG.push('ERROR '+e.message)});
const ink=()=>{const c=$('#lace'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let k=0;for(let i=3;i<d.length;i+=16)k+=d[i]>0;return k};
try{
 for(const p of LACES)for(const m of Object.keys(p.mend).length||p.whole||p.castm?[true,false]:[true]){pick(p.key,m);stop();const want=m;const c=P.check,n=$('#rows').children.length;
  ok((c.ok&&(P.closes||p.key=='malines'))==want,p.key+' '+m+' '+JSON.stringify(c.why||''));ok(n==(m&&p.whole||p.rows).length,p.key+' rows '+n);ok(/adds up\./.test($('#sum').textContent)==c.ok,p.key+' verdict '+$('#sum').textContent);
  const max=+$('#at').max;let last=-1;for(let r=0;r<=max;r+=Math.max(1,Math.floor(max/6))){$('#at').value=r;$('#at').oninput({target:$('#at')});const k=ink();if(r&&k<last)ok(false,p.key+' ink shrinks at '+r);last=k}ok(last>300,p.key+' ink '+last);
  pos=flat.length;paint();ok($('#from a').href.includes(p.scan+'/page/n'+(p.page+p.off)),p.key+' link');ok(location.hash=='#'+p.key,'hash '+location.hash);
  const b=Lace.box(M),cw=$('#lace').width/z,ch=$('#lace').height/z;ok(b[2]-b[0]<=cw*1.001&&b[3]-b[1]<=ch*1.001,p.key+' is cut off');
  // what stands in the box is the same pattern
  const s=Knit.split($('#box').value);ok(s.cast==P.n&&s.first==p.first&&JSON.stringify(s.rows)==JSON.stringify(P.words),p.key+' box '+s.cast+' '+s.rows.length+' '+s.first)}
 pick('pen',false);ok(document.querySelectorAll('#fix li').length==3,'mends of pen '+$('#fix').textContent);$('#fix button').click();stop();ok(P.check.ok&&P.closes,'the first mend does not work');ok(P.words[10]==LACES.find(p=>p.key=='pen').mend[11],'not the bracket of the pen: '+P.words[10]);
 pick('diamond',false);{const b=$('#fix button');const seen=new Set();for(let i=0;i<6;i++){b.click();stop();ok(P.check.ok&&P.closes,'place '+i);seen.add(P.words[0])}ok(seen.size==6,'places '+seen.size);ok(seen.has(LACES.find(p=>p.key=='diamond').mend[1]),'the right place is not among them')}
 const put=t=>{$('#box').value=t;own();stop();return $('#sum').textContent};
 ok(/^Every row adds up/.test(put(SAMPLE)),'sample '+$('#sum').textContent);ok(P.closes,'sample closes');
 ok(/2nd row doesn’t add up.*10 loops on the pin, and it uses 9/.test(put('Cast on 10\nRow 1: k10\nRow 2: k9')),'plain misfit '+$('#sum').textContent);
 ok(/can’t be read.*“wrap and turn”/.test(put('Cast on 10\nRow 1: k5, wrap and turn')),'odd words '+$('#sum').textContent);
 ok(/3rd row doesn’t add up/.test(put('Cast on 21\nRow 1: k2, *yo, k2tog; rep from * to last st, k1\nRow 2: purl\nRow 3: *k3, yo, k2tog; rep from * to end')),'repeat misfit '+$('#sum').textContent);
 ok(/No rows found/.test(put('hello')),'nothing '+$('#sum').textContent);ok(/No rows found/.test(put('')),'empty');
 ok(/^Every row adds up/.test(put('Row 1: k2, yo, k2tog, k4\nRow 2: purl'))&&P.n==8,'cast on found '+P.n);
 ok(/^Every row adds up/.test(put('Cast on 12.\nFirst row.—Knit two together; bring the thread forward, knit one, four times; knit two together, twice; knit two.\nSecond row.—Pearl.')),'old words '+$('#sum').textContent);
 ok(/same as row 9/.test(put('Cast on 4\nRow 1: knit\nRow 2: same as 9th row')),'nosuch '+$('#sum').textContent);
 // garbage: made of the page's own words, so that much of it is nearly right
 let q=7;const rnd=n=>(q=(q*48271)%2147483647)%n,W=['knit','purl','k2tog','yo','make 1','2','3','(',')','*','repeat','from *','twice','to end','end with','instead of','cast off','slip 1','knit 2 together','Row 2:','Row 1:','\n','Cast on 9','same as','1st row','all but','the rest','times','to last 2 sts','ß∆','<b>','"',"'",';','.',','];
 let t0=performance.now(),slow=0;for(let i=0;i<400;i++){let s=rnd(3)?'Cast on '+(1+rnd(30))+'\nRow 1: ':'';for(let k=rnd(24);k>=0;k--)s+=W[rnd(W.length)]+(rnd(4)?' ':'');const t=performance.now();try{put(s)}catch(e){ok(false,'garbage '+JSON.stringify(s)+' '+e.message)}slow=Math.max(slow,performance.now()-t)}N+=400;
 ok(!document.querySelector('#rows b'),'text became markup');LOG.push('garbage: 400 texts, slowest '+Math.round(slow)+' ms');
 {const t=performance.now();const s='Cast on 200\n'+Array.from({length:60},(_,i)=>'Row '+(i+1)+': k1, *yo, k2tog; rep from * to last st, k1').join('\n');put(s);LOG.push('200 x 60 loops '+Math.round(performance.now()-t)+' ms, '+$('#sum').textContent.slice(0,60))}
 document.querySelectorAll('[data-see]').forEach(b=>{b.click();stop();ok(P.key==b.dataset.see&&P.check.ok==(b.dataset.m!='0'),'button '+b.textContent)});
}catch(e){BAD++;LOG.push('STOPPED '+e.stack)}
const o=document.createElement('pre');o.id='LOG';o.textContent=LOG.join('\n')+'\n'+N+' checks, '+(BAD?BAD+' BAD':'ALL GOOD')+'\nEND';document.body.replaceChildren(o);
'''
def go(w):
    d = tmp(); s = open(H+'index.html', encoding='utf-8').read().replace('</body>', '<script>'+JS+'</script></body>'); open(d+'/t.html', 'w', encoding='utf-8').write(s)
    return dom(d+'/t.html', w, 900)
bad = False
W = (1280, 380)
with ThreadPoolExecutor(2) as ex: pages = list(ex.map(go, W))
for w, out in zip(W, pages):
    m = re.search(r'<pre id="LOG">(.*?)</pre>', out, re.S); t = html.unescape(m[1]) if m else 'no answer: '+out[-300:]; print('--', w, 'wide'); print(t); bad |= not t.endswith('ALL GOOD\nEND')
sys.exit(bad)
