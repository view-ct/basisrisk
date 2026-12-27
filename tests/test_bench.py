"""Plan P24: the test bench command."""
import os,pathlib,re,subprocess,sys,time
import numpy as np,pandas as pd,pytest
from panel import R,TRAIN,KORAT
from units import HELDOUT,unit_loss
from ship_loss import training_loss

ROOT=pathlib.Path(__file__).parents[1]; EX=ROOT/'examples'; DATA=ROOT/'basisrisk/data'
TEN={**TRAIN,**KORAT}
FORBIDDEN=('good insurance','approved','passed','recommended')

def command(folder,*args):
    env={k:v for k,v in os.environ.items() if k!='PYTHONPATH'}
    return subprocess.run([sys.executable,'-m','basisrisk',*map(str,args)],cwd=folder,env=env,capture_output=True,text=True)

def bench(folder,index,*args): return command(folder,'test',index,*args)

def test_shipped_loss_is_the_ten_provinces_only():
    d=pd.read_csv(DATA/'training_loss.csv')
    assert set(d.province)==set(TEN.values()) and len(TEN)==10
    want=unit_loss({en:((en,),(th,)) for th,en in TEN.items()})
    assert len(d)==int(want.notna().sum().sum())
    for p,y,v in d.itertuples(index=False): assert abs(v-want.loc[y,p])<5.1e-7
    pd.testing.assert_frame_equal(d,training_loss().reset_index(drop=True),atol=5.1e-7,rtol=0,check_dtype=False)

def test_no_kept_back_name_in_the_package_data():
    units=pd.read_csv(R/'notes/09_country_units.csv')
    names={'Phetchabun','เพชรบูรณ์'}|set(units.unit_en)|set(units.unit_th)
    for en,(polys,thai) in HELDOUT.items(): names|={en,*polys,*thai}
    names={n.lower() for n in names}
    for f in DATA.iterdir():
        for line in f.read_text(encoding='utf8').splitlines():
            assert not names&{c.strip().lower() for c in line.split(',')},(f.name,line)

def test_khon_kaen_payments_equal_p20_and_own_loss_route_is_the_same(tmp_path):
    from panel import chirps_wide_rain,indices,NAMES
    base=pd.read_csv(R/'results/index_table.csv').query('province=="Khon Kaen"').sort_values('year')
    years=base.year.to_numpy()
    mm=indices(chirps_wide_rain(['Khon Kaen'])[years-1981][:,:,0],years)[NAMES[1]].to_numpy(float)
    pd.DataFrame({'year':years,'value':mm}).to_csv(tmp_path/'r.csv',index=False)
    a=bench(tmp_path,'r.csv','--bad','low','--province','Khon Kaen','--tries','5','--out','a.csv')
    assert a.returncode==0,a.stderr
    out=pd.read_csv(tmp_path/'a.csv')
    assert list(out.columns)==['year','index','loss_percent','payment_percent','worst']
    assert np.array_equal(out.year,years) and np.abs(out.payment_percent/100-base.pay_r.to_numpy()).max()<1e-9
    shipped=pd.read_csv(DATA/'training_loss.csv').query('province=="Khon Kaen"')
    shipped[['year','loss']].to_csv(tmp_path/'l.csv',index=False)
    b=bench(tmp_path,'r.csv','--bad','low','--loss','l.csv','--tries','5','--out','b.csv')
    assert b.returncode==0,b.stderr
    pd.testing.assert_frame_equal(out,pd.read_csv(tmp_path/'b.csv'))
    rib=lambda s:re.search(r'RIB\): \S+ .*',s).group(0)
    assert rib(a.stdout)==rib(b.stdout)
    seen='These years have been seen before'; tuned='If the index was chosen or tuned on these same years'
    assert seen in a.stdout and tuned not in a.stdout and tuned in b.stdout and seen not in b.stdout
    for text in (a.stdout,b.stdout):
        for note in ('You stated 5 versions tried','Payments use terms from the other years'):
            assert note in text
        assert not any(w in text.lower() for w in FORBIDDEN)
    for note in ("Loss is for the whole province",'non-commercial use only',"province's true loss"):
        assert note in a.stdout and note not in b.stdout
    assert 'loss in your file' in b.stdout

