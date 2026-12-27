"""Plan P13: a user's own rainfall file. All data here are made up."""
import datetime as dt,math,os,pathlib,subprocess,sys
import numpy as np,pandas as pd,pytest
from basisrisk import indices,pentads,payout,terms,premium,read_rain,read_loss,season_index,run_contract

ROOT=pathlib.Path(__file__).parents[1]; EX=ROOT/'examples'

def write(tmp_path,text,name='a.csv',encoding='utf-8'):
    p=tmp_path/name; p.write_text(text,encoding=encoding); return p

def test_three_indices_equal_the_project_ones():
    D=np.random.default_rng(3).gamma(.5,12,(214,6)); D[D<4]=0
    days={}
    for j,y in enumerate(range(2001,2007)):
        for i in range(214): days[dt.date(y,5,1)+dt.timedelta(i)]=D[i,j]
    T=indices(pentads(D).T,years=range(2001,2007))
    for name,col,sign in (('total','I1_total_JulOct',1),('driest30','I2_driest30d',1),('run','I3_dry_run(-)',-1)):
        v,missing=season_index(pd.Series(days),name)
        assert missing==[] and list(v.index)==list(range(2001,2007))
        assert np.abs(v.to_numpy()-sign*T[col].to_numpy()).max()<1e-9

def test_one_season_by_hand():
    # July 2001 only: 3 mm on every day. Periods 1-5 have 5 days (15 mm), the sixth has days 26-31 (18 mm).
    # Then days 6-20 are set to 1 mm, so periods 2, 3 and 4 hold 5 mm each.
    # total = 15+5+5+5+15+18 = 63; six periods in one month, so driest30 = 63; longest run under 10 mm = 3
    s=pd.Series({dt.date(2001,7,d):(1. if 6<=d<=20 else 3.) for d in range(1,32)})
    for name,want in (('total',63),('driest30',63),('run',3)):
        v,missing=season_index(s,name,7,7)
        assert missing==[] and v[2001]==want
    with pytest.raises(ValueError,match='crosses the new year'): season_index(s,'total',11,2)

def test_example_missing_seasons():
    kind,s=read_rain(EX/'my_rain.csv')
    v,missing=season_index(s,'driest30')
    assert kind=='daily' and missing==[(1997,10),(2003,1)]
    assert list(v.index)==[y for y in range(1985,2025) if y not in (1997,2003)]

def test_contract_equals_direct_call():
    values=season_index(read_rain(EX/'my_rain.csv')[1],'driest30')[0]
    r=run_contract(values,pay_share=20)
    x=-values.to_numpy(); t,e=terms(x,.80,.95); pay=payout(x,t,e)
    assert r['trigger']==pytest.approx(-t) and r['exit']==pytest.approx(-e)
    assert np.allclose(r['payments'].to_numpy(),pay) and r['premium']==pytest.approx(premium(pay))
    assert r['burn_cost']==pytest.approx(pay.mean())

def test_hits_and_chance():
    values=season_index(read_rain(EX/'my_rain.csv')[1],'driest30')[0]
    loss=read_loss(EX/'my_loss.csv'); r=run_contract(values,loss=loss)
    years=[int(y) for y in values.index]; n=len(years); k=int(n*0.2+0.5)
    ranked=sorted((-float(loss[y]),y) for y in years); worst={y for _,y in ranked[:k]}
    paid={int(y) for y,v in r['payments'].items() if v>0}
    c=r['comparison']
    assert (c['years'],c['worst'],c['paid'],c['hit'],c['worst_not_paid'])==(n,k,len(paid),len(paid&worst),len(worst-paid))
    assert c['chance_hit']==pytest.approx(len(paid)*k/n)

def test_ties_go_to_the_earlier_year():
    years=range(2001,2011)
    r=run_contract(pd.Series(np.arange(10.),index=years),loss=pd.Series(5.,index=years))
    assert r['comparison']['worst']==2 and r['comparison']['hit']==2   # driest are 2001 and 2002

