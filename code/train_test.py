"""notes/02_plan.md: five indices on the nine training provinces. usage: train_test.py power|chirps   (from the repository root)
'chirps' is the primary test (task 3); 'power' the secondary one (task 6). Held-out provinces are not read."""
import sys,numpy as np,pandas as pd
from panel import *
src=sys.argv[1]; th=list(TRAIN); en=list(TRAIN.values())
P={'power':power_rain,'chirps':chirps_wide_rain}[src](en); L=loss_table(th)
S=[indices(P[:,:,j]) for j in range(len(th))]; X=np.array([s.to_numpy(float) for s in S])
limit={'chirps':.05,'power':.025}[src]
print(f'{src}: nine training provinces, 1981-2024. Expected sign negative. Pass: adjusted p < {limit}.')
print('years with loss data:',dict(zip(en,L.notna().sum().tolist())))
def dt(a):  # linear trend removed, missing years ignored
    a=np.array(a,float); ok=~np.isnan(a); a[ok]-=np.polyval(np.polyfit(Y[ok],a[ok],1),Y[ok]); return a
def run(name,X,L,main=False):
    rho,m,p,adj=panel_test(X,L)
    print(f'\n{name} (years {L.shape[0]})')
    for k,c in enumerate(NAMES): print('  %-20s mean rho %+.3f  p %.4f  adj %.4f  provinces right sign %d/9%s'%(c,m[k],p[k],adj[k],(rho[:,k]<0).sum(),'  PASS' if main and m[k]<0 and adj[k]<limit else ''))
    return rho
rho=run('MAIN',X,L.to_numpy(),main=True)
print('\nrho by province (MAIN)'); print(pd.DataFrame(rho,index=en,columns=[c.split('_')[0] for c in NAMES]).round(2).to_string())
run('detrended',np.array([np.column_stack([dt(x[:,k]) for k in range(5)]) for x in X]),np.column_stack([dt(L[c]) for c in L]))
for name,k in (('1981-2010',Y<2011),('2011-2024',Y>=2011),('without 2010-11',~np.isin(Y,(2010,2011)))): run(name,X[:,k],L.to_numpy()[k])
