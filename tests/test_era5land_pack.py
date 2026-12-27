import sys,pathlib,numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).parents[1]/'code'))
from pack_era5land import five_day,pack
from panel import pentads
def test_periods_match_project_definition():
    d=np.random.default_rng(0).gamma(.4,12,(214,3,2)); p=five_day(d); assert p.shape==(42,3,2)
    assert np.allclose(p[12:36],pentads(d)) and np.isclose(p.sum(),d.sum())
def test_pack_keeps_missing():
    v=pack(np.array([[1.234,1088.0,np.nan]])); assert v.tolist()==[[62,54400,65535]]
