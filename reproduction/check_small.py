"""Cross-check the small-threshold table against the full cycle-order recursion."""
import csv
from pathlib import Path
from audit_singh import distributions
def check():
    with Path(__file__).with_name('small-orders.csv').open() as f:
        table={int(row['n']):row for row in csv.DictReader(f)}
    assert set(table)==set(range(3,1001))
    for n,r in table.items():
        assert int(r['thresholds'])==(n-1)//2
        assert int(r['first_s_at_max'])==1
        assert int(r['max_D'])<0 and int(r['max_jump'])<0
    cnt=0
    for n,E,O in distributions(130):
        if n<3:continue
        jumps=[E.get(s,0)-O.get(s,0) for s in range(1,(n-1)//2+1)]
        gaps=[sum(jumps[:j+1]) for j in range(len(jumps))]
        cnt+=len(jumps)
        r=table[n]
        assert int(r['first_s_at_max'])==gaps.index(max(gaps))+1
        assert int(r['max_D'])==max(gaps)
        assert int(r['max_jump'])==max(jumps)
    print('full distribution cross-checks',cnt,'total thresholds',sum(int(r['thresholds']) for r in table.values()))
if __name__=='__main__':check()
