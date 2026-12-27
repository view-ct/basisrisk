import pathlib,numpy as np
D=pathlib.Path(__file__).parents[1]/'data_raw/chirps_v3_wide'
def test_wide_complete_and_sane():
    for y in range(1981,2025):
        a=np.load(D/f'chirps_{y}.npz')['mm']
        assert a.shape==(42,92,110) and not np.isinf(a).any() and np.nanmin(a)>=0 and np.isnan(a).any(0).sum()<=1
