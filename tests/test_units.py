import sys,pathlib,numpy as np,pandas as pd,pytest
sys.path.insert(0,str(pathlib.Path(__file__).parents[1]/'code'))
import heldout_test
from units import HELDOUT,PLANTED,HARVESTED,unit_loss

def made_up(rows):
    return pd.DataFrame([dict(year=y+543,prov_dsc=p,item=i,data=v) for y,p,a,b in rows for i,v in ((PLANTED,a),(HARVESTED,b))])

def test_heldout_loss_needs_the_flag(monkeypatch):
    monkeypatch.setattr(pd,'read_csv',lambda *a,**k:pytest.fail('file was read'))
    with pytest.raises(PermissionError): unit_loss(HELDOUT)

def test_child_is_added_from_its_first_year_and_missing_parent_is_nan():
    u={'U':(('P','C'),('พ่อ','ลูก'))}
    t=made_up([(1993,'พ่อ',100,90),(1994,'พ่อ ',60,54),(1994,'ลูก',40,16),(1995,'ลูก',40,16),(1996,'พ่อ',100,np.nan),(1996,'ลูก',40,16)])
    L=unit_loss(u,table=t)['U']
    assert L[1993]==pytest.approx(10) and L[1994]==pytest.approx(30)
    assert np.isnan(L[1995]) and np.isnan(L[1996]) and np.isnan(L[1981])

@pytest.mark.parametrize('have',[(),('freeze',),('opening',)])
def test_open_refuses_when_a_file_is_absent(monkeypatch,tmp_path,have):
    for name in have: (tmp_path/name).write_text('x')
    monkeypatch.setattr(heldout_test,'FREEZE',tmp_path/'freeze')
    monkeypatch.setattr(heldout_test,'OPENING',tmp_path/'opening')
    monkeypatch.setattr(heldout_test,'report',lambda *a:pytest.fail('held-out data used'))
    with pytest.raises(SystemExit,match='refused'): heldout_test.main('open')

def test_wet_test_runs_with_an_unknown_loss():
    rng=np.random.default_rng(0); P=rng.gamma(1.5,30,(44,24,2)); L=rng.uniform(0,30,(44,2)); L[5,1]=np.nan
    G,each,T,p,cp=heldout_test.wet_test(P,L)
    assert G.shape==(44,2) and np.isfinite(each).all() and np.isfinite(T) and 0<p<=1 and 0<cp<=1
