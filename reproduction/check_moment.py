"""Finite independent checks of the random divisor identity and the prime
perturbation. All comparisons are exact. Requires Python >=3.9, audit_singh.py.
"""
from math import gcd, lcm, factorial, prod, isqrt
from fractions import Fraction as F
from pathlib import Path
import csv
from audit_singh import distributions

def primes(H):
    return [i for i in range(2,H+1) if all(i%d for d in range(2,isqrt(i)+1))]
def histograms(H):
    out=[({1:1},{}),({1:1},{})]
    for k,E,O in distributions(H):
        out.append((E,{2*d:v for d,v in O.items()}))
    return out

def divisor_law(H,t):
    # Truncate every prime exponent at floor(log_p H).
    law={1:F(1)}
    for p in primes(H):
        cap=1
        while cap*p<=H:cap*=p
        power=1
        new={}
        while power<=cap:
            mass=F(1,power**t)
            if power<cap:mass-=F(1,(power*p)**t)
            for m,v in law.items():new[m*power]=v*mass
            power*=p
        law=new
    assert sum(law.values())==1
    return law

def identity(H,out):
    hist=histograms(H)
    for t in (1,2,3):
        calc=[F(0) for _ in range(H+1)]
        law=divisor_law(H,t)
        for d,v in law.items():
            # h! times the coefficient in exp(sum_{j|d} z^j/j).
            counts=[1]
            for h in range(1,H+1):
                counts.append(sum(counts[h-j]*(factorial(h-1)//factorial(h-j))
                                  for j in range(1,h+1) if d%j==0))
            for h,c in enumerate(counts):calc[h]+=v*c
        for h,pair in enumerate(hist):
            direct=sum(F(c,m**t) for side in pair for m,c in side.items())
            assert calc[h]==direct
            f=direct/factorial(h)
            out.writerow(['moment',t,h,len(law),f.numerator,f.denominator])
        print('moment t, H, divisor states',t,H,len(law))
def changed(z,p,L):
    # Set the lowest p-digit to the parity; keep the remaining digits modulo L.
    b=z%2
    power=p
    while L%(power*p)==0:power*=p
    other=L//power
    z2=(z+other*(((b-z%p)*pow(other,-1,power))%power))%L
    assert (z2-z)%other==0 and (z2-z)%power==(b-z%p)%power
    return z2

def perturb(H,B,out):
    hist=histograms(H)
    S=factorial(H); L=lcm(*range(1,H+1))
    pset=primes(H)
    checks=positive=0
    for p in (5,7):
        sensitive=[]
        for k,pair in enumerate(hist):
            for parity,side in enumerate(pair):
                for m,num in side.items():
                    if m%p==0:
                        sensitive.append((k,m,parity,num*(S//factorial(k))))
        for z in range(48):
            b=z%2
            if (z-b)%p==0: continue
            y=changed(z,p,L)
            U=V=0
            # Each candidate has a strict part and a jump at k>=r.
            base=[0]*(B+1)
            jumps=[[0]*(H+1) for i in range(B+1)]
            for k,m,parity,w in sensitive:
                e=1 if (z-k-1+parity)%2==0 else -1
                u=m//gcd(m,z-k);v=m//gcd(m,y-k)
                if u==v:continue
                if (z-k)%p==0 and u<=2*B:U+=w
                if (y-k)%p==0 and e<0 and v<=2*B:V+=w
                for i in range(2,B+1):
                    cut=i if e==1 else 2*i
                    base[i]+=e*w*((v<cut)-(u<cut))
                    jumps[i][k]+=e*w*((v==cut)-(u==cut))
            best=[]
            for i in range(2,B+1):
                js=[1] if i<p else [j for j in pset if 2*j<=i<=3*j and j!=p and (z-b)%j!=0]
                assert all(p*j+b<=H for j in js)
                gain=sum(S//(p*j) for j in js)
                value=base[i]
                worst=value
                for r in range(H,-1,-1):
                    value+=jumps[i][r]
                    worst=min(worst,value)
                assert worst>=gain-U-V
                checks+=H+2
                if gain>0:positive+=H+2
                margin=F(worst-(gain-U-V),S)
                out.writerow(['switch',p,z,i,margin.numerator,margin.denominator])
            assert y%p==b
    print('candidate checks, with explicit positive source:',checks,positive)

def periodic(H,K,B):
    # Full and reduced periods for the truncated candidate functions.
    L=lcm(*range(1,H+1))
    Q=L
    large=[p for p in primes(H) if p>K]
    for p in large:
        while Q%p==0: Q//=p
    S=factorial(H)
    data=[]
    for k,pair in enumerate(histograms(H)):
        for parity,side in enumerate(pair):
            for m,num in side.items():
                data.append((k,parity,m,gcd(m,Q),num*(S//factorial(k))))
    def candidates(z,short):
        # Store strict contributions by the first i for which they enter.
        base=[0]*(B+2)
        jumps=[[0]*(H+1) for _ in range(B+1)]
        bound=0
        for k,parity,m,m0,w in data:
            cut=1 if (z-k-1+parity)%2==0 else 2
            e=1 if cut==1 else -1
            u=m//gcd(m0 if short else m,z-k)
            if u>2*B:continue
            if not short:
                bound+=w*sum(m%p==0 and (z-k)%p==0 for p in large)
            i,r=divmod(u,cut)
            if i<=B:
                base[i+1]+=e*w
                if not r:jumps[i][k]+=e*w
        strict=0
        values=[]
        for i in range(1,B+1):
            strict+=base[i]
            v=strict
            values.append(v)
            for jump in reversed(jumps[i]):
                v+=jump
                values.append(v)
        return values,bound
    assert L%Q==0 and Q%2==0
    reduced=[candidates(z,True)[0] for z in range(Q)]
    changed=0
    for z in range(L):
        v,bound=candidates(z,False)
        u=candidates(z,True)[0]
        assert u==reduced[z%Q]
        assert max(abs(a-b) for a,b in zip(u,v))<=bound
        changed+=u!=v
    print('period, reduced, changes, candidate comparisons',L,Q,changed,L*B*(H+2))


if __name__=='__main__':
    with Path(__file__).with_name('moment-switch.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['test','t_or_prime','h_or_residue','states_or_i','value_numerator','value_denominator'])
        identity(24,w)
        perturb(60,16,w)
    periodic(12,3,8)