def test_semicolon_and_bom(tmp_path):
    a=write(tmp_path,'date,mm\n2001-07-01,1.5\n2001-07-02,\n')
    b=write(tmp_path,' Date ; MM \n2001-07-01;1.5\n\n2001-07-02;\n','b.csv','utf-8-sig')
    pd.testing.assert_series_equal(read_rain(a)[1],read_rain(b)[1])
    assert math.isnan(read_rain(a)[1].iloc[1])

@pytest.mark.parametrize('text,line,reason',[
    ('day,mm\n',1,'header'),
    ('date,mm\n2001-07-01\n',2,'columns'),
    ('date,mm\n2001-07-01,1\n2001-02-30,1\n',3,'bad date'),
    ('date,mm\n20010701,1\n',2,'bad date'),
    ('year,value\n01,1\n',2,'bad year'),
    ('date,mm\n\n2001-07-01,abc\n',3,'finite'),
    ('date,mm\n2001-07-01,nan\n',2,'is not a number'),
    ('date,mm\n2001-07-01,1e999\n',2,'finite'),
    ('date;mm\n2001-07-01;1,5\n',2,'finite'),
    ('date,mm\n2001-07-01,-1\n',2,'negative'),
    ('date,mm\n2001-07-01,1\n2001-07-01,2\n',3,'twice'),
    ('year,value\n2001,1\n2001,1\n',3,'twice')])
def test_rain_errors(tmp_path,text,line,reason):
    with pytest.raises(ValueError,match=f'^line {line}: .*{reason}'): read_rain(write(tmp_path,text))

@pytest.mark.parametrize('text,line',[('year,value\n',1),('year,loss\n2001,101\n',2),('year,loss\n2001,1\n2002,-1\n',3)])
def test_loss_errors(tmp_path,text,line):
    with pytest.raises(ValueError,match=f'^line {line}: '): read_loss(write(tmp_path,text))

def test_few_years():
    nine=run_contract(pd.Series(np.arange(9.),index=range(2001,2010)))
    assert nine['warnings']==['Fewer than 10 usable years: no premium is given.'] and nine['premium'] is None
    twelve=run_contract(pd.Series(np.arange(12.),index=range(2001,2013)))
    assert twelve['warnings']==['Fewer than 30 usable years: the premium is very uncertain.'] and twelve['premium']>0
    with pytest.raises(ValueError): run_contract(pd.Series([1.]),pay_share=51)

def command(tmp_path,*args):
    env={k:v for k,v in os.environ.items() if k!='PYTHONPATH'}
    return subprocess.run([sys.executable,'-m','basisrisk',*map(str,args)],cwd=tmp_path,env=env,capture_output=True,text=True)

def test_command_from_another_folder(tmp_path):
    ok=command(tmp_path,EX/'my_rain.csv','--loss',EX/'my_loss.csv','--out','t.csv')
    assert ok.returncode==0,ok.stderr
    assert 'Usable years: 38' in ok.stdout and len(pd.read_csv(tmp_path/'t.csv'))==38
    for bad in (command(tmp_path,write(tmp_path,'date,mm\nx,1\n')),command(tmp_path,'no_such.csv'),
                command(tmp_path,EX/'my_rain.csv','--dry-is','low'),command(tmp_path,EX/'my_rain.csv','--season','11-2'),
                command(tmp_path,EX/'my_rain.csv','--index','mean'),
                command(tmp_path,write(tmp_path,'year,value\n2001,1\n','y.csv'),'--index','run')):
        assert bad.returncode==2 and 'Traceback' not in bad.stderr and len(bad.stderr.strip().splitlines())==1,bad.stderr

def test_example_files_equal_the_script(tmp_path):
    subprocess.run([sys.executable,str(EX/'make_example_csv.py'),str(tmp_path)],check=True)
    for f in ('my_rain.csv','my_loss.csv'): assert (tmp_path/f).read_bytes()==(EX/f).read_bytes()
    assert (EX/'my_rain.csv').stat().st_size<200_000