def test_errors_are_one_line(tmp_path):
    def write(name,text): (tmp_path/name).write_text(text); return name
    ok=EX/'my_index.csv'; where=('--province','Khon Kaen')
    daily=write('d.csv','date,mm\n2001-07-01,1\n')
    constant=write('c.csv','year,value\n'+''.join(f'{y},1\n' for y in range(1981,2001)))
    nine=write('n.csv','year,value\n'+''.join(f'{y},{y%7}\n' for y in range(1981,1990)))
    cases=[bench(tmp_path,ok,'--bad','low',*where),
           bench(tmp_path,ok,'--bad','low','--province','Roi Et','--tries','1'),
           bench(tmp_path,daily,'--bad','low',*where,'--tries','1'),
           bench(tmp_path,constant,'--bad','low',*where,'--tries','1'),
           bench(tmp_path,nine,'--bad','low',*where,'--tries','1'),
           bench(tmp_path,ok,'--bad','low',*where,'--tries','0')]
    for r in cases:
        assert r.returncode==2 and len(r.stderr.strip().splitlines())==1 and 'Traceback' not in r.stderr,r.stderr
    assert 'Khon Kaen' in cases[1].stderr and 'kept back by agreement' in cases[1].stderr
    assert 'python -m basisrisk' in cases[2].stderr

def test_example_and_short_record_warning(tmp_path):
    start=time.time()
    r=bench(tmp_path,EX/'my_index.csv','--bad','low','--province','khon kaen','--tries','1')
    assert r.returncode==0 and time.time()-start<30,r.stderr
    assert 'Years used: 44' in r.stdout and not any(w in r.stdout.lower() for w in FORBIDDEN)
    (tmp_path/'s.csv').write_text('\n'.join((EX/'my_index.csv').read_text().split('\n')[:21])+'\n')
    s=bench(tmp_path,'s.csv','--bad','high','--province','Loei','--tries','1')
    assert s.returncode==0 and 'Warning: only 20 years' in s.stdout,s.stderr

def test_example_index_equals_the_script(tmp_path):
    subprocess.run([sys.executable,str(EX/'make_example_csv.py'),str(tmp_path)],check=True)
    assert (tmp_path/'my_index.csv').read_bytes()==(EX/'my_index.csv').read_bytes()

def yearly(folder,name,column,values,first=1981):
    (folder/name).write_text(f'year,{column}\n'+''.join(f'{first+i},{v}\n' for i,v in enumerate(values)))
    return name

def own(folder,index,loss,bad='low',tries=1):
    """The command on two made-up yearly records from 1981."""
    r=bench(folder,yearly(folder,'i.csv','value',index),'--bad',bad,
            '--loss',yearly(folder,'l.csv','loss',loss),'--tries',str(tries))
    assert not any(w in r.stdout.lower() for w in FORBIDDEN)
    return r

NO_INSURANCE='Not shown to be better than no insurance.'
NOT_RANDOM='Not clearly better than paying in random years'

def test_near_total_loss_without_payment_is_one_sentence(tmp_path):
    loss=[99.9 if y in (9,14) else 10+y%5 for y in range(20)]
    index=[60 if v==99.9 else v for v in loss]
    r=own(tmp_path,index,loss)
    assert r.returncode==2 and 'near-total loss' in r.stderr and len(r.stderr.strip().splitlines())==1,r.stderr

def test_worse_than_no_insurance_and_no_interval(tmp_path):
    loss=[5+(7*y)%23 for y in range(30)]
    worse=own(tmp_path,loss,loss).stdout        # pays when the loss is small
    assert 'Worse than no insurance on these years.' in worse and NO_INSURANCE not in worse
    few=[0]*20; few[6]=40; few[13]=30
    none=own(tmp_path,[(7*y)%20 for y in range(20)],few).stdout
    assert 'no interval' in none and NO_INSURANCE in none
    # (d) two years with any loss, four years counted as worst
    assert 'Warning: only 2 years have any loss, so some of the worst years counted here had none.' in none

def test_an_index_that_never_pays_is_named(tmp_path):
    r=own(tmp_path,[0]*12+list(range(1,9)),[5+(7*y)%23 for y in range(20)])
    assert r.returncode==0 and 'This index never pays under these terms' in r.stdout,r.stderr
    assert r.stdout.index('This index never pays')<r.stdout.index('Paid in 0 years.')

def test_stated_tries_change_the_chance_line(tmp_path):
    one=bench(tmp_path,EX/'my_index.csv','--bad','low','--province','Khon Kaen','--tries','1').stdout
    for part in ('RIB): -0.356, 95% interval -1.016 to +0.100','mean -0.246, 95th percentile +0.146',
                 'chance that a useless index scores this high: about ','You stated 1 version tried.',
                 NOT_RANDOM+'.','The chance figure treats the versions as independent tries'):
        assert part in one,part
    many=bench(tmp_path,EX/'my_index.csv','--bad','low','--province','Khon Kaen','--tries','20').stdout
    assert 'chance that the best of 20 useless indices scores this high: about ' in many
    assert NOT_RANDOM+' after 20 versions tried.' in many

