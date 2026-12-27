"""Rainfall index contract: payout, price and wrong payouts.
x is always "dryness": larger means drier. Payout is a share of the sum insured (0..1)."""
import numpy as np,pandas as pd
from scipy import stats,optimize

def payout(x,trigger,exit):
    """0 at or below trigger, 1 at or above exit, linear between."""
    assert exit>trigger
    return np.clip((np.asarray(x,float)-trigger)/(exit-trigger),0,1)

def terms(x,q_trigger=.80,q_exit=.95):
    a,b=np.quantile(x,(q_trigger,q_exit))
    return float(a),float(b if b>a else a+1e-9)   # tied quantiles: all-or-nothing above the trigger

def premium(pay,k=.2):
    """Expected payout plus k standard deviations. k is an assumption."""
    return float(np.mean(pay)+k*np.std(pay))

def fitted_total_rain(total,trigger,exit):
    """Expected payout when total rain is gamma distributed; trigger and exit are in dryness units (-mm)."""
    a,_,s=stats.gamma.fit(total,floc=0); d=stats.gamma(a,scale=s)
    u=(np.arange(200000)+.5)/200000
    return float(payout(-d.ppf(u),trigger,exit).mean())

def fitted_run(run,trigger,exit):
    """Expected payout when the longest run is a Gumbel variable rounded to whole periods (maximum likelihood)."""
    run=np.asarray(run,float); K=np.arange(0,int(run.max())+40)
    def pmf(m,b):
        F=stats.gumbel_r.cdf(K+.5,m,b); p=np.diff(np.r_[0,F]); p[-1]+=1-F[-1]; return p
    nll=lambda t:-np.log(np.maximum(pmf(t[0],np.exp(t[1]))[run.astype(int)],1e-300)).sum()
    r=optimize.minimize(nll,(run.mean(),0.),method='Nelder-Mead',options={'xatol':1e-8,'fatol':1e-10,'maxiter':2000}); assert r.success
    return float((pmf(r.x[0],np.exp(r.x[1]))*payout(K,trigger,exit)).sum())

def bootstrap(x,trigger=None,exit=None,n=10000,seed=1):
    """95% interval of burn cost over resampled years. Terms fixed if given, else re-estimated in each draw."""
    x=np.asarray(x,float); S=x[np.random.default_rng(seed).integers(0,len(x),(n,len(x)))]
    m=[payout(s,*((trigger,exit) if trigger is not None else terms(s))).mean() for s in S]
    return tuple(float(v) for v in np.quantile(m,(.025,.975)))

def wrong_payouts(pay,damaged):
    paid=np.asarray(pay)>0; d=np.asarray(damaged,bool)
    return dict(paid=int(paid.sum()),damaged=int(d.sum()),hit=int((paid&d).sum()),
                damaged_not_paid=int((d&~paid).sum()),paid_not_damaged=int((paid&~d).sum()),
                chance_hit=float(paid.sum()*d.sum()/len(d)))

def compare(datasets,damaged,reference,k=.2):
    """datasets: {name: dryness series, same years}. Each priced with its own terms and with the reference's terms."""
    rows=[]
    for name,x in datasets.items():
        for how,src in (('own',name),('reference',reference)):
            t,e=terms(datasets[src]); p=payout(x,t,e)
            rows.append(dict(dataset=name,terms=how,trigger=t,exit=e,burn_cost=float(p.mean()),premium=premium(p,k),**wrong_payouts(p,damaged)))
    return pd.DataFrame(rows)
