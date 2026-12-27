"""Plan P17: units, rain and loss for the whole-country test (notes/09_country_design.md)."""
import json,numpy as np,pandas as pd
from panel import R,Y,pentads,weights
from units import unit_loss

CSV=R/'notes/09_country_units.csv'
FREEZE=R/'notes/10_country_freeze.md'; OPENING=R/'notes/11_country_opening.md'
CHIRPS=R/'data_extra/chirps_country'; POWER=R/'data_extra/nasa_power_country'

def units(group):
    """'rain' or 'reserve', file order: {unit_en: (polygons, Thai names, region)}."""
    assert group in ('rain','reserve'),group
    d=pd.read_csv(CSV,encoding='utf8')
    return {r.unit_en:(tuple(r.unit_en.split('+')),tuple(r.unit_th.split('+')),r.region) for r in d[d.group==group].itertuples()}

def _chirps_parts(names):
    """Weights (unit, lat, lon), no-data mask (lat, lon) and rain (year, 24, lat, lon) in mm."""
    g=json.loads((CHIRPS/'grid.json').read_text()); w=weights(names,g['transform'],g['shape'])
    V=np.stack([np.load(CHIRPS/f'chirps_{y}.npz')['v'] for y in Y])
    return w,(V==65535).any((0,1)),V

def sea_share(names):
    """Share of each unit's weight on no-data cells."""
    w,nod,_=_chirps_parts(names); return w[:,nod].sum(1)

def chirps_country_rain(names):
    """CHIRPS country files: (year, 24, unit) in mm. No-data cells may hold at most 2% of a unit's weight."""
    w,nod,V=_chirps_parts(names); share=w[:,nod].sum(1)
    assert (share<=.02).all(),('no-data share above 2%',[(n,float(s)) for n,s in zip(names,share) if s>.02])
    w=np.where(nod,0,w); w=w/w.sum((1,2),keepdims=True)
    use=(w>0).any(0)
    return np.einsum('ytc,nc->ytn',V[:,:,use]*0.1,w[:,use])

def power_country_rain(names):
    """NASA POWER country files: (year, 24, unit) in mm."""
    P=[];grid=None
    for y in Y:
        with np.load(POWER/f'power_{y}.npz') as z:
            lat,lon=z['lat'],z['lon']; mm=z['mm'].astype(float)
        assert len(mm)==214
        if grid is None: grid=(lat,lon)
        assert np.allclose(lat,grid[0]) and np.allclose(lon,grid[1])
        P.append(pentads(mm))
    lat,lon=grid; assert np.allclose(np.diff(lat),.5) and np.allclose(np.diff(lon),.625)
    w=weights(names,(.625,0,lon[0]-.3125,0,.5,lat[0]-.25),(len(lat),len(lon)))
    P=np.array(P); use=(w>0).any(0); v=P[:,:,use]
    assert np.isfinite(v).all() and (v>=0).all(),'missing POWER value inside a unit'
    return np.einsum('ytc,nc->ytn',v,w[:,use])

def country_loss(group,allow=False):
    """years x units, percent. Closed until the freeze and opening notes exist; 'reserve' is always closed."""
    if group=='reserve': raise PermissionError('the reserve group stays closed')
    if allow is not True or not FREEZE.exists() or not OPENING.exists():
        raise PermissionError('country loss is closed: needs allow=True, notes/10_country_freeze.md and notes/11_country_opening.md')
    return unit_loss({u:(p,th) for u,(p,th,_) in units(group).items()})
