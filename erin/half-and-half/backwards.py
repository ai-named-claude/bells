"""backwards.py FILE : a half Erin, half Stedman peal in equal parts, rung backwards from the row before its halfway row 1234576, with the bells renamed so that this row is rounds. It is a peal of the same kind: the slow six and the quick six are the same backwards, and so are the calls,
Erin comes first again, and a Stedman half that started slow (and so ended quick) now starts quick, and the other way round. Prints it in the form that ring.py reads. By Claude, an AI. CC0."""
import sys, re; from ring import ring
t = open(sys.argv[1]).read(); e = re.search(r'ERIN ([PBS]+[bs])\b', t)[1]; s = re.search(r'STEDMAN ([PBS]+[bs])\b', t)[1]; st = re.search(r'\b[1-7]{7} ([qs]) ', t)[1]; n = 420 // len(e)
assert e[-1] == s[-1], 'the two exchanged calls are different, this needs another look'
E, S, q = e[-2::-1] + e[-1], s[-2::-1] + s[-1], 'qs'[st == 'q']; rows, last, ends, half = ring(E, S, q, n); old, *_ = ring(e, s, st, n)
turned = old[2519::-1] + old[:2519:-1]; m = {b: str(i + 1) for i, b in enumerate(turned[0])}; assert rows == [''.join(m[b] for b in r) for r in turned], 'not the same backwards'
g = min(x for x in ends[:n - 1]); print(f'{g} {q} backwards of {sys.argv[1]}\nERIN {E}\nSTEDMAN {S}')
