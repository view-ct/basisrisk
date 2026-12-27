import sys,pathlib,numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).parents[1]/'code'))
from panel import R,TRAIN,era5_rain,weights

def test_era5_finite_and_one_province_year_by_plain_loop():
    en=list(TRAIN.values()); P=era5_rain(en)
    assert P.shape==(44,24,9) and np.isfinite(P).all()
    j=en.index('Khon Kaen')
    with np.load(R/'data_raw/era5_land_pentad/era5land_2011.npz') as z: v=z['v']
    w=weights(['Khon Kaen'],(.1,0,100.45,0,-.1,18.65),v.shape[1:])[0]
    for t in range(24):
        total=0.
        for i in range(v.shape[1]):
            for k in range(v.shape[2]):
                if w[i,k]>0: total+=float(v[12+t,i,k])*0.02*w[i,k]
        assert abs(P[2011-1981,t,j]-total)<1e-6
