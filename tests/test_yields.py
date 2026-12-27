"""Plan P59: a yield record as input."""
import contextlib,io
import numpy as np,pandas as pd,pytest
from basisrisk import bench as bench_module,drift
from basisrisk.userdata import read_yields,read_country_loss
from test_bench import EX,ROOT,bench,command

def write(folder,name,column,years,values):
    (folder/name).write_text(f'year,{column}\n'+''.join(f'{y},{float(v)!r}\n' for y,v in zip(years,values)))
    return folder/name

def run(*args):
    out=io.StringIO()
    with contextlib.redirect_stdout(out): bench_module.run([str(a) for a in args])
    return out.getvalue()

LINES=('Paid in','Floor to ceiling','chance that','Base premium')
def first_lines(out): return [next(l for l in out.splitlines() if k in l) for k in LINES]

def test_yield_file_and_the_losses_written_out_give_the_same_result(tmp_path):
    y,usual,loss=read_yields(EX/'my_yields.csv')
    write(tmp_path,'loss.csv','loss',loss.index,loss)
    a=run(EX/'my_index.csv','--bad','low','--loss',EX/'my_yields.csv','--tries','1','--out',tmp_path/'a.csv')
    b=run(EX/'my_index.csv','--bad','low','--loss',tmp_path/'loss.csv','--tries','1','--out',tmp_path/'b.csv')
    first,second=pd.read_csv(tmp_path/'a.csv'),pd.read_csv(tmp_path/'b.csv')
    pd.testing.assert_frame_equal(first.iloc[:,:5],second.iloc[:,:5])
    assert list(first.columns[5:])==['yield','expected_yield'] and list(second.columns)==list(first.columns[:5])
    np.testing.assert_allclose(first['yield'],y)
    np.testing.assert_allclose(first.expected_yield,usual)
    assert first_lines(a)==first_lines(b)
    assert f'against your yield file {EX/"my_yields.csv"}, loss worked out from it.' in a.splitlines()[0]
    assert '1 = pays on the loss worked out from your yields, but only' in a
    lines=a.splitlines(); i=lines.index('Loss worked out from your yields. It is an estimate, not a measured loss.')
    assert lines[i-1]=='' and lines[i+2]=='  year       yield    expected    loss %'
    assert lines[i+3]==f'  1981{y.iloc[0]:>12.2f}{usual.iloc[0]:>12.2f}{loss.iloc[0]:>10.1f}'
    assert lines[i+47].startswith('Compare it with what you remember.') and lines[i+49]=='The slow change of the yields has been taken out by this step.'
    assert lines[i+50].startswith('Payment levels')

def line_fit(years,y,at,w):
    keep=w>0
    return np.polyval(np.polyfit(years[keep],y[keep],1,w=np.sqrt(w[keep])),at)

def tricube(years,at):
    d=np.abs(years-at); reach=sorted(d)[int(np.ceil(2/3*len(years)))-1]
    return np.clip(1-(d/reach)**3,0,None)**3

def by_hand(years,y,at):
    robust=np.ones(len(y))
    for _ in range(2):
        e=np.array([abs(v-line_fit(years,y,t,robust*tricube(years,t))) for t,v in zip(years,y)])
        m=6*np.median(e)
        robust=np.clip(1-(e/m)**2,0,None)**2
    return line_fit(years,y,at,robust*tricube(years,at))

def test_expected_and_loss_of_the_example_worked_out_again():
    d=pd.read_csv(EX/'my_yields.csv'); years,y=d.year.to_numpy(float),d['yield'].to_numpy(float)
    want=np.array([by_hand(np.delete(years,k),np.delete(y,k),years[k]) for k in range(len(y))])
    got_y,usual,loss=read_yields(EX/'my_yields.csv')
    np.testing.assert_allclose(usual,want,rtol=0,atol=1e-9)
    lost=100*np.clip(1-y/want,0,None); lost[lost<1e-7]=0
    np.testing.assert_allclose(loss,lost,rtol=0,atol=1e-9)
    assert list(got_y.index)==list(range(1981,2025))

