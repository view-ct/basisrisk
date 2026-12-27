"""Plan P14: published Khon Kaen terms."""
import re,pathlib,sys
import numpy as np,pandas as pd
R=pathlib.Path(__file__).parents[1]; sys.path.insert(0,str(R/'code'))
from published_terms import pay_of
from units import HELDOUT

T=pd.read_csv(R/'results/published_terms.csv'); TXT=(R/'results/published_terms.txt').read_text(encoding='utf8')
DATASETS=('CHIRPS','POWER','ERA5-Land')

def test_rule_at_the_limits():
    assert pay_of(100,500)==0 and pay_of(99.9,500)==.10 and pay_of(99.9,100)==.10
    assert pay_of(100,320)==0 and pay_of(100,319.9)==.15 and pay_of(100,220)==.15 and pay_of(100,219.9)==.40

def test_csv_shape_and_payments():
    assert len(T)==10*3*44 and T.groupby(['province','dataset']).size().eq(44).all()
    held={x for polys,names in HELDOUT.values() for x in (*polys,*names)}
    assert not held&set(T.province)
    far=((T.july_mm-100).abs()>.001)&((T.augsep_mm-220).abs()>.001)&((T.augsep_mm-320).abs()>.001)
    want=np.select([T.july_mm<100,T.augsep_mm<220,T.augsep_mm<320],[.10,.40,.15],0.)
    assert np.allclose(T.payment[far],want[far])

def test_khon_kaen_block_from_csv():
    draws=np.random.default_rng(1).integers(0,44,(10000,44))
    for name in DATASETS:
        p=T.query('province=="Khon Kaen" and dataset==@name').sort_values('year').payment.tolist()
        n={v:sum(abs(x-v)<1e-9 for x in p) for v in (.10,.40,.15)}
        means=[sum(p[i] for i in row)/44 for row in draws]
        lo,hi=np.percentile(means,[2.5,97.5]); mean=sum(p)/44
        assert (f'{name}: July below 100 mm {n[.10]}, Aug-Sep below 220 mm {n[.40]}, Aug-Sep 220 to below 320 mm {n[.15]}; '
                f'paid in {sum(n.values())} years; mean payment {mean:.4f} (95% interval {lo:.4f} to {hi:.4f}); '
                f'minus 0.0575 = {mean-0.0575:+.4f}') in TXT
