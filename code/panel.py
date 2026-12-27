"""Shared pieces for the multi-province test in notes/02_plan.md: rain series, five indices, whole-year permutation test."""
import json,pathlib,numpy as np,pandas as pd
from affine import Affine
from rasterio.features import rasterize
from shapely.geometry import shape,box
from shapely.ops import unary_union
from basisrisk.indices import NAMES,longest_dry,indices,pentads
from basisrisk.stats import _z,panel_test
R=pathlib.Path(__file__).parents[1]; Y=np.arange(1981,2025)
TRAIN={'เลย':'Loei','สกลนคร':'Sakon Nakhon','ยโสธร':'Yasothon','ศรีสะเกษ':'Si Sa Ket','สุรินทร์':'Surin','บุรีรัมย์':'Buri Ram','มหาสารคาม':'Maha Sarakham','กาฬสินธุ์':'Kalasin','ขอนแก่น':'Khon Kaen'}
KORAT={'นครราชสีมา':'Nakhon Ratchasima'}

def weights(names,transform,shp):
    """Area weights (province, lat, lon): share of each cell inside the province (10x10 supersample) times cos(lat)."""
    F=json.loads((R/'data_raw/tha_adm1_simplified.geojson').read_text(encoding='utf8'))['features']
    by={f['properties']['shapeName'].removesuffix(' Province'):shape(f['geometry']) for f in F}
    T=Affine(*transform); H,W=shp; b=box(min(T.c,T.c+W*T.a),min(T.f,T.f+H*T.e),max(T.c,T.c+W*T.a),max(T.f,T.f+H*T.e))
    cos=np.cos(np.deg2rad(T.f+(np.arange(H)+.5)*T.e))[:,None]; out=[]
    for n in names:
        g=unary_union([by[m] for m in n]) if isinstance(n,tuple) else by[n]; assert b.contains(g),(n,g.bounds,b.bounds)
        w=rasterize([g],out_shape=(H*10,W*10),transform=T*Affine.scale(.1)).reshape(H,10,W,10).mean((1,3))*cos; out.append(w/w.sum())
    return np.stack(out)

def power_rain(names):
    """NASA POWER: (year, 24, province) in mm."""
    P=[];grid=None
    for y in Y:
        with np.load(R/f'data_raw/nasa_power/power_{y}.npz') as z:
            lat,lon=z['lat'],z['lon']; P.append(pentads(z['mm'].astype(float)))
        if grid is None: grid=(lat,lon)
        assert np.allclose(lat,grid[0]) and np.allclose(lon,grid[1])
    lat,lon=grid; assert np.allclose(np.diff(lat),.5) and np.allclose(np.diff(lon),.625)
    w=weights(names,(.625,0,lon[0]-.3125,0,.5,lat[0]-.25),(len(lat),len(lon)))
    return np.einsum('ytij,nij->ytn',np.array(P),w)

def era5_rain(names):
    """ERA5-Land 5-day files: (year, 24, province) in mm."""
    P=[];grid=None
    for y in Y:
        with np.load(R/f'data_raw/era5_land_pentad/era5land_{y}.npz') as z:
            v=z['v'][12:36]; lat=np.round(z['lat'].astype(float),1); lon=np.round(z['lon'].astype(float),1)
        nodata=v==65535
        if grid is None:
            grid=(lat,lon,nodata[0])
            assert np.allclose(np.diff(lat),-.1) and np.allclose(np.diff(lon),.1) and lat[0]==18.6 and lat[-1]==14.0 and lon[0]==100.5 and lon[-1]==106.0
        assert (lat==grid[0]).all() and (lon==grid[1]).all() and (nodata==grid[2]).all(),y
        P.append(np.where(nodata,0,v*0.02))
    w=weights(names,(.1,0,100.45,0,-.1,18.65),grid[2].shape)
    assert not (grid[2]&(w.sum(0)>0)).any(), 'no-data cell inside a unit'
    return np.einsum('ytij,nij->ytn',np.array(P),w)

def chirps_wide_rain(names):
    """CHIRPS wide window: (year, 24, province) in mm. Needs all 44 files."""
    d=R/'data_raw/chirps_v3_wide'; g=json.loads((d/'grid.json').read_text()); w=weights(names,g['transform'],g['shape']); out=[]
    for y in Y:
        a=np.load(d/f'chirps_{y}.npz')['mm'][12:36].astype(float)   # months 7-10 of May-November
        assert not (np.isnan(a).any(0)&(w.sum(0)>0)).any(); out.append(np.einsum('tij,nij->tn',np.nan_to_num(a),w))
    return np.array(out)

def loss_table(provinces):
    """1 - harvested/planted, percent; years x provinces (Thai names). Missing stays NaN."""
    d=pd.read_csv(R/'data_raw/wet_rice_product.csv',encoding='utf-8-sig'); d=d.assign(p=d.prov_dsc.str.strip(),y=d.year-543)
    t=d[d.p.isin(provinces)].pivot_table(index=['y','p'],columns='item',values='data')
    return (100*(1-t['เนื้อที่เก็บเกี่ยว']/t['เนื้อที่เพาะปลูก'])).unstack().reindex(index=Y,columns=list(provinces))
