"""Plan P28: the results table."""
import json,re,shutil
import numpy as np,pandas as pd,pytest
from panel import R,chirps_wide_rain,indices,NAMES
from index_table import NINE,YEARS
from results_table import OURS,build,render,submission

ROWS={r['name']:r for r in build()}
NUM=r'([+-]\d\.\d{3})'

def printed(path,name):
    """RIB, low, high, paid, hits of one row in a printed table."""
    text=(R/path).read_text(encoding='utf8')
    a=re.search(re.escape(name)+r'\s+'+NUM+r'\s+'+NUM+' to '+NUM,text)
    b=re.search(re.escape(name)+r'\s+(\d+)\s+(\d+)\s+[\d.]+\s',text)
    return [float(v) for v in a.groups()],[int(v) for v in b.groups()]

def test_every_own_row_equals_the_printed_one():
    for k,(name,*_) in OURS.items():
        r=ROWS[name]
        numbers,counts=printed('results/soil_index.txt' if k in 'se' else 'results/index_table.txt',name)
        assert np.abs(np.array([r['RIB'],r['95% low'],r['95% high']])-numbers).max()<.001,name
        assert [r['paid'],r['hits']]==counts,name

ABOUT=dict(name='Z: made up, the rain of R again',bad='low',source='made up',licence='none',window='Jul-Oct',tries=2)

def rain_table():
    years=np.array(YEARS); rain=chirps_wide_rain(NINE)[years-1981]
    return pd.concat([pd.DataFrame({'province':n,'year':years,
                                    'value':indices(rain[:,:,j],years)[NAMES[1]].to_numpy(float)})
                      for j,n in enumerate(NINE)],ignore_index=True)

def put(root,table,about,name='mine'):
    f=root/name; f.mkdir(parents=True)
    table.to_csv(f/'index.csv',index=False); (f/'about.json').write_text(json.dumps(about))
    return f

def test_a_submission_that_repeats_r_gives_r(tmp_path):
    put(tmp_path,rain_table(),ABOUT)
    rows={r['name']:r for r in build(tmp_path)}
    mine=rows[ABOUT['name']]; base=ROWS[OURS['r'][0]]
    for k in ('RIB','95% low','95% high','paid','hits','chance'): assert mine[k]==pytest.approx(base[k]),k
    assert mine['tries']==2 and list(rows)[-1]==ABOUT['name'] and len(rows)==len(ROWS)+1
    assert 'made up' in render(list(rows.values()))[1]

def test_bad_submissions_are_refused_with_the_folder_name(tmp_path):
    t=rain_table()
    tenth=pd.concat([t,pd.DataFrame({'province':'Roi Et','year':YEARS,'value':np.arange(42.)})])
    cases={'missing_year':(t.drop(index=5),ABOUT,'has no value for'),
           'tenth':(tenth,ABOUT,'not one of the nine provinces'),
           'no_key':(t,{k:v for k,v in ABOUT.items() if k!='licence'},'exactly the keys'),
           'zero_tries':(t,{**ABOUT,'tries':0},'at least 1')}
    for name,(table,about,words) in cases.items():
        with pytest.raises(ValueError,match=f'^submissions/{name}: .*{words}'):
            submission(put(tmp_path,table,about,name))

def test_no_made_up_submission_is_committed_and_the_table_is_current():
    assert [p.name for p in (R/'submissions').iterdir()]==['README.md']
    a,b=render(list(ROWS.values()))
    assert a==(R/'results/results_table.csv').read_text(encoding='utf8')
    assert b==(R/'results/results_table.md').read_text(encoding='utf8')
    assert len((R/'submissions/README.md').read_text(encoding='utf8').splitlines())<=40

def test_every_row_names_its_source_and_licence():
    for r in ROWS.values():
        assert r['source'].strip() and r['licence'].strip() and 'results/index_table.txt' not in r['source']+r['licence']