def test_the_loss_itself_is_above_both_floors(tmp_path):
    d=pd.read_csv(DATA/'training_loss.csv').query('province=="Khon Kaen"').sort_values('year')
    d.rename(columns={'loss':'value'})[['year','value']].to_csv(tmp_path/'i.csv',index=False)
    r=bench(tmp_path,'i.csv','--bad','high','--province','Khon Kaen','--tries','1')
    assert 'Above both floors on these years.' in r.stdout,r.stdout[-1500:]
    assert NO_INSURANCE not in r.stdout and NOT_RANDOM not in r.stdout
    assert not any(w in r.stdout.lower() for w in FORBIDDEN)

def test_drift_note_follows_the_tries_note(tmp_path):
    lines=bench(tmp_path,EX/'my_index.csv','--bad','low','--province','Khon Kaen','--tries','1').stdout.splitlines()
    i=next(i for i,l in enumerate(lines) if l.startswith('- The chance figure treats the versions'))
    assert lines[i+1]==('- The chance figure also treats the years as independent. If index and loss both drift slowly '
                        'over the years, chance alone reaches such a score more often than stated.')

def test_help_texts(tmp_path):
    top=command(tmp_path,'--help')
    assert top.returncode==0
    assert top.stdout.rstrip().splitlines()[-1]=='To test an index of your own against loss: python -m basisrisk test --help'
    h=' '.join(command(tmp_path,'test','--help').stdout.split())
    for part in ('against crop loss','CSV file year,value','are low or high values bad?',
                 'one of the ten Thai provinces shipped with the package','your own loss file, CSV year,loss in percent',
                 'how many versions of the index you looked at, this one included','write the yearly table to this CSV file'):
        assert part in h,part

def test_new_example_loss_file(tmp_path):
    r=bench(tmp_path,EX/'my_index.csv','--bad','low','--loss',EX/'my_yearly_loss.csv','--tries','1')
    assert r.returncode==0 and 'Years used: 44' in r.stdout,r.stderr

def test_the_note_on_years_and_the_perfect_index(tmp_path):
    seen='- These years have been seen before.'; tuned='- If the index was chosen or tuned on these same years'
    index=EX/'my_index.csv'
    country=ROOT/'countries/sudan/sudan_loss.csv'
    runs=[(bench(tmp_path,index,'--bad','low','--province','Khon Kaen','--tries','1'),seen,tuned),
          (bench(tmp_path,index,'--bad','low','--loss',EX/'my_yearly_loss.csv','--tries','1'),tuned,seen),
          (bench(tmp_path,index,'--bad','low','--loss',country,'--region','Gedaref','--crop','sorghum, mechanized rainfed',
                 '--tries','1'),tuned,seen)]
    for r,there,absent in runs:
        assert r.returncode==0 and there in r.stdout and absent not in r.stdout,r.stderr
        notes=r.stdout[r.stdout.index('\nNotes\n'):].splitlines()
        i=next(i for i,l in enumerate(notes) if l.startswith('- Payments use terms from the other years'))
        assert notes[i+1].startswith('- The loss itself, used as the index, would score ')
        assert 'The loss itself' not in r.stdout[:r.stdout.index('\nNotes\n')]

def test_perfect_index_score_is_the_rib_the_command_prints(tmp_path):
    d=pd.read_csv(DATA/'training_loss.csv').query('province=="Khon Kaen"').sort_values('year')
    d.rename(columns={'loss':'value'})[['year','value']].to_csv(tmp_path/'i.csv',index=False)
    r=bench(tmp_path,'i.csv','--bad','high','--province','Khon Kaen','--tries','1')
    assert 'RIB): +0.953,' in r.stdout and 'would score +0.953 here' in r.stdout,r.stderr

def test_a_loss_of_99_far_above_the_others_is_warned_about(tmp_path):
    rng=np.random.default_rng(40)
    loss=[float(v) for v in np.round(rng.uniform(2,35,44),1)]
    index=[float(v) for v in np.round(rng.uniform(-2,2,44),3)]
    paid=int(np.argmin(index))
    def lines(values):
        r=own(tmp_path,index,values)
        assert r.returncode==0,r.stderr
        return [s for s in r.stdout.splitlines() if 'code for a missing value' in s]
    assert lines(loss)==[]
    for code in (99,99.9,99.99):
        changed=list(loss); changed[paid]=code
        assert lines(changed)==[f'Warning: the loss of {1981+paid} is {code:g}%, far above the other years. '
                                'If that is a code for a missing value, leave the cell empty.']
    beside=list(loss); beside[paid]=99; beside[(paid+1)%44]=60
    assert lines(beside)==[]
    r=bench(tmp_path,yearly(tmp_path,'i.csv','value',index),'--bad','low','--province','Khon Kaen','--tries','1')
    assert r.returncode==0 and 'code for a missing value' not in r.stdout,r.stderr

