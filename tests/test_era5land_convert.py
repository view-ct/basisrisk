"""Checks the day shift and unit change on a made-up file; no account needed."""
import sys,pathlib,datetime as dt,numpy as np,pytest
nc4=pytest.importorskip('netCDF4'); sys.path.insert(0,str(pathlib.Path(__file__).parents[1]/'code'))
from fetch_era5land import convert
def test_day_shift_and_units(tmp_path):
    f=tmp_path/'x.nc'; t=[dt.datetime(2001,5,1)+dt.timedelta(days=k) for k in range(230)]
    with nc4.Dataset(f,'w') as d:
        for n,k in (('valid_time',230),('latitude',2),('longitude',3)): d.createDimension(n,k); d.createVariable(n,'f8',(n,))
        d['valid_time'].units='seconds since 1970-01-01'; d['valid_time'][:]=[(x-dt.datetime(1970,1,1)).total_seconds() for x in t]
        v=d.createVariable('tp','f8',('valid_time','latitude','longitude')); v[:]=np.arange(230)[:,None,None]/1000*np.ones((1,2,3))
    a,_,_=convert(f,2001); assert a.shape==(214,2,3) and abs(a[0]-1).max()<1e-4 and abs(a[213]-214).max()<1e-3   # 1 May's rain is stamped 2 May
