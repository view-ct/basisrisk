"""Five rainfall indices from 5-day totals, July-October."""
import numpy as np,pandas as pd
NAMES=['I1_total_JulOct','I2_driest30d','I3_dry_run(-)','I4_total_SepOct','I5_dry_run_Oct(-)']

def pentads(daily):
    """daily: (214 days from 1 May, ...) -> July-October 5-day totals (24, ...); days 26 to month end form the sixth."""
    start={7:61,8:92,9:123,10:153}; length={7:31,8:31,9:30,10:31}
    return np.stack([daily[start[m]+5*p:start[m]+(5*p+5 if p<5 else length[m])].sum(0) for m in (7,8,9,10) for p in range(6)])

def longest_dry(x,thr=10):
    b=c=0
    for v in x: c=c+1 if v<thr else 0; b=max(b,c)
    return b

def indices(P,years=None):
    """P: (year, 24) for one province. All five oriented so that lower = drier.
    years: row labels; None means 1981-2024 when there are 44 rows, otherwise 0..n-1."""
    if years is None: years=np.arange(1981,2025) if len(P)==44 else np.arange(len(P))
    return pd.DataFrame(dict(zip(NAMES,[P.sum(1),[min(x[i:i+6].sum() for i in range(19)) for x in P],
        [-longest_dry(x) for x in P],P[:,12:].sum(1),[-longest_dry(x[18:]) for x in P]])),index=years)
