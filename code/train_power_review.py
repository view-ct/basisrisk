"""Sceptical check of results/train_power.txt: cell-centre masks, pandas pentads, scipy Spearman, other permutation schemes."""
import numpy as np,pandas as pd,json
from shapely.geometry import shape,Point
from scipy.stats import spearmanr
from panel import TRAIN,NAMES,R,Y,indices,loss_table
F=json.loads((R/'data_raw/tha_adm1_simplified.geojson').read_text(encoding='utf8'))['features']
by={f['properties']['shapeName'].removesuffix(' Province'):shape(f['geometry']) for f in F}
z=np.load(R/'data_raw/nasa_power/power_1981.npz'); lat,lon=z['lat'],z['lon']
M={}
for n in TRAIN.values():
    m=np.array([[by[n].contains(Point(o,l)) for o in lon] for l in lat],float)*np.cos(np.deg2rad(lat))[:,None]
    assert m.sum()>0,n; M[n]=m/m.sum()
P={n:[] for n in M}
for y in Y:
    a=np.load(R/f'data_raw/nasa_power/power_{y}.npz')['mm'].astype(float); days=pd.date_range(f'{y}-05-01',periods=214)
    key=days.month*10+np.minimum((days.day-1)//5,5); keep=(days.month>=7)&(days.month<=10)
    for n,m in M.items(): P[n].append(pd.Series((a*m).sum((1,2))[keep]).groupby(np.asarray(key)[keep]).sum().to_numpy())
S={n:indices(np.array(P[n])) for n in M}; L=loss_table(list(TRAIN)); L.columns=list(TRAIN.values())
r=np.array([[spearmanr(S[n][c],L[n]).statistic for c in NAMES] for n in M]); obs=r.mean(0)
print('cell centres per province',{n:int((m>0).sum()) for n,m in M.items()})
print('mean rho, second method     ',dict(zip([c[:2] for c in NAMES],obs.round(3).tolist())))
def stat(order):
    return np.array([[spearmanr(S[n][c],L[n].to_numpy()[order]).statistic for c in NAMES] for n in M]).mean(0)
rng=np.random.default_rng(7); q=np.array([stat(rng.permutation(44)) for _ in range(2000)])
print('permutation, 2000 draws: adjusted p',dict(zip([c[:2] for c in NAMES],((1+(q.min(1)[:,None]<=obs).sum(0))/2001).round(4).tolist())))
q=np.array([stat(np.roll(np.arange(44),s)) for s in range(1,44)])
print('circular shifts (keeps year-to-year structure, smallest possible p 0.023): adjusted p',dict(zip([c[:2] for c in NAMES],((1+(q.min(1)[:,None]<=obs).sum(0))/44).round(3).tolist())))
k=1; lop=[np.delete(r[:,k],i).mean() for i in range(9)]
loy=[np.mean([spearmanr(np.delete(S[n][NAMES[k]].to_numpy(),i),np.delete(L[n].to_numpy(),i)).statistic for n in M]) for i in range(44)]
print('I2 mean rho: leave one province out %.3f to %.3f; leave one year out %.3f to %.3f'%(min(lop),max(lop),min(loy),max(loy)))
d=pd.DataFrame(np.diff(L.to_numpy(),axis=0),columns=L.columns)
print('year-on-year changes, mean rho',dict(zip([c[:2] for c in NAMES],np.mean([[spearmanr(np.diff(S[n][c]),d[n]).statistic for c in NAMES] for n in M],0).round(3).tolist())))
c=pd.DataFrame(L).rank().corr().to_numpy(); print('mean rank correlation of loss between provinces %.2f'%c[~np.eye(9,dtype=bool)].mean())