def far_lines(r): return re.findall(r'Warning: the value of (\d+) is (\S+), far outside the other years\.',r.stdout)

@pytest.mark.parametrize('code',[-3000,-1,255,32767,65535])
def test_a_far_value_is_named_and_still_scored(tmp_path,code):
    rng=np.random.default_rng(41); x=[round(float(v),3) for v in rng.normal(.55,.08,44)]
    loss=[round(float(v),2) for v in rng.uniform(0,30,44)]; bad=(5,20,33)
    with_code=[code if i in bad else v for i,v in enumerate(x)]
    empty=['' if i in bad else v for i,v in enumerate(x)]
    yearly(tmp_path,'loss.csv','loss',loss)
    for values,want in ((with_code,[(str(1981+i),str(code)) for i in bad]),(empty,[])):
        yearly(tmp_path,'i.csv','value',values)
        for r in (bench(tmp_path,'i.csv','--bad','low','--loss','loss.csv','--tries',1),
                  command(tmp_path,'i.csv','--loss','loss.csv')):
            assert r.returncode==0,r.stderr
            assert far_lines(r)==want

def test_the_example_index_has_no_far_value(tmp_path):
    for r in (bench(tmp_path,EX/'my_index.csv','--bad','low','--province','Khon Kaen','--tries',1),
              command(tmp_path,EX/'my_index.csv')):
        assert r.returncode==0 and 'far outside' not in r.stdout

def both(folder,index,loss,*extra):
    return (bench(folder,index,'--bad','low','--loss',loss,'--tries','1',*extra),command(folder,index,'--loss',loss,*extra))

def made_up_44():
    rng=np.random.default_rng(42)
    return [float(v) for v in np.round(rng.uniform(-2,2,44),3)],[float(v) for v in np.round(rng.uniform(2,35,44),1)]

def test_a_loss_of_99_without_payment_is_named_in_the_error(tmp_path):
    index,loss=made_up_44(); i=int(np.argmax(index)); loss[i]=99
    r=own(tmp_path,index,loss)
    assert r.returncode==2 and len(r.stderr.strip().splitlines())==1,r.stderr
    assert (f'near-total loss' in r.stderr and f'; the largest loss is 99% in {1981+i}, if that is a code for a missing '
            'value, leave the cell empty') in r.stderr,r.stderr

def test_the_loss_of_99_is_warned_about_in_both_commands(tmp_path):
    index,loss=made_up_44(); i=int(np.argmin(index)); loss[i]=99
    yearly(tmp_path,'i.csv','value',index); yearly(tmp_path,'l.csv','loss',loss)
    for r in both(tmp_path,'i.csv','l.csv'):
        assert r.returncode==0 and f'Warning: the loss of {1981+i} is 99%, far above' in r.stdout,r.stderr

def test_losses_that_look_like_shares_are_warned_about(tmp_path):
    index,loss=made_up_44(); yearly(tmp_path,'i.csv','value',index)
    words='Warning: nearly all losses are 1 percent or lower.'
    shares=[round(v/100,3) for v in loss]; shares[int(np.argmin(index))]=12.0
    for values,there in ((shares,True),(loss,False)):
        yearly(tmp_path,'l.csv','loss',values)
        for r in both(tmp_path,'i.csv','l.csv'):
            assert r.returncode==0 and (words in r.stdout)==there,r.stderr

def test_out_never_overwrites_an_input(tmp_path):
    index,loss=made_up_44(); yearly(tmp_path,'i.csv','value',index); yearly(tmp_path,'l.csv','loss',loss)
    before={f:(tmp_path/f).read_bytes() for f in ('i.csv','l.csv')}
    for out in ('i.csv','./i.csv','l.csv','./l.csv'):
        for r in both(tmp_path,'i.csv','l.csv','--out',out):
            assert r.returncode==2 and len(r.stderr.strip().splitlines())==1 and 'would be overwritten' in r.stderr,r.stderr
    assert before=={f:(tmp_path/f).read_bytes() for f in before}
    for r in both(tmp_path,'i.csv','l.csv','--out','t.csv'): assert r.returncode==0,r.stderr

def test_tries_takes_ascii_digits_only(tmp_path):
    r=bench(tmp_path,EX/'my_index.csv','--bad','low','--province','Loei','--tries','²')
    assert r.returncode==2 and '--tries must be a whole number of at least 1' in r.stderr,r.stderr