def files(folder):
    """Bad files of plan P27: name -> words the one sentence must hold."""
    buddha='looks like a Buddhist year, write 1981 (subtract 543)'
    not_text='is not a plain UTF-8 text file: save the table as CSV UTF-8'
    for name,content in (('buddha.csv',b'year,value\n2524,1\n'),('buddhadate.csv',b'date,mm\n2524-07-01,1\n'),
                         ('old.csv',b'year,value\n1700,1\n'),('late.csv',b'date,mm\n2101-07-01,1\n'),
                         ('excel.xlsx',b'PK\x03\x04\x00\x00\xff\xfe'),('zero_byte.csv',b'year,value\n1981,1\x00\n'),
                         ('empty.csv',b'year,value\n\n')):
        (folder/name).write_bytes(content)
    (folder/'folder.csv').mkdir()
    return {'buddha.csv':'line 2: year 2524 '+buddha,'buddhadate.csv':'line 2: date 2524-07-01 '+buddha,
            'old.csv':'line 2: year 1700 is out of range','late.csv':'line 2: date 2101-07-01 is out of range',
            'excel.xlsx':not_text,'zero_byte.csv':not_text,'empty.csv':'the file has a header but no rows',
            'no_such.csv':'file not found: no_such.csv','folder.csv':'this is a folder, a CSV file is needed: folder.csv'}

def one_sentence(r,words):
    assert r.returncode==2 and 'Traceback' not in r.stderr and len(r.stderr.strip().splitlines())==1,r.stderr
    assert words in r.stderr,r.stderr

def test_each_bad_file_is_one_clear_sentence(tmp_path):
    where=('--bad','low','--tries','1')
    for name,words in files(tmp_path).items():
        one_sentence(command(tmp_path,name),words)
        one_sentence(command(tmp_path,'test',name,*where,'--province','Loei'),words)

def test_each_bad_loss_file_is_one_clear_sentence(tmp_path):
    cases={k:v for k,v in files(tmp_path).items() if k in ('excel.xlsx','zero_byte.csv','no_such.csv','folder.csv')}
    for name,content,words in (
            ('shares.csv','1981,0.12\n1982,0.3\n','shares from 0 to 1: give percent, 12 instead of 0.12'),
            ('buddhaloss.csv','2524,12\n','line 2: year 2524 looks like a Buddhist year, write 1981 (subtract 543)'),
            ('noloss.csv','','the file has a header but no rows')):
        (tmp_path/name).write_text('year,loss\n'+content); cases[name]=words
    for name,words in cases.items():
        one_sentence(command(tmp_path,EX/'my_rain.csv','--loss',name),words)
        one_sentence(command(tmp_path,'test',EX/'my_index.csv','--bad','low','--tries','1','--loss',name),words)

def test_loss_of_zero_or_above_one_is_percent(tmp_path):
    assert list(read_loss(write(tmp_path,'year,loss\n2001,0\n2002,0\n')))==[0,0]
    assert list(read_loss(write(tmp_path,'year,loss\n2001,0.5\n2002,1.5\n')))==[.5,1.5]

CODES=('-99.9','-99.99','-999','-999.9','-999.99','-9999','-9999.9','-32768','-99999')

def test_a_missing_value_code_is_refused(tmp_path):
    where=('--bad','low','--tries','1','--province','Loei')
    for i,code in enumerate(CODES):
        for head,row in (('year,value','2001,'),('date,mm','2001-07-01,')):
            f=write(tmp_path,f'{head}\n{row}{code}\n',f'{i}{head[0]}.csv')
            with pytest.raises(ValueError,match=f'^line 2: {code} looks like a code'): read_rain(f)
    for name in ('5y.csv','5d.csv'):
        words='line 2: -9999 looks like a code for a missing value, leave the cell empty'
        one_sentence(command(tmp_path,name),words)
        one_sentence(command(tmp_path,'test',name,*where),words)

def test_other_negative_yearly_values_are_still_accepted(tmp_path):
    assert read_rain(write(tmp_path,'year,value\n2001,-5\n'))[1][2001]==-5

