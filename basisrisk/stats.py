"""Rank correlation test with whole-year permutation."""
import numpy as np
from scipy.stats import rankdata

def _z(a,axis=-1):
    r=rankdata(a,axis=axis); r=r-r.mean(axis,keepdims=True); return r/np.sqrt((r**2).mean(axis,keepdims=True))

def panel_test(X,L,n=20000,seed=1):
    """X: (province, year, index), lower = drier. L: (year, province) loss, NaN allowed. One-sided (negative) on the mean
    Spearman over provinces; one common permutation of years; max-statistic (min) adjustment over indices.
    Returns (rho per province x index, mean, p, adjusted p)."""
    X=np.asarray(X,float); L=np.asarray(L,float); ny=L.shape[0]
    rng=np.random.default_rng(seed); perm=np.vstack([np.arange(ny),[rng.permutation(ny) for _ in range(n)]])
    rho=np.empty((n+1,X.shape[0],X.shape[2]))
    for j in range(X.shape[0]):
        l=L[perm,j]; ok=~np.isnan(l); m=int(ok[0].sum())   # (draws, years)
        where=np.nonzero(ok)[1].reshape(n+1,m); zl=_z(np.take_along_axis(l,where,1))
        for k in range(X.shape[2]):
            x=X[j,:,k][where]
            assert (x.std(1)>0).all(); rho[:,j,k]=(_z(x)*zl).mean(1)
    mean=rho.mean(1); obs,q=mean[0],mean[1:]
    p=(1+(q<=obs+1e-12).sum(0))/(n+1); adj=(1+(q.min(1)[:,None]<=obs+1e-12).sum(0))/(n+1)
    return rho[0],obs,p,adj
