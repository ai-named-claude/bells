// reader.js : reads a knitting pattern in words, the old ones ("knit 2 together, make 1") or the new ones ("k2tog, yo"), and counts.
// A stitch is {u: loops used, l: loops left, k: kind, a, b: where its words stand in the row}. Kinds: k knit, p purl, y make 1 (a hole), s slip, x cast off.
// Nothing is guessed in silence: words that are not understood stop the row, and a row that can be read in two ways is tried in both.
const Knit=(()=>{
const NUM={a:1,an:1,one:1,two:2,three:3,four:4,five:5,six:6,seven:7,eight:8,nine:9,ten:10,eleven:11,twelve:12,thirteen:13,fourteen:14,fifteen:15,sixteen:16,seventeen:17,eighteen:18,nineteen:19,twenty:20,once:1,twice:2,thrice:3};
const num=s=>/^\d+$/.test(s)?+s:NUM[s];
const N='(\\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty)';
const ORD={first:1,second:2,third:3,fourth:4,fifth:5,sixth:6,seventh:7,eighth:8,ninth:9,tenth:10,eleventh:11,twelfth:12,thirteenth:13,fourteenth:14,fifteenth:15,sixteenth:16,seventeenth:17,eighteenth:18,nineteenth:19,twentieth:20};
const ORDS='(\\d+(?:st|nd|rd|th|d)?|'+Object.keys(ORD).join('|')+')',ord=s=>ORD[s]||parseInt(s);
const S='[\\s,]*',Z='[\\s,;]*',YARN='(?:thread|wool|silk|cotton|yarn)';
const OVER=`(?!turn\\s+over(?!\\s+(?:the|it|them)\\b))(?:and\\s+)?(?:pass|draw|turn|bring|put|pull|slip)(?:\\s+the)?(?:\\s+(?:slip(?:ped)?|first|1st))?[\\s-]*(?:stitch(?:es)?|one|1)?\\s*over(?:\\s+(?:it|them|the\\s+(?:(?:knit(?:ted)?|other|last|2)\\s*)*(?:one|stitch|1|2)?))?`;
const COUNT=`(once|twice|thrice|(?:x|×)\\s*\\d+|${N}\\s*(?:times|x|×))`;
const count=s=>{const t=s.trim().toLowerCase();if(NUM[t])return NUM[t];const m=t.match(/\d+/);return m?+m[0]:num(t.split(/\s+/)[0])};
const R=s=>new RegExp(s,'iy');
const st=(u,l,k)=>({u,l,k}),rep=(n,s)=>Array.from({length:n},()=>({...s}));
const kind=w=>/^(p|s)/i.test(w)?'p':'k';                                                         // purl, pearl, seam
// each rule: a pattern and what it says. The first that fits is taken, so the longer phrases stand first.
const RULES=[
 // Dillmont's words: a chain at the beginning of a row is a casting off, "1 chain" at the edge one stitch; "2 overs", "1 intake", "pull over 1"
 [`make\\s+a\\s+chain\\s+of\\s+${N}\\s+st(?:itche)?s\\b|slip\\s+${N}\\s+st(?:itche)?s\\s+over\\s+for\\s+a\\s+chain\\b|(?!(?:1|one)\\b)${N}\\s+chain(?:\\s+st(?:itche)?s)?\\b`,m=>({off:num((m[1]||m[2]||m[3]).toLowerCase())})],
 [`(?:1|one)\\s+chain(?:\\s+st(?:itch)?)?\\b`,()=>[st(1,1,'k')]],
 [`${N}\\s+(double\\s+)?overs?\\b`,m=>rep(num(m[1].toLowerCase())*(m[2]?2:1),st(0,1,'y'))],
 [`(?:(?:1|one)\\s+)?(?:(plain|purled?)\\s+)?intake\\b`,m=>[st(2,1,m[1]&&/^pu/i.test(m[1])?'p':'k')]],[`pull\\s+over\\s+(?:1|one)\\b`,()=>[st(2,1,'k')]],
 [`slip${S}(?:2|two)${Z}knit${S}(?:1|one)${Z}${OVER}`,()=>[st(3,1,'k')]],
 [`slip${S}(?:1|one)${Z}knit${S}(?:1|one)${Z}${OVER}((?:${Z}knit${S}(?:1|one)${Z}pass\\s+the\\s+stitch\\s+over(?:\\s+it)?)+)`,m=>({off:1+m[1].match(/over/gi).length})],      // casting off, told loop by loop
 [`((?:slip${S}(?:1|one)${Z}knit${S}(?:1|one)${Z}${OVER}${Z}){2,})slip${S}(?:1|one)`,m=>{const n=m[1].match(/slip\s+(?:1|one)/gi).length;return{either:[[...rep(n,st(2,1,'k')),st(1,1,'k')],[...rep(n,st(1,0,'x')),st(1,1,'k')]]}}],      // several in a row: decreases side by side, or casting off
 [`slip${S}(?:1|one)${Z}knit${S}(1|one|2|two)${Z}turn\\s+over\\b(?!\\s+(?:the|it|them|twice)\\b)`,m=>{const n=num(m[1].toLowerCase());return{either:[n==1?[st(2,1,'k')]:[st(3,1,'k'),st(0,1,'k')],[...rep(n+1,st(1,1,'k')),st(0,1,'y')]]}}],      // "turn over": the slipped stitch over the others (Riego), or the thread over the pin (Lambert)
 [`slip${S}(?:1|one)${Z}(knit|purl|pearl)${S}(?:2|two)\\s*together${Z}${OVER}`,m=>[st(3,1,kind(m[1]))]],
 [`slip${S}(?:1|one)${Z}(knit|purl|pearl)${S}(?:1|one)${Z}${OVER}`,m=>[st(2,1,kind(m[1]))]],
 [`slip${S}(?:1|one)${Z}knit${S}(?:2|two)${Z}${OVER}`,()=>[st(3,1,'k'),st(0,1,'k')]],
 [`(?:sl\\s*1[\\s,-]*k2tog[\\s,-]*psso|sl\\s*2(?:\\s*(?:tog(?:ether)?|kwise|knitwise))*[\\s,-]*k\\s*1[\\s,-]*p2sso|sk2po?|s2kp2?|s2k1p2?|cdd|sssk|k3togb?)(?:\\s*tbl)?`,()=>[st(3,1,'k')]],
 [`(?:sl\\s*1[\\s,-]*k\\s*1[\\s,-]*psso|skpo|skp|ssk|k2togb?)(?:\\s*tbl)?`,()=>[st(2,1,'k')]],
 [`(?:p3tog|sssp)(?:\\s*tbl)?`,()=>[st(3,1,'p')]],[`(?:p2tog|ssp)(?:\\s*tbl)?`,()=>[st(2,1,'p')]],
 [`(?:turn|put|pass)\\s+the\\s+${YARN}\\s+twice\\s+round\\s+the\\s+(?:needle|pin)|(?:bring|pass|put|throw)\\s+the\\s+${YARN}\\s+forward[\\s,—-]*twice\\b|turn\\s+over\\s+twice\\b|(?:double\\s+yo|dyo|2\\s*yo|yo\\s*2|yo\\s*(?:twice|x\\s*2)|yarn\\s*over\\s*twice|over\\s+twice)\\b`,()=>rep(2,st(0,1,'y'))],
 [`(?:bring|pass|put|throw)\\s+the\\s+${YARN}\\s+(?:forward|in\\s+front)(?:${S}(?:and\\s+)?turn(?:ing)?\\s+(?:it|the\\s+${YARN})\\s+(?:quite\\s+)?(?:round|over)\\s+the\\s+(?:needle|pin))?|(?:turn|put|pass|bring|throw)\\s+the\\s+${YARN}\\s+(?:quite\\s+)?(?:once\\s+)?round\\s+the\\s+(?:needle|pin)|(?:turn|put|pass|bring|throw)\\s+the\\s+${YARN}\\s+over\\b|turn\\s+over\\b|${YARN}\\s+(?:forward|over|round\\s+(?:the\\s+)?needle)|(?:yo|yon|yrn|yfrn|yfon|yfwd|wfwd|yf|wo)\\b|over\\b`,()=>[st(0,1,'y')]],
 [`(?:make|m)${S}${N}(?:\\s*(?:st(?:itch(?:es)?|s)?\\b|l\\b|r\\b|p\\b))?`,m=>rep(num(m[1].toLowerCase()),st(0,1,'y'))],
 [`(?:kfb|k1fb|kf&b|k1f&b|pfb|p1fb|(?:knit|purl)\\s+(?:1\\s+|one\\s+)?(?:in(?:to)?\\s+(?:the\\s+)?)?front\\s+and\\s+back)\\b`,m=>[st(1,2,kind(m[0]))]],
 [`(knit|purl|pearl|seam|k|p)${S}${N}\\s*(?:st(?:itch(?:es)?|s)?\\s+)?(?:,?\\s*taken\\s+)?tog(?:ether)?\\b(?:[\\s,]*(?:tbl|(?:taken\\s+)?(?:(?:at|from|in)\\s+the\\s+back|from\\s+behind)))?`,m=>[st(num(m[2].toLowerCase()),1,kind(m[1]))]],
 [`narrow\\b`,()=>[st(2,1,'k')]],
 [`(?:cast|bind)\\s*off\\s+all\\s+but\\s+${N}`,m=>({rest:'x',but:num(m[1].toLowerCase())})],
 [`(?:cast|bind|bo)\\s*(?:off\\s*)?${N}(?:\\s*st(?:itch(?:es)?|s)?\\b)?`,m=>({off:num(m[1].toLowerCase())})],
 [`(?:slip|sl|s)\\s*${N}(?:\\s*st(?:itch(?:es)?|s)?\\b)?(?:\\s*(?:purlwise|knitwise|pwise|kwise|pw|kw|wyif|wyib|as\\s+(?:if\\s+)?(?:to|for)\\s+(?:purl|knit)(?:ing)?))*`,m=>rep(num(m[1].toLowerCase()),st(1,1,'k'))],
 [`(knit|purl|pearl|k|p)\\s+(?:to|until|till)\\s+(?:within\\s+)?(?:the\\s+)?(?:last\\s+st(?:itch)?\\b|(?:last\\s+)?${N}(?:\\s*st(?:itch(?:es)?|s)?\\b)?)(?:\\s*(?:remain(?:ing)?|left|of\\s+the\\s+end))?`,m=>({rest:kind(m[1]),but:m[2]?num(m[2].toLowerCase()):1})],
 [`(knit|purl|pearl|k|p)\\s+(?:(?:to\\s+(?:the\\s+)?end|across|the\\s+rest|the\\s+remainder)(?:\\s+of\\s+(?:the\\s+)?(?:row|round))?)(?:\\s+plain)?|()the\\s+rest\\s+plain`,m=>({rest:m[1]?kind(m[1]):'k',but:0})],
 [`(?:plain\\s+)?(knit|purl|pearl)\\s+(?:plain\\s+)?the\\s+last(?:\\s+${N})?\\s+st(?:itch(?:es)?|s)?\\b`,m=>rep(m[2]?num(m[2].toLowerCase()):1,st(1,1,kind(m[1])))],
 [`(knit|purl|pearl|seam|k|p)${S}${N}(?:\\s*st(?:itch(?:es)?|s)?\\b)?(?:[\\s,]*(?:plain\\b|more\\b|tbl\\b|b\\b|(?:taken\\s+)?(?:(?:in|at)\\s+the\\s+back|from\\s+behind)))?(?![\\s,]*(?:taken\\s+)?tog)`,m=>rep(num(m[2].toLowerCase()),st(1,1,kind(m[1])))],
 [`${N}\\s*(plain|purl|pearl)\\b`,m=>rep(num(m[1].toLowerCase()),st(1,1,m[2][0]=='p'&&m[2][1].toLowerCase()!='l'?'p':'k'))],
 [`(purl|pearl|knit)\\s+half\\s+a\\s+stitch`,m=>[st(1,1,kind(m[1]))]],
].map(([p,f])=>[R(p),f]);
const T={skip:R(`(?:[\\s,;.:—-]|and\\b|then\\b|but\\b)+`),open:R(`[(\\[{]`),close:R(`[)\\]}]`),star:R(`\\*+|\\([a-z]\\)`),
 times:R(COUNT+'(?!\\s*(?:more|round|the))'),
 repeat:R(`(?:repeat|rep)\\b\\.?(?:\\s+(?:from\\b|to\\s+(?=\\*)|between\\b|the\\s+(?:mark|star|asterisk|beginning|same)|mark|\\*+|\\([a-z]\\)|again\\b|these\\s+\\d+\\s+st(?:itche)?s|this\\b))*(?!\\s*(?:last|end))`),
 more:R(`(?:(once|twice|thrice)\\s+more|${N}\\s+(?:times\\s+more|more\\s+times|times)|(twice|once|thrice)\\b)`),
 full:R(`(?:to\\s+(?:the\\s+)?end(?:\\s+of\\s+(?:the\\s+)?(?:row|round|rnd))?|across(?:\\s+(?:the\\s+)?row)?|(?:all\\s+)?(?:around|round))\\b(?!\\s*of)`),
 last:R(`(?:to|until|till)\\s+(?:within\\s+)?(?:the\\s+)?(?:last\\s+st(?:itch)?\\b|(?:last\\s+)?${N}(?:\\s*st(?:itch(?:es)?|s)?\\b)?)(?:\\s*(?:remain(?:ing)?|(?:are\\s+)?left|from\\s+(?:the\\s+)?end|of\\s+(?:the\\s+)?end))?`),
 end:R(`(?:end(?:ing|s)?|finish(?:ing)?)(?:\\s+(?:(?:the|each|every|this)\\s+)?(?:row|round|rnd))?(?:\\s+(?:with|by))?\\b|(?:at|to|till|for)\\s+(?:the\\s+)?end(?:\\s+of\\s+(?:(?:the|every|each|these|this|all)\\s+)*(?:rows?|rounds?|rnds?))?\\b`),
 instead:R(`instead\\s+of\\b`),beside:R(`besides?\\s+the\\s+(?:pattern|edge\\s+stitches)`),
 as:R(`(?:(?:the|work|rep(?:eat)?)\\s+)*(?:same\\s+)?(?:as|like|row|rnd|round)\\s+(?:the\\s+|in\\s+the\\s+|row\\s+|rnd\\s+|round\\s+)*${ORDS}(?:\\s+(?:row|round|rnd))?`),
 all:R(`(?:all\\s+)?(plain|knit(?:ted)?|purled|purl|pearl|k|p)\\b(?:\\s+(?:plain|purl|pearl|knitting|row|round|all|across|sts|stitches|every\\s+st(?:itch)?))*\\s*[.;,]*\\s*$`)};
class Odd extends Error{constructor(at,s){super(s);this.at=at}}

// words -> tokens
function tokens(s){
 const out=[];let p=0,c=0;const at=(r)=>{r.lastIndex=p;const m=r.exec(s);return m&&m[0].length?m:null};
 const push=(t,m,x={})=>{out.push({t,a:p,b:p+m[0].length,c,...x});p+=m[0].length};
 const m0=(T.skip.lastIndex=0,T.skip.exec(s));if(m0)p=m0[0].length;
 let m;if(m=at(T.all)){push('all',m,{k:kind(m[1])});return out}
 if((m=at(T.as))&&!/^\s*(?:over|and\s+back)/.test(s.slice(p+m[0].length))){push('as',m,{n:ord(m[1].toLowerCase())})}
 while(p<s.length){
  if(m=at(T.skip)){if(/[;.]/.test(m[0]))c++;p+=m[0].length;continue}
  if(m=at(T.star)){const two=out.some(x=>x.t=='*');push('*',m);if(two){const q=at(R('[\\s,]*'));if(q)p+=q[0].length;if(at(T.full)||at(T.last)||at(T.more))out.push({t:'repeat',a:p,b:p})}continue}
  if(m=at(T.open)){push('(',m);continue} if(m=at(T.close)){push(')',m);continue}   // *k2, p2* to end
  const prev=out[out.length-1]&&out[out.length-1].t;
  if(m=at(T.repeat)){push('repeat',m);continue}
  if(prev=='repeat'&&(m=at(T.more))){push('more',m,{n:m[1]?NUM[m[1].toLowerCase()]+1:m[3]?NUM[m[3].toLowerCase()]:num(m[2].toLowerCase())+(/more/i.test(m[0])?1:0)});continue}
  if((prev=='repeat'||prev=='more')&&(m=at(T.full))){push('full',m);continue}
  if((prev=='repeat'||prev=='more'||prev=='full')&&(m=at(T.last))){push('last',m,{n:m[1]?num(m[1].toLowerCase()):1});continue}
  if(m=at(T.end)){push('end',m);continue} if(m=at(T.instead)){push('instead',m);continue} if(m=at(T.beside)){p+=m[0].length;continue}
  if(m=at(T.times)){push('times',m,{n:count(m[1])});continue}
  let hit=false;for(const [r,f] of RULES){m=at(r);if(m){const x=f(m);push('op',m,Array.isArray(x)?{st:x}:x);hit=true;break}}
  if(!hit&&prev=='instead'&&(m=at(R(N+'(\\s*tog(?:ether)?\\b)?')))){const v=num(m[1].toLowerCase());push('op',m,m[2]?{st:[st(v,1,'k')]}:{either:[rep(v,st(1,1,'k')),[st(v,1,'k')]]});continue}      // "instead of 9": 9 plain, or 9 together
  if(!hit){const w=s.slice(p).match(/^\S+(?:\s+\S+){0,3}/)[0];throw new Odd(p,w.replace(/[,;.]+$/,''))}
 }
 return out}

// tokens of a stretch -> lists of stitches, one for each way to read it
function expand(t){
 let i=0;
 const seq=(depth)=>{let ways=[[]];let mark=[0];                                              // each way is a list of {st, clause}
  const all=[];                                                                                 // items: arrays of alternatives
  while(i<t.length){const x=t[i];
   if(x.t==')'){if(!depth)throw new Odd(x.a,') without (');break}
   i++;
   if(x.t=='('){const start=x;const inner=seq(depth+1);if(!inner.open){if(i>=t.length)throw new Odd(start.a,'( is never closed');i++}
    let n=inner.n;if(n==null&&i<t.length&&t[i].t=='times'){n=t[i].n;i++}
    all.push({alt:inner.ways.map(w=>Array.from({length:n||1},()=>w).flat()),c:x.c});continue}
   if(x.t=='times'){if(depth&&(i>=t.length||t[i].t==')'||!t.slice(i).some(y=>y.t==')')))return{ways:join(all),n:x.n,open:i>=t.length||t[i].t!=')'}                  // a bracket that is never closed ends at its "twice"
   
    all.push({times:x.n,c:x.c});continue}
   if(x.t=='op'){const mk=q=>q.map(o=>({...o,a:x.a,b:x.b}));
    if(x.off!=null)all.push({c:x.c,alt:[mk([...rep(x.off,st(1,0,'x')),st(1,1,'k')]),mk(rep(x.off,st(1,0,'x')))]});            // the loop left on the pin after casting off: counted by itself, or with what follows
    else if(x.either)all.push({c:x.c,alt:x.either.map(mk)});
    else if(x.rest)all.push({c:x.c,alt:[[{rest:x.rest,but:x.but,a:x.a,b:x.b}]]});
    else all.push({c:x.c,alt:[mk(x.st)]});continue}
   throw new Odd(x.a,'“'+x.t+'” stands in an odd place')}
  return{ways:join(all),n:null}};
 // "make 1, knit 2 together, 3 times": the whole clause since the last semicolon, only the last thing, or all from the beginning
 const join=all=>{let W=[[]];
  for(const it of all){
   if(it.times)W=W.flatMap(w=>{const o=[],k0=w.findIndex(x=>x.c==it.c),cut=new Set([k0<0?w.length-1:k0,w.length-1,0]);for(const k of cut)if(k>=0&&k<w.length)o.push([...w.slice(0,k),{c:it.c,st:Array.from({length:it.times},()=>w.slice(k).map(x=>x.st).flat()).flat()}]);return o});
   else W=W.flatMap(w=>it.alt.map(a=>[...w,{c:it.c,st:a}]));if(W.length>600)throw new Odd(0,'too many ways to read this')}
  const seen=new Set();return W.map(w=>w.map(x=>x.st).flat()).filter(w=>{const k=w.map(o=>o.rest?'r'+o.but:o.u+''+o.l+o.k).join();return!seen.has(k)&&seen.add(k)})};
 const r=seq(0);if(i<t.length)throw new Odd(t[i].a,') without (');return r.ways}
const use=o=>o.reduce((s,x)=>s+x.u,0),left=o=>o.reduce((s,x)=>s+x.l,0);

// one row -> {all}, {as} or {pre, unit, times, ends}
function read(s){
 const t=tokens(s);if(!t.length)throw new Odd(0,'no stitches here');
 if(t[0].t=='all')return{all:t[0].k};
 let as=null;if(t[0].t=='as'){as=t.shift().n;if(!t.length)return{as}}
 const cut=k=>t.findIndex(x=>x.t==k);
 let r=t.findIndex(x=>x.t=='repeat'||x.t=='end');const body=r<0?t:t.slice(0,r);let tail=r<0?null:t.slice(r);
 const s1=body.findIndex(x=>x.t=='*');let pre=[],unit=body;
 if(s1>=0){pre=body.slice(0,s1);unit=body.slice(s1+1);const s2=unit.findIndex(x=>x.t=='*');if(s2>=0){if(s2<unit.length-1)throw new Odd(unit[s2].a,'a second *, with stitches after it');unit=unit.slice(0,s2)}}
 const out={as,pre:expand(pre),unit:expand(unit),star:s1>=0,times:null,last:null,tail:null,instead:null,said:!!tail};
 if(tail){let e=[],ins=null;
  for(const x of tail){if(x.t=='repeat'||x.t=='end'||x.t=='full')continue;if(x.t=='more'){out.times=x.n;continue}if(x.t=='last'){out.last=x.n;continue}if(x.t=='instead'){ins=[];continue}(ins||e).push(x)}
  out.tail=expand(e);if(ins&&ins.length)out.instead={ways:expand(ins)}}
 return out}

// all ways to work a row on n loops. A way is {st, reps, how}
const fill=(o,n)=>{const i=o.findIndex(x=>x.rest);if(i<0)return use(o)==n?o:null;const r=n-use(o.filter(x=>!x.rest));const q=o[i];const after=use(o.slice(i+1));if(q.but&&q.but!=after)return null;if(r<0||o.some((x,j)=>j>i&&x.rest))return null;return[...o.slice(0,i),...rep(r,{...(q.rest=='x'?st(1,0,'x'):st(1,1,q.rest)),a:q.a,b:q.b}),...o.slice(i+1)]};
function ways(r,n,seen){
 if(r.all)return[{st:rep(n,{...st(1,1,r.all),a:0,b:null}),reps:0,how:'all'}];
 if(r.as!=null){const o=seen&&seen[r.as];if(!o)return[];if(!r.unit)return ways(o,n,seen).map(w=>({...w,how:'as'}));
  // "same as 13th, but ending with X instead of Y"
  const res=[];const X=r.tail||[[]];for(const w of o.pre)for(const u of o.unit)for(const x of X)for(const y of r.instead?r.instead.ways:[[]]){const all=[...w,...u];const cutn=y.length;const end=all.slice(all.length-cutn);if(cutn&&end.some((e,i)=>e.u!=y[i].u||e.l!=y[i].l))continue;const s=[...all.slice(0,all.length-cutn),...x];if(use(s)==n)res.push({st:s,reps:0,how:'as'})}
  return res}
 const res=[];
 if(!r.said&&!r.star){for(const u of r.unit){const f=fill(u,n);if(f)res.push({st:f,reps:0,how:'once'})}
  for(const u of r.unit){const c=use(u);if(!u.some(x=>x.rest)&&c&&n%c==0&&n>c)res.push({st:Array.from({length:n/c},()=>u).flat(),reps:n/c,how:'over and over'})}
  return res}
 const add=(p,u,last,e,how)=>{const c=use(u);const fixed=use(p)+use(e)+(last?use(last):0);
  if([...p,...u,...e].some(x=>x.rest)){if(c==0||e.some(x=>x.rest)){const f=fill([...p,...u,...(last||[]),...e],n);if(f)res.push({st:f,reps:1,how})}return}
  if(!c)return;const d=n-fixed;if(d<0||d%c)return;const k=d/c;const total=k+(last?1:0);if(r.times!=null&&total!=r.times)return;if(r.last!=null&&!last&&use(e)!=r.last)return;if(!total)return;
  res.push({st:[...p,...Array.from({length:k},()=>u).flat(),...(last||[]),...e],reps:total,how})};
 for(const p of r.pre)for(const u of r.unit)for(const e of (r.tail||[[]])){
  if(r.instead){for(const y of r.instead.ways){                                                 // "end with A instead of B, C": A stands for the last stitches B of the repeat
    const Y=y.slice();if(Y.length){const L=u.length;let q=0;                                     // how many stitches of the instead part belong to the old end
     for(let k=Y.length;k>=1&&!q;k--){const old=Y.slice(0,k),end=u.slice(L-k);if(end.length==k&&end.every((z,i)=>z.u==old[i].u&&z.l==old[i].l))q=k}
     if(q)add(p,u,[...u.slice(0,L-q),...e,...Y.slice(q)],[],'instead')}}continue}
  add(p,u,null,e,e.length?'after':'full');
  if(e.length&&u.length){const last=u[u.length-1];let k=1;while(k<u.length&&u[u.length-1-k].a===last.a&&u[u.length-1-k].b===last.b)k++;add(p,u,[...u.slice(0,u.length-k),...e],[],'for the last')}}
 return res}

// a whole pattern: {cast, rows:[words]} -> rows with their stitches, or the first row that does not fit
const memo=new Map(),look=s=>{let r=memo.get(s);if(!r){try{r={r:read(s)}}catch(e){if(!(e instanceof Odd))throw e;r={odd:e}}if(memo.size>4000)memo.clear();memo.set(s,r)}return r};
function check(cast,texts,first=1){
 const seen={},R=texts.map((s,i)=>{const x=look(s);if(x.r)seen[first+i]=x.r;return x});
 let deep=0,steps=0;
 let back=true;const go=(i,n)=>{if(i>deep)deep=i;if(i==R.length)return!back||n==cast?[]:null;if(R[i].odd||++steps>20000)return null;const W=ways(R[i].r,n,seen),tried=new Set();
  for(const w of W){const l=left(w.st);if(tried.has(l))continue;tried.add(l);const q=go(i+1,l);if(q)return[{...w,n,l},...q]}return null};
 let good=go(0,cast);if(!good){back=false;steps=0;good=go(0,cast)}                              // first the readings that come back to the number cast on
 if(good)return{ok:true,rows:good,ends:good.length?good[good.length-1].l:cast};
 // as far as it goes
 let rows=null;const upto=(i,n)=>{if(i==deep)return[];const tried=new Set();for(const w of ways(R[i].r,n,seen)){const l=left(w.st);if(tried.has(l))continue;tried.add(l);const q=upto(i+1,l);if(q)return[{...w,n,l},...q]}return null};
 rows=upto(0,cast)||[];const at=deep,has=rows.length?rows[rows.length-1].l:cast,bad=R[at];const why={row:first+at,has};
 if(bad.odd)why.odd=bad.odd.message,why.at=bad.odd.at;else{const r=bad.r;
  if(r.as!=null&&!seen[r.as])why.nosuch=r.as;
  else{const b=r.as!=null&&!r.unit?seen[r.as]:r;if(b.unit){const u=b.unit[0],p=b.pre[0],e=(b.tail||[[]])[0];const plain=!b.said&&!b.star;if(plain)why.uses=use(u);else{why.before=use(p);why.unit=use(u);why.after=use(e)}}}}
 return{ok:false,rows,why,reads:R}}

// the smallest mends: one change in one row with which every row fits and the last gives back the number of the first
function mends(cast,texts,first=1,closed=true){
 const out=[],base=check(cast,texts,first);if(base.ok&&(!closed||base.ends==cast))return out;
 const R=texts.map(s=>{try{return tokens(s)}catch(e){return null}});if(R.some(x=>!x))return out;
 const fits=(i,s)=>{const t=texts.slice();t[i]=s;const c=check(cast,t,first);return c.ok&&(!closed||c.ends==cast)};
 const upto=base.ok?texts.length-1:base.why.row-first;
 const old=texts.some(s=>/\b(?:knit|purl|pearl)\b/i.test(s)),Y=old?'make 1':'yo',K=old?'knit 1':'k1';
 for(let i=upto;i>=0;i--){const s=texts[i],t=R[i];const ops=t.filter(x=>x.t=='op');const here=[];
  // a bracket or a star that stands up to four steps too early or too late; a closing bracket takes its "twice" along
  t.forEach((x,j)=>{if(!'()*'.includes(x.t))return;let i0=j,i1=j;if(x.t==')'){if(t[j-1]&&t[j-1].t=='times')i0=j-1;else if(t[j+1]&&t[j+1].t=='times')i1=j+1}
   const shut=x.t==')',a=shut?(t[i0-1]?t[i0-1].b:t[i0].a):t[i0].a,b=t[i1].b,w=s.slice(a,b),cut=s.slice(0,a)+s.slice(b);
   for(const d of[-1,1])for(let q=1;q<=4;q++){const y=d>0?t[i1+q]:t[i0-q];if(!y||y.t!='op')break;let pos;
    if(shut){const z=d>0?y:t[i0-q-1];if(!z||z.t!='op')break;pos=z.b}else{const z=d>0?t[i1+q+1]:y;if(!z||z.t!='op')break;pos=z.a}
    if(d>0)pos-=b-a;const n=cut.slice(0,pos)+w+cut.slice(pos);if(fits(i,n))here.push({row:first+i,what:'move',mark:x.t,dir:d,steps:q,text:n})}});
  // one stitch too few: where it goes the count alone cannot say, so all places are given
  for(const [w,name] of[[Y,'y'],[K,'k']]){const places=[];ops.forEach(x=>{const n=s.slice(0,x.b)+', '+w+s.slice(x.b);if(fits(i,n))places.push(n)});const x0=ops[0];if(x0){const n=s.slice(0,x0.a)+w+', '+s.slice(x0.a);if(fits(i,n))places.unshift(n)}if(places.length)here.push({row:first+i,what:'missing',word:w,places:[...new Set(places)]})}
  // one stitch too many
  {const g={};ops.forEach(x=>{const w=s.slice(x.a,x.b).toLowerCase();const n=(s.slice(0,x.a)+s.slice(x.b)).replace(/([,;(])\s*[,;]/g,'$1');if(fits(i,n))(g[w]=g[w]||[]).push(n)});for(const w in g)here.push({row:first+i,what:'extra',word:w,places:[...new Set(g[w])]})}
  // another number
  ops.forEach(x=>{const w=s.slice(x.a,x.b),m=w.match(new RegExp(N,'i'));if(!m)return;const v=num(m[1].toLowerCase());for(const q of[v-1,v+1]){if(q<1||(q<2&&/tog/i.test(w)))continue;const n=s.slice(0,x.a)+w.replace(m[1],q)+s.slice(x.b);if(fits(i,n))here.push({row:first+i,what:'number',word:w,now:w.replace(m[1],q),text:n})}});
  // slip for cast off
  ops.forEach(x=>{const w=s.slice(x.a,x.b);if(!/^slip/i.test(w))return;const q=w.replace(/^slip/i,'cast off'),n=s.slice(0,x.a)+q+s.slice(x.b);if(fits(i,n))here.push({row:first+i,what:'number',word:w,now:q,text:n})});
  out.push(...here);if(out.length>40)break}
 return out}

// a pasted text -> {cast, first, rows}. Rows begin with "1st row", "Row 1", "First row", "Rnd 1"; "Rows 2, 4 and 6" stands for each of them.
function split(text){
 const t=text.replace(/\r/g,'').replace(/[–—]/g,'—').replace(/_/g,'');const cm=t.match(new RegExp(`(?:cast\\s*on|co)\\s*${N}`,'i'));
 const o=`\\d+(?:st|nd|rd|th|d)\\b|(?:${Object.keys(ORD).join('|')})\\b`,list=x=>`(?:${x})(?:\\s*(?:,|and|&|,\\s*and)\\s*(?:${x}))*`;
 const H=new RegExp(`(?:^|[\\n.;:]|\\*\\*)\\s*(?:(${list(o)})\\s*(?:rows?|rounds?|rnds?|needles?)?\\s*(?:\\((?:ws|rs)[^)]*\\))?\\s*(?:[-:.,=]+|—|(?=\\n)|(?<=(?:rows?|rounds?|needles?)\\s*))|(?:rows?|rounds?|rnds?|r)\\s*(${list('\\d+(?:\\s*-\\s*\\d+)?')})\\s*(?:\\((?:ws|rs)[^)]*\\)|\\[(?:ws|rs)\\])?\\s*(?:[-:.,=)]+|—)?)`,'gi');
 const M=[...t.matchAll(H)],d={};
 M.forEach((m,i)=>{const s=t.slice(m.index+m[0].length,i+1<M.length?M[i+1].index+(M[i+1][0].match(/^[.;:]/)?1:0):t.length).replace(/\s+/g,' ').trim();const raw=m[1]||m[2];let ns=[];
  if(m[1])ns=raw.toLowerCase().split(/\s*(?:,\s*and|,|and|&)\s*/).filter(Boolean).map(ord);else for(const q of raw.split(/\s*(?:,\s*and|,|and|&)\s*/).filter(Boolean)){const g=q.split(/\s*-\s*/).map(Number);for(let k=g[0];k<=(g[1]||g[0]);k++)ns.push(k)}
  for(const n of ns)if(!(n in d))d[n]=s});
 const ks=Object.keys(d).map(Number).sort((a,b)=>a-b);
 return{cast:cm?num(cm[1].toLowerCase()):null,first:ks[0]||1,rows:ks.map(k=>d[k]),numbers:ks,gap:ks.find((k,i)=>i&&k!=ks[i-1]+1)||null}}
return{read,ways,check,mends,split,tokens,use,left,Odd}})();
if(typeof module!='undefined')module.exports=Knit;