# Plan P32: the remaining codes for a missing value.
def yearly(tmp_path,values,name='p32.csv'):
    return write(tmp_path,'year,value\n'+''.join(f'{1981+i},{v}\n' for i,v in enumerate(values)),name)

def with_code(code,others):
    """A yearly file with the code in two years, first on line 4."""
    v=[str(x) for x in others]; v.insert(2,code); v.insert(20,code); return v

MM=list(range(50,401,10))

@pytest.mark.parametrize('code',['-8888','-32767','-9999.99','-9999000','-3.4e38','1e20','9.96921e36','-1e15','1e15'])
def test_more_codes_are_always_refused(tmp_path,code):
    for head,row in (('year,value','2001,'),('date,mm','2001-07-01,')):
        with pytest.raises(ValueError,match=f'^line 2: {code.replace("+",".")} looks like a code'):
            read_rain(write(tmp_path,f'{head}\n{row}{code}\n'))

@pytest.mark.parametrize('code',['-9','-88','-99'])
def test_small_negative_code_beside_amounts(tmp_path,code):
    with pytest.raises(ValueError,match=f'^line 4: {code} looks like a code'): read_rain(yearly(tmp_path,with_code(code,MM)))
    anomalies=with_code(code,range(-150,151,10))
    assert read_rain(yearly(tmp_path,anomalies))[1][1983]==float(code)
    with pytest.raises(ValueError,match='^line 2: negative mm'): read_rain(write(tmp_path,f'date,mm\n2001-07-01,{code}\n2001-07-02,5\n'))
    assert read_rain(write(tmp_path,f'year,value\n2001,{code}\n2002,\n'))[1][2001]==float(code)

@pytest.mark.parametrize('code',['999','999.9','999.99','9999','9999.9','9999.99','99999'])
def test_large_code_far_above_the_rest(tmp_path,code):
    low=MM if float(code)>5*max(MM) else range(50,191,10)   # the other values stay below a fifth of the code
    with pytest.raises(ValueError,match=f'^line 4: {code} looks like a code'): read_rain(yearly(tmp_path,with_code(code,low)))
    near=with_code(code,[float(code)/5,float(code)/2])   # not more than 5 times the largest other value
    assert read_rain(yearly(tmp_path,near))[1][1983]==float(code)
    assert read_rain(write(tmp_path,f'year,value\n2001,{code}\n2002,\n'))[1][2001]==float(code)

def test_large_values_and_a_daily_file(tmp_path):
    assert read_rain(yearly(tmp_path,with_code('9999',range(5000,12001,200))))[1][1983]==9999
    days=''.join(f'2001-07-{d:02},{d}\n' for d in range(1,30))
    with pytest.raises(ValueError,match='^line 31: 999.9 looks like a code'): read_rain(write(tmp_path,'date,mm\n'+days+'2001-07-30,999.9\n'))

def test_errors_line_by_line_come_first(tmp_path):
    with pytest.raises(ValueError,match='^line 4: .*finite'): read_rain(yearly(tmp_path,['100','9999','abc']))

def test_one_case_of_each_rule_through_both_commands(tmp_path):
    where=('--bad','low','--tries','1','--province','Loei')
    for i,(code,line) in enumerate((('-8888',4),('-99',4),('9999',4))):
        name=f'rule{i+1}.csv'; yearly(tmp_path,with_code(code,MM),name)
        words=f'line {line}: {code} looks like a code for a missing value, leave the cell empty'
        one_sentence(command(tmp_path,name),words)
        one_sentence(command(tmp_path,'test',name,*where),words)

# Plan P35: two different codes in one file.
def years44(codes,low=50,high=400):
    """44 made-up values from low to high, with the codes in place of some of them, from line 4 on."""
    v=[str(round(low+i*(high-low)/(44-len(codes)-1))) for i in range(44-len(codes))]
    for i,code in enumerate(codes): v.insert(2+9*i,code)
    assert len(v)==44
    return v

