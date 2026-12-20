from pathlib import Path
from csv import DictReader
from fractions import Fraction
from collections import Counter
root=Path(__file__).resolve().parent
with (root/'cut100.csv').open() as fp:
    vals=list(DictReader(fp))
assert len(vals)==99999
with (root/'fixed-cut.csv').open() as fp:
    prev=list(DictReader(fp))
assert len(prev)==19999 and prev==vals[:len(prev)]
signs={}
for i,r in enumerate(vals,2):
    assert int(r['n'])==i and int(r['scale'])==9999999999995040
    x,y=int(r['center']),int(r['radius'])
    assert y>=0
    s='+' if x>y else '-' if x < -y else '0' if x==y==0 else '?'
    assert s==r['sign'] and s!='?'
    signs[i]=s
print(Counter(signs.values()))
for i in (130,1000,5000,10000,20000,40000,60000,80000,100000):
    ct=sum(signs[j]=='+' for j in range(2,i+1))
    print(i,ct,round(100*ct/(i-1),6))
for l in [2,3,4]:
    seq=[i for i in range(2,100002-l) if all(signs[j]=='+' for j in range(i,i+l))]
    print(l,len(seq),seq[:6])
print('even/odd:',[sum(s=='+' for i,s in signs.items() if i%2==r) for r in [0,1]])
print('closest to zero:',sorted((float(Fraction(int(r['n'])*(abs(int(r['center']))-int(r['radius'])),int(r['scale']))),r['n']) for r in vals[6:])[:3])
