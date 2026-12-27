// knit.js : knits rows of stitches {u, l, k, a, b} into a net of loops, lets it settle, and draws it one stitch at a time.
// Rows are worked to and fro, so every second one is seen from its back. No loop is longer than another: it is a model, not a photograph.
const Lace=(()=>{
function cast(n,rows,o={}){
 const N=[],R=[],A=[];let cur=[];const W=1,H=o.h||1;                                                   // R: the loops of each row, A: what was done, stitch by stitch
 const node=(x,y,r,k)=>{const q={x,y,r,k,i:N.length,par:[],kid:null};N.push(q);return q};
 for(let i=0;i<n;i++)cur.push(node(-i*W,0,0,'c'));R.push(cur);A.push(cur.map(q=>({at:[q],of:[],a:0,b:0})));
 rows.forEach((row,ri)=>{const dir=ri%2?-1:1,from=cur.slice().reverse(),now=[],act=[];let j=0;          // the needle is turned: last made, first used
  for(const s of row){const back=ri%2==1,face=s.k=='y'?'y':((s.k=='p')!=back?'p':'k');                 // how it looks from the front
   if(!s.u){const q=node(0,0,ri+1,'y');now.push(q);act.push({at:[q],of:[],a:s.a,b:s.b});continue}
   const ps=from.slice(j,j+s.u);j+=s.u;const at=[];for(let a=0;a<s.l;a++){const q=node(ps.reduce((q,n)=>q+n.x,0)/s.u,ps.reduce((q,n)=>q+n.y,0)/s.u-H,ri+1,face);q.par=ps;ps.forEach(z=>z.kid=q);at.push(q);now.push(q)}
   act.push({at,of:ps,a:s.a,b:s.b})}
  if(j!=from.length)throw Error(`row ${ri+1} uses ${j} of ${from.length}`);
  const at=[0];for(let a=1;a<now.length;a++)at.push(at[a-1]+dir*W);let sx=0,sy=0,m=0;                    // the row is laid out at its own length, over the middle of the row it was drawn from
  now.forEach((q,a)=>{if(q.par.length){sx+=q.x-at[a];sy+=q.y;m++}});sx/=m||1;sy/=m||1;now.forEach((q,a)=>{q.x=at[a]+sx;q.y=sy});
  cur=now;R.push(cur);A.push(act)});
 const M={N,R,A,W,H};bonds(M,o);return M}

function bonds(M,o){
 const {R,N,W,H}=M,C=M.C=[],Y=o.yo||1.4,K=o.kn||.88,T=o.tight||.34,add=(a,b,d,k,push)=>C.push([a,b,d,k,push]),w=q=>q.k=='y'?Y:K;
 const side=(s,t)=>s.kid&&s.kid===t.kid?T:(w(s)+w(t))/2;                                                  // loops taken together stand close
 for(const row of R){for(let i=0;i+1<row.length;i++)add(row[i],row[i+1],W*side(row[i],row[i+1]),side(row[i],row[i+1])==T?.9:.55);
  for(let i=0;i+2<row.length;i++){const a=row[i],c=row[i+1],b=row[i+2];if(a.kid&&a.kid===b.kid)add(a,b,2*T*W,.7);else add(a,b,(side(a,c)+side(c,b))*W*.96,.35,1)}}       // a push, never a pull: rows do not fold
 for(const s of N){const m=s.par.length;for(const q of s.par)add(s,q,H*(m>1?1.02:1),.8);
  if(m==1){const g=s.par[0].par;if(g.length==1)add(s,g[0],2*H,.12);else for(const q of g)add(s,q,1.9*H,.2,1)}}
 const D=Math.hypot(W,H);
 for(let r=1;r<R.length;r++){const row=R[r];for(let i=0;i+1<row.length;i++){const a=row[i],b=row[i+1];for(const [s,t] of [[a,b],[b,a]])if(s.par.length==1&&t.par.length==1)add(s,t.par[0],D,.12)}           // the little squares stay square
  for(let i=0;i<row.length;i++)if(row[i].k=='y'){const a=row[i-1],b=row[i+1];if(a&&a.par.length)add(row[i],a.par[a.par.length-1],D,.1);if(b&&b.par.length)add(row[i],b.par[0],D,.1)}}}

function settle(M,steps=400){
 const C=M.C,n=C.length;
 for(let t=0;t<steps;t++){const f=1-.5*t/steps;
  for(let e=0;e<n;e++){const c=C[t%2?n-1-e:e],a=c[0],b=c[1];let dx=b.x-a.x,dy=b.y-a.y;const d=Math.hypot(dx,dy)||1e-6;if(c[4]&&d>c[2])continue;const m=(d-c[2])/d*.5*c[3]*f;dx*=m;dy*=m;a.x+=dx;a.y+=dy;b.x-=dx;b.y-=dy}}
 let s=0;for(const c of C)if(c[3]>.3)s+=Math.abs(Math.hypot(c[0].x-c[1].x,c[0].y-c[1].y)-c[2]);M.strain=s/n;return M}
function turn(M,deg){const c=Math.cos(deg*Math.PI/180),s=Math.sin(deg*Math.PI/180);for(const n of M.N){const x=n.x;n.x=x*c-n.y*s;n.y=x*s+n.y*c}return M}
// an edging is knitted along its length: hang it from its straight side, points down. The straight side is the one whose ends lie closest to a line.
function hang(M){
 const line=q=>{let x=0,y=0,a=0,b=0,c=0;for(const n of q){x+=n.x/q.length;y+=n.y/q.length}for(const n of q){a+=(n.x-x)**2;b+=(n.x-x)*(n.y-y);c+=(n.y-y)**2}const t=.5*Math.atan2(2*b,a-c);return{t,x,y,off:q.reduce((s,n)=>s+((n.y-y)*Math.cos(t)-(n.x-x)*Math.sin(t))**2,0)/q.length}};
 const R=M.R.filter(r=>r.length),e=[0,1].map(k=>line(R.map((r,i)=>r[(k+i)%2?r.length-1:0]))),top=e[0].off<=e[1].off?e[0]:e[1];
 turn(M,-top.t*180/Math.PI);const c=Math.cos(-top.t),s=Math.sin(-top.t),y0=top.x*s+top.y*c;let y=0;for(const n of M.N)y+=n.y/M.N.length;if(y<y0)turn(M,180);return M}
function box(M){let a=1e9,b=1e9,c=-1e9,d=-1e9;for(const n of M.N){a=Math.min(a,n.x);b=Math.min(b,n.y);c=Math.max(c,n.x);d=Math.max(d,n.y)}return[a-1,b-1,c+1,d+1]}

// a pen that draws the loops of M on a canvas; z pixels for a loop, the origin at ox, oy
function pen(M,z,ox,oy,o={}){
 const w=Math.max((o.w||.13)*z,o.least||0),rim=w>(o.least||0)*1.3?2.1:1.7;M.R.forEach(row=>row.forEach((n,i)=>{n.p=i}));
 const P=(x,y)=>[ox+x*z,oy+y*z];
 const curve=(g,q)=>{g.beginPath();g.moveTo(...q[0]);const e=q.length-2;for(let i=1;i<=e;i++)g.quadraticCurveTo(q[i][0],q[i][1],i==e?q[i+1][0]:(q[i][0]+q[i+1][0])/2,i==e?q[i+1][1]:(q[i][1]+q[i+1][1])/2)};
 const ink=(g,c)=>{g.lineCap=g.lineJoin='round';g.strokeStyle=o.dark;g.lineWidth=w*rim;g.stroke();g.strokeStyle=c;g.lineWidth=w;g.stroke()};
 const head=s=>{const row=M.R[s.r],a=row[s.p-1]||s,b=row[s.p+1]||s;let ux=b.x-a.x,uy=b.y-a.y;const d=Math.hypot(ux,uy)||1;ux/=d;uy/=d;let vx=uy,vy=-ux,p=null;
  if(s.par.length){p=[0,0];for(const n of s.par){p[0]+=n.x/s.par.length;p[1]+=n.y/s.par.length}if((s.x-p[0])*vx+(s.y-p[1])*vy<0){vx=-vx;vy=-vy}}
  else{const g=(a.par&&a.par[0])||(b.par&&b.par[0]);if(g?((s.x-g.x)*vx+(s.y-g.y)*vy<0):s.kid&&((s.kid.x-s.x)*vx+(s.kid.y-s.y)*vy<0)){vx=-vx;vy=-vy}}
  return{ux,uy,vx,vy,p}};
 const loop=s=>{const {ux,uy,vx,vy,p}=head(s),t=(x,y,u,v)=>P(x+ux*u+vx*v,y+uy*u+vy*v);
  if(!p)return[t(s.x,s.y,-.62,0),t(s.x,s.y,-.42,-.05),t(s.x,s.y,-.2,.16),t(s.x,s.y,.2,.16),t(s.x,s.y,.42,-.05),t(s.x,s.y,.62,0)];
  const mx=(s.x+p[0])/2,my=(s.y+p[1])/2;
  return[t(p[0],p[1],-.5,-.12),t(p[0],p[1],-.12,-.1),t(mx,my,-.2,0),t(s.x,s.y,-.42,.02),t(s.x,s.y,-.2,.24),t(s.x,s.y,.2,.24),t(s.x,s.y,.42,.02),t(mx,my,.2,0),t(p[0],p[1],.12,-.1),t(p[0],p[1],.5,-.12)]};
 const top=s=>{const {ux,uy,vx,vy}=head(s),t=(u,v)=>P(s.x+ux*u+vx*v,s.y+uy*u+vy*v);return[t(-.42,0),t(-.2,.24),t(.2,.24),t(.42,0)]};
 const chain=q=>{const {ux,uy,vx,vy}=head(q),t=(u,v)=>P(q.x+ux*u+vx*v,q.y+uy*u+vy*v);return[t(-.5,.12),t(-.1,.34),t(.3,.3),t(.55,.12)]};
 // at the end of a row the thread turns up to the next one
 const foot=(s,e)=>{const {ux,uy,vx,vy,p}=head(s);return p?[p[0]+ux*.5*e-vx*.12,p[1]+uy*.5*e-vy*.12,ux*e,uy*e]:[s.x+ux*.62*e,s.y+uy*.62*e,ux*e,uy*e]};
 const round=(g,r,c)=>{const o=M.R[r-1],n=M.R[r];if(r<2||!o.length||!n.length)return;const a=foot(o[o.length-1],1),b=foot(n[0],-1),d=.45;curve(g,[P(a[0],a[1]),P(a[0]+a[2]*d,a[1]+a[3]*d),P(b[0]+b[2]*d,b[1]+b[3]*d),P(b[0],b[1])]);ink(g,c)};
 const act=(g,r,j,c)=>{const a=M.A[r][j];if(!r){curve(g,top(a.at[0]));ink(g,c);return}
  if(!j&&a.at.length)round(g,r,c);
  for(const s of a.at){curve(g,loop(s));ink(g,c);if(s.k=='p')for(const q of s.par){curve(g,top(q));ink(g,c)}}
  if(!a.at.length)for(const q of a.of){curve(g,chain(q));ink(g,c)}};
 // the two pins: the loops already made in this row, and those of the row before that still wait
 const pin=(g,L,c)=>{if(!L.length)return;const q=L.map(s=>{const h=head(s);return P(s.x+h.vx*.08,s.y+h.vy*.08)});const e=q.length-1,far=(a,b,k)=>{const d=Math.hypot(a[0]-b[0],a[1]-b[1])||1;return[a[0]+(a[0]-b[0])/d*k*z,a[1]+(a[1]-b[1])/d*k*z]};
  const pts=e?[far(q[0],q[1],.9),...q,far(q[e],q[e-1],.9)]:[[q[0][0]-z,q[0][1]],q[0],[q[0][0]+z,q[0][1]]];curve(g,pts);g.lineCap='round';g.strokeStyle=c;g.lineWidth=Math.max(1.5,.11*z);g.stroke()};
 const pins=(g,r,j,c)=>{const A=M.A[r];const made=[];for(let k=0;k<=j&&k<A.length;k++)made.push(...A[k].at);pin(g,made,c);if(r){const wait=[];for(let k=j+1;k<A.length;k++)wait.push(...A[k].of);pin(g,wait,c)}};
 return{act,pins}}
return{cast,settle,turn,hang,box,pen}})();