@pytest.mark.parametrize('codes',[('-9','-99'),('-99','-9'),('-9','-88','-99'),('9999','9999.9'),('-99','9999')])
def test_two_codes_do_not_hide_each_other(tmp_path,codes):
    with pytest.raises(ValueError,match=f'^line 4: {codes[0]} looks like a code'): read_rain(yearly(tmp_path,years44(codes)))

def test_two_codes_among_values_of_their_size_are_accepted(tmp_path):
    out=read_rain(yearly(tmp_path,years44(('-9','-99'),-150,150)))[1]
    assert out[1983]==-9 and out[1992]==-99
    out=read_rain(yearly(tmp_path,years44(('9999','9999.9'),5000,12000)))[1]
    assert out[1983]==9999 and out[1992]==9999.9

def test_daily_file_with_two_large_codes(tmp_path):
    days=''.join(f'2001-07-{d:02},{d}\n' for d in range(1,30))
    with pytest.raises(ValueError,match='^line 31: 999.9 looks like a code'):
        read_rain(write(tmp_path,'date,mm\n'+days+'2001-07-30,999.9\n2001-07-31,9999\n'))

def test_two_codes_through_both_commands(tmp_path):
    yearly(tmp_path,years44(('-9','-99')),'two.csv')
    words='line 4: -9 looks like a code for a missing value, leave the cell empty'
    one_sentence(command(tmp_path,'two.csv'),words)
    one_sentence(command(tmp_path,'test','two.csv','--bad','low','--tries','1','--province','Loei'),words)

# Plan P37: codes beside negative values and beside large totals.
def seeded(low,high,codes,seed=37):
    """44 made-up yearly values between low and high, both ends included, the codes in place of some, from line 4 on."""
    v=[f'{x:.2f}' for x in np.random.default_rng(seed).uniform(low,high,44)]
    v[0],v[1]=str(low),str(high)
    for i,code in enumerate(codes): v[2+9*i]=code
    return v

@pytest.mark.parametrize('low,high,codes',[(-3,3,('-99',)),(-3,3,('-9',)),(-3,3,('-9','-99')),(-3,3,('-99','9999')),
    (-40,40,('-99',)),(50,400,('999',)),(50,400,('999','999')),(900,2500,('9999',))])
def test_code_far_outside_the_other_values(tmp_path,low,high,codes):
    with pytest.raises(ValueError,match=f'^line 4: {codes[0]} looks like a code'):
        read_rain(yearly(tmp_path,seeded(low,high,codes)))

def test_daily_file_with_999_beside_a_wet_day(tmp_path):
    days=''.join(f'2001-07-{d:02},{d}\n' for d in range(1,30))
    with pytest.raises(ValueError,match='^line 32: 999 looks like a code'):
        read_rain(write(tmp_path,'date,mm\n'+days+'2001-07-30,210\n2001-07-31,999\n'))

@pytest.mark.parametrize('low,high,codes',[(-150,150,('-9','-99')),(5000,12000,('9999','9999.9')),
    (100,700,('999',)),(-12,12,('-9',))])
def test_code_of_the_size_of_the_values_is_a_value(tmp_path,low,high,codes):
    out=read_rain(yearly(tmp_path,seeded(low,high,codes)))[1]
    assert [out[1983+9*i] for i in range(len(codes))]==[float(c) for c in codes]

@pytest.mark.parametrize('word',['NA','N/A','NaN','null','none','-'])
def test_words_for_a_missing_value(tmp_path,word):
    for text in (word,word.lower(),word.upper()):
        with pytest.raises(ValueError) as e: read_rain(yearly(tmp_path,['1',text]))
        assert str(e.value)==f'line 3: {text} is not a number, leave the cell empty for a missing value'

def test_other_header_through_both_commands(tmp_path):
    write(tmp_path,'Year,NDVI\n2001,1\n','ndvi.csv')
    r=command(tmp_path,'test','ndvi.csv','--bad','low','--tries','1','--province','Loei')
    one_sentence(r,'line 1: the header must be year,value')
    assert 'date,mm' not in r.stderr
    one_sentence(command(tmp_path,'ndvi.csv'),'line 1: the header must be date,mm or year,value')

