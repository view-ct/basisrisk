"""Read only the northeast/central Thailand window of CHIRPS v3 pentad COGs over HTTP range requests.
usage: fetch_chirps.py FIRST_YEAR LAST_YEAR MONTH[,MONTH..]   Resumable: one .npy per pentad, float32 mm/pentad."""
import sys,time,json,threading,pathlib,numpy as np,rasterio
from rasterio.windows import from_bounds
from concurrent.futures import ThreadPoolExecutor,as_completed
URL='/vsicurl/https://data.chc.ucsb.edu/products/CHIRPS/v3.0/pentads/global/cogs/chirps-v3.0.{}.{:02d}.{}.cog'
BOX=(100.5,14.0,106.0,17.0)
OUT=pathlib.Path(__file__).parents[1]/'data_raw'/'chirps_v3_pentad'; OUT.mkdir(parents=True,exist_ok=True)
def one(k):
    p=OUT/'{}_{:02d}_{}.npy'.format(*k)
    if p.exists(): return None
    for n in range(5):
        try:
            with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.cog',GDAL_HTTP_TIMEOUT='40'):
                with rasterio.open(URL.format(*k)) as d:
                    w=from_bounds(*BOX,d.transform).round_offsets().round_lengths(); a=d.read(1,window=w); t=d.window_transform(w)
            assert a.shape==(60,110) and a.min()>=0,(a.shape,a.min())
            meta=OUT/'grid.json'
            if not meta.exists(): meta.write_text(json.dumps({'transform':list(t)[:6],'shape':a.shape}))
            tmp=p.with_suffix('.part'); 
            with open(tmp,'wb') as f: np.save(f,a)
            tmp.replace(p); return None
        except Exception as e: err=repr(e)[:160]; time.sleep(4*(n+1))
    return f'{k} {err}'
if __name__=='__main__':
    K=[(y,m,p) for y in range(int(sys.argv[1]),int(sys.argv[2])+1) for m in map(int,sys.argv[3].split(',')) for p in range(1,7)]
    t=time.time(); bad=[]
    with ThreadPoolExecutor(4) as ex:
        for i,r in enumerate(as_completed([ex.submit(one,k) for k in K]),1):
            if r.result(): bad.append(r.result())
            if i%100==0: print(i,len(K),f'{time.time()-t:.0f}s fail {len(bad)}',flush=True)
    print('done',len(K),f'{time.time()-t:.0f}s','fail',len(bad),bad[:3])
