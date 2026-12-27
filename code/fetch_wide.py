"""CHIRPS v3 pentads, wider northeast window, May-November, one compressed file per year.
usage: fetch_wide.py FIRST_YEAR LAST_YEAR   Resumable by year. Array 'mm': (42 pentads, 92 lat, 110 lon), month then pentad."""
import sys,time,json,pathlib,numpy as np,rasterio
from rasterio.windows import from_bounds
from concurrent.futures import ThreadPoolExecutor
from fetch_chirps import URL
BOX=(100.5,14.0,106.0,18.6); SHAPE=(92,110); MONTHS=range(5,12)
OUT=pathlib.Path(__file__).parents[1]/'data_raw'/'chirps_v3_wide'
TMP=OUT/'_parts'   # finished pentads of an unfinished year, not committed
def one(k):
    c=TMP/'{}_{:02d}_{}.npz'.format(*k)
    if c.exists():
        with np.load(c) as z: return z['a'],z['t'].tolist()
    for n in range(7):
        try:
            with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.cog',GDAL_HTTP_TIMEOUT='40',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='3',CPL_VSIL_CURL_NON_CACHED='/vsicurl/'):
                with rasterio.open(URL.format(*k)) as d:
                    w=from_bounds(*BOX,d.transform).round_offsets().round_lengths(); a=d.read(1,window=w); t=d.window_transform(w)
            a=np.where(a==-9999,np.nan,a); assert a.shape==SHAPE and np.isnan(a).sum()<=1 and np.nanmin(a)>=0,(k,a.shape,np.nanmin(a),np.isnan(a).sum())  # one sea cell (18.6N 105.95E) has no data
            q=c.with_suffix('.part')
            with open(q,'wb') as f: np.savez(f,a=a.astype('float32'),t=list(t)[:6])
            q.replace(c); return a.astype('float32'),list(t)[:6]
        except Exception as e: err=e; time.sleep(8*(n+1))
    raise RuntimeError(f'{k} {err!r}'[:200])
if __name__=='__main__':
    TMP.mkdir(parents=True,exist_ok=True); t0=time.time()
    with ThreadPoolExecutor(3) as ex:
        for y in range(int(sys.argv[1]),int(sys.argv[2])+1):
            p=OUT/f'chirps_{y}.npz'
            if p.exists(): continue
            r=list(ex.map(one,[(y,m,q) for m in MONTHS for q in range(1,7)]))
            (OUT/'grid.json').write_text(json.dumps({'transform':r[0][1],'shape':SHAPE,'months':list(MONTHS)}))
            tmp=p.with_suffix('.part')
            with open(tmp,'wb') as f: np.savez_compressed(f,mm=np.stack([a for a,_ in r]))
            tmp.replace(p); [x.unlink() for x in TMP.glob(f'{y}_*.npz')]; print(y,f'{time.time()-t0:.0f}s',p.stat().st_size,flush=True)
