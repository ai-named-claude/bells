"""tally.py KNITDIR : how many rows were held against the row before, book by book. Rows that are only "plain" or "pearl" are left out, and so is everything the readers could not read. A lower bound."""
import json, re, subprocess, sys
H = __file__.rsplit('/', 1)[0]+'/'; K = sys.argv[1]+'/'; run = lambda *a: subprocess.run([sys.executable, '-I', *a], capture_output=True, text=True, check=True).stdout
real = lambda s: not re.fullmatch(r'(?i)(plain|pearl|purl|knit)\.?( commence.*)?', s.strip())
L = json.load(open(H+'laces.json')); T = {}
T['Riego 1848'] = sum(real(s) for p in L if p['year'] == 1848 for s in p['rows'])
# the patterns of that book that are not on the page: the rows that check1.py works through whole
c = run(H+'check1.py', K+'58335.txt'); sect = re.split(r'^== ', c, flags=re.M)[1:]; more = 0
import importlib.util
sys.path.insert(0, H)
for s in sect:
    name = s.split(' cast on')[0]
    if name.startswith(('Border for Shetland', 'Chemisette, point', 'Manchette, pattern')): n = len(re.findall(r'^ +\d+ ok .*\[\[', s, re.M))+len(re.findall(r'^ +\d+ ok  \[(\d+)\] -> \[(?!\1\])', s, re.M)); more += n; print('   ', name, n)
T['Riego 1848'] += more
m = run(H+'maltese.py', K+'58335.txt'); n = len(re.findall(r'^ +\d+ \((\d+), (\d+)\)', m, re.M)); print('    Maltese Cross', n); T['Riego 1848'] += n
r = run(H+'rest.py'); n = len(re.findall(r'^  row .* has ', r, re.M)); print('    Chemisette, collar', n); T['Riego 1848'] += n
o = run(H+'riego2.py', K+'36669.txt', '370', '1700'); T['Riego 1846'] = int(re.search(r'before (\d+)\s*$', o)[1])+16+6+12+6                              # and the four edgings of edgings.py, without their plain rows
for k, f, s in (('Lambert, first', 'lambert.py', '33502'), ('Lambert, second', 'lambert.py', '58180'), ('Mee', 'mee.py', '21032')): T[k] = int(re.search(r'before (\d+)\s*$', run(H+f, K+s+'.txt'))[1])
print(T, 'together', sum(T.values()))