def test_another_unit_gives_the_same_losses(tmp_path):
    y,_,loss=read_yields(EX/'my_yields.csv')
    other=read_yields(write(tmp_path,'kg.csv','yield',y.index,1000*y))[2]
    np.testing.assert_allclose(other,loss,rtol=0,atol=1e-9)

def test_example_file_is_the_one_the_plan_describes():
    d=pd.read_csv(EX/'my_yearly_loss.csv').set_index('year').loss
    n=np.random.default_rng(5).uniform(0,1,44)
    want='year,yield\n'+''.join(f'{y},{round((2+.02*k)*(1-d[y]/100+.05*n[k]),2)}\n' for k,y in enumerate(range(1981,2025)))
    assert (EX/'my_yields.csv').read_text()==want

GOOD=[(1981+i,3.0+.1*(i%5)) for i in range(20)]
def text(rows): return 'year,yield\n'+''.join(f'{y},{v}\n' for y,v in rows)
def changed(k,row): return text(GOOD[:k]+[row]+GOOD[k+1:])

@pytest.mark.parametrize('content,words,extra',[
    (changed(3,(1984,-2)),'a yield cannot be negative',()),
    (changed(3,(1984,-999)),'looks like a code for a missing value',()),
    (changed(3,(1984,9999)),'looks like a code for a missing value',()),
    (changed(3,(1984,'low')),'not a finite number',()),
    (changed(3,(2527,3.1)),'looks like a Buddhist year',()),
    (changed(3,(1983,3.1)),'this year is given twice',()),
    (text(GOOD[:14]),'only 14 years have a yield',()),
    (text(GOOD),'--region and --crop are only for a country file',('--region','Loei'))])
def test_refusals_are_one_sentence(tmp_path,content,words,extra):
    (tmp_path/'y.csv').write_text(content)
    r=bench(tmp_path,EX/'my_index.csv','--bad','low','--tries','1','--loss','y.csv',*extra)
    assert r.returncode==2 and words in r.stderr and len(r.stderr.strip().splitlines())==1,r.stderr
    assert not r.stdout

def test_a_steady_rise_has_no_loss_and_no_score(tmp_path):
    years=range(1981,2025)
    write(tmp_path,'y.csv','yield',years,[2+.03*k for k in range(44)])
    assert (read_yields(tmp_path/'y.csv')[2]==0).all()
    r=bench(tmp_path,EX/'my_index.csv','--bad','low','--tries','1','--loss','y.csv')
    assert r.returncode==2 and YIELD_NO_SCORE in r.stderr,r.stderr
    write(tmp_path,'zero.csv','loss',years,[0]*44)
    same=bench(tmp_path,EX/'my_index.csv','--bad','low','--tries','1','--loss','zero.csv')
    assert same.returncode==2 and not same.stdout and len(same.stderr.strip().splitlines())==1,same.stderr
    assert same.stderr.strip().endswith('the score cannot be worked out: none of the years used has a loss'),same.stderr

# Plan P63: the message speaks of the file the visitor gave.
YIELD_NO_SCORE=('the score cannot be worked out: the loss worked out from your yields has no bad years to insure, '
                'or is too large')
LOSS_NO_SCORE='the score cannot be worked out: the loss file has no bad years to insure, or losses are too large'

@pytest.mark.parametrize('column,value,words',[('yield',3.0,YIELD_NO_SCORE),('loss',30,LOSS_NO_SCORE)])
def test_thirty_equal_values_name_the_file_that_was_given(tmp_path,column,value,words):
    years=range(1981,2011); rng=np.random.default_rng(63)
    write(tmp_path,'x.csv','value',years,rng.normal(100,10,30))
    write(tmp_path,'f.csv',column,years,[value]*30)
    r=bench(tmp_path,'x.csv','--bad','low','--tries','1','--loss','f.csv')
    assert r.returncode==2 and not r.stdout and len(r.stderr.strip().splitlines())==1,r.stderr
    assert r.stderr.strip().endswith(words),r.stderr

