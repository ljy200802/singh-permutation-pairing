import csv
from collections import defaultdict
from math import factorial
from pathlib import Path
p=Path(__file__).resolve().parent
def get(name):
    with (p/name).open() as f:return list(csv.DictReader(f))
old={int(r['n']):r for r in get("bands.csv")}
fixed={int(r['n']):r for r in get("cut100.csv")}
found=defaultdict(set)
witnesses={}
compared=resolved=0
rows=get("linear-scan.csv")
assert len(rows)==999*7
for r in rows:
    n,b,s,l,h,sc,f,fr=map(int,r.values())
    ref=fixed[n]
    assert int(ref['center'])==f and int(ref['radius'])<=fr and int(ref['scale'])==sc
    assert bool(s)==(l>0) and l<=h
    if n<=130 and b in [1,2,5,10,100]:
        v=int(old[n]['max_in_band_'+str(b)])
        assert l*factorial(n)<=v*sc<=h*factorial(n)
        compared+=1
    if l<=0<h:
        assert int(old[n]['max_all'])==0
        resolved+=1
    if l>0:
        found[b].add(n)
        witnesses[n]=s
assert all(n in found[1] for n in range(2,1001) if fixed[n]['sign']=='+')
print('exact comparisons',compared,'resolved by exact full maximum',resolved)
for b in sorted(found):
    print('B',b,len(found[b]),'positive witnesses outside fixed cut',[(n,witnesses[n]) for n in sorted(found[b]) if fixed[n]['sign']!='+'])
print('all cuts excluding s<n/2',sum(100*n-(n+1)//2+1 for n in range(2,1001)))
print('all cuts from 1',sum(100*n for n in range(2,1001)))
