"""A user's own rainfall file: read it, make one index per year, set terms and compare with a loss file.
The terms are set on the same years they are judged on."""
import csv,datetime as dt,math,os,pathlib,re,unicodedata
import numpy as np,pandas as pd
from .contract import payout,terms,premium
from .indices import longest_dry
from .trend import expected

NOTE='The terms were set on the same years they are judged on, so real results would look worse.'
FEW='Fewer than 10 usable years: no premium is given.'
SHORT='Fewer than 30 usable years: the premium is very uncertain.'
_NUMBER=re.compile(r'[+-]?([0-9]+(\.[0-9]*)?|\.[0-9]+)([eE][+-]?[0-9]+)?')

_CODES=(-99.9,-99.99,-999,-999.9,-999.99,-9999,-9999.9,-32768,-99999,-8888,-32767,-9999.99,-9999000)
_WORDS=('na','n/a','#n/a','nan','null','none','-')   # words people write for a missing value
_HUGE=1e15                                   # a number this large or larger, either sign, is a code too
_LOW_CODES=(-9,-9.9,-9.99,-88,-99)           # a code when every other value is 0 or more
_HIGH_CODES=(999,999.9,999.99,9999,9999.9,9999.99,99999)   # a code when far above every other value
_YEARLY_HIGH=(99,99.9,99.99)                 # the same, in a yearly file only: 99 mm on one day is ordinary rain
LOSS_IS='the percentage of the planted area that was lost; a record of yields or of money cannot be used as it is'
_DAY_LIMIT=2000                              # mm; the most ever measured on one day is about 1825 mm

_MONTHLY=('this file has one row per month, but only daily rain can be turned into yearly numbers here: add up the months of '
          'your season for each year in a spreadsheet, leave a year empty when one of these months has no value, and save '
          'the result with the header year,value')

def _bad(n,reason): raise ValueError(f'line {n}: {reason}')

def _bad_code(n,text): _bad(n,f'{text} looks like a code for a missing value, leave the cell empty')

def _codes_by_context(cells,high=_HIGH_CODES):
    """cells = [(line number, number or NaN, text)] of a whole rain file. Some numbers are codes only beside the others."""
    others=[w for _,w,_ in cells if w==w and w not in _LOW_CODES and w not in high]   # no code counts
    if not others: return
    none_below=min(others)>=0; big=max(map(abs,others))
    for n,v,text in cells:
        if (v in _LOW_CODES and none_below) or ((v in _LOW_CODES or v in high) and abs(v)>2*big): _bad_code(n,text)

def _lines(path):
    """(lines of a UTF-8 text file, a function that splits one line into cells, the header in lower case)."""
    if os.path.isdir(path): raise ValueError(f'this is a folder, a CSV file is needed: {path}')
    not_text=f'{path} is not a plain UTF-8 text file: save the table as CSV UTF-8'
    try:
        with open(path,encoding='utf-8-sig',newline='') as f: text=f.read()
    except FileNotFoundError: raise ValueError(f'file not found: {path}') from None
    except UnicodeDecodeError: raise ValueError(not_text) from None
    if '\0' in text: raise ValueError(not_text)
    lines=text.splitlines()
    first=lines[0] if lines else ''
    sep=';' if ';' in first else ','
    split=lambda line:[c.strip() for c in next(csv.reader([line],delimiter=sep))]
    head=tuple(c.lower() for c in split(first)) if first.strip() else ()
    return lines,split,head

def _rows(path,headers,wanted=None,meaning=''):
    """Returns (header, [(line number, key text, number or NaN)]). Stops at a bad header or a bad number of columns."""
    lines,split,head=_lines(path)
    if head not in headers: _bad(1,'the header must be '+' or '.join(','.join(h) for h in wanted or headers)+meaning)
    if not any(line.strip() for line in lines[1:]): raise ValueError('the file has a header but no rows')
    def rows():
        for n,line in enumerate(lines[1:],2):
            if not line.strip(): continue
            cells=split(line)
            if len(cells)!=2: _bad(n,'wrong number of columns, two are expected')
            yield n,cells[0],cells[1]
    return head,rows()

def _number(n,text):
    if text=='': return math.nan
    if text.casefold() in _WORDS: _bad(n,f'{text} is not a number, leave the cell empty for a missing value')
    if not _is_number(text):
        rest=text[:-1].strip()
        if text.endswith('%') and _is_number(rest): _bad(n,f'{text} has a percent sign, write {rest}')
        if re.fullmatch(r'[+-]?[0-9]{1,3}(,[0-9]{3})+\.[0-9]+',text):
            _bad(n,f'{text} has a comma between the thousands, write {text.replace(",","")}')
        _bad(n,'not a finite number (decimals use a point)')
    return float(text)