def test_code_beside_negative_values_through_both_commands(tmp_path):
    yearly(tmp_path,seeded(-3,3,('-99',)),'spi.csv')
    words='line 4: -99 looks like a code for a missing value, leave the cell empty'
    one_sentence(command(tmp_path,'spi.csv'),words)
    one_sentence(command(tmp_path,'test','spi.csv','--bad','low','--tries','1','--province','Loei'),words)

SHORT_CODES=('99','99.9','99.99','-9.9','-9.99')

@pytest.mark.parametrize('low,high,code',[(a,b,c) for a,b in ((-3,3),(0.1,0.9)) for c in SHORT_CODES]+[(0,40,'99')])
def test_five_short_codes_beside_small_values(tmp_path,low,high,code):
    with pytest.raises(ValueError,match=f'^line 4: {code} looks like a code'):
        read_rain(yearly(tmp_path,seeded(low,high,(code,))))

@pytest.mark.parametrize('low,high,code',[(0,100,'99'),(0,60,'99'),(-12,12,'-9.9')])
def test_short_code_of_the_size_of_the_values_is_a_value(tmp_path,low,high,code):
    assert read_rain(yearly(tmp_path,seeded(low,high,(code,))))[1][1983]==float(code)

def test_daily_file_with_a_day_of_99_mm(tmp_path):
    days=''.join(f'2001-07-{d:02},{d+10}\n' for d in range(1,30))
    out=read_rain(write(tmp_path,'date,mm\n'+days+'2001-07-30,99\n2001-07-31,99.9\n'))[1]
    assert list(out.iloc[-2:])==[99,99.9]

def test_a_point_between_thousands_is_refused(tmp_path):
    def read(sep,a,b):
        return read_rain(write(tmp_path,f'year{sep}value\n2001{sep}{a}\n2002{sep}{b}\n','t.csv'))
    with pytest.raises(ValueError,match='line 3: the point in 1.192 looks like a thousands separator, write 1192'):
        read(';','794','1.192')
    for sep,a,b in ((',','794','1.192'),(';','0.550','1'),(';','794.125','1192'),(';','794.12','800')):
        assert len(read(sep,a,b)[1])==2

def test_more_rain_than_ever_on_one_day(tmp_path):
    f=lambda mm:write(tmp_path,f'date,mm\n2001-07-01,3\n2001-07-02,{mm}\n','d.csv')
    assert read_rain(f('1825'))[1].max()==1825
    for mm in ('2000.1','3276.7'):
        with pytest.raises(ValueError,match=f'line 3: {mm} mm is more rain than was ever measured'): read_rain(f(mm))

def test_the_spreadsheet_word_for_missing(tmp_path):
    with pytest.raises(ValueError,match='leave the cell empty for a missing value'):
        read_rain(write(tmp_path,'year,value\n2001,#N/A\n','na.csv'))

def _cli(*args,cwd):
    import subprocess,sys
    return subprocess.run([sys.executable,'-m','basisrisk',*map(str,args)],cwd=cwd,capture_output=True,text=True,encoding='utf-8')