def test_a_small_index_is_not_printed_as_zero(tmp_path):
    index,loss=made_up_44(); small=[round(.001+v/10000,6) for v in index]
    r=own(tmp_path,small,loss)
    assert r.returncode==0 and f'{small[0]:.3g}' in r.stdout and ' 0.00 ' not in r.stdout,r.stderr

def test_twenty_tries_print_the_chance_warning(tmp_path):
    loss=pd.read_csv(DATA/'training_loss.csv').query('province=="Khon Kaen"')['loss'].to_numpy(float)
    x=np.round(np.random.default_rng(16).normal(size=44)+.45*(loss-loss.mean())/loss.std(),3)
    pd.DataFrame({'year':range(1981,2025),'value':x}).to_csv(tmp_path/'b.csv',index=False)
    a=bench(tmp_path,'b.csv','--bad','high','--province','Khon Kaen','--tries','20')
    assert a.returncode==0,a.stderr
    assert 'Not clearly better than paying in random years after 20 versions tried.' in a.stdout

def closed_output(*args):
    env={k:v for k,v in os.environ.items() if k!='PYTHONPATH'}
    r,w=os.pipe(); os.close(r)   # the reader is gone before the command starts
    p=subprocess.Popen([sys.executable,'-m','basisrisk',*map(str,args)],cwd=ROOT,env=env,stdout=w,
                       stderr=subprocess.PIPE,text=True)
    os.close(w)
    err=p.communicate()[1]
    return p.returncode,err

@pytest.mark.skipif(sys.platform=='win32',reason='no broken pipe error on Windows')
def test_cut_output_ends_quietly_and_keeps_the_out_file(tmp_path):
    code,err=closed_output('test','examples/my_index.csv','--bad','low','--province','Khon Kaen','--tries','1',
                           '--out',tmp_path/'o.csv')
    assert (code,err)==(1,'')
    assert len((tmp_path/'o.csv').read_text().splitlines())==45

@pytest.mark.skipif(sys.platform=='win32',reason='no broken pipe error on Windows')
def test_cut_output_of_the_rain_command_ends_quietly():
    assert closed_output('examples/my_rain.csv')==(1,'')

# P45
def _p45_file(tmp_path,x,years,empty=()):
    f=tmp_path/'p45.csv'
    f.write_text('year,value\n'+''.join(f'{y},{"" if y in empty else round(float(v),4)}\n' for y,v in zip(years,x)))
    return str(f)

def _p45_run(*args):
    import subprocess,sys
    r=subprocess.run([sys.executable,'-m','basisrisk','test',*args],capture_output=True,text=True,encoding='utf-8',cwd=ROOT)
    assert r.returncode==0,r.stderr
    return r.stdout

def _p45_khon_kaen():
    import numpy as np
    from basisrisk.bench import province_loss
    loss=province_loss('Khon Kaen')[1]
    return loss.index.to_numpy(),loss.to_numpy()/100,np

def test_p45_both_follow_years():
    import numpy as np
    from basisrisk.bench import both_follow_years
    y=np.arange(1981,2025); up=y*1.
    assert both_follow_years(up,up**2,y) and both_follow_years(-up,-up,y)
    assert not both_follow_years(up,-up,y)
    assert not both_follow_years(up,np.ones(44),y)
    assert not both_follow_years(up,np.tile([0.,1.],22),y)

def test_p45_calendar_year_is_not_praised(tmp_path):
    years=range(1974,2025)
    out=_p45_run(_p45_file(tmp_path,years,years),'--bad','low','--loss','countries/brazil/data/brazil_loss.csv',
                 '--region','Mato Grosso','--crop','rice','--tries','2')
    assert 'Floor to ceiling (RIB): +0.649' in out
    assert 'Warning: the index and the loss both follow the calendar year here' in out
    assert 'says nothing about the index.' in out and 'Above both floors on these years.' not in out

def test_p63_shared_drift_says_the_score_alone_is_not_enough(tmp_path):
    import numpy as np
    years=np.arange(1981,2011); rng=np.random.default_rng(63)
    loss=np.clip(rng.gamma(1.5,.08,30)+.2*np.arange(30)/30,0,.9)
    x=2*np.arange(30)/30+1.5*(loss-loss.mean())/loss.std()+rng.normal(0,.5,30)
    (tmp_path/'l.csv').write_text('year,loss\n'+''.join(f'{y},{100*v:.1f}\n' for y,v in zip(years,loss)))
    out=_p45_run(_p45_file(tmp_path,x,years),'--bad','high','--loss',str(tmp_path/'l.csv'),'--tries','2')
    assert 'Above both floors, but because of this shared trend this score alone says nothing about the index.' in out
    for f in (ROOT/'basisrisk').rglob('*.py'):
        assert 'that says nothing about the index' not in f.read_text(encoding='utf-8'),f

