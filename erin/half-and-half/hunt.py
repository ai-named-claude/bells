"""hunt.py SECONDS SEED CALLS TRY GROUPSTART ... : many short tries with kissat for half Erin, half Stedman in equal parts (gen.py), over the given arrangements (PARTEND:START).
When the sixes are chosen but fall into several rounds, part of the choice is freed and solved again, until there is one round. By Claude, an AI, 31 December 2026. CC0."""
import sys, os, subprocess, time, random
from math import gcd; from itertools import combinations; from gen import *
class Prob:
    def __init__(s, pe, start, calls):
        s.pe, s.start, s.calls = pe, start, calls; P = s.P = Parts(pe, start); s.K = K = 840 // P.n; s.half = K // 2
        s.N = [n for n in P.nodes if 'S' in calls or even(n[1]) == (n[0] == 'E')]; s.num = {n: i + 1 for i, n in enumerate(s.N)}; top = len(s.N); C = []; s.cl = {n: P.cls(n[1]) for n in s.N}; mem = {}
        for n in s.N: mem.setdefault(s.cl[n], []).append(n)
        assert len(mem) == K; s.mem = mem; amo = lambda L: C.extend([-a, -b] for a, b in combinations(L, 2)); s.arc = {}; out = {n: [] for n in s.N}; inn = {n: [] for n in s.N}
        for l in mem.values(): C.append([s.num[n] for n in l]); amo([s.num[n] for n in l])
        for n in s.N:
            for c, y, k in P.arcs(n, calls):
                if y in s.num: top += 1; s.arc[top] = (n, c, y, k); out[n].append(top); inn[y].append(top)
        for n in s.N:
            for L in (out[n], inn[n]): C.append([-s.num[n]] + L); C.extend([-a, s.num[n]] for a in L); amo(L)
        for n in P.ends: C.append([s.num[n]])
        # a bob or a single leaves the two last bells where they are and always makes the same next first five: so a cycle of such first rows needs a plain (or an exchanged call) that leads out
        done = set(); s.cycles = 0
        for n in s.N:
            if n in done: continue
            cyc = []; todo = [n]
            while todo:
                m = todo.pop()
                if m in done: continue
                done.add(m); cyc.append(m)
                for c, y, k in P.arcs(m, 'BS'): todo += [y] if c in 'BS' and y in s.num else []
                l = do(m[1], LAST[m[0]])
                for c in 'BS': y = (NEXT[m[0]], P.rep(do(l, CALL[c]))[0]); todo += [y] if y in s.num else []
            ex = [a for m in cyc for a in out[m] if s.arc[a][1] in 'Pbs']; s.cycles += 1
            for m in cyc: C.append([-s.num[m]] + ex)
        E = []
        for l in mem.values():
            top += 1; E.append(top); C.extend([-s.num[n], top if n[0] == 'E' else -top] for n in l)
        s.evar = dict(zip(mem, E)); cnt = {}
        for i, e in enumerate(E):
            new = {}
            for j in range(1, min(i + 1, s.half + 1) + 1):
                top += 1; new[j] = top; a = cnt.get(j); b = cnt.get(j - 1)
                if a: C.append([-a, top])
                if j == 1 or b: C.append(([-b] if j > 1 else []) + [-e, top])
                C.append([-top, e] + ([a] if a else []))
                if j > 1: C.append([-top] + ([a] if a else []) + ([b] if b else []))
            cnt = new
        C += [[cnt[s.half]], [-cnt[s.half + 1]]]; s.C = C; s.top = top; s.txt = ''.join(' '.join(map(str, c)) + ' 0\n' for c in C)
    def sheets(s, halves='Eqs'):
        """every six gets a number: in which part it lies when the half is rung from its beginning. A call that leads k parts on adds k. Each half has to end in another part than it began (for all parts to be rung in one go)."""
        n = s.P.n; v = {k: [s.top + 1 + 7 * 0 + i for i in range(n)] for k in ()}; C = []
        for k in s.mem: v[k] = [s.top + 1 + i for i in range(n)]; s.top += n; C.append(v[k]); C.extend([-a, -b] for a, b in combinations(v[k], 2))
        for q in s.P.ends: C.append([v[s.cl[q]][0]])
        for a, (m, c, y, k) in s.arc.items():
            if m[0] not in halves: continue
            for i in range(n):
                if c in 'bs':
                    if gcd(i + k, n) != 1: C.append([-a, -v[s.cl[m]][i]])
                else: C.append([-a, -v[s.cl[m]][i], v[s.cl[y]][(i + k) % n]])
        s.C += C; s.txt += ''.join(' '.join(map(str, c)) + ' 0\n' for c in C)
    def ask(s, extra, sec, seed):
        f = f'/tmp/q{os.getpid()}.cnf'
        with open(f, 'w') as h: h.write(f'p cnf {s.top} {len(s.C) + len(extra)}\n' + s.txt + ''.join(' '.join(map(str, c)) + ' 0\n' for c in extra))
        try: o = subprocess.run(['kissat', '-q', '--sat', f'--seed={seed}', f], capture_output=True, text=True, timeout=sec)
        except subprocess.TimeoutExpired: return None
        if o.returncode == 20: return False
        assert o.returncode == 10, o.stderr[:200]; on = {int(x) for l in o.stdout.split('\n') if l.startswith('v') for x in l.split()[1:]}; nx = {s.arc[a][0]: s.arc[a] for a in s.arc if a in on}; assert len(nx) == s.K; return nx
    def rounds(s, nx):
        rest = set(nx); R = []
        while rest:
            a = ('E', X0) if ('E', X0) in rest else min(rest); w = []
            while a in rest: rest.discard(a); w.append(a); a = nx[a][2]
            R.append(w)
        return R