def test_p49_daily_rain_becomes_a_file_the_test_reads(tmp_path):
    days=pd.date_range('1995-01-01','2010-12-31'); mm=[(d.dayofyear*7+d.year*13)%23/2 for d in days]
    lines=[f'{d:%Y-%m-%d},{"" if f"{d:%Y-%m-%d}"=="2003-08-05" else v}' for d,v in zip(days,mm)]
    (tmp_path/'rain.csv').write_text('date,mm\n'+'\n'.join(lines)+'\n',encoding='utf-8')
    r=_cli('rain.csv','--index','total','--season','5-9','--yearly','T.csv',cwd=tmp_path); assert r.returncode==0,r.stderr
    assert 'T.csv --bad low' in r.stdout
    got=pd.read_csv(tmp_path/'T.csv'); assert list(got.columns)==['year','value'] and list(got.year)==list(range(1995,2011))
    rain=pd.Series(mm,days); wanted=rain[(days.month>=5)&(days.month<=9)].groupby(days[(days.month>=5)&(days.month<=9)].year).sum()
    for y,v in zip(got.year,got.value): assert (v!=v) if y==2003 else abs(v-wanted[y])<.006
    (tmp_path/'loss.csv').write_text('year,loss\n'+''.join(f'{y},{(y*7)%19}\n' for y in range(1995,2011)),encoding='utf-8')
    r=_cli('test','T.csv','--bad','low','--loss','loss.csv','--tries','1',cwd=tmp_path)
    assert r.returncode==0 and 'Dropped, no index value: 2003' in r.stdout
    r=_cli('test','rain.csv','--bad','low','--loss','loss.csv','--tries','1',cwd=tmp_path)
    assert r.returncode==2 and '--yearly T.csv' in r.stderr and 'July to October' in r.stderr
    before=(tmp_path/'rain.csv').read_bytes(); r=_cli('rain.csv','--yearly','rain.csv',cwd=tmp_path)
    assert r.returncode==2 and '--yearly rain.csv is one of the files to read' in r.stderr and (tmp_path/'rain.csv').read_bytes()==before
    assert _cli('T.csv','--yearly','U.csv',cwd=tmp_path).returncode==2 and not (tmp_path/'U.csv').exists()

def test_p49_a_record_of_yields_is_named(tmp_path):
    from basisrisk.userdata import yields_warning
    loss=[(y*7)%19 for y in range(1990,2010)]; years=range(1990,2010)
    assert yields_warning(pd.Series(loss,years,dtype=float)) is None
    assert 'upside down' in yields_warning(pd.Series([2.4*(1-v/100) for v in loss],years))
    shipped=pd.read_csv(pathlib.Path(__file__).parents[1]/'basisrisk/data/training_loss.csv')
    assert not any(yields_warning(g.loss) for _,g in shipped.groupby('province'))
    for text in ('year,yield\n2001,2.4\n','year,loss\n2001,380\n'):
        (tmp_path/'l.csv').write_text(text,encoding='utf-8')
        with pytest.raises(ValueError,match='a record of yields or of money cannot be used as it is'): read_loss(tmp_path/'l.csv')

def test_p49_errors_say_what_to_do_next(tmp_path):
    (tmp_path/'i.csv').write_text('year,value\n'+''.join(f'{y},{10**9+y%4}\n' for y in range(1990,2015)),encoding='utf-8')
    (tmp_path/'l.csv').write_text('year,loss\n'+''.join(f'{y},{(y*7)%19}\n' for y in range(1990,2015)),encoding='utf-8')
    r=_cli('test','i.csv','--bad','low','--loss','l.csv',cwd=tmp_path); assert 'python -m basisrisk test --help' in r.stderr
    r=_cli('test','i.csv','--bad','low','--province','Bangkok','--tries','1',cwd=tmp_path); assert '--loss FILE' in r.stderr
    r=_cli('test','i.csv','--bad','low','--loss','l.csv','--tries','1',cwd=tmp_path)
    assert r.returncode==2 and r.stderr.startswith('error: the index values are too large') and 'Traceback' not in r.stderr

LEFT_OUT=('A season is left out when even one of its days has no rain value, because a missing day is not a dry day. '
          'If your file lists only the days with rain, add the dry days with 0.')

def daily(tmp_path,years,short=(),without=()):
    """July to October of each year, 1 mm a day; the years in short lack 2 July, the months in without are absent."""
    rows=['date,mm']
    for y in years:
        d=dt.date(y,7,1)
        while d<dt.date(y,11,1):
            if not (y in short and d==dt.date(y,7,2)) and d.month not in without: rows.append(f'{d},{1+y%7}')
            d+=dt.timedelta(1)
    (tmp_path/'d.csv').write_text('\n'.join(rows)+'\n')

