"""Plan P15: planting months by province."""
import pathlib
import numpy as np,pandas as pd
R=pathlib.Path(__file__).parents[1]
T=pd.read_csv(R/'results/planting_calendar.csv',encoding='utf-8')
ORDER=['apr','may','jun','jul','aug','sep','oct','nov','dec','jan_mar']

def test_rows_and_roles():
    assert len(T)==77 and T.province_th.is_unique and list(T.province_th)==sorted(T.province_th)
    assert T.role.value_counts().to_dict()=={'korat':1,'training':9,'heldout':10,'new':57}

def test_periods_sum_to_100():
    for k in ('p1','p2'):
        X=T[[f'{k}_{m}' for m in ORDER]].dropna(how='all')
        assert len(X) and not X.isna().any().any() and np.abs(X.sum(axis=1)-100).max()<=.01

def test_korat_may_june_from_percentages():
    by_year={}
    d=pd.read_csv(R/'data_raw/wet_rice_plant_month.csv',encoding='utf-8-sig')
    for prov,year,month,item,value in zip(d.prov_dsc,d.year,d.month,d['item'],d['data']):
        if prov.strip()=='นครราชสีมา' and item=='ร้อยละเนื้อที่เพาะปลูก' and 2015<=year-543<=2024:
            by_year[year]=by_year.get(year,0)+(value if month.strip() in ('พฤษภาคม','มิถุนายน') else 0)
    row=T[T.province_th=='นครราชสีมา'].iloc[0]
    assert abs(row.p2_may+row.p2_jun-sum(by_year.values())/len(by_year))<=1.5

def test_script_reads_no_outcome():
    src=(R/'code/planting_calendar.py').read_text(encoding='utf8')
    assert 'เนื้อที่เก็บเกี่ยว' not in src and 'ผลผลิต' not in src
