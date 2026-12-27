"""State loss cost by cause from RMA files: indemnity of a cause group / liability of ALL insured acres.
Indemnity by cause comes from colsom; liability comes from sobcov, because colsom only holds claims (README.md, section 3).
Writes data/usa_loss_open.csv and data/usa_loss_held_back.csv (states kept for one later test; do not open that file).
Run: python countries/usa/scripts/usa_loss.py FOLDER_WITH_ZIPS"""
import hashlib,sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import pandas as pd
HERE=Path(__file__).resolve().parents[1]
CROPS={'0011':'wheat','0018':'rice','0041':'corn','0081':'soybeans'}
YEARS=range(1989,2026)
COL='year st region cty county crop cropname plan planname cat stage cause causename month monthname loss_year pol_prem pol_ind planted endorsed liability premium prodprem subsidy stsub addsub efa determined indemnity lr'.split()
SOB='year st region cty county crop cropname plan planname cat delivery level pol_sold pol_prem pol_ind units units_ind qtype planted endorsed liability premium subsidy stsub addsub efa indemnity lr'.split()
NUM='pol_prem pol_ind planted endorsed liability premium subsidy determined indemnity'.split()
KEY=['region_code','region','crop','year']
COLUMNS=['country','region_code','region','crop','year','cause_group','indemnity','liability','loss_percent']
# U.S. Census regions, only for the states that pass `eligible`
CENSUS={'Midwest':'IA IL IN KS MI MN MO ND NE OH SD WI','South':'AR KY LA MS NC OK TN TX','West':'CA CO ID MT OR WA','Northeast':'PA'}

def groups():
    t=pd.read_csv(HERE/'cause_groups.csv',dtype=str,keep_default_na=False)
    assert t.code.is_unique
    return dict(zip(t.code,t.cause_group))

def read(path,columns):
    """One yearly file, the four crops only. Every row must have the layout's number of fields."""
    d=pd.read_csv(path,sep='|',header=None,dtype=str,encoding='latin-1',keep_default_na=False,quoting=3)
    if d.shape[1]!=len(columns): raise ValueError(f'{path}: {d.shape[1]} fields, layout has {len(columns)}')
    d.columns=columns
    if not d.lr.str.strip().ne('').any(): raise ValueError(f'{path}: last field is empty')
    d=d[d.crop.str.strip().isin(CROPS)].copy()
    for c in d.columns: d[c]=d[c].str.strip()
    for c in NUM:
        if c in d: d[c]=pd.to_numeric(d[c])
    d['year']=d.year.astype(int); d['crop']=d.crop.map(CROPS); d['region_code']=d.st
    return d

def tidy(col,sob,mapping=None):
    """Long table. Every insured state, crop and year has every group; a group without claims is 0.
    Negative indemnity (corrections and similar) is kept as it is, so that sums equal RMA's totals."""
    mapping=mapping or groups()
    new=set(col.cause)-set(mapping)
    if new: raise ValueError(f'cause codes without a group: {sorted(new)}')
    if sob[['liability','indemnity']].isna().any().any() or col.indemnity.isna().any(): raise ValueError('missing liability or indemnity')
    base=sob.groupby(KEY).liability.sum(); base=base[base>0]
    part=col.assign(cause_group=col.cause.map(mapping)).pivot_table(index=KEY,columns='cause_group',values='indemnity',aggfunc='sum',fill_value=0)
    lost=part.index.difference(base.index)
    if len(lost): raise ValueError(f'claims without liability: {list(lost)[:3]}')
    part=part.reindex(base.index,fill_value=0).reindex(columns=sorted(set(mapping.values())),fill_value=0)
    part['all']=part.sum(axis=1)
    t=part.rename_axis(columns='cause_group').stack().rename('indemnity').reset_index()
    t=t.merge(base.reset_index(),on=KEY,validate='m:1')
    t['loss_percent']=100*t.indemnity/t.liability; t['country']='USA'
    return t[COLUMNS].sort_values(['crop','region_code','year','cause_group'],ignore_index=True)

def kept_back():
    """{FIPS code: postal code} of the states in held_back.txt."""
    lines=(HERE/'held_back.txt').read_text(encoding='utf-8').splitlines()
    return {a.strip():b.strip() for a,_,b in (s.partition('#') for s in lines) if a.strip()}

def eligible(sob):
    """States insured in every year 1989-2021 with at least 0.5% of a crop's liability. Looks at liability only, never at loss."""
    s=sob[sob.year<=2021].groupby(['crop','region','year']).liability.sum(); s=s[s>0]
    n=s.groupby(['crop','region']).size(); share=s.groupby(['crop','region']).sum(); share=share/share.groupby('crop').transform('sum')
    return n[(n==33)&(share>=.005)].index

def held_back(states):
    """A third of the states of each census region (rounded), whole states, chosen by a hash of the postal code."""
    out=[]
    for names in CENSUS.values():
        s=sorted((x for x in names.split() if x in states),key=lambda x:hashlib.sha256(f'usa-held-back-1|{x}'.encode()).hexdigest())
        out+=s[:round(len(s)/3)]
    left=set(states)-set(' '.join(CENSUS.values()).split())
    if left: raise ValueError(f'states without a census region: {left}')
    return sorted(out)

def load(folder,years=YEARS):
    with ProcessPoolExecutor() as ex:
        return [pd.concat(ex.map(read,[Path(folder)/f'{n}_{y}.zip' for y in years],[c]*len(years)),ignore_index=True) for n,c in (('colsom',COL),('sobcov',SOB))]

if __name__=='__main__':
    if len(sys.argv)!=2: sys.exit(__doc__)
    col,sob=load(sys.argv[1]); t=tidy(col,sob); held=held_back(set(eligible(sob).get_level_values('region')))
    codes=dict(zip(sob.region_code,sob.region))
    assert {c:codes[c] for c in kept_back()}==kept_back() and held==sorted(kept_back().values()),'held-back states changed'
    is_held=t.region.isin(held)
    for name,part in (('open',t[~is_held]),('held_back',t[is_held])):
        f=HERE/f'data/usa_loss_{name}.csv'; part.to_csv(f,index=False,float_format='%.6f',lineterminator='\n')
        print(f.name,len(part),'rows',part.region.nunique(),'states',f'{f.stat().st_size/1e6:.1f} MB')
