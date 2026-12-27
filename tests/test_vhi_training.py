"""Plan P18: recompute from the source file and from the result csv."""
import csv,io,pathlib,re,tokenize,numpy as np,pandas as pd
from scipy.stats import spearmanr
R=pathlib.Path(__file__).parents[1]
TEN=['Nakhon Ratchasima','Loei','Sakon Nakhon','Yasothon','Si Sa Ket','Surin','Buri Ram','Maha Sarakham','Kalasin','Khon Kaen']
NINE=TEN[1:]
table=lambda:pd.read_csv(R/'results/vhi_training.csv')
text=lambda:(R/'results/vhi_training.txt').read_text(encoding='utf8')

def test_rows_and_names():
    d=table()
    assert len(d)==420 and set(d.province)==set(TEN) and (d.groupby('province').year.nunique()==42).all()
    assert 1994 not in set(d.year) and np.isfinite(d.iloc[:,1:].to_numpy(float)).all()
    assert text().startswith('Training provinces only; exploratory. 1 further index tried.')

def test_g_from_source():
    with open(R/'data_extra/noaa_vhi/vhi.csv',newline='',encoding='utf8') as f:
        v=[float(r['SMN']) for r in csv.DictReader(f) if r['province']=='Surin' and r['year']=='2004' and 36<=int(r['week'])<=43]
    d=table(); assert len(v)==8
    assert abs(d[(d.province=='Surin')&(d.year==2004)].g.item()-sum(v)/8)<1e-9

def test_mean_rho():
    d=table(); m=np.mean([spearmanr(d[d.province==n].g,d[d.province==n].loss).statistic for n in NINE])
    assert abs(float(re.search(r'mean rho ([+-][\d.]+)  permutation',text()).group(1))-m)<1e-4

def test_paid_and_money_share():
    d=table(); d=d[d.province.isin(NINE)]
    worst=pd.concat([x.sort_values(['loss','year'],ascending=[False,True]).head(9) for _,x in d.groupby('province')]).index
    for c,col in (('R','pay_r'),('V','pay_v'),('M','pay_m')):
        line=re.search(rf'^{c}: .*?  +(\d+) +(\d+) +([\d.]+) +([\d.]+) +([\d.]+)$',text(),re.M)
        assert int(line.group(1))==(d[col]>0).sum()
        assert int(line.group(2))==(d.loc[worst,col]>0).sum()
        assert abs(float(line.group(4))-d.loc[worst,col].sum()/d[col].sum())<1e-4

def test_no_scaled_index():
    src=(R/'code/vhi_training.py').read_text(encoding='utf8')
    code=[t.string for t in tokenize.generate_tokens(io.StringIO(src).readline) if t.type!=tokenize.COMMENT]
    assert not any('VCI' in s for s in code)
