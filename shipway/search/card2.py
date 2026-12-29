"""card2.py BIN SECONDS [ITEMS] [SAVE] : runs card2.cl over the branches in BIN (written by swift ... tips), or goes on from SAVE. Plain Python with ctypes and OpenCL, nothing to install.
When no branch is left to hand out and too many items stand idle, or at the end of the time, all stacks are read back and every open choice becomes a branch of its own; so the work spreads again, and a run can be stopped and taken up.
SAVE holds the branches still to do, the nodes counted so far and the finds. Every call of the card is short (about 30 ms), because a screen may hang on it. Stops at the end of the time or when a file 'halt' appears."""
import array, ctypes as C, os, struct, sys, time
NW, NS, LEV, GW = 107, 227, int(os.environ.get('LEV', 96)), 160; assert LEV <= 150
class Card:
    def __init__(self, defines, group):
        cl = self.cl = C.CDLL('libOpenCL.so.1'); V = C.c_void_p; self.group = group
        for f in ('clCreateContext', 'clCreateCommandQueue', 'clCreateBuffer', 'clCreateProgramWithSource', 'clCreateKernel'): getattr(cl, f).restype = V
        pf, dv, e = V(), V(), C.c_int(); cl.clGetPlatformIDs(1, C.byref(pf), None); cl.clGetDeviceIDs(pf, C.c_ulong(4), 1, C.byref(dv), None)
        self.ctx = V(cl.clCreateContext(None, 1, C.byref(dv), None, None, C.byref(e))); assert e.value == 0, e.value
        self.q = V(cl.clCreateCommandQueue(self.ctx, dv, C.c_ulong(0), C.byref(e))); assert e.value == 0
        src = C.c_char_p(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'card2.cl'), 'rb').read()); pg = V(cl.clCreateProgramWithSource(self.ctx, 1, C.byref(src), None, C.byref(e)))
        if cl.clBuildProgram(pg, 0, None, defines.encode(), None, None): log = C.create_string_buffer(20000); cl.clGetProgramBuildInfo(pg, dv, 0x1183, C.c_size_t(20000), log, None); sys.exit(log.value.decode())
        self.k = V(cl.clCreateKernel(pg, b'work', C.byref(e))); assert e.value == 0; self.bufs = []
    def buf(self, data=None, size=0):
        e = C.c_int(); n = max(4, len(data)*data.itemsize) if data is not None else size; b = C.c_void_p(self.cl.clCreateBuffer(self.ctx, C.c_ulong(1 | (32 if data else 0)), C.c_size_t(n), C.c_void_p(data.buffer_info()[0]) if data else None, C.byref(e))); assert e.value == 0, (e.value, n)
        if data is None:
            z = bytes(min(n, 1 << 24)); p = 0
            while p < n: m = min(len(z), n-p); assert self.cl.clEnqueueWriteBuffer(self.q, b, 1, C.c_size_t(p), C.c_size_t(m), z, 0, None, None) == 0; p += m
        return b
    def free(self, b): self.cl.clReleaseMemObject(b)
    def read(self, b, words, at=0):
        a = array.array('I', bytes(4*words)); assert self.cl.clEnqueueReadBuffer(self.q, b, 1, C.c_size_t(4*at), C.c_size_t(4*words), C.c_void_p(a.buffer_info()[0]), 0, None, None) == 0; return a
    def write(self, b, a): assert self.cl.clEnqueueWriteBuffer(self.q, b, 1, C.c_size_t(0), C.c_size_t(4*len(a)), C.c_void_p(a.buffer_info()[0]), 0, None, None) == 0
    def run(self, items, args):
        for i, a in enumerate(args): r = self.cl.clSetKernelArg(self.k, i, C.c_size_t(C.sizeof(a)), C.byref(a)); assert r == 0, (i, r)
        if os.environ.get('LOC'): r = self.cl.clSetKernelArg(self.k, len(args), C.c_size_t(self.group*1020), None); assert r == 0, r
        r = self.cl.clEnqueueNDRangeKernel(self.q, self.k, 1, None, (C.c_size_t*1)(items), (C.c_size_t*1)(self.group), 0, None, None); assert r == 0, r; r = self.cl.clFinish(self.q); assert r == 0, r
def groups(T):
    """the 240 groups of six nodes to leave and six to enter, their places numbered so that the arcs are: bob j -> j, plain 0 1 2 -> 1 2 0 and 3 4 5 -> 5 3 4, single j <-> j+3. Checked for every arc."""
    TT, ON, go, gi = [0]*1440, [], {}, {}; su = lambda e, k: T[e*6+k]; pr = lambda f, k: T[f*6+3+k]                             # letters: 0 plain, 1 bob, 2 single
    for e in range(1440):
        if e in go: continue
        i = [su(e, 1)]; o = [e]
        for _ in range(2): i.append(su(o[-1], 0)); o.append(pr(i[-1], 1))                                                      # plain from place j goes to place j+1, and there a bob comes from place j+1
        i += [su(x, 2) for x in o]; o += [pr(x, 1) for x in i[3:]]; g = len(ON)//12; ON += o+i
        for j in range(6): assert o[j] not in go and i[j] not in gi; go[o[j]] = (g, j); gi[i[j]] = (g, j)
    assert len(ON) == 2880 and len(go) == len(gi) == 1440
    for e in range(1440):
        g, j = go[e]; TT[e] = g | j << 8 | gi[e][0] << 16 | gi[e][1] << 24
        assert gi[su(e, 1)] == (g, j) and gi[su(e, 2)] == (g, (j+3) % 6) and gi[su(e, 0)] == (g, (j+1) % 3 if j < 3 else 3+(j-4) % 3)
    return array.array('I', TT), array.array('H', ON)
