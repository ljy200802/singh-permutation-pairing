"""Check the reduction to candidate thresholds for the truncated model.
Only finite equalities are tested. Python 3.9+, standard library.
"""
from math import gcd,lcm,factorial
from audit_singh import distributions
from collections import defaultdict
def test(K=10, B=4):
    hist=[({1:1},{}),({1:1},{})]
    for k,E,O in distributions(K):
        hist.append((E,{2*m:c for m,c in O.items()}))
    first=(2*B+1)*(K+1)+1
    for n in range(first,first+1000):
        den=factorial(K)*lcm(*range(n-K,n+1))
        raw=defaultdict(int)
        reduced=defaultdict(int)
        for k,(E,O) in enumerate(hist):
            ell=n-k
            for parity,group in enumerate((E,O)):
                sign=(-1)**(ell-1+parity)
                c=1 if sign>0 else 2
                for m,count in group.items():
                    value=sign*count*n*(den//(ell*factorial(k)))
                    order=lcm(ell,m)
                    assert order%c==0
                    raw[order//c]+=value
                    u=m//gcd(m,ell)
                    for i in range(1,B+1):
                        if u<c*i:
                            reduced[i,K+1]+=value
                        elif u==c*i:
                            reduced[i,k]+=value
        s0=(n+1)//2
        total=sum(v for s,v in raw.items() if s<s0)
        best=None
        for s in range(s0,B*n+1):
            total+=raw.get(s,0)
            if best is None or total>best:best=total
        candidate=None
        for i in range(1,B+1):
            total=0
            for r in range(K+1,-1,-1):
                total+=reduced[i,r]
                if candidate is None or total>candidate:candidate=total
        assert best==candidate,(n,best,candidate)
    print('Weighted candidates equal all-threshold maximum:',K,B,first,first+999)
if __name__=='__main__':
    test()
    test(8,1)
    test(6,10)