def test_p45_fitted_index_gets_the_condition(tmp_path):
    y,L,np=_p45_khon_kaen()
    X=np.c_[np.ones(44),np.random.default_rng(16).normal(size=(44,8))]
    out=_p45_run(_p45_file(tmp_path,X@np.linalg.lstsq(X,L,rcond=None)[0],y),'--bad','high','--province','Khon Kaen','--tries','1')
    assert 'It counts only if the index was not fitted to these losses.' in out
    assert 'both follow the calendar year' not in out and 'Not judged for that reason' not in out
    assert 'cannot be judged here, whatever number is stated' in out and 'Places, crops, first years' in out

def test_p45_empty_worst_years_are_counted(tmp_path):
    y,L,np=_p45_khon_kaen()
    out=_p45_run(_p45_file(tmp_path,np.random.default_rng(35).normal(size=44),y,{1986,1992,2002,2012,2015,2019}),
                 '--bad','high','--province','Khon Kaen','--tries','1')
    assert 'Not judged for that reason: 6 of the 9 worst loss years of the whole record.' in out

def test_p46_praise_names_the_worst_years_not_judged(tmp_path):
    y,L,np=_p45_khon_kaen()
    x=np.random.default_rng(35).normal(size=44)
    out=_p45_run(_p45_file(tmp_path,x,y,{1986,1992,2002,2012,2015,2019}),'--bad','high','--province','Khon Kaen','--tries','1')
    praise=[l for l in out.splitlines() if l.startswith('Above both floors')]
    assert len(praise)==1 and praise[0].endswith(
        'And 6 of the 9 worst loss years were not judged, because the index has no value there.')
    X=np.c_[np.ones(44),np.random.default_rng(16).normal(size=(44,8))]
    out=_p45_run(_p45_file(tmp_path,X@np.linalg.lstsq(X,L,rcond=None)[0],y),'--bad','high','--province','Khon Kaen','--tries','1')
    assert 'Above both floors' in out and 'were not judged' not in out

KK=('--province','Khon Kaen','--tries','1')
def _p47(folder,bad,*levels,index=EX/'my_index.csv',out='t.csv'):
    r=bench(folder,index,'--bad',bad,*KK,*levels,'--out',out)
    return r,(pd.read_csv(folder/out) if r.returncode==0 else None)

def test_p47_own_levels_pay_as_worked_by_hand(tmp_path):
    r,t=_p47(tmp_path,'low','--start','100','--full','60')
    assert r.returncode==0,r.stderr
    want=[100*min(1,max(0,(100-v)/40)) for v in t['index']]
    assert np.abs(t.payment_percent-want).max()<1e-9 and 0<(t.payment_percent>0).sum()<len(t)
    assert 'Payment levels, given by you: starts to pay below 100, pays in full at 60 or below.' in r.stdout
    assert f'Base premium: {np.mean(want):.2f}% ' in r.stdout
    assert 'Payment levels chosen after looking at these years flatter the result.' in r.stdout
    assert 'Payments use terms from the other years' not in r.stdout
    # what the contract really pays, beside the score
    assert 'whether the contract pays in the right years, not whether it pays enough' in r.stdout
    w=t[t.worst==1].sort_values('loss_percent',ascending=False,kind='stable')
    rows=[f'  {int(y)}: loss {l:.1f}%, payment {p:.1f}%' for y,l,p in zip(w.year,w.loss_percent,w.payment_percent)]
    assert len(rows)==9 and '\n'.join(rows) in r.stdout
    assert (f'average payment {np.mean(want):.1f}% of the sum insured per year; in the 9 worst years {w.payment_percent.mean():.1f}%, '
            f'where the average loss was {w.loss_percent.mean():.1f}%') in r.stdout
    # the same contract on the index turned around
    d=pd.read_csv(EX/'my_index.csv'); d['value']=-d['value']; d.to_csv(tmp_path/'n.csv',index=False)
    s,u=_p47(tmp_path,'high','--start','-100','--full','-60',index='n.csv',out='u.csv')
    assert s.returncode==0,s.stderr
    assert np.abs(u.payment_percent-t.payment_percent).max()<1e-9
    rib=lambda q:re.search(r'RIB\): .*',q.stdout).group(0)
    assert rib(r)==rib(s) and 'starts to pay above -100, pays in full at -60 or above' in s.stdout

def test_p47_equal_levels_are_all_or_nothing_and_include_the_level(tmp_path):
    level=sorted(pd.read_csv(EX/'my_index.csv')['value'])[5]
    r,t=_p47(tmp_path,'low','--start',repr(level),'--full',repr(level))
    assert r.returncode==0,r.stderr
    assert np.array_equal(t.payment_percent,np.where(t['index']<=level,100.,0.)) and (t['index']==level).any()
    assert 'and nothing otherwise.' in r.stdout

