"""Turn the owner's daily ERA5-Land files into small 5-day files for the repository.
Input data_raw/era5_land/era5land_YYYY.npz (daily, not committed). Output data_raw/era5_land_pentad/era5land_YYYY.npz:
'v' uint16, rain in mm = v * 0.02 (highest storable 1310 mm; October 2020 reaches 1088 mm near the Vietnamese border), (42 five-day periods from 1 May to 30 November, lat, lon), 65535 = no data (water); 'lat','lon' = cell centres, 0.1 degree.
Same period order as CHIRPS wide, so July-October is [12:36]. Source: ERA5-Land hourly data, Copernicus Climate Change Service (CC BY 4.0); modified here by summing and cutting out an area."""
import pathlib,numpy as np
R=pathlib.Path(__file__).parents[1]/'data_raw'; LEN=[31,30,31,31,30,31,30]
def five_day(daily):
    s=0; out=[]
    for n in LEN:
        out+=[daily[s+5*p:s+(5*p+5 if p<5 else n)].sum(0) for p in range(6)]; s+=n
    assert s==len(daily)==214; return np.stack(out)
def pack(a):
    v=np.round(a/0.02); assert np.nanmax(v)<65535; return np.where(np.isnan(v),65535,v).astype('uint16')
if __name__=='__main__':
    O=R/'era5_land_pentad'; O.mkdir(exist_ok=True); g=None
    for p in sorted((R/'era5_land').glob('era5land_*.npz')):
        with np.load(p) as z: a,lat,lon=z['mm'],z['lat'],z['lon']
        g=g or (lat,lon,np.isnan(a[0])); assert np.allclose(lat,g[0]) and np.allclose(lon,g[1]) and (np.isnan(a)==g[2]).all(),p.name
        np.savez_compressed(O/p.name,v=pack(five_day(a.astype(float))),lat=lat.astype('float32'),lon=lon.astype('float32'))
    f=sorted(O.glob('*.npz')); print(len(f),'files',round(sum(x.stat().st_size for x in f)/1e6,1),'MB')
