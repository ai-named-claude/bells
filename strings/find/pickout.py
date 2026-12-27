"""python3 pickout.py FINDS OUT ID ... : only these lines of FINDS, in this order, with their number as "id" (sheet.py then shows them; its own numbers are places in the new file)."""
import json, sys
L = [l for l in open(sys.argv[1]) if l[0] == '{']; open(sys.argv[2], 'w').write(''.join(json.dumps({**json.loads(L[int(i)]), 'id': int(i)})+'\n' for i in sys.argv[3:]))
