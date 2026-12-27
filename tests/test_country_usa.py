import subprocess,sys,zipfile
from pathlib import Path
import pandas as pd,pytest
HERE=Path(__file__).resolve().parents[1]/'countries'/'usa'; sys.path.insert(0,str(HERE/'scripts'))
import usa_loss as u
OPEN=HERE/'data/usa_loss_open.csv'
built=pytest.mark.skipif(not OPEN.exists(),reason='RMA data are not committed; run usa_fetch.py and usa_loss.py first')

def made_up():
    col=pd.DataFrame([dict(region_code='99',region='ZZ',crop='corn',year=2000,cause=c,indemnity=v,liability=200.) for c,v in (('11',30.),('11',-5.),('31',4.),('51',6.),('01',10.))])
    sob=pd.DataFrame([dict(region_code='99',region='ZZ',crop='corn',year=y,liability=l,indemnity=i) for y,l,i in ((2000,600.,45.),(2000,400.,0.),(2001,500.,0.),(2002,0.,0.))])
    return col,sob

def test_loss_is_divided_by_all_insured_liability_not_by_the_claims():
    t=u.tidy(*made_up()).set_index(['year','cause_group'])
    assert list(t.reset_index()[u.COLUMNS].columns)==u.COLUMNS
    assert t.loc[(2000,'drought'),'loss_percent']==pytest.approx(2.5)                 # (30-5)/1000, a negative row is kept
    assert t.loc[(2000,'excess_moisture_flood'),'loss_percent']==pytest.approx(1.0)
    assert t.loc[(2000,'all'),'indemnity']==45
    assert t.loc[(2001,'drought'),'loss_percent']==0 and 2002 not in t.index.get_level_values(0)   # insured without claims is 0, not insured is absent

def test_unknown_cause_and_claims_without_liability_stop_the_build():
    col,sob=made_up()
    with pytest.raises(ValueError,match='without a group'): u.tidy(col.assign(cause='77'),sob)
    with pytest.raises(ValueError,match='without liability'): u.tidy(col.assign(year=2002),sob)

def test_reader_strips_names_and_refuses_another_layout(tmp_path):
    row=['2012','31','NE','001','Adams   ','0041','CORN   ','02','RP  ','A','H ','11','Drought','07','JUL','2012','1','1','2.0','0','100.0','9','4','5','0','0','0','2.0','50.0','5.5']
    def zipped(rows):
        f=tmp_path/'x.zip'
        with zipfile.ZipFile(f,'w') as z: z.writestr('x.txt','\n'.join('|'.join(r) for r in rows))
        return f
    d=u.read(zipped([row,row[:5]+['0021']+row[6:]]),u.COL)
    assert len(d)==1 and d.iloc[0][['region','crop','year','cause','stage','indemnity']].tolist()==['NE','corn',2012,'11','H',50.0]
    with pytest.raises(ValueError,match='fields'): u.read(zipped([row+['x']]),u.COL)

def test_groups_separate_drought_from_price_and_from_unknown_causes():
    g=u.groups()
    assert {k for k,v in g.items() if v=='drought'}=={'10','11'} and {k for k,v in g.items() if v=='excess_moisture_flood'}=={'31','32','51'}
    assert g['01']=='price' and g['55']=='area_plan_cause_unknown' and g['12']=='heat' and 'all' not in g.values()

def test_held_back_states_follow_the_rule_and_never_need_loss():
    held=sorted(u.kept_back().values()); states=' '.join(u.CENSUS.values()).split()
    assert u.held_back(set(states))==held and len(states)==27 and len(held)==9
    sob=pd.DataFrame([dict(crop='corn',region=r,year=y,liability=l) for y in range(1989,2022) for r,l in (('NE',99.),('KS',.9),('VT',.1),('TX',5. if y>1990 else 0.))])   # no indemnity column at all
    assert set(u.eligible(sob))=={('corn','NE'),('corn','KS')}

def test_held_back_file_holds_codes_that_the_command_understands():
    from basisrisk.userdata import _kept_back
    assert _kept_back(HERE/'data'/'any.csv')==set(u.kept_back()) and all(len(c)==2 and c.isdigit() for c in u.kept_back())
    assert u.kept_back()['05']=='AR' and u.kept_back()['46']=='SD'

@built
@pytest.mark.parametrize('region,crop,year,drought,every,liability',[('KS','wheat',2014,295322250.12,400581843,1681406068),('TX','wheat',2011,156522611.66,184243556,454265047)])
def test_two_more_totals_read_with_awk_from_the_raw_rows(region,crop,year,drought,every,liability):
    t=pd.read_csv(OPEN); r=t[(t.region==region)&(t.crop==crop)&(t.year==year)].set_index('cause_group')
    assert r.indemnity['drought']==pytest.approx(drought) and r.indemnity['all']==pytest.approx(every) and r.liability['all']==liability

def test_no_rma_data_in_git():
    got=subprocess.run(['git','ls-files','.'],cwd=HERE,capture_output=True,text=True,check=True).stdout.split()
    assert [f for f in got if f.startswith('data/')] in ([],['data/.gitignore']) and not [f for f in got if f.endswith(('.zip','.txt')) and f!='held_back.txt']

@built
def test_built_file_is_complete_and_leaves_out_the_held_back_states():
    t=pd.read_csv(OPEN,dtype={'region_code':str}); held=u.kept_back()
    assert list(t.columns)==u.COLUMNS and not t.duplicated(u.KEY+['cause_group']).any() and t.notna().all().all()
    assert not set(t.region)&set(held.values()) and not set(t.region_code)&set(held) and set(t.crop)==set(u.CROPS.values()) and set(t.year)==set(u.YEARS)
    w=t.pivot_table(index=u.KEY,columns='cause_group',values='indemnity',aggfunc='sum')
    assert (w.drop(columns='all').sum(axis=1)-w['all']).abs().max()<.01 and set(w.columns)==set(u.groups().values())|{'all'}

@built
def test_readme_example_equals_the_built_file():
    """2012 corn in Nebraska; the README shows the same numbers from the raw rows with awk."""
    t=pd.read_csv(OPEN); r=t[(t.region=='NE')&(t.crop=='corn')&(t.year==2012)].set_index('cause_group')
    assert r.indemnity['drought']==pytest.approx(944729714.07) and r.indemnity['all']==pytest.approx(1197226914) and r.liability['all']==5926603362
    for name in ('README.md','README_TH.md'):
        text=(HERE/name).read_text(encoding='utf8')
        for x in ('944,729,714','5,926,603,362','1,197,226,914',f"{r.loss_percent['drought']:.2f}%"): assert x in text