def report(p, nx, T):
    P = p.P; res = []
    for a in (('E', X0), (p.start, Y)):
        t = ''; k = 0
        while True:
            _, c, a, d = nx[a]; t += c; k += d
            if c in 'bs': break
        res.append((t, k % P.n))
    (e, ke), (st, ks) = res; good = len(e) == p.half and gcd(ke, P.n) == 1 == gcd(ks, P.n)
    print(p.pe, p.start, p.calls, 'ONE ROUND' if good else 'one round, but wrong turns', ke, ks, 'singles', e.count('S'), st.count('S'), f'{time.time() - T:.0f} s\nERIN {e}\nSTEDMAN {st}', flush=True); return good
def join(p, nx, rnd, T, until, held=()):
    """from a choice of sixes to one round: free a part of it, ask again, with the demand that some call leads out of every round ever seen"""
    R = p.rounds(nx); best = len(R); print(p.pe, p.start, p.calls, 'sixes chosen,', best, f'rounds, {time.time() - T:.0f} s', flush=True); fr = p.K // 2; go = 0; seen = {}
    if not hasattr(p, 'from_'):
        p.from_ = {}
        for a, (n, c, y, k) in p.arc.items(): p.from_.setdefault(p.cl[n], []).append((p.cl[y], a))
    cut = lambda U: [a for u in U for v, a in p.from_[u] if v not in U]
    while time.time() < until:
        go += 1
        if len(R) == 1 and report(p, nx, T): return True
        used = {next_arc(p, nx, n) for n in nx}; bad = []
        if len(R) > 1:
            for w in R:
                U = frozenset(p.cl[n] for n in w)
                if U not in seen: seen[U] = cut(U)
                bad.append(U)
            hold = [c for U, c in seen.items() if U not in bad and any(a in used for a in c)]        # these are kept: they hold already
            ask = [U for U in bad if rnd.random() < .5] or [rnd.choice(bad)]
            extra = [seen[U] for U in ask] + hold
        else: extra = [[-p.num[n] for n in nx]]
        cl = {n: p.cl[n] for n in nx}; keep = set(rnd.sample(sorted(set(cl.values())), p.K - fr)); extra += [[p.num[n]] for n in nx if cl[n] in keep]; extra += held
        new = p.ask(extra, 4, rnd.randrange(10 ** 6))
        if new is None: fr = max(p.K // 5, fr - 2); continue
        if new is False: fr = min(p.K - 5, fr + 1); continue
        q = p.rounds(new)
        if len(q) <= len(R) + (rnd.random() < .2): nx, R = new, q
        if len(R) < best or go % 200 == 0:
            if len(R) < best: print('STATE', p.pe, p.start, int(p.calls == 'PB'), *(n[0] + ''.join(str(b + 1) for b in n[1]) for n in nx))
            best = min(best, len(R)); print('  ', p.pe, p.start, best, 'rounds (now', len(R), 'of', sorted(len(w) for w in R), ')', go, 'steps, free', fr, ',', len(seen), 'demands,', f'{time.time() - T:.0f} s', flush=True)
def next_arc(p, nx, n):
    if not hasattr(p, 'arcno'): p.arcno = {(m, c, y): a for a, (m, c, y, k) in p.arc.items()}
    m, c, y, k = nx[n]; return p.arcno[m, c, y]
if __name__ == '__main__':
    T = time.time(); sec, seed, calls, short = float(sys.argv[1]), int(sys.argv[2]), sys.argv[3], float(sys.argv[4]); rnd = random.Random(seed); L = sys.argv[5:]
    dead = set(); pr = {}; tries = 0
    while time.time() - T < sec:
        g = rnd.choice([x for x in L if x not in dead] or sys.exit('nothing left'))
        if g not in pr: pr[g] = Prob(*g.split(':'), calls)
        nx = pr[g].ask([], short, rnd.randrange(10 ** 6)); tries += 1
        if nx is False: dead.add(g); print('impossible:', g, flush=True)
        elif nx and join(pr[g], nx, rnd, T, min(T + sec, time.time() + 300)): break
        if len(pr) > 12: pr.pop(next(iter(pr)))
    print('seed', seed, 'tries', tries, f'{time.time() - T:.0f} s', flush=True)
