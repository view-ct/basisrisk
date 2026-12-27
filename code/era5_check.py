"""Plan P05: rain only (no loss data is read). CHIRPS, POWER and ERA5-Land for nine training provinces and six held-out
units (polygons only). Writes results/era5_rain.txt. Run from the repository root."""
import json,re,numpy as np
from scipy.stats import spearmanr
from panel import R,TRAIN,NAMES,chirps_wide_rain,power_rain,era5_rain,weights,indices
from units import HELDOUT

units=list(TRAIN.values())+list(HELDOUT); polys=[(e,) for e in TRAIN.values()]+[HELDOUT[u][0] for u in HELDOUT]
data={'CHIRPS':chirps_wide_rain(polys),'POWER':power_rain(polys),'ERA5':era5_rain(polys)}
for name,P in data.items(): assert P.shape==(44,24,15) and np.isfinite(P).all(),name
assert np.allclose(weights(polys,(.1,0,100.45,0,-.1,18.65),(47,56)).sum((1,2)),1)
S={n:[indices(P[:,:,j]) for j in range(15)] for n,P in data.items()}
IDX=(('I1',NAMES[0]),('I2',NAMES[1]),('I5',NAMES[4]))
PAIRS=(('CHIRPS','ERA5'),('POWER','ERA5'),('CHIRPS','POWER'))
C=np.array([[[spearmanr(S[a][j][c],S[b][j][c]).statistic for _,c in IDX] for a,b in PAIRS] for j in range(15)])  # unit,pair,index

# check: CHIRPS and POWER correlations of the six units equal results/heldout_rain.txt
old=(R/'results/heldout_rain.txt').read_text().split('rank correlation CHIRPS vs POWER')[1]
for j,u in enumerate(HELDOUT):
    seen=[float(v) for v in re.search(r'^'+re.escape(u)+r'\s+(.*)$',old,re.M).group(1).split()]
    here=C[9+j,2]; diff=np.abs(here-np.array(seen)[[0,1,3]]).max(); assert diff<=.01,(u,diff)
med=float(np.median(C[:9,0,0])); assert med>.3,('median CHIRPS-ERA5 I1 over nine',med)

out=['Rain only, 1981-2024, July-October. No loss data is read. I5 is the negated run length (5-day periods).',
     'All 44 x 24 x 15 values finite in three datasets. Unit weights sum to 1. CHIRPS-POWER correlations of the six',
     'units equal results/heldout_rain.txt within 0.01.','',
     '%-17s %-6s %9s %10s %8s'%('unit','data','JO mean','I2 median','I5 mean')]
for j,u in enumerate(units):
    if j==9: out.append('-- held-out units (rain only) --')
    for n,P in data.items():
        out.append('%-17s %-6s %9.1f %10.1f %8.2f'%(u,n,P[:,:,j].sum(1).mean(),S[n][j][NAMES[1]].median(),S[n][j][NAMES[4]].mean()))
out+=['','rank correlation over years','%-17s '%'unit'+' '.join('%20s'%f'{a}-{b}: I1 I2 I5' for a,b in PAIRS)]
fmt=lambda m:' '.join('%20s'%' '.join('%5.2f'%v for v in row) for row in m)
for j,u in enumerate(units):
    if j==9: out.append('-- held-out units (rain only) --')
    out.append('%-17s '%u+fmt(C[j]))
out+=['%-17s '%'median, nine'+fmt(np.median(C[:9],0)),'%-17s '%'median, six'+fmt(np.median(C[9:],0))]
(R/'results/era5_rain.txt').write_text('\n'.join(out)+'\n',encoding='utf8',newline='\n')
print('\n'.join(out))
