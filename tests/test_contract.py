import sys,pathlib,numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).parents[1]/'code'))
from contract import *

def test_payout_shape():
    p=payout([0,2,3,4,5,9],2,4)
    assert list(p)==[0,0,.5,1,1,1]
def test_tied_quantiles_all_or_nothing():
    t,e=terms([1]*99+[2]); assert list(payout([1,2],t,e))==[0,1]
def test_identical_datasets_identical_rows():
    x=np.random.default_rng(0).gamma(5,100,44); d=x>np.quantile(x,.8)
    r=compare({'a':x,'b':x.copy()},d,'a').drop(columns=['dataset','terms'])
    assert (r.nunique()==1).all()
def test_shifted_dataset_differs_only_under_reference_terms():
    x=np.random.default_rng(0).normal(0,1,44); r=compare({'a':x,'b':x+1},x>1,'a').set_index(['dataset','terms'])
    assert abs(r.loc[('b','own'),'burn_cost']-r.loc[('a','own'),'burn_cost'])<1e-9
    assert r.loc[('b','reference'),'burn_cost']>r.loc[('a','own'),'burn_cost']
def test_wrong_payout_counts():
    w=wrong_payouts([0,.5,1,0],[1,1,0,0]); assert (w['hit'],w['damaged_not_paid'],w['paid_not_damaged'],w['chance_hit'])==(1,1,1,1.0)
def test_fitted_close_to_truth_on_large_samples():
    g=np.random.default_rng(2)
    rain=g.gamma(20,40,5000); t,e=terms(-rain); assert abs(fitted_total_rain(rain,t,e)-payout(-rain,t,e).mean())<.01
    run=np.round(g.gumbel(2,.8,5000)).clip(0); assert abs(fitted_run(run,2,4)-payout(run,2,4).mean())<.01
def test_bootstrap_contains_mean():
    x=np.random.default_rng(3).normal(0,1,44); lo,hi=bootstrap(x,.8,2,n=2000); assert lo<=payout(x,.8,2).mean()<=hi
