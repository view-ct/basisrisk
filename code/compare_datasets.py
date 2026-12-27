"""Task 7 comparison, plan in LOG.md (2026-12-25, 16:14 run). CHIRPS against NASA POWER, nine training provinces, in-sample.
Contract settings in contract.py are unchanged. Run from the repository root."""
import numpy as np,pandas as pd
from panel import *
from contract import *
en=list(TRAIN.values()); L=loss_table(list(TRAIN)).to_numpy()
P={'CHIRPS':chirps_wide_rain(en),'POWER':power_rain(en)}
S={s:[indices(P[s][:,:,j]) for j in range(len(en))] for s in P}
CASES=(('CHIRPS','own'),('POWER','own'),('POWER','CHIRPS'))
for col,label in (('I1_total_JulOct','total rain'),('I3_dry_run(-)','dry run')):
    X={s:np.array([-S[s][j][col].to_numpy() for j in range(9)]) for s in P}
    pay={}
    for s,how in CASES:
        pay[s,how]=np.array([payout(X[s][j],*terms(X[s if how=='own' else how][j])) for j in range(9)])
    print(f'\n=== {label} ===\nburn cost by province')
    b=pd.DataFrame({f'{s}, {how} terms':pay[s,how].mean(1) for s,how in CASES},index=en); print(b.round(3).to_string())
    for how in ('own','CHIRPS'):
        d=pay['POWER',how].mean(1)-pay['CHIRPS','own'].mean(1); a,c=pay['CHIRPS','own']>0,pay['POWER',how]>0
        print(f'POWER ({how} terms) minus CHIRPS burn cost: median {np.median(d):+.3f}, range {d.min():+.3f} to {d.max():+.3f}; '
              f'paid province-years: both {(a&c).sum()}, CHIRPS only {(a&~c).sum()}, POWER only {(c&~a).sum()}')
    for dn in ('worst9','loss>10%'):
        hit={}; known=~np.isnan(L.T)
        D=np.zeros_like(known)
        for j in range(9):
            l=pd.Series(L[:,j]).dropna()
            D[j,l.nlargest(9).index if dn=='worst9' else l[l>10].index]=True
        print(f'pooled, damaged = {dn} (province-years with loss data {known.sum()}, damaged {D.sum()})')
        for s,how in CASES:
            paid=(pay[s,how]>0)&known; h=(paid&D).sum(); hit[s,how]=(paid&D).sum(0)
            assert h+(D&~paid).sum()==D.sum()
            print(f'  {s}, {how} terms: paid {paid.sum()}, hit {h}, damaged not paid {(D&~paid).sum()}, paid not damaged {(paid&~D).sum()}, chance hit {(paid.sum(1)*D.sum(1)/known.sum(1)).sum():.1f}')
        draw=np.random.default_rng(1).integers(0,44,(10000,44))
        for how in ('own','CHIRPS'):
            d=hit['POWER',how]-hit['CHIRPS','own']; q=np.quantile(d[draw].sum(1),(.025,.975))
            print(f'  hits, POWER ({how} terms) minus CHIRPS: {d.sum():+d}, 95% over whole years {q[0]:+.0f} to {q[1]:+.0f}')
