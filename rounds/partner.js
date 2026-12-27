'use strict';
// ---- look for a partner yourself: more.js (from more.py) holds the songs and which go together; here two of them are put together, as make.py does it
const SIG={0:0,7:1,2:2,9:3,4:4,11:5,6:6,5:-1,10:-2,3:-3,8:-4,1:-5},signs=(ton,mi)=>SIG[mi?(ton+3)%12:ton];
const nameOf=S=>S.l+':'+S.u+S.v;          // more than one score of the same article: ~2, ~3
function notesOf(s){const o=[];let at=0;for(let i=0;i<s.n.length;i+=3){at+=s.n[i];o.push([at,s.n[i+1],s.n[i+2],s.w[i/3]||0]);at+=s.n[i+1]}return o}
function together(q){const [ia,ib,tr,sp,s,ton,mi,share,score,ch,rough]=q,A=MORE.songs[ia],B=MORE.songs[ib],sc=2**sp,L=Math.max(A.e,B.e*sc),sh=A.p-B.p*sc,B4=4*U*A.m[0]/A.m[1];
 const lay=(S,c,t,z)=>{const o=[],k=Math.max(1,Math.round(L/(S.e*c)));for(let j=0;j<k;j++)for(const [a,d,m,w] of notesOf(S))o.push([a*c+j*S.e*c+z,d*c,m+t+s,w]);return o};
 let vs=[lay(A,1,0,0),lay(B,sc,tr,sh)];const add=Math.max(0,-Math.min(vs[0][0][0],vs[1][0][0]));vs=vs.map(v=>v.map(([o,d,m,w])=>[o+add,d,m,w]));const pick=A.p+add;let end=Math.max(L+add,...vs.flat().map(n=>n[0]+n[1]));
 const over=(((end-pick)%B4)+B4)%B4;if(over&&over!=B4-pick)end+=B4-over;
 const c=[];for(let i=0;i<ch.length;i+=2)c.push([ch[i],ch[i+1]]);const homes=[[A,0],[B,tr]].map(([S,t])=>[(((S.k+t+s)%12)+12)%12,S.mo]),bpm={'4/4':108,'2/4':92,'3/4':112,'6/8':102,'3/8':60,'2/2':120,'3/2':120,'6/4':150,'9/8':100};
 const p={id:'with='+[A,B].map(nameOf).join('|'),k:'pair',t:[A.t,B.t],m:A.m,p:pick,e:end,sh:signs(ton,mi),mi,ton,q:bpm[A.m.join('/')]||104,n:2,lag:0,v:vs.map(v=>({n:v.flatMap(x=>x.slice(0,3)),w:v.filter(x=>x[3]).map(x=>[x[0],x[3]])})),c,r:rough.map(t=>[t]),share,score};
 if(homes[0].join()!=homes[1].join())p.ks=homes;p.abc=abcText(p);return p}
// a pitch as a letter with its sign, as it stands in this key
const BASE={C:0,D:2,E:4,F:5,G:7,A:9,B:11};
function spell(m,sh){const sig={};[...(sh>0?'FCGDAEB'.slice(0,sh):'BEADGCF'.slice(0,-sh))].forEach(c=>sig[c]=Math.sign(sh));const pc=m%12;
 for(const c in BASE)if((BASE[c]+(sig[c]||0)+12)%12==pc)return [c,sig[c]||0,Math.floor((m-(sig[c]||0))/12)-1];
 for(const c in BASE)if(BASE[c]==pc)return [c,0,Math.floor(m/12)-1];
 for(const c of sh>=0?'FCGDA':'BEADG'){const x=sh>=0?1:-1;if((BASE[c]+x+12)%12==pc)return [c,x,Math.floor((m-x)/12)-1]}}
