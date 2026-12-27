"""Sceptical check of results/train_chirps.txt and compare_datasets.txt: cell-centre masks, pandas pentads, scipy
Spearman, circular shifts, leave-one-out, mean rain by dataset. Run from the repository root."""
import json,numpy as np,pandas as pd
from shapely.geometry import shape,Point
from scipy.stats import spearmanr
from panel import TRAIN,NAMES,R,Y,indices,loss_table,power_rain
F=json.loads((R/'data_raw/tha_adm1_simplified.geojson').read_text(encoding='utf8'))['features']
by={f['properties']['shapeName'].removesuffix(' Province'):shape(f['geometry']) for f in F}
d=R/'data_raw/chirps_v3_wide'; T=json.loads((d/'grid.json').read_text())['transform']
lon=T[2]+(np.arange(110)+.5)*T[0]; lat=T[5]+(np.arange(92)+.5)*T[4]; M={}
for n in TRAIN.values():
    b=by[n].bounds; i=np.nonzero((lat>b[1])&(lat<b[3]))[0]; j=np.nonzero((lon>b[0])&(lon<b[2]))[0]
    m=np.array([[by[n].contains(Point(lon[y],lat[x])) for y in j] for x in i],float)*np.cos(np.deg2rad(lat[i]))[:,None]
    M[n]=(np.ix_(i,j),m/m.sum())
P={n:[] for n in M}
for y in Y:
    a=np.load(d/f'chirps_{y}.npz')['mm'][12:36].astype(float)
    for n,((i,j),m) in M.items(): P[n].append((a[:,i,j]*m).sum((1,2)))
S={n:indices(np.array(P[n])) for n in M}; L=loss_table(list(TRAIN)); L.columns=list(TRAIN.values()); assert L.notna().all().all()
r=np.array([[spearmanr(S[n][c],L[n]).statistic for c in NAMES] for n in M]); obs=r.mean(0); short=[c[:2] for c in NAMES]
print('mean rho, second method',dict(zip(short,obs.round(3).tolist())))
# ranks once per province, then permute the ranked loss: same statistic, fast
z=lambda v:(v-v.mean())/v.std()
X=np.array([[z(S[n][c].rank().to_numpy()) for c in NAMES] for n in M]); Z=np.array([z(L[n].rank().to_numpy()) for n in M])
stat=lambda o:np.einsum('nky,ny->k',X,Z[:,o])/(9*44)
assert np.allclose(stat(np.arange(44)),obs)
rng=np.random.default_rng(7); q=np.array([stat(rng.permutation(44)) for _ in range(20000)])
print('permutation, another seed: adjusted p',dict(zip(short,((1+(q.min(1)[:,None]<=obs).sum(0))/20001).round(4).tolist())))
q=np.array([stat(np.roll(np.arange(44),s)) for s in range(1,44)])
print('circular shifts (smallest possible p 0.023): adjusted p',dict(zip(short,((1+(q.min(1)[:,None]<=obs).sum(0))/44).round(3).tolist())))
for k in (1,4):
    lop=[np.delete(r[:,k],i).mean() for i in range(9)]
    loy=[np.mean([spearmanr(np.delete(S[n][NAMES[k]].to_numpy(),i),np.delete(L[n].to_numpy(),i)).statistic for n in M]) for i in range(44)]
    print('%s mean rho: leave one province out %.3f to %.3f; leave one year out %.3f to %.3f'%(short[k],min(lop),max(lop),min(loy),max(loy)))
print('year-on-year changes, mean rho',dict(zip(short,np.mean([[spearmanr(np.diff(S[n][c]),np.diff(L[n])).statistic for c in NAMES] for n in M],0).round(3).tolist())))
# pooled hits on the worst 9 years, own terms: paid = dryness above its own 80th percentile
W=power_rain(list(M))
for col,k in (('total rain',0),('dry run',2)):
    for src,T_ in (('CHIRPS',S),('POWER',{n:indices(W[:,:,j]) for j,n in enumerate(M)})):
        h=0
        for n in M:
            x=-T_[n][NAMES[k]]; h+=len(set(x.index[x>x.quantile(.8)])&set(L[n].nlargest(9).index))
        print(f'hits, {col}, {src} own terms: {h}')
print('mean Jul-Oct rain mm (CHIRPS, POWER)',{n:(int(np.sum(P[n],1).mean()),int(W[:,:,j].sum(1).mean())) for j,n in enumerate(M)})