def test_p47_never_and_always_paying_contracts_are_named(tmp_path):
    r,t=_p47(tmp_path,'low','--start','1','--full','0')
    assert r.returncode==0 and 'This contract never pays on these years' in r.stdout and not t.payment_percent.any()
    assert 'Above both floors' not in r.stdout and 'Floor to ceiling (RIB): +0.000' in r.stdout
    r,t=_p47(tmp_path,'low','--start','9999','--full','9998')
    assert r.returncode==0 and 'This contract pays in every year here' in r.stdout and (t.payment_percent==100).all()
    assert 'Above both floors' not in r.stdout and re.search(r'RIB\): [+-]0\.000',r.stdout)

def test_p47_wrong_levels_are_one_sentence(tmp_path):
    for bad,levels,part in (('low',('--start','100'),'given together'),('low',('--full','60'),'given together'),
                            ('low',('--start','60','--full','100'),'must not be above --start'),
                            ('high',('--start','100','--full','60'),'must not be below --start'),
                            ('low',('--start','1,000','--full','60'),'plain number'),
                            ('low',('--start','nan','--full','60'),'plain number'),
                            ('low',('--start','100','--full','6_0'),'plain number')):
        r,_=_p47(tmp_path,bad,*levels)
        assert r.returncode!=0 and not r.stdout and part in r.stderr and len(r.stderr.strip().splitlines())==1,(levels,r.stderr)

def test_p47_levels_set_by_the_tool_are_named(tmp_path):
    r,t=_p47(tmp_path,'low')
    x=t['index'].to_numpy()
    q=np.array([np.quantile(np.delete(x,i),(.2,.05)) for i in range(len(x))])
    a,b=(f'about {c.min():.2f} to {c.max():.2f}' for c in q.T)
    assert f'starts to pay below {a}, pays in full at {b} or below.' in r.stdout
    assert 'given by you' not in r.stdout and 'not whether it pays enough' not in r.stdout and '- Payments use terms from the other years' in r.stdout

def test_p47_praise_names_the_levels(tmp_path):
    y,L,np_=_p45_khon_kaen()
    f=_p45_file(tmp_path,L,y)
    out=_p45_run(f,'--bad','high',*KK,'--start',repr(float(np_.quantile(L,.8))),'--full',repr(float(L.max())))
    praise=[l for l in out.splitlines() if l.startswith('Above both floors')]
    assert len(praise)==1 and praise[0].endswith('and the payment levels were not chosen by looking at these years.')
    assert 'used as the index with levels set by this tool, would score' in out

def test_p51_the_contract_that_scores_one_is_named_and_worked_out():
    """The top of the score, the cover and the +0.40 of the guides, worked out here without the package's score functions."""
    out=bench(ROOT,'examples/my_index.csv','--bad','low','--province','Khon Kaen','--tries',1).stdout
    d=pd.read_csv(R/'basisrisk/data/training_loss.csv').query('province=="Khon Kaen"').set_index('year')['loss']/100
    x=-pd.read_csv(R/'examples/my_index.csv').set_index('year')['value'].loc[d.index].to_numpy(float); L=d.to_numpy(float)
    q=lambda v,i,c:np.percentile(np.delete(v,i),c); n=range(len(L)); worth=lambda w:1/np.mean(1/w)
    pay=np.array([np.clip((x[i]-q(x,i,80))/(q(x,i,95)-q(x,i,80)),0,1) for i in n]); top=np.array([max(0,L[i]-q(L,i,80)) for i in n])
    gain=lambda p:worth(1-L+p*top.mean()/p.mean()-top.mean())-worth(1-L)
    assert f'Floor to ceiling (RIB): {gain(pay)/gain(top):+.3f},' in out
    assert "  1 = pays on the province's true loss, but only the part above its worst-20% level, for the same premium" in out
    assert f'full payment is worth {100*top.mean()/pay.mean():.1f}% of the crop' in out and 'relative risk aversion of 2' in out
    whole=f'{gain(L)/gain(top):+.2f}'
    for f in ('README.md','README_TH.md','CONTRIBUTING.md','CONTRIBUTING_TH.md'): assert whole in (R/f).read_text(encoding='utf8'),f

def _p55_limit(pay,L,top):
    """Largest addition to the premium in percent, on a fine grid, without the package's score functions."""
    worth=lambda w:1/np.mean(1/w) if w.min()>0 else 0
    add=np.arange(0,1,.0001); ok=[worth(1-L+pay*top.mean()/pay.mean()-top.mean()*(1+a))>worth(1-L) for a in add]
    return 100*add[ok].max() if any(ok) else None