def lines(tmp_path,*args):
    r=command(tmp_path,*args); assert r.returncode==0,r.stderr
    return r.stdout.splitlines()

def ready(n=None):
    if n is None:
        return ('One number per year is in T.csv, low values are bad. To test it against crop loss: '
                'python -m basisrisk test T.csv --bad low --loss LOSS.csv --tries N')
    return f'The yearly numbers are in T.csv, {n}, and the test needs at least 10.'

@pytest.mark.parametrize('n_short,line',[(1,None),(9,'but only 3 years have one'),(11,'but only 1 year has one'),
                                         (12,'but no year has one'),(2,None)])
def test_missing_days_are_explained(tmp_path,n_short,line):
    years=range(1990,2002); daily(tmp_path,years,short=years[:n_short])
    out=lines(tmp_path,'d.csv','--yearly','T.csv')
    assert out[1]==ready(line) and out[2]==f'Usable years: {12-n_short}'
    assert out[3].startswith('Missing seasons: 1990 (1 day)') and out[4]==LEFT_OUT
    assert not any(l.startswith('The file has no rain values') for l in out)

@pytest.mark.parametrize('without,season,months',[((7,),'7-10','July'),((),'5-9','May and June'),
                                                  ((),'4-7','April, May and June')])
def test_months_without_any_value_are_named(tmp_path,without,season,months):
    daily(tmp_path,range(1990,2002),without=without)
    out=lines(tmp_path,'d.csv','--yearly','T.csv','--season',season)
    i=out.index(LEFT_OUT)
    assert out[i-1].startswith('Missing seasons: ')
    assert out[i+1]==f'The file has no rain values for {months} in any year. Choose the months with --season.'
    assert ready('but no year has one') in out

def test_complete_and_yearly_files_have_no_new_line(tmp_path):
    daily(tmp_path,range(1990,2002))
    out=lines(tmp_path,'d.csv','--yearly','T.csv')
    assert out[1]==ready() and 'Missing seasons: none' in out
    (tmp_path/'y.csv').write_text('year,value\n1990,5\n1992,7\n')
    for o in (out,lines(tmp_path,'y.csv')):
        assert not any(l.startswith(('A season is left out','The file has no rain values','The yearly numbers')) for l in o)

MONTHLY=('error: this file has one row per month, but only daily rain can be turned into yearly numbers here: add up the '
         'months of your season for each year in a spreadsheet, leave a year empty when one of these months has no value, '
         'and save the result with the header year,value')

def monthly(tmp_path,rows,day=lambda y,m:1,mm=lambda i:100+i%7):
    months=[(y,m) for y in range(1990,2020) for m in range(1,13)][:rows]
    (tmp_path/'m.csv').write_text('date,mm\n'+''.join(f'{dt.date(y,m,day(y,m))},{mm(i)}\n' for i,(y,m) in enumerate(months)))

@pytest.mark.parametrize('kw',[{},{'mm':lambda i:'' if i%5==0 else 100},
                               {'day':lambda y,m:(dt.date(y+m//12,m%12+1,1)-dt.timedelta(1)).day}])
@pytest.mark.parametrize('rows',[12,360])
def test_monthly_rain_is_named_in_both_commands(tmp_path,kw,rows):
    monthly(tmp_path,rows,**kw)
    for args in (('m.csv',),('test','m.csv','--bad','low','--province','Khon Kaen','--tries','1')):
        r=command(tmp_path,*args)
        assert r.returncode==2 and r.stderr.strip().splitlines()==[MONTHLY] and not r.stdout,r.stderr

def test_eleven_monthly_rows_and_a_daily_file_are_not_called_monthly(tmp_path):
    monthly(tmp_path,11)
    assert read_rain(tmp_path/'m.csv')[0]=='daily'
    p=write(tmp_path,'date,mm\n'+''.join(f'{dt.date(2000,1,1)+dt.timedelta(i)},1\n' for i in range(400)))
    assert read_rain(p)[0]=='daily'
