"""How much do a few missing days change the score? A trial with made-up losses on station rain (plan P67).
No loss record of any place is read and the tool is not changed."""
import calendar,datetime as dt,pathlib
import numpy as np,pandas as pd
from basisrisk.score import ceiling_payments,gains,judged_payments

ROOT=pathlib.Path(__file__).resolve().parents[1]
STATIONS=('Loei','Sakon Nakhon','Khon Kaen','Mukdahan','Nakhon Ratchasima','Surin')
COUNTS=(8,8,6,8,7,7)                       # complete seasons of 44 that the plan expects, in the order of STATIONS
NS=(1,2,5,10); WAYS=('scattered','block','wettest'); TREATMENTS=('zero','mean'); INDICES=('total','driest30')
DAYS=123; SEASONS=30; DAMAGED=15

def _periods():
    """(123 days, 24 periods of July-October): 1 where the day belongs to the period."""
    M=np.zeros((DAYS,24)); day=0
    for i,m in enumerate((7,8,9,10)):
        for d in range(1,calendar.monthrange(2001,m)[1]+1):
            M[day,6*i+min((d-1)//5,5)]=1; day+=1
    return M
PERIODS=_periods()
WINDOWS=np.array([[1. if i<=p<i+6 else 0. for i in range(19)] for p in range(24)])   # 30 days = 6 periods

def index_values(days):
    """days (..., 123) -> {'total', 'driest30'}, as season_index defines them."""
    p=days@PERIODS
    return dict(total=p.sum(-1),driest30=(p@WINDOWS).min(-1))

def complete_seasons():
    """(mm of each complete season, shape (44, 123); [(station, year)]), each station scaled to the common mean total."""
    folder=ROOT/'data_extra'/'ghcn_daily'
    names=pd.read_csv(folder/'stations.csv')
    rain=pd.read_csv(folder/'rain.csv',dtype={'qflag':str})
    rain=rain[rain.qflag.isna()&rain.mm.notna()]
    rows=[]; labels=[]; station_of=[]
    for i,name in enumerate(STATIONS):
        code=names.station[names.name==name].item()
        r=rain[rain.station==code]; by_day=dict(zip(r.date,r.mm))
        for y in range(1981,2025):
            first=dt.date(y,7,1)
            v=[by_day.get(str(first+dt.timedelta(k))) for k in range(DAYS)]
            if all(x is not None for x in v): rows.append(v); labels.append((name,y)); station_of.append(i)
    days=np.array(rows,float); station_of=np.array(station_of)
    counts=tuple(int((station_of==i).sum()) for i in range(len(STATIONS)))
    if counts!=COUNTS: raise SystemExit(f'complete seasons per station are {counts}, expected {COUNTS}')
    totals=days.sum(1); common=totals.mean()
    for i in range(len(STATIONS)): days[station_of==i]*=common/totals[station_of==i].mean()
    return days,labels

def draw(rng,days,ns=NS):
    """One made-up record: the seasons drawn, the gamma part of the loss, and the days taken away."""
    seasons=rng.choice(len(days),SEASONS,replace=False)
    base=rng.gamma(1.5,0.05,SEASONS)
    damaged=rng.choice(SEASONS,DAMAGED,replace=False)
    gone={}
    for N in ns:
        m=rng.integers(1,N+1,DAMAGED) if N else np.zeros(DAMAGED,int)
        for way in WAYS: gone[N,way]=np.zeros((SEASONS,DAYS),bool)
        for s,k in zip(damaged,m):
            gone[N,'scattered'][s,rng.choice(DAYS,k,replace=False)]=True
            start=rng.integers(0,DAYS-k+1); gone[N,'block'][s,start:start+k]=True
            gone[N,'wettest'][s,np.argsort(-days[seasons[s]],kind='stable')[:k]]=True
    return seasons,base,gone

def treated(complete,gone,treatment):
    """The days of the seasons (30, 123) with the missing days filled in."""
    if treatment=='zero': return np.where(gone,0.,complete)
    recorded=np.where(gone,0.,complete).sum(1)/(~gone).sum(1)
    return np.where(gone,recorded[:,None],complete)

def _score(x,loss):
    a,b=gains(judged_payments(-x),loss,ceiling_payments(loss))
    return float(a/b) if b>1e-12 and np.isfinite(a) else np.nan

def differences(days,seasons,base,gone,ns=NS):
    """{(index, N, way, treatment) and (index, 'left out'): score of the variant minus score of the complete record}."""
    complete=days[seasons]; full=index_values(complete)
    loss={i:np.clip(base+0.25*(full[i]<full[i].mean()-0.8*full[i].std()),0,0.9) for i in INDICES}
    ref={i:_score(full[i],loss[i]) for i in INDICES}
    out={}
    for N in ns:
        for way in WAYS:
            for t in TREATMENTS:
                v=index_values(treated(complete,gone[N,way],t))
                for i in INDICES: out[i,N,way,t]=_score(v[i],loss[i])-ref[i]
    keep=~gone[ns[0],WAYS[0]].any(1)                     # the same seasons are damaged for every N and way
    for i in INDICES:
        out[i,'left out']=(_score(full[i][keep],loss[i][keep]) if not keep.all() else ref[i])-ref[i]
    return out

def check_fast(days,labels,n=20,seed=67):
    """Check (a): the matrix values equal season_index on the same days as a daily series."""
    from basisrisk.userdata import season_index
    rng=np.random.default_rng(seed); seasons,_,gone=draw(rng,days,ns=(10,))
    worst=0.
    for k,s in enumerate(range(n)):
        complete=days[seasons]
        filled=treated(complete,gone[10,WAYS[k%3]],'mean')
        for data in (complete,filled):
            y=labels[seasons[s]][1]
            series=pd.Series(data[s],index=[dt.date(y,7,1)+dt.timedelta(j) for j in range(DAYS)])
            for i in INDICES:
                worst=max(worst,abs(season_index(series,i)[0][y]-index_values(data[s])[i]))
    if not worst<=1e-9: raise SystemExit(f'check (a) failed: the fast values differ by {worst:g}')
    return worst

def check_nothing_taken(days,records=5,seed=67):
    """Check (c): with no days taken away every difference is 0."""
    rng=np.random.default_rng(seed)
    for _ in range(records):
        d=differences(days,*draw(rng,days,ns=(0,)),ns=(0,))
        bad={k:v for k,v in d.items() if not abs(v)<=1e-12}
        if bad: raise SystemExit(f'check (c) failed: {bad}')

def run(records=1000,seed=67):
    days,labels=complete_seasons()
    check_fast(days,labels); check_nothing_taken(days)
    rng=np.random.default_rng(seed); used=[]; left=0
    for _ in range(records):
        d=differences(days,*draw(rng,days))
        if all(np.isfinite(v) for v in d.values()): used.append(d)
        else: left+=1
    table={}
    for key in used[0]:
        d=np.array([u[key] for u in used])
        table[key]=(float(np.median(d)),float(np.median(np.abs(d))),float((np.abs(d)>0.25).mean()))
    return table,len(used),left,labels

def meets(table,N):
    for i in INDICES:
        for way in ('scattered','block'):
            _,size,share=table[i,N,way,'mean']
            if not (size<=0.05 and share<=0.05): return False
        if not table[i,N,'wettest','mean'][1]<=table[i,'left out'][1]: return False
    return True

def report(table,used,left,labels):
    counts=', '.join(f'{s} {sum(1 for n,_ in labels if n==s)}' for s in STATIONS)
    out=['Missing days: a trial with made-up losses on station rain (plan P67). No loss record of any place is read.',
         f'Complete seasons of July to October, 1981 to 2024: {len(labels)} ({counts}).',
         f'Made-up records: {used} used, {left} left out because a score could not be worked out.',
         'd = score with missing days minus score of the complete record of 30 seasons; 15 of the 30 seasons lose days.',
         '',f'{"index":<10}{"N":>4}  {"way":<10}{"treatment":<10}{"median d":>10}{"median |d|":>12}{"share |d|>0.25":>16}']
    row=lambda i,N,way,t,v: f'{i:<10}{N:>4}  {way:<10}{t:<10}{v[0]:>10.3f}{v[1]:>12.3f}{v[2]:>16.3f}'
    for i in INDICES:
        out+=[row(i,N,way,t,table[i,N,way,t]) for N in NS for way in WAYS for t in TREATMENTS]
        out.append(row(i,'-','-','left out',table[i,'left out']))
    good=[N for N in NS if meets(table,N)]
    out+=['',(f'By the rule fixed before, the largest N that may be offered with treatment mean is {max(good)}.' if good
              else 'By the rule fixed before, none of N = 1, 2, 5, 10 may be offered with treatment mean.')]
    return '\n'.join(out)+'\n'

if __name__=='__main__':
    text=report(*run())
    (ROOT/'results'/'missing_days.txt').write_text(text,encoding='utf-8',newline='\n')
    print(text)
