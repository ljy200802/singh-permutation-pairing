"""Finite check of the five-cycle replacement, not a check of the asymptotic threshold.
Python 3.11+ standard library. Decimal is used only for choosing the examples.
Every asserted order, weight, parity and inverse is computed by integer arithmetic.
"""
from decimal import Decimal as D,getcontext
from fractions import Fraction
from math import factorial,prod,lcm,isqrt
from collections import Counter
from itertools import combinations,product
from pathlib import Path
import csv
getcontext().prec=70
X=10**17
def interval(j,signs):
    x=D(X)
    return [(x/j*(1+(-D(j).ln()+D(v)/32)/x.ln()))**(1/D(j)) for v in signs]
def primes(j,signs,limit):
    lo,hi=interval(j,signs)
    out=[]
    for v in range(int(lo)+1,int(hi)+1):
        if all(v%i for i in range(2,isqrt(v)+1)):
            out.append(v)
            if len(out)==limit:break
    assert len(out)==limit
    return out
def z(seq):
    return prod(v**a*factorial(a) for v,a in Counter(seq).items())
def run():
    P=primes(2,(-2,-1),5);R=primes(3,(1,2),5)
    print('P',P,'R',R)
    stats=[]
    with Path(__file__).with_name('high-switch.csv').open('w',newline='') as out:
        writer=csv.writer(out)
        writer.writerow(['p1','p2','r1','r2','r3','t1','t2','t3','n','f','source_order','target_order','ratio_lower_num','ratio_lower_den','weight_num','weight_den'])
        for p,r,t in product(combinations(P,2),combinations(R,3),product((1,2,3,5),repeat=3)):
            old=[v**2 for v in p]+[u*v**2 for u,v in zip(t,r)]
            new=list(p)+[v**3 for v in r]
            f=sum(old)-sum(new)
            assert max(p)<f<min(v*v for v in p)
            # Spare witnesses for cofactors, duplicate small primes and filler.
            keep=[2,3,5,p[0],p[1],p[1]]
            if (sum(old+keep)-len(old+keep))%2==0:keep.append(2)
            source=old+keep; target=new+[f]+keep
            n=sum(source)
            assert n==sum(target) and (n-len(source))%2==1 and (n-len(target))%2==0
            a,b=lcm(*source),lcm(*target)
            assert b*prod(p)% (a*prod(r))==0
            assert b*prod(p)>=a*prod(r) and 2*prod(r)>prod(p)
            assert all(b%(v*v)!=0 for v in p)
            assert all(b%(v**3)==0 for v in r)
            q=Fraction(z(source),z(target))
            w=Counter(source)
            expected=Fraction(prod(p)*prod(t),prod(r)*f*(w[f]+1)*prod(w[v]+1 for v in p))
            assert q==expected
            inv=Counter(target)
            inv.subtract(new+[f])
            assert min(inv.values())>=0
            inv.update(old)
            assert inv==Counter(source)
            writer.writerow([*p,*r,*t,n,f,a,b,prod(r),prod(p),q.numerator,q.denominator])
            stats.append((Fraction(prod(r),prod(p)),f,q))
    print('cases',len(stats))
    for v in zip(*stats):print(float(min(v)),float(max(v)))
if __name__=='__main__':run()