def test_p55_the_room_for_costs_is_printed_and_worked_out(tmp_path):
    d=pd.read_csv(R/'basisrisk/data/training_loss.csv'); limits=[]
    q=lambda v,i,c:np.percentile(np.delete(v,i),c)
    for name,g in d.groupby('province'):
        L=g['loss'].to_numpy(float)/100; n=range(len(L)); top=np.array([max(0,L[i]-q(L,i,80)) for i in n])
        limits.append(_p55_limit(top,L,top))
        if name!='Khon Kaen': continue
        pay=np.array([np.clip((L[i]-q(L,i,80))/(q(L,i,95)-q(L,i,80)),0,1) for i in n]); own=_p55_limit(pay,L,top)
        f=tmp_path/'same.csv'; f.write_text('year,value\n'+''.join(f'{y},{v}\n' for y,v in zip(g['year'],g['loss'])))
        out=bench(ROOT,f,'--bad','high','--province',name,'--tries',1).stdout
        assert f'once the premium is about {limits[-1]:.0f}% above the average payment; your index, once it is about {own:.0f}% above.' in out
        assert '  0 = as good as no insurance, at a premium without costs or profit' in out and 'even a useful index' not in out
        assert 'falls outside it more often than 1 time in 20' in out
    limits.sort(); figures=f'{limits[0]:.0f} to {limits[-1]:.0f} percent'
    assert limits[6]<=21<limits[7] and figures in (R/'METHOD.md').read_text(encoding='utf8')
    assert figures.replace('to','ถึง').replace('percent','เปอร์เซ็นต์') in (R/'METHOD_TH.md').read_text(encoding='utf8')
    out=bench(ROOT,'examples/my_index.csv','--bad','low','--province','Khon Kaen','--tries',1).stdout
    assert 'above the average payment.\n' in out and 'your index, once' not in out and 'even a useful index often cannot be told from luck' in out

# Plan P65: refusals that name the year and the sign.
def refused(r,words):
    assert r.returncode==2 and not r.stdout and len(r.stderr.strip().splitlines())==1,r.stderr
    assert r.stderr.strip().endswith(words),r.stderr

@pytest.mark.parametrize('years,words',[
    ([1994],'the loss of 1994 is 100%, which is the whole crop, and the score cannot be worked out with such a year. '
            'If 100 stands for a missing value, leave the cell empty'),
    ([2003,2022],'the losses of 2003, 2022 are 100%, which is the whole crop, and the score cannot be worked out with '
                 'such years. If 100 stands for a missing value, leave the cells empty')])
def test_a_loss_of_100_is_refused_with_its_year(tmp_path,years,words):
    index,loss=made_up_44()
    for y in years: loss[y-1981]=100
    refused(own(tmp_path,index,loss),words)

@pytest.mark.parametrize('text,words',[
    ('12.5%','line 2: 12.5% has a percent sign, write 12.5'),
    ('-3 %','line 2: -3 % has a percent sign, write -3'),
    ('"1,234.5"','line 2: 1,234.5 has a comma between the thousands, write 1234.5'),
    ('"1,234"','line 2: not a finite number (decimals use a point)'),
    ('"12,5"','line 2: not a finite number (decimals use a point)'),
    ('%','line 2: not a finite number (decimals use a point)')])
def test_signs_in_numbers_are_named(tmp_path,text,words):
    (tmp_path/'i.csv').write_text(f'year,value\n1981,{text}\n')
    refused(bench(tmp_path,'i.csv','--bad','low','--tries',1,'--province','Khon Kaen'),words)

def test_a_level_that_stands_for_zero_has_no_minus_sign(tmp_path):
    index=[0]*30+[1+i for i in range(14)]
    r=own(tmp_path,index,made_up_44()[1],'low')
    assert r.returncode==0 and 'Payment levels, set by this tool' in r.stdout and '-0.00' not in r.stdout,r.stdout+r.stderr
    assert re.search(r'starts to pay below about 0\.00, pays in full at about 0\.00 or below\.',r.stdout),r.stdout

def test_a_chance_is_never_printed_as_zero(tmp_path):
    loss=[5+(7*i)%31 for i in range(30)]
    first=own(tmp_path,loss,loss,bad='high').stdout
    assert 'chance that a useless index scores this high: less than 0.1%' in first and 'about 0.0%' not in first
    r=bench(tmp_path,EX/'my_index.csv','--bad','low','--province','Khon Kaen','--tries','1')
    assert 'chance that a useless index scores this high: about 66.0%' in r.stdout
