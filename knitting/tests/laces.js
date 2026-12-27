// every lace, as printed and as mended. A mended one must fit and come back; a misprint must be noticed.
let bad=0,n=0;for(const p of DATA){const M=Object.keys(p.mend).length||p.whole||p.castm;
 for(const m of M?[0,1]:[0]){const t=m&&p.whole||p.rows.map((r,i)=>m&&p.mend[p.first+i]||r),cast=m&&p.castm||(m&&p.widem?p.widem[0]*3:p.cast),c=Knit.check(cast,t,p.first);n++;say(p.key,m?'mended':'as printed',t.length,'rows',c.ok?'ALL FIT '+cast+' -> '+c.ends:c.why);
  if(m||!M){if(!c.ok||(c.ends!=cast&&p.key!='malines'))bad++}else if(c.ok&&c.ends==p.cast)bad++}}
{const p=DATA.find(p=>p.key=='malines'),c=Knit.check(476,p.rows);if(!(c.ok&&c.ends==251))bad++;say('malines with 476:',c.ends)}
for(const p of DATA)if(p.wide&&p.wide[2]&&p.key!='malines'){const c=Knit.check(p.wide[2],p.rows);say(p.key,'with the number of the book',p.wide[2],c.ok?'fits':c.why);if(!c.ok)bad++}
say(n,'texts',bad?'SOME ARE WRONG '+bad:'ALL GOOD');
