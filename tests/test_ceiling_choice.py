"""Plan P53: the scores of made-up records worked out a second way, and the figures the plan names."""
from pathlib import Path
import re
import numpy as np
import ceiling_choice as cc

R=Path(__file__).resolve().parents[1]
TEXT=(R/'results/ceiling_choice.txt').read_text(encoding='utf8')

def second(x,loss,contract,rho):
    """The same score without gains and ceiling_payments; None where it cannot be worked out."""
    n=len(x); pay=np.empty(n); top=np.empty(n)
    for t in range(n):
        others=[i for i in range(n) if i!=t]
        start,full=np.quantile(x[others],.8),np.quantile(x[others],.95)
        pay[t]=min(1.,max(0.,(x[t]-start)/(full-start)))
        q={'70th':.7,'80th':.8,'90th':.9}.get(contract)
        top[t]=loss[t] if q is None else max(0.,loss[t]-np.quantile(loss[others],q))
    premium=top.sum()/n
    scale=premium/(pay.sum()/n) if pay.sum()>0 else 0.
    def worth(w):
        if min(w)<=0: return np.nan
        if rho==1: return np.exp(sum(np.log(v) for v in w)/n)
        return (sum(v**(1-rho) for v in w)/n)**(1/(1-rho))
    none=worth(1-loss)
    a=worth(1-loss+scale*pay-(premium if pay.sum()>0 else 0))-none
    b=worth(1-loss+top-premium)-none
    return a/b if b>1e-12 and not np.isnan(a) else None

def test_first_records_worked_out_twice():
    loss,index=cc.made_up()
    for i in range(20):
        x=index[.6][i]
        got=cc.scores(cc.judged_payments(x),loss[i],cc.ceilings(loss[i]))
        for v,(c,rho) in zip(got,cc.PAIRS):
            other=second(x,loss[i],c,rho)
            assert np.isnan(v) if other is None else abs(v-other)<1e-9

def test_the_figures_named_in_the_plan():
    medians=[re.search(rf'^ *{r} +80th +2 +(\S+)',TEXT,re.M).group(1) for r in ('0.0','0.3','0.6','0.9')]
    assert medians==['-0.345','-0.095','+0.296','+0.757']
    b=lambda name,contract:re.search(rf'^{name} +{contract} +2 +(\S+) +(\S+)$',TEXT,re.M).groups()
    assert b('example index','80th')==('-0.356','8.6')
    assert b('example index','whole loss')[0]=='-7.963'
    assert b('loss itself','80th')[0]=='+0.953' and b('loss itself','whole loss')[0]=='-4.327'
    assert TEXT.startswith('For information. The tool keeps the 80th percentile and risk aversion 2; no other choice is recommended here.\n')
