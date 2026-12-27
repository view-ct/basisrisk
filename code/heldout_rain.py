"""Plan P01: rain only for the held-out units, CHIRPS and POWER. No loss data is read. Run from the repository root."""
import numpy as np
from scipy.stats import spearmanr
from panel import NAMES,chirps_wide_rain,power_rain,weights,indices
from units import HELDOUT
import json
from panel import R

units=list(HELDOUT); polys=[HELDOUT[u][0] for u in units]
data={'CHIRPS':chirps_wide_rain(polys),'POWER':power_rain(polys)}
for name,P in data.items(): assert P.shape==(44,24,6) and np.isfinite(P).all(),name

# checks: weights sum to 1; a two-polygon union series lies between the two single-polygon series
g=json.loads((R/'data_raw/chirps_v3_wide/grid.json').read_text())
assert np.allclose(weights(polys,g['transform'],g['shape']).sum((1,2)),1)
worst=0.
for j,u in enumerate(units):
    if len(polys[j])==2:
        S=chirps_wide_rain(list(polys[j])); lo,hi=S.min(2),S.max(2); x=data['CHIRPS'][:,:,j]
        worst=max(worst,float(np.maximum(lo-x,x-hi).max()))
assert worst<=.01,('union outside the two parts',worst)

print('Held-out units, rain only, 1981-2024. Constant 1981 boundaries. I3 and I5 are negated run lengths (5-day periods).')
print('All 44 x 24 x 6 values finite in both datasets. Unit weights sum to 1 (CHIRPS grid).')
print('CHIRPS union series outside the range of its two parts by at most %.4f mm (limit 0.01).'%max(worst,0))
S={name:[indices(P[:,:,j]) for j in range(6)] for name,P in data.items()}
print('\n%-17s %-6s %6s %8s %8s %8s %9s %8s %8s'%('unit','data','finite','JO mean','JO min','JO max','I2 median','I3 mean','I5 mean'))
for j,u in enumerate(units):
    for name,P in data.items():
        t=P[:,:,j].sum(1); s=S[name][j]
        print('%-17s %-6s %6d %8.1f %8.1f %8.1f %9.1f %8.2f %8.2f'%(u,name,np.isfinite(P[:,:,j]).sum(),t.mean(),t.min(),t.max(),
              s[NAMES[1]].median(),s[NAMES[2]].mean(),s[NAMES[4]].mean()))
print('\nrank correlation CHIRPS vs POWER'); print('%-17s %6s %6s %6s %6s'%('unit','I1','I2','I3','I5'))
for j,u in enumerate(units):
    print('%-17s '%u+' '.join('%6.2f'%spearmanr(S['CHIRPS'][j][NAMES[k]],S['POWER'][j][NAMES[k]]).statistic for k in (0,1,2,4)))
