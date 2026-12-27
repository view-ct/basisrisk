"""Plan P30: the test bench on a country loss file. Kept-back regions appear here by name only."""
import os,pathlib,re,subprocess,sys
import pandas as pd

ROOT=pathlib.Path(__file__).parents[1]; EX=ROOT/'examples'; SUDAN=ROOT/'countries/sudan/sudan_loss.csv'
CROP='sorghum, mechanized rainfed'
HEADER='country,region_code,region,crop,year,planted,harvested,production,loss_percent\n'
KEPT=('Kordofan','White Nile','Darfur without')

def bench(folder,*args):
    env={k:v for k,v in os.environ.items() if k!='PYTHONPATH'}
    return subprocess.run([sys.executable,'-m','basisrisk','test',str(EX/'my_index.csv'),'--bad','low','--tries','1',
                           *map(str,args)],cwd=folder,env=env,capture_output=True,text=True)

def gedaref(folder,region,crop,*extra):
    return bench(folder,'--loss',SUDAN,'--region',region,'--crop',crop,*extra)

def one_line(r,*words):
    assert r.returncode==2 and 'Traceback' not in r.stderr and len(r.stderr.strip().splitlines())==1,r.stderr
    for w in words: assert w in r.stderr,r.stderr

def test_country_file_equals_a_plain_file_cut_out_of_it(tmp_path):
    a=gedaref(tmp_path,'Gedaref',CROP,'--out','a.csv')
    assert a.returncode==0,a.stderr
    d=pd.read_csv(SUDAN,dtype=str).query('region=="Gedaref" and crop==@CROP')
    d[['year','loss_percent']].rename(columns={'loss_percent':'loss'}).to_csv(tmp_path/'l.csv',index=False)
    b=bench(tmp_path,'--loss','l.csv','--out','b.csv')
    assert b.returncode==0,b.stderr
    pd.testing.assert_frame_equal(pd.read_csv(tmp_path/'a.csv'),pd.read_csv(tmp_path/'b.csv'))
    numbers=lambda s:s[s.index('  year'):s.index('Notes')].replace("region's loss in the file",'loss in your file')
    assert numbers(a.stdout)==numbers(b.stdout)
    assert f'against Sudan, Gedaref, {CROP} (file {SUDAN}).' in a.stdout.splitlines()[0]
    for note in ('- Loss is for the whole region and has many causes.',
                 '- Read the page beside the loss file first: source, licence, gaps.',"1 = pays on the region's loss in the file"):
        assert note in a.stdout and note not in b.stdout
    assert 'non-commercial' not in a.stdout
    code=gedaref(tmp_path,' sd-gedaref ',CROP.upper(),'--out','c.csv')
    assert code.returncode==0,code.stderr
    assert (tmp_path/'c.csv').read_bytes()==(tmp_path/'a.csv').read_bytes() and code.stdout==a.stdout

def test_wrong_or_missing_choices(tmp_path):
    for r in (bench(tmp_path,'--loss',SUDAN),bench(tmp_path,'--loss',SUDAN,'--crop',CROP),
              gedaref(tmp_path,'Atlantis',CROP)):
        one_line(r,'--region','Gedaref','Sinnar')
        assert not any(k in r.stderr for k in KEPT),r.stderr
    for r in (bench(tmp_path,'--loss',SUDAN,'--region','Gedaref'),gedaref(tmp_path,'Gedaref','rice')):
        one_line(r,'--crop',CROP,'sesame, mechanized rainfed')
    (tmp_path/'l.csv').write_text('year,loss\n'+''.join(f'{y},{y%9}\n' for y in range(1981,2001)))
    for r in (bench(tmp_path,'--loss','l.csv','--region','Gedaref'),bench(tmp_path,'--loss','l.csv','--crop',CROP),
              bench(tmp_path,'--province','Loei','--region','Gedaref')):
        one_line(r,'--region and --crop are only for a country file')

def test_kept_back_region_is_refused_by_code_and_name(tmp_path):
    for region in ('SD-KOR','sd-kor','Kordofan (North, South, West)','White Nile','Darfur without North Darfur'):
        one_line(gedaref(tmp_path,region,CROP),'is kept back by agreement, so that an index can still be tested')

def made_up(folder,losses):
    (folder/'sub').mkdir()
    rows=[f'Nowhere,XX-{c},Region {c},wheat,{1981+i},1,1,1,{v}' for c in 'AB' for i,v in enumerate(losses)]
    (folder/'sub/x.csv').write_text(HEADER+'\n'.join(rows)+'\n')

