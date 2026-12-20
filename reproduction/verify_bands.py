"""Exact band maxima for n up to 130, using the full distribution."""
import csv
from pathlib import Path
from audit_singh import distributions
def run():
    root=Path(__file__).resolve().parent
    with (root/'singh-deficit.csv').open() as f:
        old={int(r['n']):r for r in csv.DictReader(f)}
    Bs=(1,2,5,10,100)
    bad={b:[] for b in Bs}
    with (root/'bands.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['n','D_n_at_n']+['max_in_band_'+str(b) for b in Bs]+['max_all'])
        for n,E,O in distributions(130):
            lo=(n+1)//2
            cuts=sorted(set(E)|set(O)|{lo,n})
            a=0
            by_s={}
            for s in cuts:
                a+=E.get(s,0)-O.get(s,0)
                by_s[s]=a
            assert by_s[n]==int(old[n]['signed_gap_at_s_equal_n'])
            assert max(by_s.values())==int(old[n]['minimum_unmatched'])
            vals=[]
            for b in Bs:
                best=max(v for k,v in by_s.items() if lo<=k<=b*n)
                vals.append(best)
                if best>0:bad[b].append(n)
            out.writerow([n,by_s[n],*vals,max(by_s.values())])
    print(bad)
if __name__=='__main__':run()
