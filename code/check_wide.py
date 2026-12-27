"""Task 1 pass rule (LOG.md, 2026-12-25). Boundary shapes only; no loss data. Run from the repository root."""
import json,numpy as np
from affine import Affine
from panel import R,Y,TRAIN,KORAT,weights
HELD=['Chaiyaphum','Nakhon Phanom','Roi Et','Nong Khai','Udon Thani','Ubon Ratchathani']
d=R/'data_raw/chirps_v3_wide'; g=json.loads((d/'grid.json').read_text()); old=R/'data_raw/chirps_v3_pentad'
To=json.loads((old/'grid.json').read_text())['transform']; T=g['transform']
r0,c0=round((To[5]-T[5])/T[4]),round((To[2]-T[2])/T[0]); assert np.allclose(Affine(*T)*(c0,r0),(To[2],To[5]),atol=1e-6)
nan=set(); diff=0; size=0
for y in Y:
    p=d/f'chirps_{y}.npz'; size=max(size,p.stat().st_size); a=np.load(p)['mm']
    assert a.shape==(42,92,110) and not np.isinf(a).any() and np.nanmin(a)>=0
    nan|={(int(i),int(j)) for _,i,j in np.argwhere(np.isnan(a))}
    for m in (7,8,9,10):
        for q in range(1,7):
            diff+=not np.array_equal(a[(m-5)*6+q-1][r0:r0+60,c0:c0+110],np.load(old/f'{y}_{m:02d}_{q}.npy'))
w=weights(list(KORAT.values())+list(TRAIN.values())+HELD,T,g['shape'])   # asserts every province is inside the box
print('files',len(Y),' largest bytes',size,' NaN cells (lat,lon)',[(round(T[5]+(i+.5)*T[4],3),round(T[2]+(j+.5)*T[0],3)) for i,j in nan])
print('overlap with earlier window: pentad files that differ',diff,'of',44*24,' provinces inside box',len(w))
assert size<20e6 and diff==0 and len(nan)<=1 and all(w[:,i,j].max()==0 for i,j in nan)
print('PASS')
