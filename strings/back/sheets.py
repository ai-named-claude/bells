"""sheets.py : roth/sheets.json, what the page needs to lay a made string onto Roth's drawing: the traced string as a curve in space (shape.py) and where the picture lies.
D: key in roth.js: (tracing in drawn/, reading of the crossings that a hand hides, turned over so that the thumbs are above)"""
import json, os, struct, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import trace as T; from shape import shape, S
D = dict(cassowary=('r47', ''), cockatoos=('r53', ''), duck=('r56', ''), shrimps=('r82', 'ba', True), log=('r86', ''), limb=('r91', ''), clouded=('r101', 'b'), sun=('r102', ''), star=('r107', 'ab'), river=('r114', ''), spear4=('r121m', '', True))
def drawn(fig, hidden='', turned=False):
    "the traced drawing as a line of crossings"
    way, over = [l for l in open(f'{H}/drawn/{fig}.txt').read().split('\n') if l.strip()][:2]; over = over.strip()
    for c in hidden: over = over.replace('?', c, 1)
    return dict(T.lines(T.parse(way), over))['turned over top-bottom' if turned else 'as drawn']
if __name__ == '__main__':
    top = json.load(open(H+'/../roth/top.json')); out = {}
    for k, (fig, *more) in D.items():
        way = [l for l in open(f'{H}/drawn/{fig}.txt').read().split('\n') if l.strip()][0]; ys = [y for w in T.parse(way)[1] for _, y in w]; mid = (min(ys)+max(ys))/2; turned = len(more) > 1 and more[1]
        w, h = struct.unpack('>II', open(f'{H}/../roth/{k}.png', 'rb').read(24)[16:]); s = 1400/w      # points of the tracing for one of the picture
        out[k] = dict(shape(fig, *more), box=[round(v, 3) for v in (-700/S, (top[k]-mid)/S, 1400/S, h*s/S)], turned=turned)      # left, upper edge, width, height in the measure of string.js, before turning over
    open(H+'/../roth/sheets.json', 'w').write(json.dumps(out, separators=(',', ':'))); print(len(out), 'sheets', os.path.getsize(H+'/../roth/sheets.json')//1000, 'kB'); [print(k, v['box'], v['corners']) for k, v in out.items()]
