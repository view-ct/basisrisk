"""Plan P20: checks on results/index_table.csv and on the RIB function."""
import csv,pathlib,sys,numpy as np,pandas as pd
R=pathlib.Path(__file__).parents[1]; sys.path.insert(0,str(R/'code'))
from index_table import rib
NINE=['Loei','Sakon Nakhon','Yasothon','Si Sa Ket','Surin','Buri Ram','Maha Sarakham','Kalasin','Khon Kaen']
table=lambda:pd.read_csv(R/'results/index_table.csv')
def wide(d,c): return np.array([d[d.province==n].sort_values('year')[c].to_numpy(float) for n in NINE])

def test_rows_and_names():
    d=table()
    assert len(d)==9*42 and set(d.province)==set(NINE) and (d.groupby('province').year.nunique()==42).all()
    assert np.isfinite(d.iloc[:,1:].to_numpy(float)).all()
    assert (R/'results/index_table.txt').read_text(encoding='utf8').startswith(
        'Training provinces only, already seen; exploratory. 3 further indices tried (D, H, C).')

def test_same_payments_as_p18():
    d=table(); o=pd.read_csv(R/'results/vhi_training.csv')
    m=d.merge(o,on=['province','year'],suffixes=('','_old'),validate='1:1'); assert len(m)==len(d)
    for c in ('pay_r','pay_v','pay_m'): assert np.abs(m[c]-m[c+'_old']).max()<1e-9
    assert np.abs(m.loss-m.loss_old/100).max()<1e-9

def test_rib_values():
    d=table(); L=wide(d,'loss'); ceil=wide(d,'ceiling')
    for c,v in (('pay_r',.113),('pay_v',-.260),('pay_m',.121)):
        assert abs(rib(wide(d,c),L,ceil)-v)<.001
    assert abs(rib(ceil,L,ceil)-1)<1e-12

def test_d_by_hand():
    with open(R/'data_extra/noaa_vhi/vhi.csv',newline='',encoding='utf8') as f:
        w={}
        for r in csv.DictReader(f):
            if r['province']=='Surin' and 36<=int(r['week'])<=43 and int(r['year'])!=1994 and 1982<=int(r['year'])<=2024:
                w.setdefault(int(r['year']),[]).append(float(r['SMN']))
    years=np.array(sorted(w),float); g=np.array([np.mean(w[y]) for y in sorted(w)]); assert len(years)==42
    t=list(years).index(2004); o=np.arange(42)!=t
    x,y=years[o],g[o]; slope=((x-x.mean())*(y-y.mean())).sum()/((x-x.mean())**2).sum()
    bad=-(g-(y.mean()+slope*(years-x.mean())))
    a,b=np.quantile(bad[o],(.80,.95)); p=min(max((bad[t]-a)/(b-a),0),1)
    d=table(); assert abs(d[(d.province=='Surin')&(d.year==2004)].pay_d.item()-p)<1e-9

def test_rib_two_years_by_hand():
    # one province, losses 0 and 0.4; ceiling pays 0 and 0.2 (fair premium 0.1); index pays 0 and 1, so s = 0.1/0.5 = 0.2
    L=np.array([[0,.4]]); ceil=np.array([[0,.2]])
    ce=lambda a,b:2/(1/a+1/b)                      # CRRA 2
    none=ce(1,.6); top=ce(.9,.7)
    assert abs(rib(np.array([[0,1.]]),L,ceil)-(ce(1-.1,.6+.2-.1)-none)/(top-none))<1e-12
    assert rib(np.array([[0,0.]]),L,ceil)==0       # no payment: no premium
    assert abs(rib(np.array([[1.,0]]),L,ceil)-(ce(1.1,.5)-none)/(top-none))<1e-12
