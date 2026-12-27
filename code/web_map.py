"""Rain per grid cell over each province on the page for its map view, three datasets, 44 years. Rain only, no loss. Writes results/web_map/<slug>.json:
outline, and per dataset the grid (west, north, dx, dy, nx, ny), cells = how many cells touch the province, mm = one text per year:
zlib + base64 of whole mm, [25 layers][cells], low bytes then high bytes. Layers 0-23 are the 5-day periods from 1 July, layer 24 is the July-October total. 0 in cells that do not touch the province."""
import base64,json,zlib,numpy as np
from shapely.geometry import box,shape
from panel import R,Y,pentads
from web_data import PROVINCES
F={f['properties']['shapeName'].removesuffix(' Province'):f['geometry'] for f in json.loads((R/'data_raw/tha_adm1_simplified.geojson').read_text(encoding='utf8'))['features']}
def outline(en):
    g=shape(F[en]); return max(g.geoms,key=lambda q:q.area) if g.geom_type=='MultiPolygon' else g
def sources():
    """{dataset: (rain (year, 24, lat, lon) north first, west edge, north edge, dx, dy)}"""
    d=R/'data_raw/chirps_v3_wide'; T=json.loads((d/'grid.json').read_text())['transform']; C=[]; P=[]; E=[]
    for y in Y:
        with np.load(d/f'chirps_{y}.npz') as z: C.append(z['mm'][12:36].astype(float))
        with np.load(R/f'data_raw/nasa_power/power_{y}.npz') as z: lat,lon=z['lat'],z['lon']; P.append(pentads(z['mm'].astype(float))[:,::-1])
        with np.load(R/f'data_raw/era5_land_pentad/era5land_{y}.npz') as z: v=z['v'][12:36]; E.append(np.where(v==65535,np.nan,v*.02)); west,north=round(float(z['lon'][0])-.05,2),round(float(z['lat'][0])+.05,2)
    return dict(chirps=(np.array(C),T[2],T[5],round(T[0],4),round(-T[4],4)),power=(np.array(P),float(lon[0])-.3125,float(lat[-1])+.25,.625,.5),era5land=(np.array(E),west,north,.1,.1))
def cut(g,rain,w,n,dx,dy):
    """The window that covers province outline g, packed."""
    x0,y0,x1,y1=g.bounds; i0,j0=int((x0-w)//dx),int((n-y1)//dy); a=rain[:,:,j0:int((n-y0)//dy)+1,i0:int((x1-w)//dx)+1]; ny,nx=a.shape[2:]; w,n=round(w+i0*dx,4),round(n-j0*dy,4)
    keep=np.array([[g.intersects(box(w+i*dx,n-(j+1)*dy,w+(i+1)*dx,n-j*dy)) for i in range(nx)] for j in range(ny)]); assert np.isfinite(a[:,:,keep]).all()
    a=np.where(keep,a,0); mm=[]
    for y in np.concatenate([a,a.sum(1,keepdims=True)],1):
        b=np.rint(y).astype('<u2').tobytes(); mm.append(base64.b64encode(zlib.compress(b[::2]+b[1::2],9)).decode())
    return dict(west=w,north=n,dx=dx,dy=dy,nx=nx,ny=ny,cells=int(keep.sum()),mm=mm)
if __name__=='__main__':
    S=sources(); out=R/'results/web_map'; out.mkdir(exist_ok=True)
    for q in PROVINCES:
        g=outline(q['en']); f=out/f"{q['slug']}.json"
        f.write_text(json.dumps(dict(outline=[[round(a,3),round(b,3)] for a,b in g.simplify(.004).exterior.coords],datasets={d:cut(g,*s) for d,s in S.items()}),separators=(',',':')),encoding='utf8')
        print(q['slug'],f.stat().st_size,{d:v['cells'] for d,v in json.loads(f.read_text())['datasets'].items()})
