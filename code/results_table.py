"""Plan P28: one table of the indices tried on the nine training provinces, which others can extend. Not a ranking.
usage: results_table.py   (from the repository root)"""
import csv,io,json,math,pathlib,sys
import numpy as np,pandas as pd
from panel import R
from index_table import NINE,YEARS,rib,rib_parts,pay_years,fixed
from contract_final import damaged_years

COLUMNS=['name','RIB','95% low','95% high','paid','hits','chance','tries','source','licence','first shown']
KEYS=('name','bad','source','licence','window','tries')
UNREAD='terms not read at the source'
CHIRPS=('CHIRPS v3, Climate Hazards Center, UC Santa Barbara, doi:10.15780/G2JQ0P',UNREAD)
NOAA=('NOAA STAR blended vegetation health, weekly means by province (code/fetch_vhi.py)',UNREAD)
BOTH=('CHIRPS v3 and NOAA STAR vegetation health',f'CHIRPS: {UNREAD}; NOAA STAR: {UNREAD}')
ERA5=('ERA5-Land (Munoz Sabater 2019), Copernicus Climate Change Service, doi:10.24381/cds.e2161bac','CC BY 4.0')
# column of the stored payments -> (name, tries, source and licence); the baselines come first, in this order
OURS={'r':('R: driest 30 days (I2), CHIRPS [baseline]','baseline',CHIRPS),
      't':('T: total rain Jul-Oct (I1), CHIRPS','baseline',CHIRPS),
      'e':('E: driest 30 days (I2), ERA5-Land rain','baseline',ERA5),
      'v':('V: greenness, -SMN',9,NOAA),
      'd':('D: greenness, -SMN, trend removed',9,NOAA),
      'h':('H: warm surface, SMT',9,NOAA),
      'c':('C: z(-SMN) and z(SMT), mean',9,NOAA),
      'm':('M: half R + half V',9,BOTH),
      's':('S: dry soil water Sep-Oct, ERA5-Land',9,ERA5)}
BASELINES=3
FIRST='2026-12-26'        # first commit of results/index_table.txt and results/soil_index.txt (Bangkok time)
NONE_BETTER='No index here is shown to be better than no insurance: every interval includes 0 or lies below it.'
ABOVE=('Nine provinces of north-east Thailand, 42 years, all seen before. '+NONE_BETTER
       +' A high place here proves nothing.')
BELOW=['R was picked on these same provinces and lost its advantage on six others (13 hits against 12.1 by chance).',
       "The ceiling pays on province loss. A farmer's own basis risk is larger and cannot be measured here."]

def stored():
    """(loss, ceiling, {column: payments}), each (province, year)."""
    a=pd.read_csv(R/'results/index_table.csv'); b=pd.read_csv(R/'results/soil_index.csv')
    def grid(d,c): return d.pivot(index='province',columns='year',values=c).loc[NINE,YEARS].to_numpy(float)
    L=grid(a,'loss'); assert np.abs(grid(b,'loss')-L).max()<1e-9
    return L,grid(a,'ceiling'),{k:grid(b if k in ('s','e') else a,'pay_'+k) for k in OURS}

