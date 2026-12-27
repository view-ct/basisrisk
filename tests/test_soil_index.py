import json
import numpy as np,pandas as pd
from affine import Affine
from shapely.geometry import shape,box
from panel import R,Y
from index_table import NINE,rib
from soil_index import soil_water

def table(): return pd.read_csv(R/'results/soil_index.csv')

def test_rows_and_loss_equal_index_table():
    d=table(); base=pd.read_csv(R/'results/index_table.csv')
    assert len(d)==9*42 and set(d.province)==set(NINE) and (d.groupby('province').size()==42).all()
    m=d.merge(base,on=['province','year'],suffixes=('','_base'),validate='one_to_one')
    assert len(m)==9*42 and np.array_equal(m.loss,m.loss_base)
    assert np.isfinite(d[['loss','pay_s','pay_e']]).all().all()

def test_no_name_outside_the_nine():
    assert set(table().province)<=set(NINE) and len(NINE)==9

def test_rib_of_r():
    d=pd.read_csv(R/'results/index_table.csv')
    a=lambda c:np.stack([d[d.province==n][c].to_numpy(float) for n in NINE])
    assert abs(rib(a('pay_r'),a('loss'),a('ceiling'))-.113)<.001

def test_loader_one_province_year_cell_by_cell():
    name='Khon Kaen'; year=2004; step=10
    F=json.loads((R/'data_raw/tha_adm1_simplified.geojson').read_text(encoding='utf8'))['features']
    g=[shape(f['geometry']) for f in F if f['properties']['shapeName'].removesuffix(' Province')==name][0]
    with np.load(R/f'data_extra/era5_land_soil_country/soil_{year}.npz') as z:
        v=z['v'][12+step]; lat=z['lat'].astype(float); lon=z['lon'].astype(float)
    total=weight=0.
    x0,y0,x1,y1=g.bounds
    for i,la in enumerate(lat):
        if la<y0-.1 or la>y1+.1: continue
        for j,lo in enumerate(lon):
            if lo<x0-.1 or lo>x1+.1: continue
            share=g.intersection(box(lo-.05,la-.05,lo+.05,la+.05)).area/.01
            if share>0:
                assert v[i,j]!=65535
                w=share*np.cos(np.deg2rad(la)); total+=w*v[i,j]*0.0001; weight+=w
    got=soil_water([name])[list(Y).index(year),step,0]
    assert abs(got-total/weight)<.001

def test_constant_field_gives_the_constant(monkeypatch):
    real=np.load
    class Flat:
        def __init__(self,p): self.z=real(p)
        def __enter__(self):
            return {'v':np.full(self.z['v'].shape,3000,np.uint16),'lat':self.z['lat'],'lon':self.z['lon']}
        def __exit__(self,*a): self.z.close()
    monkeypatch.setattr(np,'load',Flat)
    assert np.allclose(soil_water(NINE),.3)
