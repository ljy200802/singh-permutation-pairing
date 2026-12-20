"""Exact deficiency for Singh (11), with an independent divisor check.
Python >=3.9, standard library. python audit_singh.py [limit=130] [crosscheck=60]
"""
from collections import defaultdict
from math import lcm, factorial, gcd
from pathlib import Path
from itertools import permutations
import csv,sys

def feasible(n):
    # Prime-power cost of m, plus two when an even length needs a parity correction.
    primes=[]
    for p in range(2,n+1):
        if all(p%q for q in primes):
            primes.append(p)
    def extend(start,room,m):
        yield m
        for i in range(start,len(primes)):
            p=primes[i]
            if p>room:break
            power=p
            while power+(2 if p==2 else 0)<=room:
                yield from extend(i+1,room-power-(2 if p==2 else 0),m*power)
                power*=p
    return sorted(extend(0,n,1))

def distributions(limit):
    hist=[({1:1},{})]
    for n in range(1,limit+1):
        pair=(defaultdict(int),defaultdict(int))
        c=1
        for j in range(1,n+1):
            for side in [0,1]:
                out=pair[side^((j-1)%2)]
                for m,v in hist[n-j][side].items():
                    out[lcm(j,m)]+=v*c
            c*=n-j
        hist.append(pair)
        if n>=2:
            assert all(m%2==0 for m in pair[1])
            yield n,pair[0],{m//2:v for m,v in pair[1].items()}

def divides(n,d):
    # Number of permutations with order dividing d, split by sign.
    lengths=[j for j in range(1,n+1) if d%j==0]
    E,O=[1],[0]
    for i in range(1,n+1):
        e=o=0
        for j in lengths:
            if j>i:break
            c=factorial(i-1)//factorial(i-j)
            a,b=E[i-j],O[i-j]
            if j%2==0:a,b=b,a
            e+=c*a
            o+=c*b
        E.append(e)
        O.append(o)
    return E[n],O[n]

def arithmetic(n):
    rows=[]
    for m in feasible(n):
        a,b=divides(n,m)[0],divides(n,2*m)[1]
        for d,e,o in rows:
            if m%d==0:
                a-=e
                b-=o
        assert a>0 and b>=0
        rows.append((m,a,b))
    return {m:a for m,a,b in rows},{m:b for m,a,b in rows if b}

def brute(n):
    E,O=defaultdict(int),defaultdict(int)
    for p in permutations(range(n)):
        seen=set()
        length=1
        parity=0
        for i in range(n):
            if i in seen:continue
            j=0
            while i not in seen:
                seen.add(i)
                j+=1
                i=p[i]
            length=lcm(length,j)
            parity^=(j-1)%2
        if parity:O[length//2]+=1
        else:E[length]+=1
    return E,O

def run(limit,check):
    with Path(__file__).with_name('singh-deficit.csv').open('w',newline='',encoding='utf-8') as fp:
        wr=csv.writer(fp)
        wr.writerow(['n','failed','first_max_cutoff_s','minimum_unmatched','signed_gap_at_s_equal_n','gap_numerator','gap_denominator'])
        allbad=[]; fixed=[]
        for n,E,O in distributions(limit):
            assert sum(E.values())==sum(O.values())==factorial(n)//2
            assert O.keys()<=E.keys()
            if n<=check:
                assert (dict(E),dict(O))==arithmetic(n)
            if n<=8:
                assert (E,O)==brute(n)
            total=best=w=gap=0
            for m in sorted(E):
                total+=E[m]-O.get(m,0)
                if total>best:best=total;w=m
                if m<=n:gap=total
            assert total==0
            if best:allbad.append(n)
            if gap>0:fixed.append(n)
            den=factorial(n-1)
            g=gcd(gap,den)
            wr.writerow([n,int(best>0),w,best,gap,gap//g,den//g])
        print('All bad',allbad)
        print('Fixed cutoff bad',fixed)
        print('Done',limit,'divisor crosscheck',min(check,limit),'brute',min(8,limit))
if __name__=='__main__':
    run(int(sys.argv[1]) if len(sys.argv)>1 else 130,int(sys.argv[2]) if len(sys.argv)>2 else 60)
