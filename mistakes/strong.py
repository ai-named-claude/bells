"""Do the sentences that had to be corrected give themselves away by their words?
The lists of words were written down before the corrections were looked at.
usage: strong.py REPO COMMIT FILE [COMMIT0]   compares FILE before COMMIT (or at COMMIT0) with after"""
import re,sys,subprocess,math
L={'all':'all every everything everybody everyone each whole always any anything'.split(),
   'none':'no none nobody nothing never neither nowhere not cannot'.split(),
   'only':'only just alone single exactly merely'.split(),
   'reason':'because so therefore since thus reason why means shows proves explains'.split(),
   'compare':'more less most least best better worst worse than same equally first last'.split(),
   'must':'must impossible certain certainly clearly clear sure surely obviously of-course'.split()}
def sents(t):
    t=re.sub(r'```.*?```','',t,flags=re.S); out=[]
    for para in re.split(r'\n\s*\n|\n(?=[-*#|] ?)',t):
        para=' '.join(para.split())
        if para.startswith(('|','#')): continue
        out+= [s.strip() for s in re.split(r'(?<=[.!?:])\s+(?=[A-Z"“*(\[])',para) if len(s.split())>3]
    return out
def words(s): return set(re.findall(r"[a-z]+",re.sub(r"n't\b"," not",s.lower().replace('of course','of-course'))))
def main(repo,c,f,c0=None):
    g=lambda r:subprocess.run(['git','-C',repo,'show',f'{r}:{f}'],capture_output=True,text=True,check=True).stdout
    a=sents(g(c0 or c+'~1')); b=set(sents(g(c)))
    bad=[s for s in a if s not in b]; good=[s for s in a if s in b]
    print(f'{repo} {f}: {len(a)} sentences, {len(bad)} changed, {len(good)} kept')
    lb=sum(len(s.split()) for s in bad)/max(1,len(bad)); lg=sum(len(s.split()) for s in good)/max(1,len(good))
    print(f'  words per sentence: changed {lb:.1f}, kept {lg:.1f}')
    for k,w in L.items():
        x=sum(bool(words(s)&set(w)) for s in bad); y=sum(bool(words(s)&set(w)) for s in good)
        rb=sum(len([q for q in re.findall(r"[a-z]+",s.lower()) if q in w]) for s in bad)/max(1,sum(len(s.split()) for s in bad))*100
        rg=sum(len([q for q in re.findall(r"[a-z]+",s.lower()) if q in w]) for s in good)/max(1,sum(len(s.split()) for s in good))*100
        print(f'  {k:8} in {x/max(1,len(bad)):.0%} of changed, {y/max(1,len(good)):.0%} of kept; per 100 words {rb:.2f} / {rg:.2f}')
    return bad,good
if __name__=='__main__': main(*sys.argv[1:])
