"""Plan P16: the country CHIRPS files. Skips while a year is missing."""
import json,re,pathlib,numpy as np,pytest
from affine import Affine
R=pathlib.Path(__file__).parents[1]; D=R/'data_extra/chirps_country'; W=R/'data_raw/chirps_v3_wide'
Y=range(1981,2025)
pytestmark=pytest.mark.skipif(not all((D/f'chirps_{y}.npz').exists() for y in Y),reason='country CHIRPS not complete')

def load(y):
    with np.load(D/f'chirps_{y}.npz') as z: return z['v']

def test_files_shape():
    g=json.loads((D/'grid.json').read_text())
    assert sorted(p.name for p in D.glob('chirps_*.npz'))==[f'chirps_{y}.npz' for y in Y]
    for y in Y:
        v=load(y); assert v.dtype==np.uint16 and v.shape==(24,*g['shape'])

def test_no_gaps_in_kept_provinces():
    import fetch_chirps_country as F
    g=json.loads((D/'grid.json').read_text()); T=Affine(*g['transform'])
    line=re.search(r'^P16 sea cells \(lat,lon\): (.*)$',(D/'sea_cells.txt').read_text(encoding='utf8'),re.M).group(1)
    sea=set() if line=='none' else {tuple(float(x) for x in c.split(',')) for c in line.split('; ')}
    touch=F.touching(g['transform'],g['shape'])
    for y in Y:
        bad=(load(y)==65535).any(0)&touch
        cells={(round(T.f+(i+.5)*T.e,3),round(T.c+(j+.5)*T.a,3)) for i,j in np.argwhere(bad)}
        assert cells<=sea,(y,cells-sea)

def test_overlap_with_wide_window():
    g=json.loads((D/'grid.json').read_text()); h=json.loads((W/'grid.json').read_text())
    T=Affine(*g['transform']); U=Affine(*h['transform'])
    assert abs(T.a-U.a)<1e-9 and abs(T.e-U.e)<1e-9
    j=(U.c-T.c)/T.a; i=(U.f-T.f)/T.e; assert abs(i-round(i))<1e-6 and abs(j-round(j))<1e-6
    i,j=round(i),round(j); H,Wd=h['shape']
    for y in Y:
        new=load(y)[:,i:i+H,j:j+Wd]; old=np.load(W/f'chirps_{y}.npz')['mm'][12:36].astype(float)
        assert new.shape==old.shape
        both=(new!=65535)&~np.isnan(old)
        assert both.sum()>24*1000
        assert np.abs(new[both]*0.1-old[both]).max()<=0.051,y