def _is_number(text): return bool(_NUMBER.fullmatch(text)) and math.isfinite(float(text))

def _check_year(n,y,what):
    """what = the words that name the value in the message."""
    if 2300<=y<=2700: _bad(n,f'{what} looks like a Buddhist year, write {y-543} (subtract 543)')
    if not 1800<=y<=2100: _bad(n,f'{what} is out of range')

def _year(n,text):
    if not re.fullmatch(r'[0-9]{4}',text): _bad(n,'bad year, four digits are expected')
    _check_year(n,int(text),f'year {text}')
    return int(text)

def _date(n,text):
    if re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}',text):
        _check_year(n,int(text[:4]),f'date {text}')
        try: return dt.date.fromisoformat(text)
        except ValueError: pass
    _bad(n,'bad date, YYYY-MM-DD is expected')

def _series(rows,key,check,what):
    out={}
    for n,k,v in rows:
        k=key(n,k); text=v; v=_number(n,text); check(n,v,text)
        if k in out: _bad(n,f'this {what} is given twice')
        out[k]=v
    return pd.Series(out,dtype=float).sort_index()

def _thousands(rows):
    """Stops when a point separates thousands: every value with a point looks like 1.192, the others are whole and below 1000."""
    point=[(n,t) for n,_,t in rows if '.' in t]; whole=[t for _,_,t in rows if t and '.' not in t]
    if (point and all(re.fullmatch(r'[1-9][0-9]{0,2}\.[0-9]{3}',t) for _,t in point)
        and whole and all(re.fullmatch(r'[0-9]{1,3}',t) for t in whole) and max(map(int,whole))>=100):
        n,t=point[0]; _bad(n,f'the point in {t} looks like a thousands separator, write {t.replace(".","")}')

def far_outside(values,k=10):
    """[(year, value)] of the values more than k interquartile ranges from the median."""
    v=values.dropna()
    if len(v)<10: return []
    low,mid,high=np.quantile(v.to_numpy(float),(.25,.5,.75))
    return [(int(y),float(x)) for y,x in v.items() if high>low and abs(x-mid)>k*(high-low)]

def far_outside_warnings(values,what='value'):
    return [f'Warning: the {what} of {y} is {x:g}, far outside the other years. If that is a code for a missing value, '
            'leave the cell empty.' for y,x in far_outside(values)]

def read_rain(path,yearly_only=False):
    """('daily', mm by date) for a date,mm file or ('yearly', value by year) for a year,value file. Empty = missing.
    yearly_only: the caller takes yearly values only, so a bad header asks for year,value."""
    head,rows=_rows(path,(('date','mm'),('year','value')),(('year','value'),) if yearly_only else None)
    cells=[]
    def code(n,v,text):
        if v in _CODES or abs(v)>=_HUGE: _bad_code(n,text)
        cells.append((n,v,text))
    if head==('year','value'):
        rows=list(rows)
        if ';' in _lines(path)[0][0]: _thousands(rows)
        kind,out='yearly',_series(rows,_year,code,'year')
    else:
        def check(n,v,text):
            code(n,v,text)
            if v<0: _bad(n,'negative mm')
        kind,out='daily',_series(rows,_date,check,'date')
    _codes_by_context(cells,_HIGH_CODES+_YEARLY_HIGH if kind=='yearly' else _HIGH_CODES)
    if kind=='daily':
        if len(out)>=12 and len({(d.year,d.month) for d in out.index})==len(out): raise ValueError(_MONTHLY)
        for n,v,text in cells:
            if v>_DAY_LIMIT: _bad(n,f'{text} mm is more rain than was ever measured on one day; if it is a code for a '
                                    'missing value, leave the cell empty')
    return kind,out

def read_loss(path):
    """Loss in percent by year from a year,loss file."""
    _,rows=_rows(path,(('year','loss'),),meaning=f', where loss is {LOSS_IS}')
    def check(n,v,text):
        if v<0 or v>100: _bad(n,f'loss must be between 0 and 100 percent, it is {LOSS_IS}')
    out=_series(rows,_year,check,'year')
    if 0<out.max()<=1: raise ValueError('the loss column looks like shares from 0 to 1: give percent, 12 instead of 0.12')
    return out

def is_yields(path):
    return _lines(path)[2]==('year','yield')

