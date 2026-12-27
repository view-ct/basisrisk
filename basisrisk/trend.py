"""Slowly changing level of a yearly series: robust locally weighted straight lines (LOWESS, as described by Lu, Carbone and Gao 2017).
Used by drift.py for the second result without the drift and by userdata.py for the loss of a yield file; tried on made-up records. Settings fixed before any result was seen (METHOD.md):
two thirds of the years, tricube weights, two robust rounds."""
import numpy as np

SHARE=2/3
ROUNDS=2

def _near(at,years,share):
    """Tricube weights, shape (len(at), len(years)); the reach is the distance to the ceil(share*n)-th nearest year."""
    d=np.abs(np.asarray(at,float)[:,None]-years[None,:])
    reach=np.sort(d,axis=1)[:,int(np.ceil(share*len(years)))-1][:,None]
    return np.clip(1-(d/reach)**3,0,None)**3

def _lines(y,years,near,at,robust):
    """Value at each year of `at` of the weighted straight line fitted there. y, robust: (records, years)."""
    x=years[None,:]-np.asarray(at,float)[:,None]                      # (at, years), 0 = the year itself
    s0,s1,s2=(robust@(near*x**k).T for k in (0,1,2))                  # (records, at)
    t0,t1=((robust*y)@(near*x**k).T for k in (0,1))
    det=s0*s2-s1*s1
    if not (det>1e-9*s0*s0).all(): raise ValueError('too few years to follow the level')
    return (s2*t0-s1*t1)/det

def level(y,years,at=None,share=SHARE,rounds=ROUNDS):
    """Level at the years `at` (default: the years of the series). y: (years,) or (records, years)."""
    one=np.ndim(y)==1; y=np.atleast_2d(np.asarray(y,float)); years=np.asarray(years,float)
    at=years if at is None else np.asarray(at,float)
    robust=np.ones_like(y); inside=_near(years,years,share)
    for _ in range(rounds):
        e=np.abs(y-_lines(y,years,inside,years,robust)); m=6*np.median(e,axis=1,keepdims=True)
        robust=np.where(m>1e-12*np.abs(y).max(),np.clip(1-(e/np.where(m>0,m,1))**2,0,None)**2,1.)
    out=_lines(y,years,_near(at,years,share),at,robust)
    return out[0] if one else out

def expected(y,years,share=SHARE,rounds=ROUNDS):
    """Level of each year worked out without that year."""
    y=np.asarray(y,float); years=np.asarray(years,float); keep=~np.eye(len(years),dtype=bool)
    return np.stack([level(y[...,k],years[k],years[t:t+1],share,rounds)[...,0] for t,k in enumerate(keep)],axis=-1)
