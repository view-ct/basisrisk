"""Rain for Thailand without the South (lon 97-106, lat 11.5-20.75), May-November, 1981-2024. Owner's computer only: ERA5-Land needs the owner's Copernicus key
(see fetch_era5land.py) and the cloud runs may not reach NASA POWER. The South is left out: its rainy season and rice calendar differ, so May-November rain does not fit it.
usage: fetch_country.py power|era5|soil FIRST_YEAR LAST_YEAR   Resumable.
power -> data_raw/nasa_power_country/power_YYYY.npz as in fetch_power.py.
era5  -> data_raw/era5_land_country/era5land_YYYY.npz: 5-day sums as in pack_era5land.py ('v' uint16 x 0.02 mm, 65535 = no data), daily values are not kept.
soil  -> data_extra/era5_land_soil_country/soil_YYYY.npz: 5-day means of ERA5-Land soil water in the top 28 cm, 'v' uint16 x 0.0001 m3/m3, 65535 = no data; one value a day at 00:00 UTC (07:00 in Thailand).
Everything goes to data_extra/, because data_raw/ is pinned by the frozen held-out test."""
import sys,time,numpy as np
import fetch_power as P, fetch_era5land as E
from pack_era5land import five_day,pack
R=P.OUT.parents[1]/'data_extra'; LEN=np.concatenate([[5]*5+[n-25] for n in (31,30,31,31,30,31,30)])[:,None,None]
def soil(nc,y):
    import datetime as dt; from netCDF4 import Dataset,num2date
    with Dataset(nc) as d:
        t=d['valid_time' if 'valid_time' in d.variables else 'time']; T=num2date(t[:],t.units,only_use_cftime_datetimes=False); lat,lon=(np.asarray(d[k][:]) for k in('latitude','longitude'))
        a,b=(np.ma.filled(np.ma.asarray(d[k][:]).astype('float64'),np.nan) for k in('swvl1','swvl2'))
    day={q.date():i for i,q in enumerate(T)}; w=[day[dt.date(y,5,1)+dt.timedelta(days=k)] for k in range(214)]; x=(a*7+b*21)[w]/28
    assert np.nanmin(x)>-.001 and np.nanmax(x)<1 and np.isfinite(x).mean()>.5; return np.clip(x,0,None),lat,lon
def main(kind,a,b):
    out=R/{'power':'nasa_power_country','era5':'era5_land_country','soil':'era5_land_soil_country'}[kind]; out.mkdir(parents=True,exist_ok=True); t0=time.time()
    if kind!='power': import cdsapi; c=cdsapi.Client(quiet=True)
    for y in range(a,b+1):
        p=out/f"{dict(power='power',era5='era5land',soil='soil')[kind]}_{y}.npz"
        if p.exists(): continue
        if kind=='power':
            x,lat,lon,_=P.year(y,{'latitude-min':11.5,'latitude-max':20.75,'longitude-min':97,'longitude-max':106},None); np.savez_compressed(p,mm=x,lat=lat,lon=lon); time.sleep(.5)
        else:
            nc=out/f'{y}.nc'
            c.retrieve('reanalysis-era5-land',{'variable':['total_precipitation'] if kind=='era5' else ['volumetric_soil_water_layer_1','volumetric_soil_water_layer_2'],'year':str(y),'month':[f'{m:02d}' for m in range(5,13)],'day':[f'{d:02d}' for d in range(1,32)],'time':['00:00'],'area':[20.8,97,11.5,106],'data_format':'netcdf','download_format':'unarchived'},str(nc))
            x,lat,lon=E.convert(nc,y,.5) if kind=='era5' else soil(nc,y); v=pack(five_day(x.astype(float))) if kind=='era5' else pack(five_day(x.astype(float))/LEN*200); np.savez_compressed(p,v=v,lat=lat.astype('float32'),lon=lon.astype('float32')); nc.unlink()
        print(y,f'{time.time()-t0:.0f}s',x.shape,round(float(np.nanmean(x.sum(0) if kind!='soil' else x)),3),'mm' if kind!='soil' else 'm3/m3',p.stat().st_size,flush=True)
if __name__=='__main__': main(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
