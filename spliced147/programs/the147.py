"""The 147: the rules of the 41 (Graham John, ringing-theory, 6 February 2012, and in every dodge the treble comes to each of its two places once in course and once out of course),
applied to every treble dodging method, not only to Surprise."""
import collections, contextlib, io
import methods as M
with contextlib.redirect_stdout(io.StringIO()): import filt
def the():
    return sorted(m for m in filt.g if not any('5' in c for c in m[0][:11]))
if __name__=='__main__':
    t=the(); print(len(t)); print(collections.Counter(('4' if m[0][3]=='14' else '-')+('3' if m[0][7]=='36' else '-') for m in t))
    print(len({m[0] for m in t}),'different above and below, lead end apart')
    print('two ends', collections.Counter(collections.Counter(m[0] for m in t).values()))
    print('under',len({m[0][:7] for m in t}),'over',len({m[0][4:] for m in t}), 'middle',collections.Counter(m[0][4:7] for m in t))
