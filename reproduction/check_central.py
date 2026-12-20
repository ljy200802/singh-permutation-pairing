"""Exact finite checks for the signed order bound and the final two added cycles.
Uses Python 3.11+, the standard library and audit_singh.py.
"""
from audit_singh import distributions
from math import lcm, factorial, gcd, isqrt
from collections import Counter
from pathlib import Path
from itertools import combinations_with_replacement
from bisect import bisect_right
import csv

def signed_test():
    N=130
    tested=0
    with Path(__file__).with_name('central-tv.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['n','n_factorial','tv_numerator','twice_max_unmatched','tested_breakpoints'])
        for n,E,Ohalf in distributions(N):
            O={2*m:c for m,c in Ohalf.items()}
            size=factorial(n)
            keys=sorted(set(E)|set(O))
            sig=[0]; mass=[0]; tv=0
            for m in keys:
                x=E.get(m,0); y=O.get(m,0)
                mass.append(mass[-1]+x+y)
                sig.append(sig[-1]+x-y)
                tv+=abs(x-y)
            assert mass[-1]==size and sig[-1]==0
            cuts=sorted(set([0])|set(E)|set(Ohalf)|set(keys))
            deficit=best=0
            for s in cuts:
                deficit+=E.get(s,0)-Ohalf.get(s,0)
                i,j=bisect_right(keys,s),bisect_right(keys,2*s)
                assert 2*deficit==sig[i]+sig[j]-(mass[j]-mass[i])
                best=max(best,deficit)
            assert deficit==0 and 2*best<=tv
            w.writerow([n,size,tv,2*best,len(cuts)])
            tested+=len(cuts)
    print('degrees, cuts:',N-1,tested)

def signed_coeff():
    # Independent enumeration over multiplicities for z^k in exp(-H(z)).
    c=0
    def partitions(n,lo=1):
        if n==0:
            yield ()
        for i in range(lo,n+1):
            for tail in partitions(n-i,i):yield (i,)+tail
    for y in range(2,16):
        Q=lcm(*range(1,y+1))
        D={j for j in range(1,y*y+1) if Q%j==0}
        a=[1]
        for k in range(1,26):
            ak=-sum(a[k-j]*(factorial(k-1)//factorial(k-j)) for j in D if j<=k)
            exact=0
            for part in partitions(k):
                if not D.issuperset(part):continue
                cells=factorial(k)
                for j,m in Counter(part).items():cells//=j**m*factorial(m)
                exact+=(-1)**len(part)*cells
            assert exact==ak
            a.append(ak);c+=1
    print('signed coefficients:',c)

def insertion():
    checks=cases=0
    for m in [1,2,9,30,77,2*3*5*7*11*13]:
        for P in [1,17,19*23]:
            if gcd(m,P)!=1:continue
            for T in range(2000,2600,2):
                for Y in (16,35,64):
                    # Here s=Y*m*P*T. 5Y/4 < j <= 3Y/2.
                    s=Y*m*P*T
                    count=0
                    for j in range(5*Y//4+1,3*Y//2+1):
                        d=T-j
                        if gcd(j,m*P*T)>1 or gcd(d,m*P)>1 or j%2==0:continue
                        assert d%2==1 and gcd(d,j)==1
                        assert lcm(m,P,j,d)==m*P*j*d
                        assert s<m*P*j*d<=2*s
                        checks+=1;count+=1
                    cases+=int(count>0)
    print('successful insertions, nonempty sets:',checks,cases)
if __name__=='__main__':
    signed_coeff()
    insertion()
    signed_test()
