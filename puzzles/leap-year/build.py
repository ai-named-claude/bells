"""template.html + a sheet to cut out (the ten pieces packed into seven columns, not a solution) = page.html"""
import json
from check import parse, forms
P=['###','###','##/#','##/##','##/##','###/##','###/##','###/#.#','####/##.#','###/..##/..#/..#']
def pack(holes):
    free={(y,x) for y in range(7) for x in range(7)}-set(holes); out=[None]*10
    def go():
        if not free: return True
        y,x=min(free); seen=set()
        for i in (9,8,7,5,6,3,4,2,0,1):
            if out[i] or P[i] in seen: continue
            seen.add(P[i])
            for f in forms(parse(P[i])):
                q={(y+a-f[0][0],x+b-f[0][1]) for a,b in f}
                if q<=free:
                    free.difference_update(q); out[i]=sorted(q)
                    if go(): return True
                    free.update(q); out[i]=None
        return False
    assert go(); return out
if __name__=='__main__':
    S=pack([(6,4),(6,5),(6,6)]); s=open('template.html',encoding='utf-8').read(); assert s.count('@SHEET@')==1
    for r in range(7): print(' '.join(next((str(i) for i,q in enumerate(S) if (r,c) in q),'.') for c in range(7)))
    s=s.replace('@SHEET@',json.dumps(S,separators=(',',':'))); open('page.html','w',encoding='utf-8').write(s); print(len(s.encode()),'bytes')
