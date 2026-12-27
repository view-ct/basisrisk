"""Sceptical review of the Korat result: independent recomputation, serial dependence, threshold choice, timing."""
import json,pathlib,numpy as np,pandas as pd
from shapely.geometry import shape,Point
from scipy.stats import spearmanr
R=pathlib.Path(__file__).parents[1]; D=R/'data_raw/chirps_v3_pentad'; Y=np.arange(1981,2025)
o=pd.read_csv(R/'results/korat_yearly.csv',index_col=0)
F=json.loads((R/'data_raw/tha_adm1_simplified.geojson').read_text(encoding='utf8'))['features']; G=shape([f for f in F if 'Nakhon Ratchasima' in f['properties']['shapeName']][0]['geometry'])
t=json.loads((D/'grid.json').read_text())['transform']
M=np.array([[G.contains(Point(t[2]+(j+.5)*t[0],t[5]+(i+.5)*t[4])) for j in range(110)] for i in range(60)])
P=np.array([[np.load(D/f'{y}_{m:02d}_{p}.npy')[M].mean() for m in (7,8,9,10) for p in range(1,7)] for y in Y])
def runs(x,th):
    best=(0,0);c=0
    for i,v in enumerate(x):
        c=c+1 if v<th else 0
        if c>best[0]: best=(c,i)
    return best
L=o.loss_pct.to_numpy(); print('max diff of total, two methods (mm)',abs(P.sum(1)-o.I1_total_JulOct).max().round(2))
r=np.array([runs(x,10)[0] for x in P]); e=np.array([runs(x,10)[1] for x in P]); print('run agrees in',(r==-o['I3_dry_run(-)']).sum(),'of 44; run lengths',dict(zip(*np.unique(r,return_counts=True))))
print('scipy rho (positive = longer dry run, more loss)',spearmanr(r,L))
s=spearmanr(r,L)[0]; sh=[spearmanr(np.roll(r,k),L)[0] for k in range(1,44)]; print('circular shifts at least as large:',sum(x>=s for x in sh),'of 43 -> p',round((1+sum(x>=s for x in sh))/44,3))
d=lambda a:np.diff(a); print('year-on-year changes',spearmanr(d(r),d(L)))
print('lag-1 autocorr loss',round(np.corrcoef(L[1:],L[:-1])[0,1],2),'dry run',round(np.corrcoef(r[1:],r[:-1])[0,1],2))
for th in (5,8,10,12,15,20): print('threshold',th,'rho %.2f p %.4f'%spearmanr([runs(x,th)[0] for x in P],L))
print('where the longest run ends: Oct',((e>=18)&(r>0)).sum(),'Sep',((e>=12)&(e<18)&(r>0)).sum(),'Jul-Aug',((e<12)&(r>0)).sum())
for a,b,n in ((0,18,'Jul-Sep only'),(18,24,'Oct only')): print(n,'rho %.2f p %.4f'%spearmanr([runs(x[a:b],10)[0] for x in P],L))
j=[spearmanr(np.delete(r,i),np.delete(L,i))[0] for i in range(44)]; print('leave one year out rho range %.2f to %.2f'%(min(j),max(j)))
g=pd.DataFrame({'run':r,'loss':L}).groupby('run').loss.agg(['count','mean','median','max']).round(1); print(g.to_string())
