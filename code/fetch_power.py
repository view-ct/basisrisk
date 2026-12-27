"""NASA POWER daily corrected precipitation (PRECTOTCORR, MERRA-2 grid 0.5 x 0.625 degree), May-November, no login.
usage: fetch_power.py FIRST_YEAR LAST_YEAR   Resumable. Array 'mm': (214 days from 1 May, lat, lon) in mm/day."""
import sys,time,json,pathlib,numpy as np,requests
URL='https://power.larc.nasa.gov/api/temporal/daily/regional'
OUT=pathlib.Path(__file__).parents[1]/'data_raw'/'nasa_power'
BOX={'latitude-min':14,'latitude-max':18.75,'longitude-min':100.5,'longitude-max':106.25}
def year(y,box=BOX,shape=(214,10,10)):
    q=dict(parameters='PRECTOTCORR',community='AG',format='JSON',start=f'{y}0501',end=f'{y}1130',**box)
    for n in range(4):
        try:
            r=requests.get(URL,params=q,timeout=90); r.raise_for_status(); d=r.json(); break
        except Exception as e: err=e; time.sleep(6*(n+1))
    else: raise RuntimeError(f'{y} {err!r}'[:200])
    v={tuple(f['geometry']['coordinates'][:2]):f['properties']['parameter']['PRECTOTCORR'] for f in d['features']}
    lon=sorted({k[0] for k in v}); lat=sorted({k[1] for k in v}); days=sorted(next(iter(v.values())))
    a=np.array([[[v[(o,l)][t] for o in lon] for l in lat] for t in days],'float32')
    assert (a.shape==shape if shape else a.shape[0]==214) and np.isfinite(a).all() and a.min()>=0,(y,a.shape,a.min())
    return a,lat,lon,d['header']
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True); S=OUT/'sources.json'; src=json.loads(S.read_text()) if S.exists() else {}
    for y in range(int(sys.argv[1]),int(sys.argv[2])+1):
        p=OUT/f'power_{y}.npz'
        if p.exists(): continue
        a,lat,lon,h=year(y); np.savez_compressed(p,mm=a,lat=lat,lon=lon); src[str(y)]=[h['sources'],h['api'],h['time_standard']]; S.write_text(json.dumps(src,sort_keys=True)); time.sleep(.5)
    print(len(src),'years; distinct sources',{json.dumps(v) for v in src.values()})
