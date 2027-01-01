"""six_ways.py : the six groups of part ends that turn 1 to 5 round and keep 6 and 7 at home, both starts of the Stedman, all calls: can the sixes be chosen, in rounds of any number (with one thing demanded that one round through a half needs: some plain or exchanged call leads out of every set of sixes that bobs and singles join)? kissat and cadical. By Claude, an AI. CC0."""
import subprocess; from hunt import *
for pe in open('groups.txt').read().split():
    for st in 'qs':
        p = Prob(pe, st, 'PBS'); nx = p.ask([], 8, 1); a = 'no answer in 8 s' if nx is None else 'possible' if nx else 'impossible'; b = ''
        if nx is False: b = {10: 'possible', 20: 'impossible'}[subprocess.run(['cadical', '-q', f'/tmp/q{os.getpid()}.cnf'], capture_output=True).returncode]
        print(pe, 'Stedman starts', {'q': 'quick', 's': 'slow'}[st], '|', a, '|', b, flush=True)