const VALUES=[288,192,144,96,72,48,36,32,24,18,16,12,9,8,6];
function abcText(p){const B=bar(p),unit=U/2,pair=p.v.length>1,out=['X:1','T:'+p.t.join(' + '),`M:${p.m[0]}/${p.m[1]}`,'L:1/8'];if(pair)out.push('%%score '+p.v.map((_,i)=>i+1).join(' '));out.push('K:'+(p.sh<0?['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','Cb']:['C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B'])[p.ton]+(p.mi?'m':''));
 const cuts=p.p?[0]:[];for(let t=p.p;t<p.e;t+=B)cuts.push(t);cuts.push(p.e);
 const gcd=(a,b)=>b?gcd(b,a%b):a,ln=(d,k=1)=>{let a=d*k,b=unit;if(k!=1){a=d*3;b=unit*2}const g=gcd(a,b);a/=g;b/=g;return a==b?'':b==1?''+a:a>1?a+'/'+b:'/'+b},third=d=>(d%unit||unit)&&(unit/gcd(d,unit))%3==0,beat=p.m[1]==8&&p.m[0]%3==0?U*3/2:U;
 const split=d=>{const o=[];while(d>0){const x=VALUES.find(v=>v<=d)||d;o.push(x);d-=x}return o},sign=(c,sh)=>[...(sh>0?'FCGDAEB'.slice(0,sh):'BEADGCF'.slice(0,-sh))].includes(c)?Math.sign(sh):0;
 p.v.forEach((v,vi)=>{const w=new Map(v.w),ch=vi?[]:p.c;if(pair)out.push(`V:${vi+1} name="${vi+1}"`);let line='',wl=[],count=0;
  for(let i=0;i+1<cuts.length;i++){const a=cuts[i],b=cuts[i+1],acc={};let s='',t=a;const ev=[];
   for(let j=0;j<v.n.length;j+=3){const o=v.n[j],d=v.n[j+1];if(o>=b||o+d<=a)continue;const x=Math.max(a,o),y=Math.min(b,o+d);if(x>t)ev.push([t,x,null]);ev.push([x,y,v.n[j+2],o>=a,o+d>b,o]);t=y}
   if(t<b)ev.push([t,b,null]);const cs=ch.filter(([q])=>q>=a&&q<b),three=new Map();
   for(let k=0;k<ev.length;){if(!third(ev[k][1]-ev[k][0])){k++;continue}let j=k+1;while(j<ev.length&&third(ev[j-1][1]-ev[k][0]))j++;three.set(ev[k][0],j-k);k=j}
   let left=0;for(const [x,y,m,begins,goes,o] of ev){if((x-p.p)%beat==0)s+=' ';while(cs.length&&cs[0][0]<=x)s+=`"${cs.shift()[1]}"`;
    if(three.has(x)){left=three.get(x);s+=left==3?'(3':'(3:2:'+left}
    const parts=left?[y-x]:split(y-x),k=left?1.5:1;left=Math.max(0,left-1);
    parts.forEach((d,pi)=>{if(m==null){s+='z'+ln(d,k);return}const [c,al,oc]=spell(m,p.sh),at=c+oc,now=at in acc?acc[at]:sign(c,p.sh);if(al!=now)s+={1:'^','-1':'_',0:'='}[al];acc[at]=al;
     s+=oc<=4?c+','.repeat(4-oc):c.toLowerCase()+"'".repeat(oc-5);s+=ln(d,k)+(pi+1<parts.length||goes?'-':'');const q=w.get(o)||'';wl.push(pi==0&&begins?(q?q.replace(/ /g,'~').replace(/-/g,'')+(q.endsWith('-')?'-':''):'*'):'*')})}
   line+=s+' |';count++;if(count%4==0||b==p.e){out.push(line.trim()+(b==p.e?']':''));if(wl.some(x=>x!='*'))out.push('w: '+wl.join(' '));line='';wl=[]}}});
 return out.join('\n')+'\n'}
// the box
const TONGUE={de:'From the German Wikipedia',en:'From the English Wikipedia',fr:'From the French Wikipedia',hu:'From the Hungarian Wikipedia'};
const wiki=(l,u)=>`https://${l}.wikipedia.org/wiki/${encodeURIComponent(u.replace(/ /g,'_'))}`;
let moreAsked=null;
function more(){return moreAsked||(moreAsked=new Promise((yes,no)=>{const s=document.createElement('script');s.src='more.js';s.onload=yes;s.onerror=()=>{moreAsked=null;no(new Error('not loaded'))};document.head.append(s)}).then(()=>{const sel=$('#song'),g={};
 MORE.songs.forEach((s,i)=>{const k=TONGUE[s.l]||'From other Wikipedias';if(!g[k]){g[k]=document.createElement('optgroup');g[k].label=k}const o=document.createElement('option');o.value=i;o.textContent=s.t;g[k].append(o)});
 [...Object.values(TONGUE),'From other Wikipedias'].forEach(k=>g[k]&&sel.append(g[k]));sel.hidden=false;$('#openmore').hidden=true;sel.onchange=()=>partners(+sel.value)}))}
function partners(i,open=true){const box=$('#partners'),me=MORE.songs[i];$('#song').value=i;box.replaceChildren();
 me.b.forEach(k=>{const q=MORE.pairs[k],o=MORE.songs[q[0]==i?q[1]:q[0]],b=document.createElement('button');b.dataset.id='with='+[q[0],q[1]].map(x=>nameOf(MORE.songs[x])).join('|');b.textContent=o.t;const sm=document.createElement('small');sm.textContent=`${q[8].toFixed(2)} points, chords ${q[7]} %, ${q[10].length?q[10].length+' rough place'+(q[10].length>1?'s':''):'nothing rubs'}`;b.append(sm);b.onclick=()=>{pick(q);if(innerWidth<641)$('#player').scrollIntoView({behavior:'smooth'})};box.append(b)});
 if(open&&me.b.length)pick(MORE.pairs[me.b[0]])}
function aboutPair(q){const box=$('#about');box.replaceChildren('The scores: ');[q[0],q[1]].forEach((i,n)=>{const s=MORE.songs[i],a=document.createElement('a');a.href=wiki(s.l,s.u);a.textContent=s.t;if(n)box.append(' and ');box.append(a)});box.append('. Words and notes stand here mostly as my program read them, and nobody has looked through all of them.')}
// a link that names a pair: #with=fr:Frère Jacques|en:...
function byName(h){let n;try{n=decodeURIComponent(h).slice(5).split('|')}catch(e){return}more().then(()=>{const f=x=>MORE.songs.findIndex(s=>nameOf(s)==x),a=f(n[0]),b=f(n[1]),q=MORE.pairs.find(q=>q[0]==a&&q[1]==b);if(q){partners(a,false);pick(q)}},()=>{})}
