"""Plan P50: the scores of the made-up records worked out a second way, and Part B against results/index_table.txt."""
from pathlib import Path
import re
import numpy as np
import level_choice as lc

R=Path(__file__).resolve().parents[1]

def second(x,loss,q_trigger,q_exit):
    """The same score without judged_payments and gains."""
    n=len(x); pay=np.empty(n); ceil=np.empty(n)
    for t in range(n):
        others=[i for i in range(n) if i!=t]
        start,full=np.quantile(x[others],q_trigger),np.quantile(x[others],q_exit)
        pay[t]=min(1.,max(0.,(x[t]-start)/(full-start)))
        ceil[t]=max(0.,loss[t]-np.quantile(loss[others],.8))
    premium=ceil.sum()/n
    scale=premium/(pay.sum()/n) if pay.sum()>0 else 0.
    worth=lambda wealth:n/sum(1/w for w in wealth)   # certainty equivalent at risk aversion 2
    none=worth(1-loss)
    index=worth(1-loss+scale*pay-(premium if pay.sum()>0 else 0))
    return (index-none)/(worth(1-loss+ceil-premium)-none)

def test_scores_of_made_up_records_worked_out_twice():
    loss,index=lc.made_up()
    for i in range(20):
        s,_=lc.one_record(index[.6][i],loss[i],lc.ceiling_payments(loss[i]))
        for k,q in enumerate(lc.LEVELS.values()):
            assert abs(s[k]-second(index[.6][i],loss[i],*q))<1e-9

def test_part_b_at_20_5_equals_the_index_table():
    new=(R/'results/level_choice.txt').read_text(encoding='utf8')
    old=(R/'results/index_table.txt').read_text(encoding='utf8')
    for key in ('t','r'):
        rib,paid=re.search(rf'^{key}: .*? 20/5 +(\S+) +(\d+)$',new,re.M).groups()
        line=next(l for l in old.splitlines() if l.startswith(f'{key.upper()}: '))
        assert line.split('CHIRPS')[1].replace('[baseline]','').split()[0]==rib
        counts=[l for l in old.splitlines() if l.startswith(f'{key.upper()}: ')][1]
        assert counts.split('CHIRPS')[1].replace('[baseline]','').split()[0]==paid=='81'
