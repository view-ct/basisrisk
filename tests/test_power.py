import pathlib,json,numpy as np
D=pathlib.Path(__file__).parents[1]/'data_raw/nasa_power'
def test_power_complete_and_one_source():
    s=json.loads((D/'sources.json').read_text()); assert len(s)==44 and {v[0][0] for v in s.values()}=={'MERRA2'}
    for y in range(1981,2025):
        with np.load(D/f'power_{y}.npz') as z: a=z['mm']; assert a.shape==(214,10,10) and np.isfinite(a).all() and a.min()>=0 and a.max()<600 and 400<a.sum(0).mean()<3500,(y,a.max(),a.sum(0).mean())
