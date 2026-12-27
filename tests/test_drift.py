"""Plan P60: the result once more with the drift over the years taken out."""
import contextlib,io,time
import numpy as np,pandas as pd,pytest
from basisrisk import bench,drift
from basisrisk.score import gains,judged_payments,ceiling_payments
from basisrisk.userdata import read_country_loss
from test_bench import EX,ROOT

BRAZIL=ROOT/'countries/brazil/data/brazil_loss.csv'
HEAD='With the drift over the years taken out'

def run(*args):
    out=io.StringIO()
    with contextlib.redirect_stdout(out): bench.run([str(a) for a in args])
    return out.getvalue()

def write(folder,name,column,years,values):
    (folder/name).write_text(f'year,{column}\n'+''.join(f'{y},{float(v)!r}\n' for y,v in zip(years,values)))
    return folder/name

def block_of(out):
    lines=out.splitlines(); i=lines.index(HEAD)
    return lines[i:lines.index('',i)]

YEARS=np.arange(1981,2025)
def drifting(seed=3):
    rng=np.random.default_rng(seed)
    loss=np.clip(.05+.006*np.arange(44)+rng.gamma(1.2,.07,44),0,.9)
    return .5*np.arange(44)+40*loss+rng.normal(0,4,44),loss

def calm(seed=4):
    rng=np.random.default_rng(seed)
    loss=rng.gamma(1.2,.09,44).clip(0,.9); x=20*loss+rng.normal(0,2,44)
    assert not drift.follows(x,YEARS) and not drift.follows(loss,YEARS)
    return x,loss

def test_calendar_year_has_nothing_left(tmp_path):
    years=range(1974,2025)
    f=write(tmp_path,'i.csv','value',years,years)
    b=block_of(run(f,'--bad','low','--loss',BRAZIL,'--region','Mato Grosso','--crop','rice','--tries','2'))
    assert b[2]=='  Nothing is left of the index then: it only follows the years.' and len(b)==4

def test_without_drift_the_output_is_as_before(tmp_path,monkeypatch):
    x,loss=calm()
    a=(write(tmp_path,'i.csv','value',YEARS,x),'--bad','high','--loss',write(tmp_path,'l.csv','loss',YEARS,100*loss),
       '--tries','1')
    now=run(*a)
    monkeypatch.setattr(bench,'drift_block',lambda *q: [])
    assert now==run(*a) and HEAD not in now

FIRST_BAD=(0.,.5); FIRST_GOOD=(.4,.01)
@pytest.mark.parametrize('first,rib,p,words',[
    (FIRST_BAD,.1,.5,'With or without the drift'),
    (FIRST_GOOD,.1,.5,'Good only while the drift is in'),
    (FIRST_BAD,.4,.01,'Better without the drift'),
    (FIRST_GOOD,.3,.01,'About the same without the drift'),
    (FIRST_GOOD,.1,.01,'Lower without the drift'),
    (FIRST_GOOD,.7,.01,'Better without the drift'),
    ((.4,None),.4,None,'With or without the drift'),
])
def test_each_way_through_the_comparison(monkeypatch,first,rib,p,words):
    monkeypatch.setattr(drift,'score',lambda *a,**k: dict(rib=rib,low=None,high=None,random_p=p))
    x,loss=drifting()
    b=drift.block(x,loss,YEARS,1,first,None)
    assert b[-2].strip().startswith(words) and b[-1].startswith('  Taking the drift out')
    assert b[3]=='  Floor to ceiling (RIB): %+.3f, no interval, too many resamples could not be scored'%rib
    assert b[4].startswith('  No comparison' if p is None else '  Chance that a useless index')

def test_who_changes_and_several_tries():
    x,loss=drifting(); calm_x,calm_loss=calm()
    line=lambda *a,**k: drift.block(*a,**k)[1]
    assert line(x,loss,YEARS,1,FIRST_BAD,None).startswith('  Index and loss both change')
    assert line(calm_x,loss,YEARS,1,FIRST_BAD,None).startswith('  The loss changes')
    assert line(x,calm_loss,YEARS,1,FIRST_BAD,None).startswith('  The index changes')
    yields=line(x,loss,YEARS,1,FIRST_BAD,None,loss_has_drift=False)
    assert yields.startswith('  The index changes') and yields.endswith('the index; the loss from yields has none left.')
    assert drift.block(calm_x,loss,YEARS,1,FIRST_BAD,None,loss_has_drift=False)==[]
    assert 'the best of 3 useless indices' in drift.block(x,loss,YEARS,3,FIRST_BAD,None)[4]

