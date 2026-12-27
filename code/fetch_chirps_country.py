"""CHIRPS v3 pentads for the country without the South, July-October, one compressed file per year (plan P16).
usage: fetch_chirps_country.py FIRST_YEAR LAST_YEAR   Resumable by year, three connections.
'v': uint16 (24 pentads, lat, lon), unit 0.1 mm, 65535 = no data or cell not kept."""
import sys,time,json,pathlib,numpy as np,pandas as pd,rasterio
from rasterio.windows import from_bounds
from rasterio.features import rasterize
from shapely.geometry import shape,box
from shapely.ops import unary_union
from affine import Affine
from concurrent.futures import ThreadPoolExecutor
from fetch_chirps import URL
R=pathlib.Path(__file__).parents[1]
BOX=(97.0,11.5,106.0,20.75); MONTHS=range(7,11); NODATA=65535
OUT=R/'data_extra'/'chirps_country'; TMP=OUT/'_parts'

def kept_names():
    """English names of provinces with south = 0 and inside_box = 1."""
    w=json.loads((R/'results/web_country.json').read_text(encoding='utf8'))
    en={p['th']:p['en'] for p in w['provinces']}
    c=pd.read_csv(R/'results/planting_calendar.csv')
    return [en[t] for t in c[(c.south==0)&(c.inside_box==1)].province_th]

def outlines():
    F=json.loads((R/'data_raw/tha_adm1_simplified.geojson').read_text(encoding='utf8'))['features']
    return {f['properties']['shapeName'].removesuffix(' Province'):shape(f['geometry']) for f in F}

def keep_mask(transform,shp):
    """Cells whose centre lies within 0.1 degree of the union of the kept outlines."""
    by=outlines(); g=unary_union([by[n] for n in kept_names()]).buffer(0.1)
    return rasterize([g],out_shape=shp,transform=Affine(*transform)).astype(bool)

def touching(transform,shp):
    """Cells with any area inside a kept province."""
    by=outlines(); g=unary_union([by[n] for n in kept_names()])
    return rasterize([g],out_shape=shp,transform=Affine(*transform),all_touched=True).astype(bool)

def sea_cells():
    """(lat, lon) centres of cells that touch a kept province and have no data in any finished file."""
    g=json.loads((OUT/'grid.json').read_text()); T=Affine(*g['transform'])
    nod=np.zeros(g['shape'],bool)
    for p in sorted(OUT.glob('chirps_*.npz')):
        with np.load(p) as z: nod|=(z['v']==NODATA).any(0)
    return [(round(T.f+(i+.5)*T.e,3),round(T.c+(j+.5)*T.a,3)) for i,j in np.argwhere(nod&touching(g['transform'],g['shape']))]

def encode(a,keep):
    """mm float array (NaN or -9999 = no data) to uint16 tenths."""
    a=np.where(a==-9999,np.nan,a.astype(float)); bad=np.isnan(a)
    assert not (a[~bad&keep]<0).any(),'negative rain'
    assert not (a[~bad&keep]>6553.4).any(),'value above 6553.4 mm'
    v=np.rint(np.where(bad|~keep,0,a)*10).astype('uint16'); v[bad|~keep]=NODATA
    return v

def one(k):
    c=TMP/'{}_{:02d}_{}.npz'.format(*k)
    if c.exists():
        with np.load(c) as z: return z['a'],z['t'].tolist()
    for n in range(7):
        try:
            with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.cog',GDAL_HTTP_TIMEOUT='40',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='3',CPL_VSIL_CURL_NON_CACHED='/vsicurl/'):
                with rasterio.open(URL.format(*k)) as d:
                    w=from_bounds(*BOX,d.transform).round_offsets().round_lengths(); a=d.read(1,window=w); t=d.window_transform(w)
            a=a.astype('float32'); q=c.with_suffix('.part')
            with open(q,'wb') as f: np.savez(f,a=a,t=list(t)[:6])
            q.replace(c); return a,list(t)[:6]
        except Exception as e: err=e; time.sleep(8*(n+1))
    raise RuntimeError(f'{k} {err!r}'[:200])

if __name__=='__main__':
    TMP.mkdir(parents=True,exist_ok=True); t0=time.time(); keep=None
    with ThreadPoolExecutor(3) as ex:
        for y in range(int(sys.argv[1]),int(sys.argv[2])+1):
            p=OUT/f'chirps_{y}.npz'
            if p.exists(): continue
            r=list(ex.map(one,[(y,m,q) for m in MONTHS for q in range(1,7)]))
            a=np.stack([x for x,_ in r]); tr=r[0][1]
            if keep is None: keep=keep_mask(tr,a.shape[1:])
            (OUT/'grid.json').write_text(json.dumps({'transform':tr,'shape':list(a.shape[1:]),'months':list(MONTHS),'unit':'0.1 mm'}))
            tmp=p.with_suffix('.part')
            with open(tmp,'wb') as f: np.savez_compressed(f,v=encode(a,keep))
            tmp.replace(p); [x.unlink() for x in TMP.glob(f'{y}_*.npz')]; print(y,f'{time.time()-t0:.0f}s',p.stat().st_size,flush=True)
    print('sea cells (lat,lon):','; '.join(f'{a},{b}' for a,b in sea_cells()))