def test_held_back_file_one_folder_up(tmp_path):
    made_up(tmp_path,[(7*i)%23 for i in range(20)])
    (tmp_path/'held_back.txt').write_text('# made up\n\nXX-B  # second\n')
    args=('--loss','sub/x.csv','--crop','wheat','--region')
    assert bench(tmp_path,*args,'XX-A').returncode==0
    for region in ('XX-B','region b'): one_line(bench(tmp_path,*args,region),'kept back by agreement')
    r=bench(tmp_path,*args,'nowhere'); one_line(r,'Region A'); assert 'Region B' not in r.stderr

def test_empty_loss_is_a_dropped_year(tmp_path):
    made_up(tmp_path,['' if i==3 else (7*i)%23 for i in range(20)])
    r=bench(tmp_path,'--loss','sub/x.csv','--region','XX-A','--crop','wheat')
    assert r.returncode==0 and 'Years used: 19' in r.stdout,r.stderr
    assert re.search(r'Dropped, an index value but no loss: 1984, 2001',r.stdout),r.stdout

def test_bad_rows_name_their_line(tmp_path):
    for i,(rows,words) in enumerate((('N,X,R,w,1981,1,1,1,101','line 2: loss must be between 0 and 100 percent'),
                                     ('N,X,R,w,2524,1,1,1,1','line 2: year 2524 looks like a Buddhist year'),
                                     ('N,X,R,w,1981,1,1,1,1\nN,X,R,w,1981,1,1,1,1','line 3: this year is given twice'),
                                     ('N,X,R,w,1981,1','line 2: wrong number of columns'))):
        (tmp_path/f'{i}.csv').write_text(HEADER+rows+'\n')
        one_line(bench(tmp_path,'--loss',f'{i}.csv','--region','X','--crop','w'),words)

# Plan P33: names with accents. All rows are made up.
PARA='Par\u00e1'

def accents(folder,regions,held=None):
    rows=[f'Nowhere,{code},{name},wheat,{1981+i},1,1,1,{(7*i)%23}' for code,name in regions for i in range(20)]
    (folder/'x.csv').write_text(HEADER+'\n'.join(rows)+'\n',encoding='utf-8')
    if held: (folder/'held_back.txt').write_text(held+'\n',encoding='utf-8')
    return ('--loss','x.csv','--crop','wheat','--region')

def test_a_name_is_found_with_and_without_accents(tmp_path):
    args=accents(tmp_path,[('XX-A',PARA)])
    for typed in ('Para','PAR\u00c1','Para\u0301',PARA):
        r=bench(tmp_path,*args,typed)
        assert r.returncode==0 and f'Nowhere, {PARA}, wheat' in r.stdout,r.stderr

def test_kept_back_without_the_accent(tmp_path):
    args=accents(tmp_path,[('XX-A',PARA),('XX-B','Other')],held='XX-A')
    for typed in ('Para','xx-a',PARA,'Para\u0301'): one_line(bench(tmp_path,*args,typed),'kept back by agreement')

def test_a_console_without_the_letter(tmp_path):
    args=accents(tmp_path,[('XX-A',PARA)])
    env={k:v for k,v in os.environ.items() if k!='PYTHONPATH'}
    env['PYTHONIOENCODING']='cp874'
    r=subprocess.run([sys.executable,'-m','basisrisk','test',str(EX/'my_index.csv'),'--bad','low','--tries','1',*args,'Para'],
                     cwd=tmp_path,env=env,capture_output=True,encoding='cp874')
    assert r.returncode==0 and 'RIB' in r.stdout and 'Par?' in r.stdout,r.stderr

def test_two_names_that_differ_only_by_the_accent(tmp_path):
    args=accents(tmp_path,[('XX-A',PARA),('XX-B','Para')])
    for typed in ('Para',PARA):
        one_line(bench(tmp_path,*args,typed),f'--region {typed} fits more than one region, give the region code'
                 if typed=='Para' else 'fits more than one region, give the region code')
    for code in ('XX-A','XX-B'): assert bench(tmp_path,*args,code).returncode==0

def test_two_crops_that_differ_only_by_the_accent(tmp_path):
    rows=[f'Nowhere,XX-A,R,{crop},{1981+i},1,1,1,{(7*i)%23}' for crop in ('mais','ma\u00eds') for i in range(20)]
    (tmp_path/'x.csv').write_text(HEADER+'\n'.join(rows)+'\n',encoding='utf-8')
    one_line(bench(tmp_path,'--loss','x.csv','--region','XX-A','--crop','mais'),'--crop mais fits more than one crop')
