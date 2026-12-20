"""Python 3.9+ independent verification of the first triple by exact counts.
Run in the same directory as fixed-cut.csv. No third-party packages.
"""
import csv
from pathlib import Path
from math import factorial
from fractions import Fraction
from collections import Counter

def verify(N=451):
    root=Path(__file__).resolve().parent
    data={int(r['n']):r for r in csv.DictReader((root/'fixed-cut.csv').open())}
    assert sorted(data)==list(range(2,20001))
    def interval(n):
        r=data[n]
        c,t,s=[int(r[key]) for key in ('center','radius','scale')]
        lo,hi=Fraction(n*(c-t),s),Fraction(n*(c+t),s)
        assert lo<=hi
        assert r['sign']==('+' if lo>0 else '-' if hi<0 else '0' if lo==hi==0 else '?')
        return lo,hi
    for n in data:interval(n)
    full=root/'singh-deficit.csv'
    if full.exists():
        with full.open() as fp:
            for r in csv.DictReader(fp):
                n=int(r['n'])
                exact=Fraction(int(r['gap_numerator']),int(r['gap_denominator']))
                lo,hi=interval(n)
                assert lo<=exact<=hi
        print('Full-distribution CSV cross-check passed.')
    starts=[n for n in range(2,19999) if all(data[n+j]['sign']=='+' for j in range(3))]
    assert not any(data[n+3]['sign']=='+' for n in starts if n+3<=20000)
    print('Signs:',Counter(r['sign'] for r in data.values()))
    print('Triple count',len(starts),'starts',starts)
    # Compute exact unscaled counts, using the cycle containing letter 1.
    f=[factorial(i) for i in range(N+1)]
    ways=[[f[i-1]//f[i-j] for j in range(i+1)] for i in range(N+1)]
    target=range(449,N+1)
    counts={n:[0]*(2*n+1) for n in target}
    for d in range(1,2*N+1):
        if d>N and d%2:continue
        div=[j for j in range(1,min(d,N)+1) if d%j==0]
        even=[1]+[0]*N
        odd=[0]*(N+1)
        for i in range(1,N+1):
            e=o=0
            for j in div:
                if j>i:break
                a,b=even[i-j],odd[i-j]
                if j%2==0:a,b=b,a
                e+=ways[i][j]*a
                o+=ways[i][j]*b
            even[i],odd[i]=e,o
        for n in target:
            if d<=n:counts[n][d]+=even[n]
            if d%2==0 and d//2<=n:counts[n][d//2]-=odd[n]
    # Subtract strict divisor contributions instead of using summatory mu.
    for n in target:
        x=counts[n]
        for d in range(1,n+1):
            for j in range(2*d,n+1,d):x[j]-=x[d]
        delta=Fraction(sum(x[1:n+1]),f[n-1])
        lo,hi=interval(n)
        assert 0<lo<=delta<=hi
        print(n,'exact ratio rounded to 12 places:',format(float(delta),'.12f'))
if __name__=='__main__':verify()
