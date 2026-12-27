"""ERA5-Land daily rain, May-November, 0.1 degree. Runs on the owner's computer only: needs a free Copernicus account.
The key stays in ~/.cdsapirc and must never be copied into this repository or the cloud.
In ERA5-Land, total precipitation stamped 00:00 UTC is the total of the UTC day before it, so only that hour is requested.
A UTC day is 07:00 to 07:00 in Thailand.
usage: fetch_era5land.py FIRST_YEAR LAST_YEAR   Resumable. (Whole country without the South: code/fetch_country.py.) Array 'mm': (214 days from 1 May, lat, lon); sea cells are NaN."""
import sys,time,pathlib,datetime as dt,numpy as np
OUT=pathlib.Path(__file__).parents[1]/'data_raw'/'era5_land'; AREA=[18.6,100.5,14.0,106.0]
def convert(nc,y,land=.9):
    from netCDF4 import Dataset,num2date
    with Dataset(nc) as d:
        t=d['valid_time' if 'valid_time' in d.variables else 'time']; T=num2date(t[:],t.units,only_use_cftime_datetimes=False)
        a=np.ma.filled(np.ma.asarray(d['tp'][:]).astype('float64'),np.nan)*1000; lat=np.asarray(d['latitude'][:]); lon=np.asarray(d['longitude'][:])
    day={(x-dt.timedelta(days=1)).date():i for i,x in enumerate(T) if x.hour==0}
    want=[dt.date(y,5,1)+dt.timedelta(days=k) for k in range(214)]; a=a[[day[w] for w in want]]
    assert a.shape[0]==214 and np.nanmin(a)>-0.01 and np.isfinite(a).mean()>land,(y,a.shape,np.nanmin(a),np.isfinite(a).mean())
    return np.clip(a,0,None).astype('float32'),lat,lon
if __name__=='__main__':
    import cdsapi
    c=cdsapi.Client(quiet=True); OUT.mkdir(parents=True,exist_ok=True); t0=time.time()
    for y in range(int(sys.argv[1]),int(sys.argv[2])+1):
        p=OUT/f'era5land_{y}.npz'
        if p.exists(): continue
        nc=OUT/f'{y}.nc'
        c.retrieve('reanalysis-era5-land',{'variable':['total_precipitation'],'year':str(y),'month':[f'{m:02d}' for m in range(5,13)],'day':[f'{d:02d}' for d in range(1,32)],'time':['00:00'],'area':AREA,'data_format':'netcdf','download_format':'unarchived'},str(nc))
        a,lat,lon=convert(nc,y); np.savez_compressed(p,mm=a,lat=lat,lon=lon); nc.unlink(); print(y,f'{time.time()-t0:.0f}s',a.shape,round(float(np.nanmean(a.sum(0)))),'mm',flush=True)