def submission(folder):
    """(about, payments (province, year)) of submissions/NAME/. Every problem is a ValueError that names the folder."""
    def bad(reason): raise ValueError(f'submissions/{folder.name}: {reason}')
    try:
        about=json.loads((folder/'about.json').read_text(encoding='utf-8-sig'))
        d=pd.read_csv(folder/'index.csv',encoding='utf-8-sig',dtype=str,keep_default_na=False)
    except (OSError,ValueError) as e: bad('index.csv and about.json are needed ('+' '.join(str(e).split())+')')
    if not isinstance(about,dict) or set(about)!=set(KEYS): bad('about.json needs exactly the keys '+', '.join(KEYS))
    if about['bad'] not in ('low','high'): bad('"bad" must be "low" or "high"')
    if type(about['tries']) is not int or about['tries']<1: bad('"tries" must be a whole number of at least 1')
    for k in ('name','source','licence','window'):
        if not isinstance(about[k],str) or not about[k].strip(): bad(f'"{k}" must be a text')
    if list(d.columns)!=['province','year','value']: bad('the header of index.csv must be province,year,value')
    values={}
    for p,y,v in d.itertuples(index=False):
        if p not in NINE: bad(f'"{p}" is not one of the nine provinces ({", ".join(NINE)})')
        if not (y.isdigit() and int(y) in YEARS): bad(f'year "{y}" is not one of the 42 years (1982-2024 without 1994)')
        try: x=float(v)
        except ValueError: x=math.nan
        if not math.isfinite(x): bad(f'no finite value for {p} {y}')
        if (p,int(y)) in values: bad(f'{p} {y} is given twice')
        values[p,int(y)]=x
    for p in NINE:
        lost=[y for y in YEARS if (p,y) not in values]
        if lost: bad(f'{p} has no value for {lost[0]} ({len(lost)} of 42 years missing)')
    sign=1 if about['bad']=='high' else -1
    return about,np.array([pay_years(fixed(sign*np.array([values[p,y] for y in YEARS]))) for p in NINE])

def build(folder=R/'submissions'):
    """The rows of the table: baselines first, then the rest by name (never by score)."""
    L,ceil,ours=stored()
    worst=np.stack([damaged_years(100*L[j])['9'] for j in range(len(NINE))])
    draw=np.random.default_rng(1).integers(0,len(YEARS),(10000,len(YEARS)))
    Ld=L[:,draw]; Cd=ceil[:,draw]
    def row(name,pay,tries,source,licence,first):
        a,b=rib_parts(pay[:,draw],Ld,Cd); low,high=np.quantile(a[b>0]/b[b>0],(.025,.975))
        got=pay>0; paid=int(got.sum())
        return dict(zip(COLUMNS,(name,float(rib(pay,L,ceil)),float(low),float(high),paid,int((got&worst).sum()),
                                 paid*9/len(YEARS),tries,source,licence,first)))
    rows=[row(name,ours[k],tries,*src,FIRST) for k,(name,tries,src) in OURS.items()]
    rest=rows[BASELINES:]
    for f in sorted(p for p in pathlib.Path(folder).iterdir() if p.is_dir()):
        about,pay=submission(f)
        rest.append(row(about['name'],pay,about['tries'],about['source'],about['licence'],'-'))
    return rows[:BASELINES]+sorted(rest,key=lambda r:r['name'])

def render(rows):
    """(text of results_table.csv, text of results_table.md)."""
    wrong=[r['name'] for r in rows if r['95% low']>0]
    if wrong:
        raise ValueError('to the maintainers: the interval of '+', '.join(wrong)+' lies above 0, so the sentence "'
                         +NONE_BETTER+'" is not true any more. Check the row and change the text by hand; '
                         'no table is written.')
    def cell(k,v):
        if k in ('RIB','95% low','95% high'): return f'{v:+.3f}'
        if k=='chance': return f'{v:.1f}'
        return ' '.join(str(v).split())
    cells=[[cell(k,r[k]) for k in COLUMNS] for r in rows]
    for name,v in (('no insurance: 0','0'),('pays on province loss: 1','1')):
        cells.append([name,v]+['']*(len(COLUMNS)-2))
    out=io.StringIO(); csv.writer(out,lineterminator='\n').writerows([COLUMNS]+cells)
    line=lambda c:'| '+' | '.join(v.replace('|','\\|') for v in c)+' |'
    md=['# Indices tried on the nine training provinces','',ABOVE,'',line(COLUMNS),line(['---']*len(COLUMNS))]
    md+=[line(c) for c in cells]
    for text in BELOW: md+=['',text]
    return out.getvalue(),'\n'.join(md)+'\n'

def main():
    try: texts=render(build())
    except ValueError as e: print(f'error: {e}',file=sys.stderr); return 2
    for name,text in zip(('results_table.csv','results_table.md'),texts):
        (R/'results'/name).write_text(text,encoding='utf8',newline='\n')
    print(texts[1])
    return 0

if __name__=='__main__': sys.exit(main())