def main():
    path, limit = sys.argv[1], float(sys.argv[2]); items = int(sys.argv[3]) if len(sys.argv) > 3 else 32768; save = sys.argv[4] if len(sys.argv) > 4 else None; group = int(os.environ.get('GROUP', 32))
    f = open(path, 'rb'); ntips, searches, L, codes = struct.unpack('4I', f.read(16)); u16 = lambda n: array.array('H', f.read(2*n)); u32 = lambda n: array.array('I', f.read(4*n)); T, B, SH = u16(8640), u16(1440), u16(540); fw = (codes+31)//32; FORB = u32(searches*fw); tips = u32(ntips*(NW+1)); total = 0; finds = []
    if os.environ.get('RANGE'): lo, hi = map(int, os.environ['RANGE'].split()); tips = tips[lo*(NW+1):hi*(NW+1)]; ntips = hi-lo; assert len(tips) == ntips*(NW+1)
    if save and os.path.exists(save): g = open(save, 'rb'); n, total, nf = struct.unpack('3Q', g.read(24)); tips = array.array('I', g.read(4*n*(NW+1))); finds = [array.array('I', g.read(4*91)) for _ in range(nf)]; ntips = n; print('taken up:', n, 'branches, nodes so far', total)
    c = Card(f'-D LEV={LEV} -D REP={os.environ.get("REP", 3)} -D FW={fw} -D TURNS={os.environ.get("TURNS", 24)}' + (' -D LOC' if os.environ.get('LOC') else ''), group); bT, bB, bS, bF = c.buf(T), c.buf(B), c.buf(SH), c.buf(FORB); bTT, bON = map(c.buf, groups(T)); G, STK = c.buf(size=4*GW*items), c.buf(size=4*NS*LEV*items); found = c.buf(size=4*(1+64*92)); one = C.c_uint
    t0 = time.time(); steps = 300; rounds = 0; last = time.time()
    while ntips:
        tip, res, nxt = c.buf(tips), c.buf(size=4*ntips), c.buf(size=4); c.write(G, array.array('I', bytes(4*GW*items))); t1 = time.time(); calls = 0; stop = False; busy = 0
        while True:
            t = time.time(); c.run(items, [G, STK, tip, res, nxt, one(ntips), one(steps), bT, bB, bS, bF, one(L), one(3**L), found, bTT, bON]); t = time.time()-t; calls += 1; busy += t; steps = max(20, min(20000, int(steps*min(1.5, max(0.5, 0.03/max(t, 1e-3))))))
            if calls % 16 == 0:
                given = c.read(nxt, 1)[0]
                if calls % 256 == 0: assert not c.read(found, 1)[0] >> 31, 'too deep'
                if time.time()-t0 > limit or os.path.exists('halt'): stop = True; break
                if save and time.time()-last > 900: break
                if given >= ntips and time.time()-t1 > 3:
                    act = c.read(G, GW*items)[::GW]; idle = sum(x == 0 for x in act)
                    if idle > items//4: break
        g, r = c.read(G, GW*items), c.read(res, ntips); given = min(c.read(nxt, 1)[0], ntips); assert given >= 0; done = sum(r); part = 0; new = array.array('I'); fo = c.read(found, 1+64*92); assert not fo[0] >> 31, 'too deep'
        for i in range(min(fo[0], 64)): finds.append(fo[1+i*92:1+i*92+91])
        if fo[0]: print('FOUND', fo[0], flush=True); c.write(found, array.array('I', bytes(4)))
        for i in range(0, items, 1024):
            m = min(1024, items-i); S = c.read(STK, m*LEV*NS, i*LEV*NS)
            for j in range(m):
                a = (i+j)*GW
                if not g[a]: continue
                lev = g[a+1]; lev = lev-(1 << 32) if lev >> 31 else lev; part += g[a+2]
                if lev < 0: new += tips[(g[a]-1)*(NW+1):g[a]*(NW+1)]; assert g[a+2] == 0
                for l in range(lev+1):
                    w = g[a+3+l]
                    if w & 0xffff: s = (j*LEV+l)*NS; new += S[s:s+NW]; new.append(w)
        total += done+part; left = tips[given*(NW+1):]; print(f'round {rounds}: branches {ntips}, given out {given}, finished {sum(x > 0 for x in r)}, nodes {done+part:.4g} in {time.time()-t1:.1f} s = {(done+part)/(time.time()-t1):.3g} a second, all {total:.6g}, steps {steps}, calls {calls}, now {len(new)//(NW+1)}+{len(left)//(NW+1)} branches, finds {len(finds)}', flush=True)
        if rounds == 0 and os.environ.get('RES'): open(os.environ['RES'], 'w').write('\n'.join(f'{i} {x}' for i, x in enumerate(r) if x)+'\n')
        tips = new+left; ntips = len(tips)//(NW+1); rounds += 1
        for b in (tip, res, nxt): c.free(b)
        if save and (stop or time.time()-last > 800 or not ntips): last = time.time(); g_ = open(save+'.new', 'wb'); g_.write(struct.pack('3Q', ntips, total, len(finds))); tips.tofile(g_); [x.tofile(g_) for x in finds]; g_.close(); os.replace(save+'.new', save)
        if stop: break
    print('COMPLETE' if not ntips else 'stopped', 'nodes', total, 'finds', len(finds), f'{time.time()-t0:.0f} s')
main()