def test_loss_from_yields_is_not_changed_again(monkeypatch):
    seen=[]
    def stub(pay,L,**k): seen.append(L); return dict(rib=0.,low=0.,high=0.,random_p=.5)
    monkeypatch.setattr(drift,'score',stub)
    x,loss=drifting()
    drift.block(x,loss,YEARS,1,FIRST_BAD,None,loss_has_drift=False)
    assert np.array_equal(seen[0],loss)

def test_cannot_be_worked_out(monkeypatch):
    def fail(*a,**k): raise ValueError('x')
    monkeypatch.setattr(drift,'score',fail)
    x,loss=drifting()
    b=drift.block(x,loss,YEARS,1,FIRST_BAD,None)
    assert b[2]=='  This second result cannot be worked out for this record.' and len(b)==4

def level_by_hand(v,years):
    """The level again, from the text of basisrisk/trend.py, with np.polyfit and plain loops."""
    n=len(v); k=int(np.ceil(2/3*n))
    def near(at):
        d=np.abs(years-at); reach=sorted(d)[k-1]
        return np.array([max(0,1-(q/reach)**3)**3 for q in d])
    def line(at,w):
        keep=w>0
        return np.polyfit(years[keep]-at,v[keep],1,w=np.sqrt(w[keep]))[1]
    robust=np.ones(n)
    for _ in range(2):
        e=np.abs(v-np.array([line(years[i],near(years[i])*robust) for i in range(n)])); m=6*np.median(e)
        robust=np.clip(1-(e/m)**2,0,None)**2
    return np.array([line(t,near(t)*robust) for t in years])

def test_figures_worked_out_again():
    x,loss=drifting(); years=YEARS.astype(float)
    a,b=level_by_hand(x,years),level_by_hand(loss,years)
    x2=x-a+a.mean(); L2=np.clip(loss-b+b.mean(),0,1)
    np.testing.assert_allclose(drift.without_drift(x,years),x2,rtol=0,atol=1e-9)
    pay=judged_payments(x2); got,best=gains(pay,L2,ceiling_payments(L2))
    out=drift.block(x,loss,years,1,FIRST_BAD,None)
    worst=sorted(range(44),key=lambda i:(-L2[i],i))[:9]; paid=int((pay>0).sum()); hits=sum(pay[i]>0 for i in worst)
    assert out[2]==f'  Paid in {paid} years. Hits: {hits} of the 9 worst years; by chance {paid*9/44:.1f}.'
    assert out[3].startswith(f'  Floor to ceiling (RIB): {got/best:+.3f}, 95% interval ')

def test_direction_and_own_levels(tmp_path):
    x,loss=drifting(); l=write(tmp_path,'l.csv','loss',YEARS,100*loss)
    high=write(tmp_path,'h.csv','value',YEARS,x); low=write(tmp_path,'n.csv','value',YEARS,-x)
    a=run(high,'--bad','high','--loss',l,'--tries','1'); b=run(low,'--bad','low','--loss',l,'--tries','1')
    assert block_of(a)==block_of(b) and len(block_of(a))==7
    assert a.index(HEAD)<a.index('Base premium')
    own=run(high,'--bad','high','--loss',l,'--tries','1','--start','20','--full','40')
    assert block_of(own)==[HEAD,'  Left out here: your payment levels hold for the real values, not for values with the drift removed.']
    assert own.index(HEAD)<own.index('This score shows whether')

@pytest.mark.parametrize('against',[('--loss',EX/'my_yearly_loss.csv'),('--province','Khon Kaen')])
def test_the_examples_have_no_second_result(against):
    assert HEAD not in run(EX/'my_index.csv','--bad','low',*against,'--tries','1')

def test_not_much_slower(tmp_path,monkeypatch):
    x,loss=drifting()
    a=(write(tmp_path,'i.csv','value',YEARS,x),'--bad','high','--loss',write(tmp_path,'l.csv','loss',YEARS,100*loss),
       '--tries','20')
    t=time.perf_counter(); assert HEAD in run(*a); both=time.perf_counter()-t
    monkeypatch.setattr(bench,'drift_block',lambda *q: [])
    t=time.perf_counter(); run(*a); one=time.perf_counter()-t
    assert both<=2*one+2
