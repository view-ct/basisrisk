"""Plan P17: country units, closed loss, loaders and the mechanical test on made-up loss."""
import numpy as np,pandas as pd,pytest
import country,country_test
from panel import TRAIN,KORAT,chirps_wide_rain,power_rain
from units import HELDOUT

def test_units():
    U={g:country.units(g) for g in ('rain','reserve')}
    for g,n,c in (('rain',8,6),('reserve',7,6)):
        regions=[r for _,_,r in U[g].values()]
        assert regions.count('North')==n and regions.count('Central')==c and len(regions)==n+c
    used=set(TRAIN)|set(KORAT)|{n for _,names in HELDOUT.values() for n in names}
    en=set(TRAIN.values())|set(KORAT.values())|{n for polys,_ in HELDOUT.values() for n in polys}
    seen={g:{n for _,th,_ in U[g].values() for n in th} for g in U}
    polys={g:{n for p,_,_ in U[g].values() for n in p} for g in U}
    assert not seen['rain']&seen['reserve'] and not polys['rain']&polys['reserve']
    for g in U:
        assert not seen[g]&used and not polys[g]&en
        assert 'เพชรบูรณ์' not in seen[g] and 'Phetchabun' not in polys[g]
    assert U['rain']['Prachin Buri+Sa Kaeo'][0]==('Prachin Buri','Sa Kaeo')

def no_rice(monkeypatch):
    real=pd.read_csv
    def guard(f,*a,**k):
        assert 'wet_rice_product' not in str(f),'rice table read'
        return real(f,*a,**k)
    monkeypatch.setattr(pd,'read_csv',guard)

def test_loss_is_closed(monkeypatch):
    no_rice(monkeypatch)
    for g in ('rain','reserve'):
        with pytest.raises(PermissionError): country.country_loss(g)
    with pytest.raises(PermissionError): country.country_loss('reserve',allow=True)
    if not (country.FREEZE.exists() and country.OPENING.exists()):
        with pytest.raises(PermissionError): country.country_loss('rain',allow=True)
        with pytest.raises(PermissionError): country_test.main('open')

def test_open_path_on_made_up_loss(monkeypatch):
    no_rice(monkeypatch)
    rng=np.random.default_rng(0); L=rng.uniform(0,30,(44,14)); L[rng.random((44,14))<.05]=np.nan
    out=country_test.open_country(loss=L)
    text='\n'.join(out)
    assert 'Test, North' in text and 'Test, Central' in text and text.count('verdict:')==2
    assert sum(line.startswith('Descriptive  ') for line in out)==1+2*2*2

def test_verdict():
    v=country_test.verdict
    assert v(.0249,.0499)=='confirmed'
    assert v(.0249,.05)=='weakly supported'
    assert v(.025,.0499)=='not confirmed'

def test_training_rain_equals_old_loaders():
    names=[(n,) for n in TRAIN.values()]; old=list(TRAIN.values())
    assert np.abs(country.chirps_country_rain(names)-chirps_wide_rain(old)).max()<=0.1
    assert np.abs(country.power_country_rain(names)-power_rain(old)).max()<=0.05
