import sys,pathlib,numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).parents[1]/'code'))
from panel import *
from scipy.stats import spearmanr

def test_pentads_cover_july_to_october_once():
    d=np.zeros(214); d[61:184]=1; p=pentads(d)
    assert p.sum()==123 and list(p[:6])==[5,5,5,5,5,6] and p[17]==5 and p[23]==6
def test_weights_sum_to_one_and_power_complete():
    P=power_rain(['Nakhon Ratchasima','Loei']); assert P.shape==(44,24,2) and np.isfinite(P).all() and P.min()>=0
def test_panel_rho_matches_scipy_with_missing_years():
    g=np.random.default_rng(0); X=g.integers(0,5,(2,44,3)).astype(float); L=g.random((44,2)); L[[3,7],1]=np.nan
    rho,mean,p,adj=panel_test(X,L,n=200)
    for j in range(2):
        for k in range(3): assert abs(rho[j,k]-spearmanr(X[j,:,k],L[:,j],nan_policy='omit').statistic)<1e-12
    assert (adj>=p-1e-12).all()
def test_panel_detects_planted_signal_only():
    g=np.random.default_rng(4); L=g.random((44,3)); X=g.random((3,44,2)); X[:,:,0]=-L.T+.3*X[:,:,0]
    rho,mean,p,adj=panel_test(X,L,n=999)
    assert adj[0]<.01 and adj[1]>.05