def read_yields(path):
    """(yield, expected yield, loss in percent), each by year, from a year,yield file, over the years with a yield.
    The loss is how far the yield falls short of the level the other years suggest."""
    _,rows=_rows(path,(('year','yield'),))
    cells=[]
    def check(n,v,text):
        if v in _CODES or abs(v)>=_HUGE: _bad_code(n,text)
        if v<0 and v not in _LOW_CODES: _bad(n,'a yield cannot be negative')
        cells.append((n,v,text))
    rows=list(rows)
    if ';' in _lines(path)[0][0]: _thousands(rows)
    out=_series(rows,_year,check,'year')
    _codes_by_context(cells,_HIGH_CODES)
    y=out.dropna()
    if len(y)<15:
        raise ValueError(f'only {len(y)} years have a yield; at least 15 are needed to work out what was to be expected '
                         'in each year')
    try: usual=pd.Series(expected(y.to_numpy(float),y.index.to_numpy(float)),index=y.index)
    except ValueError:
        raise ValueError('the yield expected in each year cannot be worked out from this record: too many years share '
                         'the same value or lie far apart') from None
    none=usual[usual<=1e-9*y.median()]
    if len(none):
        raise ValueError(f'the yield expected in {int(none.index[0])} comes out at zero, so no loss can be worked out: '
                         'check the values around that year, and whether all yields are in the same unit')
    loss=100*(1-y/usual).clip(lower=0)
    loss[loss<1e-7]=0.
    return y,usual,loss

COUNTRY_HEADER=('country','region_code','region','crop','year','planted','harvested','production','loss_percent')

def is_country_loss(path):
    return _lines(path)[2]==COUNTRY_HEADER

def _fold(text):
    """A name as it is compared: no accents (U+0300 to U+036F, so Thai marks stay), no case."""
    return ''.join(c for c in unicodedata.normalize('NFD',text.strip()) if not '\u0300'<=c<='\u036f').casefold()

def _kept_back(path):
    """Region codes in held_back.txt in the folder of the file or in the folder above it."""
    folder=pathlib.Path(path).resolve().parent
    codes=set()
    for f in (folder/'held_back.txt',folder.parent/'held_back.txt'):
        if f.is_file():
            codes|={c for c in (_fold(line.split('#')[0]) for line in f.read_text(encoding='utf-8-sig').splitlines()) if c}
    return codes

def _one_of(option,given,choices,of=''):
    what=f'{option} is needed for a country file' if given is None else f'unknown {option} "{given}"'
    raise ValueError(f'{what}{of}, one of: '+'; '.join(sorted(choices)))

def read_country_loss(path,region,crop):
    """(country, region, crop, loss in percent by year) from a file with the nine country columns. NaN = no loss figure.
    A region kept back by a held_back.txt is refused before its loss is looked at."""
    lines,split,head=_lines(path)
    if head!=COUNTRY_HEADER: _bad(1,'the header must be '+','.join(COUNTRY_HEADER))
    if not any(line.strip() for line in lines[1:]): raise ValueError('the file has a header but no rows')
    rows=[]
    for n,line in enumerate(lines[1:],2):
        if not line.strip(): continue
        cells=split(line)
        if len(cells)!=len(head): _bad(n,'wrong number of columns, nine are expected')
        rows.append((n,dict(zip(head,cells))))
    key=_fold
    kept=_kept_back(path)
    wanted=None if region is None else key(region)
    held=kept|{key(r['region']) for _,r in rows if key(r['region_code']) in kept}
    if wanted in held:
        raise ValueError(f'region {region.strip()} is kept back by agreement, so that an index can still be tested '
                         'on data nobody has tuned on')
    open_rows=[(n,r) for n,r in rows if key(r['region_code']) not in kept]
    here=[(n,r) for n,r in open_rows if wanted in (key(r['region_code']),key(r['region']))]
    if not here: _one_of('--region',region,{r['region'] for _,r in open_rows})
    if len({r['region_code'] for _,r in here})>1:
        raise ValueError(f'--region {region.strip()} fits more than one region, give the region code')
    chosen=[(n,r) for n,r in here if crop is not None and key(r['crop'])==key(crop)]
    if not chosen: _one_of('--crop',crop,{r['crop'] for _,r in here},f' for region {here[0][1]["region"]}')
    if len({r['crop'] for _,r in chosen})>1: raise ValueError(f'--crop {crop.strip()} fits more than one crop')
    def check(n,v,text):
        if v<0 or v>100: _bad(n,'loss must be between 0 and 100 percent')
    loss=_series(((n,r['year'],r['loss_percent']) for n,r in chosen),_year,check,'year')
    first=chosen[0][1]
    return first['country'],first['region'],first['crop'],loss

