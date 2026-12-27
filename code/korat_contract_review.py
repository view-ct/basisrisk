"""Second computation: rain from the cell-centre mask, payouts written out without contract.py. Run from the repository root."""
import json,pathlib,numpy as np,pandas as pd
from shapely.geometry import shape,Point
R=pathlib.Path(__file__).parents[1]; D=R/'data_raw/chirps_v3_pentad'
F=json.loads((R/'data_raw/tha_adm1_simplified.geojson').read_text(encoding='utf8'))['features']
G=shape([f for f in F if 'Nakhon Ratchasima' in f['properties']['shapeName']][0]['geometry'])
t=json.loads((D/'grid.json').read_text())['transform']
M=np.array([[G.contains(Point(t[2]+(j+.5)*t[0],t[5]+(i+.5)*t[4])) for j in range(110)] for i in range(60)])
P=[[float(np.load(D/f'{y}_{m:02d}_{p}.npy')[M].mean()) for m in (7,8,9,10) for p in range(1,7)] for y in range(1981,2025)]
def run(v):
    best=c=0
    for a in v: c=c+1 if a<10 else 0; best=max(best,c)
    return best
def quant(v,q):
    s=sorted(v); h=q*(len(s)-1); i=int(h); return s[i]+(h-i)*(s[min(i+1,len(s)-1)]-s[i])
loss=pd.read_csv(R/'results/korat_yearly.csv',index_col=0).loss_pct.tolist()
worst=set(sorted(range(44),key=lambda i:-loss[i])[:9])
for name,x in (('I1_total_JulOct',[-sum(v) for v in P]),('I3_dry_run',[run(v) for v in P])):
    a,b=quant(x,.8),quant(x,.95); pay=[min(max((v-a)/(b-a),0),1) for v in x]
    paid={i for i in range(44) if pay[i]>0}
    print(f'{name}: burn cost {sum(pay)/44:.3f} years paid {len(paid)} hit worst9 {len(paid&worst)} hit loss>10% {sum(loss[i]>10 for i in paid)}')
