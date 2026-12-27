"""Committed ERA5-Land files: complete, plausible, and lined up with CHIRPS in time."""
import pathlib,numpy as np
R=pathlib.Path(__file__).parents[1]/'data_raw'
def test_files():
    E=[];C=[]
    for y in range(1981,2025):
        with np.load(R/f'era5_land_pentad/era5land_{y}.npz') as z: v=z['v']
        c=np.load(R/f'chirps_v3_wide/chirps_{y}.npz')['mm'].astype(float); assert v.shape==(42,47,56) and (v==65535).mean()<.01
        E.append(np.nanmean(np.where(v==65535,np.nan,v*.02),(1,2))); C.append(np.nanmean(np.where(c<0,np.nan,c),(1,2)))
    E=np.array(E);C=np.array(C); r=lambda a,b:np.corrcoef(a.ravel(),b.ravel())[0,1]
    assert min(r(a,b) for a,b in zip(E,C))>.7 and r(E[:,1:-1],C[:,1:-1])>max(r(E[:,2:],C[:,1:-1]),r(E[:,:-2],C[:,1:-1]))