def season_index(daily,index,first_month=7,last_month=10):
    """index: 'total' (mm), 'driest30' (mm, lowest 6 consecutive 5-day periods) or 'run' (periods under 10 mm).
    Returns (values by year, [(year, missing days)])."""
    if index not in ('total','driest30','run'): raise ValueError('index must be total, driest30 or run')
    if not (1<=first_month<=12 and 1<=last_month<=12): raise ValueError('months must be between 1 and 12')
    if first_month>last_month: raise ValueError('a season that crosses the new year is not supported')
    values={}; missing=[]
    if len(daily):
        rain={d:float(v) for d,v in daily.items()}
        for y in range(min(rain).year,max(rain).year+1):
            periods=[]; gaps=0
            for m in range(first_month,last_month+1):
                end=(dt.date(y+(m==12),m%12+1,1)-dt.timedelta(1)).day
                for p in range(6):
                    days=range(5*p+1,(5*p+5 if p<5 else end)+1)
                    v=[rain.get(dt.date(y,m,d),math.nan) for d in days]
                    gaps+=sum(math.isnan(x) for x in v); periods.append(sum(v))
            if gaps: missing.append((y,gaps)); continue
            x=np.array(periods)
            if index=='total': values[y]=x.sum()
            elif index=='driest30': values[y]=min(x[i:i+6].sum() for i in range(len(x)-5))
            else: values[y]=longest_dry(x)
    return pd.Series(values,dtype=float),missing

def run_contract(values,dry_is='low',pay_share=20,loss=None):
    """values by year in natural units. Returns a dict; trigger and exit are in natural units."""
    if dry_is not in ('low','high'): raise ValueError("dry_is must be 'low' or 'high'")
    if not 5<=pay_share<=50: raise ValueError('pay share must be between 5 and 50')
    if loss is not None:
        loss=loss.dropna()
        if ((loss<0)|(loss>100)).any(): raise ValueError('loss must be between 0 and 100 percent')
    values=values.dropna().sort_index(); n=len(values)
    r=dict(years=n,values=values,trigger=None,exit=None,payments=None,burn_cost=None,premium=None,
           warnings=[],note=NOTE,comparison=None)
    if n<10: r['warnings'].append(FEW)
    else:
        if n<30: r['warnings'].append(SHORT)
        sign=-1 if dry_is=='low' else 1
        x=sign*values.to_numpy(float)
        t,e=terms(x,q_trigger=1-pay_share/100,q_exit=1-pay_share/400)
        pay=payout(x,t,e)
        r.update(trigger=sign*t,exit=sign*e,payments=pd.Series(pay,index=values.index),
                 burn_cost=float(pay.mean()),premium=premium(pay))
    if loss is not None:
        years=[] if r['payments'] is None else [y for y in r['payments'].index if y in loss.index]
        if len(years)<10: r['warnings'].append('Fewer than 10 years with both a payment result and a known loss: no comparison.')
        else:
            m=len(years); k=math.floor(0.2*m+0.5)
            worst=sorted(years,key=lambda y:(-loss[y],y))[:k]
            paid={y for y in years if r['payments'][y]>0}
            hit=len(paid&set(worst))
            r['comparison']=dict(years=m,worst=k,paid=len(paid),hit=hit,worst_not_paid=k-hit,chance_hit=len(paid)*k/m)
    return r

def missing_loss_warnings(loss):
    """Sentences for losses of 99, 99.9 or 99.99 percent far above the others; loss in percent by year."""
    percent=[(int(y),round(float(v),6)) for y,v in loss.dropna().items()]
    other=[v for _,v in percent if v not in _YEARLY_HIGH]
    return [f'Warning: the loss of {y} is {v:g}%, far above the other years. If that is a code for a missing value, '
            'leave the cell empty.' for y,v in percent if other and v in _YEARLY_HIGH and v>2*max(other)]

def shares_warning(loss):
    """A sentence when nearly all losses look like shares and one or a few like percent, else None."""
    v=loss.dropna(); v=v[v>0]
    if len(v)>=10 and v.max()>1 and (v<=1).mean()>=.9:
        return 'Warning: nearly all losses are 1 percent or lower. If they are shares from 0 to 1, write 12 instead of 0.12 in every year.'

def yields_warning(loss):
    """A sentence when the smallest loss is more than half the usual one, as in a record of yields, else None."""
    v=loss.dropna()
    if len(v)>=10 and v.min()>.5*v.median():
        return ('Warning: even the year with the smallest loss lost more than half as much as a usual year, which is rare in a '
                'loss record. If these numbers are yields, the result is upside down: the best harvests count as the worst years.')

def refuse_overwrite(out,*inputs,option='--out'):
    for f in inputs:
        if out and f and os.path.exists(out) and os.path.exists(f) and os.path.samefile(out,f):
            raise ValueError(f'{option} {out} is one of the files to read and would be overwritten: give another name')
