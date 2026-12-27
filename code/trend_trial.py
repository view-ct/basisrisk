"""Plan P58: what does taking the trend out of index and loss do? Made-up records.
usage: trend_trial.py   (from the repository root)"""
import pathlib
import numpy as np
from basisrisk.trend import level
from basisrisk.score import judged_payments,score
from basisrisk.bench import both_follow_years

ROOT=pathlib.Path(__file__).parents[1]
RECORDS=300
TS=(44,30)
PAIRS=(('A','noise'),('A','real'),('C','noise'),('C','real'),('B','calendar'),('B','drifting noise'),('B','drifting real'))
USELESS=(('A','noise'),('C','noise'),('B','drifting noise'))

def made(T):
    """(years, losses by name, indices by name); each (records, years), high index = bad."""
    rng=np.random.default_rng(1)
    z=rng.standard_normal((RECORDS,T)); e=rng.standard_normal((RECORDS,T)); u=np.arange(T)/(T-1); years=1981+np.arange(T)
    A=np.clip(.10*np.maximum(0,z)+.05*np.maximum(0,z-1),0,.9)
    B=np.clip(A+.10*u,0,.9)
    C=A.copy(); C[:,T//2]=.7
    index={'noise':e,'real':.6*z+.8*e,'drifting noise':e+2*u,'drifting real':.6*z+.8*e+2*u,
           'calendar':np.tile(years.astype(float),(RECORDS,1))}
    return years,dict(A=A,B=B,C=C),index

def detrended(v,years):
    """The series without its slowly changing level, the mean of the level put back. v: (records, years)."""
    lev=level(v,years)
    return v-lev+lev.mean(-1,keepdims=True)

def nothing_left(after,before):
    return np.ptp(after,axis=-1)<=1e-9*np.ptp(before,axis=-1)

def scored(x,L,years):
    """Score of one record, None if it cannot be worked out."""
    try: s=score(judged_payments(x),L,n=1000,seed=1)
    except ValueError: return None
    p=s['random_p']; low=s['low']
    good=p is not None and p<=.05
    return dict(rib=s['rib'],by_luck=good,praised=good and low is not None and low>0,
                follow=both_follow_years(x,L,years))

def pair(T,loss,name,data=None):
    """Both ways of one pair: dict with 'before', 'after' (lists, None where no score), 'error', 'nothing', 'mean_loss'."""
    years,losses,index=data or made(T)
    L=losses[loss]; x=index[name]
    x2=detrended(x,years); L2=np.clip(detrended(L,years),0,1); gone=nothing_left(x2,x)
    out=dict(before=[],after=[],error=dict(before=0,after=0),nothing=dict(before=0,after=int(gone.sum())),
             mean_loss=(float(np.median(L.mean(1))),float(np.median(L2.mean(1)))))
    for way,xs,ls,skip in (('before',x,L,np.zeros(len(x),bool)),('after',x2,L2,gone)):
        for i in range(len(x)):
            r=None if skip[i] else scored(xs[i],ls[i],years)
            if r is None and not skip[i]: out['error'][way]+=1
            out[way].append(r)
    return out

def share(rows,key):
    return np.mean([r[key] for r in rows]) if rows else np.nan

def num(v,form):
    return '-' if np.isnan(v) else form%v

def lines(T,loss,name,got):
    """The two table rows and the difference line of one pair."""
    table=[]
    for way in ('before','after'):
        rows=[r for r in got[way] if r is not None]
        means=['%.4f'%v for v in got['mean_loss']] if way=='after' else ['-','-']
        table.append('%3d %-2s %-15s %-7s %6d %8d %6d %9s %8s %8s %8s %9s %9s'%((T,loss,name,way,len(rows),
                     got['nothing'][way],got['error'][way],
                     num(np.median([r['rib'] for r in rows]) if rows else np.nan,'%+.3f'),
                     num(share(rows,'by_luck'),'%.3f'),num(share(rows,'praised'),'%.3f'),
                     num(share(rows,'follow'),'%.3f'))+tuple(means)))
    d=[abs(a['rib']-b['rib']) for b,a in zip(got['before'],got['after']) if a is not None and b is not None]
    diff='%3d %-2s %-15s %6d %9s'%(T,loss,name,len(d),num(np.median(d) if d else np.nan,'%.3f'))
    return table,diff

def verdicts(T,got):
    """The lines fixed before the result, for one T."""
    out=[]
    for loss,name in USELESS:
        v=share([r for r in got[loss,name]['after'] if r is not None],'by_luck')
        out.append('%s T=%d useless %s %s: share with random_p<=0.05 after %.3f (limit 0.10)'
                   %('PASS  ' if v<=.10 else 'MISSES',T,loss,name,v))
    before,after=(share([r for r in got['A','real'][w] if r is not None],'praised') for w in ('before','after'))
    if before==0: out.append('T=%d real index A real: cannot be judged (praised share before is 0, after %.3f)'%(T,after))
    else: out.append('%s T=%d real index A real: praised share after %.3f / before %.3f = %.3f (at least 0.5)'
                     %('PASS  ' if after/before>=.5 else 'MISSES',T,after,before,after/before))
    n=sum(r['praised'] for r in got['B','calendar']['after'] if r is not None)
    out.append('%s T=%d calendar as index: praised after in %d records (none allowed)'%('PASS  ' if n==0 else 'MISSES',T,n))
    return out

def main():
    table=[]; diffs=[]; verdict=[]
    for T in TS:
        data=made(T); got={}
        for loss,name in PAIRS:
            got[loss,name]=pair(T,loss,name,data)
            a,b=lines(T,loss,name,got[loss,name]); table+=a; diffs.append(b)
        verdict+=verdicts(T,got)
    out=['Made-up data. What the loss follows is known. The method (basisrisk/trend.py) was fixed before; nothing is',
         'chosen from this table. No real yields, no loss file, no rain.',
         '',
         '300 records for each number of years T. Losses: A about half the years 0; B = A plus a rise of 0.10; C = A with a',
         'loss of 0.7 in the middle year. Indices (high = bad): noise; real (follows what drives the loss); drifting = plus a',
         'rise of 2; calendar = the year itself. before = as they are; after = trend taken out of index and loss.',
         'scored = records with a score; nothing = nothing is left of the index, so no score; error = score cannot be',
         'worked out. The three shares are of the records scored: luck = share with random_p<=0.05; praised = share the',
         'tool would praise; follow = index and loss both follow the calendar year. mean loss = median over records of the',
         'average loss before and after taking out the trend (after clipping at 0), for information.',
         '',
         '%3s %-2s %-15s %-7s %6s %8s %6s %9s %8s %8s %8s %9s %9s'%('T','L','index','way','scored','nothing','error',
                                                               'median','luck','praised','follow','loss bef','loss aft')]
    out+=table+['','Median |score after - score before| over the records with both:',
                '%3s %-2s %-15s %6s %9s'%('T','L','index','both','median')]+diffs
    out+=['','Fixed before the result.']+verdict
    (ROOT/'results/trend_trial.txt').write_text('\n'.join(out)+'\n',encoding='utf8',newline='\n')
    print('\n'.join(out))

if __name__=='__main__': main()
