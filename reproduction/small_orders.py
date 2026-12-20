"""Exact audit of all positive integer thresholds 2*s<n.
Run with Python 3.9+: python small_orders.py [1000]
All counts use the same denominator N!, even when the ambient size is smaller.
"""
from pathlib import Path
from math import factorial
import csv,sys

def dividing(d,N,S):
    lengths=[j for j in range(1,d+1) if d%j==0]
    E=[S]+[0]*N
    O=[0]*(N+1)
    for i in range(1,N+1):
        a=b=0
        for j in lengths:
            if j>i:break
            u,v=E[i-j],O[i-j]
            if j%2==0:u,v=v,u
            a+=u;b+=v
        E[i],r=divmod(a,i)
        O[i],t=divmod(b,i)
        assert r==t==0
    return E,O

def main(N):
    S=factorial(N)
    top=(N-1)//2
    total=[0]*(N+1)
    maxdiff=[None]*(N+1)
    maxjump=[None]*(N+1)
    where=[0]*(N+1)
    jumps={}
    freq=[0,0,0]
    jf=[0,0,0]
    cases=0
    for d in range(1,top+1):
        E=dividing(d,N,S)[0]
        O=dividing(2*d,N,S)[1]
        L=[jumps[j] for j in range(1,d) if d%j==0]
        raw=[0]*(N+1)
        for n in range(2*d+1,N+1):
            step=E[n]-O[n]-sum(v[n] for v in L)
            raw[n]=step
            total[n]+=step
            if maxdiff[n] is None or total[n]>maxdiff[n]:
                maxdiff[n]=total[n];where[n]=d
            if maxjump[n] is None or step>maxjump[n]:maxjump[n]=step
            freq[(total[n]>0)-(total[n]<0)+1]+=1
            jf[(step>0)-(step<0)+1]+=1
            cases+=1
        if 2*d<=top:jumps[d]=raw
    assert cases==sum((i-1)//2 for i in range(3,N+1))
    out=Path(__file__).with_name('small-orders.csv')
    with out.open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['n','thresholds','first_s_at_max','max_D','max_jump'])
        for n in range(3,N+1):
            factor=S//factorial(n)
            a,r=divmod(maxdiff[n],factor)
            b,t=divmod(maxjump[n],factor)
            assert r==t==0
            w.writerow([n,(n-1)//2,where[n],a,b])
    print('total',cases,'negative/zero/positive:',freq,'jump:',jf)
    print('n with nonnegative max:',[n for n in range(3,N+1) if maxdiff[n]>=0][:20])
if __name__=='__main__':main(int(sys.argv[1]) if len(sys.argv)>1 else 1000)
