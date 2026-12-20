from pathlib import Path
import csv
from fractions import Fraction as Q
p=Path(__file__).resolve().parent
def read(name):
    with (p/name).open() as f:return list(csv.DictReader(f))
rows=read('singh-deficit.csv')
all_bad={int(x['n']) for x in rows if int(x['failed'])}
fixed={int(x['n']) for x in rows if int(x['signed_gap_at_s_equal_n'])>0}
top={int(x['n']):Q(int(x['odd_tail']),int(x['even_tail'])) for x in read('upper-tail.csv') if int(x['positive'])}
assert not fixed.intersection(top)
assert all_bad-fixed-set(top)=={18} and set(top)<=all_bad
print(sorted(fixed),top)
trials=read('high-switch.csv')
ratios=[Q(int(x['ratio_lower_num']),int(x['ratio_lower_den'])) for x in trials]
assert len(ratios)==6400 and min(ratios)>Q(66129,100000) and max(ratios)<Q(66141,100000)
print(len(ratios),'lower factors:',float(min(ratios)),float(max(ratios)))
