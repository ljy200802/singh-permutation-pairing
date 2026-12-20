from pathlib import Path
import csv
from audit_singh import distributions
with Path(__file__).with_name("upper-tail.csv").open('w',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['n','g','s','odd_tail','even_tail','positive'])
    for n,E,O in distributions(130):
        g=max(max(E),2*max(O))
        # For even g, s=g/2-1 is the final possible strict upper cut.
        s=(g-1)//2
        left=sum(v for k,v in O.items() if k>s)
        right=sum(v for k,v in E.items() if k>s)
        writer.writerow([n,g,s,left,right,int(left>right)])
        if left>right:print(n,g,s,left/right)
