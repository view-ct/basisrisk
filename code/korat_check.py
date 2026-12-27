"""Does CHIRPS rain explain rice-area loss in Nakhon Ratchasima? Follows notes/01_korat_plan.md."""
import json,sys,pathlib,numpy as np,pandas as pd
from affine import Affine
from rasterio.features import rasterize
from shapely.geometry import shape,box
from scipy.stats import rankdata
R=pathlib.Path(__file__).parents[1]; sys.stdout.reconfigure(encoding='utf-8')
PROV_TH,PROV_EN='นครราชสีมา','Nakhon Ratchasima'
Y=np.arange(1981,2025)
# area weights: supersample each cell 10x10
g=json.loads((R/'data_raw/chirps_v3_pentad/grid.json').read_text()); T=Affine(*g['transform']); H,W=g['shape']
F=json.loads((R/'data_raw/tha_adm1_simplified.geojson').read_text(encoding='utf8'))['features']
m=[f for f in F if PROV_EN.lower() in f['properties']['shapeName'].lower()]; assert len(m)==1,[f['properties']['shapeName'] for f in F]
geo=shape(m[0]['geometry']); b=box(T.c,T.f+H*T.e,T.c+W*T.a,T.f); assert b.contains(geo),(geo.bounds,b.bounds)
fine=rasterize([geo],out_shape=(H*10,W*10),transform=T*Affine.scale(.1)); w=fine.reshape(H,10,W,10).mean((1,3))
w=w*np.cos(np.deg2rad(T.f+(np.arange(H)+.5)*T.e))[:,None]; w/=w.sum()
P=np.array([[[(np.load(R/f'data_raw/chirps_v3_pentad/{y}_{mo:02d}_{p}.npy')*w).sum() for p in range(1,7)] for mo in (7,8,9,10)] for y in Y]).reshape(len(Y),24)
def run(x):
    b=c=0
    for v in x: c=c+1 if v<10 else 0; b=max(b,c)
    return b
S=pd.DataFrame({'I1_total_JulOct':P.sum(1),'I2_driest30d':[min(x[i:i+6].sum() for i in range(19)) for x in P],
 'I3_dry_run(-)':[-run(x) for x in P],'I4_total_SepOct':P[:,12:].sum(1)},index=Y)
d=pd.read_csv(R/'data_raw/wet_rice_product.csv',encoding='utf-8-sig'); d=d[d.prov_dsc.str.strip()==PROV_TH]
d=d.assign(y=d.year-543).pivot_table(index='y',columns='item',values='data'); loss=(100*(1-d['เนื้อที่เก็บเกี่ยว']/d['เนื้อที่เพาะปลูก'])).reindex(Y); assert loss.notna().all()
S.assign(loss_pct=loss,yield_planted=d['ผลผลิตต่อเนื้อที่เพาะปลูก']).round(2).to_csv(R/'results/korat_yearly.csv')
z=lambda a:(rankdata(a)-np.mean(rankdata(a)))/np.std(rankdata(a))
def rho(X,l): return np.array([np.mean(z(X[c])*z(l)) for c in X])
rng=np.random.default_rng(1)
def test(X,l,name,n=20000):
    r=rho(X,l); Z=np.array([z(X[c]) for c in X]); L=z(l); perm=np.array([rng.permutation(L) for _ in range(n)]); q=Z@perm.T/len(L)
    p=(1+(q<=r[:,None]+1e-12).sum(1))/(n+1); adj=(1+(q.min(0)[None]<=r[:,None]+1e-12).sum(1))/(n+1)
    print(f'\n{name} (n={len(L)}) expected sign: negative'); [print(f'  {c:18s} rho {a:+.2f}  p {b:.4f}  adj {e:.4f}') for c,a,b,e in zip(X,r,p,adj)]
dt=lambda s:s-np.polyval(np.polyfit(s.index,s,1),s.index)
print('province cells',(w>0).sum(),'mean JulOct mm',round(S.iloc[:,0].mean()))
test(S,loss,'MAIN'); test(S.apply(dt),dt(loss),'detrended'); a=Y<2011
test(S[a],loss[a],'1981-2010'); test(S[~a],loss[~a],'2011-2024'); k=~np.isin(Y,(2010,2011)); test(S[k],loss[k],'without 2010-11')
test(S,-d['ผลผลิตต่อเนื้อที่เพาะปลูก'].reindex(Y).pipe(dt),'exploratory: detrended yield shortfall')
n=9; bad=set(loss.nlargest(n).index); print(f'\nworst {n} loss years',sorted(bad))
for c in S:
    s=S[c].sort_values(kind='stable'); pay=set(s.index[:n]); print(f'  {c:18s} pays {sorted(pay)} hit {len(pay&bad)}/{n} (chance {n*n/len(Y):.1f}) tie {s.iloc[n-1]==s.iloc[n]}')
print('\nworst loss years: loss%, rank of each index (1=driest of 44)'); K=S.rank(method='min').astype(int); K.insert(0,'loss',loss.round(1)); print(K.loc[loss.nlargest(12).index].to_string())
