import pathlib,json,numpy as np,pandas as pd
R=pathlib.Path(__file__).parents[1]
def test_rain_complete_and_sane():
    d=R/'data_raw/chirps_v3_pentad'
    for y in range(1981,2025):
        for m in (7,8,9,10):
            for p in range(1,7):
                a=np.load(d/f'{y}_{m:02d}_{p}.npy'); assert a.shape==(60,110) and np.isfinite(a).all() and 0<=a.min() and a.max()<1500
def test_grid():
    t=json.loads((R/'data_raw/chirps_v3_pentad/grid.json').read_text())['transform']
    assert abs(t[0]-.05)<1e-6 and abs(t[2]-100.5)<.03 and abs(t[5]-17)<.03
def test_korat_loss_known_value():
    d=pd.read_csv(R/'data_raw/wet_rice_product.csv',encoding='utf-8-sig'); d=d[(d.prov_dsc.str.strip()=='นครราชสีมา')&(d.year==2562)].set_index('item')['data']
    assert abs(100*(1-d['เนื้อที่เก็บเกี่ยว']/d['เนื้อที่เพาะปลูก'])-42.2)<.1
def test_harvest_not_above_planted_korat():
    d=pd.read_csv(R/'data_raw/wet_rice_product.csv',encoding='utf-8-sig'); d=d[d.prov_dsc.str.strip()=='นครราชสีมา'].pivot_table(index='year',columns='item',values='data')
    assert len(d)==44 and (d['เนื้อที่เก็บเกี่ยว']<=d['เนื้อที่เพาะปลูก']).all()
