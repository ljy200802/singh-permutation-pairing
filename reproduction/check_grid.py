"""Local arithmetic checks for the five cases of the near-maximum proof.
Python 3.11+, sympy. No asymptotic assumption is tested by these examples.
"""
from decimal import Decimal as D, getcontext
from itertools import product
from math import lcm, prod, factorial, comb, ceil
from fractions import Fraction as F
from collections import Counter
from pathlib import Path
import csv
from sympy import nextprime
getcontext().prec=60
X=10**19
L=D(X).ln()
w=D('1e-7')*X/L**2
H=ceil(2*L)
limit=1-D('.1')/L
low=D('.70')
step=D('.01')/L
top=low+int((limit-low)/step)*step
r=D('.003')/L
def pick(lo,hi,n,j=1):
    v=int(lo**(1/D(j)))
    out=[]
    for _ in range(n):
        v=int(nextprime(v))
        assert lo<=v**j<=hi and v<2**64
        out.append(v)
    return out
def window(j,x,n):
    return pick((x-r)*X/j,(x+r)*X/j,n,j)
A=pick(X-2*w,X-w,12)
B=pick(X+w,X+2*w,H+12)
def weightden(seq):
    return prod(d**m*factorial(m) for d,m in Counter(seq).items())
def sample(kind,x,t,par):
    old=[]; new=[]; keep=[2,3,5,7]; gain=F(1)
    def promote(p,j):
        nonlocal gain
        keep.append(p**(j-1))
        new.append(p**j)
        gain*=p
    def demote(p,j):
        nonlocal gain
        old.append(t*p**j)
        new.append(p**(j-1))
        if t>1:new.append(t)
        keep.extend([p**(j-1)]*par)
        gain/=p
    y=x-D('.023')/L
    if kind=='long':
        old=[4*X+t]
        new=B[:3]
        gain=F(prod(new),old[0])
    elif kind=='batch':
        for p in window(2,top,2*H):demote(p,2)
        new+=B[:H-1];gain*=prod(B[:H-1])
    elif kind=='cube4':
        old=[A[0]];gain/=A[0]
        for p in window(3,y,4):promote(p,3)
    elif kind=='square4':
        old=[A[0]];gain/=A[0]
        for p in window(3,y,3):demote(p,3)
        for p in window(2,x,4):promote(p,2)
    elif kind=='cube3':
        for p in window(2,x-step,2):demote(p,2)
        for p in window(3,y,3):promote(p,3)
    else:raise ValueError(kind)
    assert gain>F(1,2)
    small=kind not in ('long','batch')
    M=ceil(100*L if small else 100*L**2)
    slack=sum(old)-sum(new)
    assert slack-4*M*w > (X*D('.001')/L if small else X*D('.4'))
    # Test seven simultaneous swaps explicitly, and reserve the full length above.
    a=A[-7:];b=B[-7:]
    oldsize=sum(old)+sum(keep)+sum(a)
    if (oldsize-len(old)-len(keep)-len(a))%2==0:keep.append(2)
    source=old+keep+a
    f=slack+sum(a)-sum(b)
    fill=[f] if (len(new)+1-len(old))%2 else [1,f-1]
    target=new+keep+b+fill
    assert min(target)>=1 and sum(source)==sum(target)
    n=sum(target)
    assert (n-len(source))%2==1 and (n-len(target))%2==0
    actual=F(lcm(*target),lcm(*source))
    assert actual>=gain*F(prod(b),prod(a))
    edits=len(old)+len(new)+len(fill)
    assert edits<=(20 if small else 20*L)
    inv=Counter(target)
    inv.subtract(new+fill)
    inv.update(old)
    inv.subtract(b)
    inv.update(a)
    assert min(inv.values())>=0 and inv==Counter(source)
    assert weightden(target)<=2**len(a)*n**(len(new)+len(fill))*weightden(source)
    return [kind,str(x),t,par,M,edits,slack,f,len(fill),float(gain),float(actual)]
def main():
    rows=[]
    for kind in ['long','batch','cube4','square4','cube3']:
        xs=[low] if kind=='cube4' else [top]
        if kind in ('square4','cube3'):xs=[low+step*i for i in [1,150,450,800,1200,1298]]
        for x,t,par in product(xs,[1,2,3,5],[0,1]):
            rows.append(sample(kind,x,t,par))
    for m in range(1,21):
        for a,b in product(range(20,41),range(4,10)):
            assert (comb(b,m)*a**m<=comb(a,m)*b**m)
    for i in [1,2]:
        M=ceil(100*L**i)
        assert 2*7**(ceil(20*L**(i-1))+1)*(3*X**2)**(2*ceil(20*L**(i-1))+40)<8**M
    with Path(__file__).with_name('upper-grid.csv').open('w',newline='') as f:
        wr=csv.writer(f)
        wr.writerow(['case','x','cofactor','repeat','swaps_planned','edits','slack','f','fill_count','lower_ratio_display','actual_ratio_display'])
        wr.writerows(rows)
    print('H, cases, filler counts, minimum lower ratio, binomial checks:',H,Counter(row[0] for row in rows),Counter(row[8] for row in rows),min(row[9] for row in rows),20*21*6)
if __name__=='__main__':main()