def test_an_expected_yield_of_zero_asks_about_the_unit(tmp_path):
    d=pd.read_csv(EX/'my_yields.csv')
    d.loc[d.year>=2003,'yield']*=1000
    d.to_csv(tmp_path/'y.csv',index=False)
    r=bench(tmp_path,EX/'my_index.csv','--bad','low','--tries','1','--loss','y.csv')
    assert r.returncode==2 and not r.stdout and len(r.stderr.strip().splitlines())==1,r.stderr
    assert r.stderr.strip().endswith('check the values around that year, and whether all yields are in the same unit'),r.stderr

def test_the_rain_command_still_refuses_yields(tmp_path):
    r=command(tmp_path,EX/'my_rain.csv','--loss',EX/'my_yields.csv')
    assert r.returncode==2 and 'the header must be year,loss, where loss is' in r.stderr,r.stderr

def test_the_second_result_takes_drift_out_of_the_index_only(tmp_path,monkeypatch):
    years=np.arange(1981,2025); rng=np.random.default_rng(2)
    bad=np.clip(rng.gamma(1.2,.1,44),0,.8)
    write(tmp_path,'y.csv','yield',years,(2+.03*np.arange(44))*(1-bad))
    write(tmp_path,'x.csv','value',years,3*np.arange(44)-40*bad+rng.normal(0,3,44))
    seen=[]; real=drift.score
    monkeypatch.setattr(drift,'score',lambda pay,L,*a,**k:(seen.append(np.array(L)),real(pay,L,*a,**k))[1])
    out=run(tmp_path/'x.csv','--bad','low','--loss',tmp_path/'y.csv','--tries','1')
    assert 'the index; the loss from yields has none left' in out
    assert len(seen)==1
    np.testing.assert_array_equal(seen[0],read_yields(tmp_path/'y.csv')[2].to_numpy(float)/100)

# Plan P62: a yield of 0, and which file a warning speaks of.
def yield_run(folder,content,index=EX/'my_index.csv'):
    (folder/'y.csv').write_text(content)
    return bench(folder,index,'--bad','low','--tries','1','--loss','y.csv')

def with_values(rows,new): return text([(y,new.get(y,v)) for y,v in rows])

@pytest.mark.parametrize('zeros,words',[
    ([1994],'the yield of 1994 is 0, which counts as the loss of the whole crop, and the score cannot be worked out '
            'with such a year. If no yield was recorded, leave the cell empty'),
    ([1994,2000],'the yields of 1994, 2000 are 0, which counts as the loss of the whole crop, and the score cannot be '
                 'worked out with such years. If no yields were recorded, leave the cells empty')])
def test_a_yield_of_0_is_refused_with_its_year(tmp_path,zeros,words):
    r=yield_run(tmp_path,with_values(GOOD,{y:0 for y in zeros}))
    assert r.returncode==2 and not r.stdout and len(r.stderr.strip().splitlines())==1,r.stderr
    assert r.stderr.strip().endswith(words),r.stderr

def test_an_empty_cell_instead_of_0_gives_a_result(tmp_path):
    r=yield_run(tmp_path,with_values(GOOD,{1994:''}))
    assert r.returncode==0 and r.stdout,r.stderr

def test_a_0_in_a_year_without_an_index_value_is_not_refused(tmp_path):
    index=pd.read_csv(EX/'my_index.csv')
    index[index.year!=1994].to_csv(tmp_path/'x.csv',index=False)
    r=yield_run(tmp_path,with_values(GOOD,{1994:0}),tmp_path/'x.csv')
    assert r.returncode==0,r.stderr

def test_a_warning_says_whether_the_yield_or_the_index_is_meant(tmp_path):
    rows=[(1981+i,3.0+.1*(i%5)) for i in range(30)]
    r=yield_run(tmp_path,with_values(rows,{1994:300}))
    assert 'Warning: the yield of 1994 is 300, far outside the other years.' in r.stdout,r.stdout+r.stderr
    index=pd.read_csv(EX/'my_index.csv')
    index.loc[index.year==1994,'value']=100000
    index.to_csv(tmp_path/'x.csv',index=False)
    r=yield_run(tmp_path,text(rows),tmp_path/'x.csv')
    assert 'Warning: the value of 1994 is 100000' in r.stdout,r.stdout+r.stderr
