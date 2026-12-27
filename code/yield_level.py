"""Plan P56: how close is a loss worked out from a yield record? Made-up records with a known loss.
usage: yield_level.py   (from the repository root)"""
import pathlib
import numpy as np
from basisrisk.trend import expected
from basisrisk.score import judged_payments,ceiling_payments,gains,worst_years

ROOT=pathlib.Path(__file__).parents[1]
RECORDS=500
TS=(44,30,15)
CASES=('flat','rise','jump','curve','disaster middle','disaster first','disaster last')
WAYS=('chosen','half','all','line')
SCORED=CASES[:4]
SHARES=dict(chosen={},half=dict(share=.5),all=dict(share=1.))

def draws(T):
    rng=np.random.default_rng(1)
    z=rng.standard_normal((RECORDS,T)); e=rng.standard_normal((RECORDS,T))
    return z,e

def made(T,case,z):
    """(years, yield, true loss, position of the disaster year or None)."""
    k=np.arange(T); years=1981+k
    L=np.clip(.10*np.maximum(0,z)+.05*np.maximum(0,z-1),0,.9)
    m={'flat':np.full(T,100.),'rise':100+100*k/(T-1),'jump':np.where(k<T//2,100.,140.),
       'curve':100+100*(k/(T-1))**2}.get(case,100+100*k/(T-1))
    y=m*(1-L+.05*np.maximum(0,-z))
    at=None
    if case.startswith('disaster'):
        at=dict(middle=T//2,first=0,last=T-1)[case.split()[1]]
        L=L.copy(); L[:,at]=.7; y[:,at]=m[at]*(1-.7)
    return years,y,L,at

def lines(y,years):
    """Ordinary least-squares straight line through the other years, read at each year."""
    out=np.empty_like(y); x=years.astype(float)
    for t in range(len(x)):
        a=np.delete(x,t); b=np.delete(y,t,axis=1); da=a-a.mean()
        slope=(b*da).sum(1)/(da*da).sum()
        out[:,t]=b.mean(1)+slope*(x[t]-a.mean())
    return out

def expectations(y,years,way):
    """(expected yields, mask of records for which they could be worked out)."""
    if way=='line': return lines(y,years),np.ones(len(y),bool)
    try: return expected(y,years,**SHARES[way]),np.ones(len(y),bool)
    except ValueError: pass
    out=np.full_like(y,np.nan); ok=np.ones(len(y),bool)
    for i in range(len(y)):
        try: out[i]=expected(y[i],years,**SHARES[way])
        except ValueError: ok[i]=False
    return out,ok

def estimate(y,years,way):
    """(estimated loss of the used records, mask of used records, left out for the error, for expected <= 0)."""
    exp,ok=expectations(y,years,way)
    low=ok&(np.nan_to_num(exp,nan=1.)<=0).any(1)
    use=ok&~low
    return np.maximum(0,1-y[use]/exp[use]),use,int((~ok).sum()),int(low.sum())

def table1_row(T,case,way,z):
    years,y,L,at=made(T,case,z)
    E,use,error,low=estimate(y,years,way)
    L=L[use]; d=100*(E-L)
    worst=np.array([worst_years(l) for l in L]); found=np.array([worst_years(v) for v in E])
    share=(worst&found).sum()/worst.sum()
    values=(d.mean(),np.abs(d)[worst].mean(),share,np.abs(d[:,0]).mean(),np.abs(d[:,-1]).mean())
    disaster='-' if at is None else '%+.3f'%d[:,at].mean()
    line='%3d %-15s %-6s %7d %7d %+11.3f %11.3f %11.3f %11.3f %11.3f %11s'%((T,case,way,error,low)+values+(disaster,))
    return line,share,E,use

def scores(x,L):
    """Score of the made-up index against the loss L, NaN if it has no meaningful score."""
    a,b=gains(judged_payments(x),L,ceiling_payments(L))
    return a/b if b>1e-12 and not np.isnan(a) else np.nan

def table2_row(T,case,way,z,e,E,use):
    """(line, median |difference|)."""
    L=made(T,case,z)[2][use]; x=(.6*z+.8*e)[use]
    true=np.array([scores(a,b) for a,b in zip(x,L)]); worked=np.array([scores(a,b) for a,b in zip(x,E)])
    both=np.isfinite(true)&np.isfinite(worked); d=np.abs(worked[both]-true[both])
    line='%3d %-15s %-6s %7d %13.3f %13.3f %12.3f %12.3f'%(T,case,way,(~both).sum(),np.median(true[both]),
                                                         np.median(worked[both]),np.median(d),np.quantile(d,.95))
    return line,float(np.median(d))

def main():
    one=[]; two=[]; verdict=[]
    for T in TS:
        z,e=draws(T)
        for case in CASES:
            for way in WAYS:
                line,share,E,use=table1_row(T,case,way,z); one.append(line)
                if case in SCORED and way in ('chosen','line'):
                    row,diff=table2_row(T,case,way,z,e,E,use); two.append(row)
                    if way=='chosen' and T in (44,30):
                        ok=share>=.70 and diff<=.25
                        verdict.append('%s T=%d %-5s share of worst years found %.3f, median difference of the score %.3f'
                                       %('PASS  ' if ok else 'MISSES',T,case,share,diff))
    out=['Made-up data. The true loss of every record is known. The method (basisrisk/trend.py) was fixed before; nothing',
         'is chosen from this table. No real yields, no loss file, no rain.',
         '',
         '500 records for each number of years T. chosen = the method; half, all = the same with half or all of the years',
         'as its width; line = an ordinary straight line. Every expected yield is worked out without the year judged.',
         '',
         'Table 1: estimated loss E against true loss L, in percentage points of loss. error = records left out because',
         'the level could not be followed; <=0 = records left out for an expected yield of 0 or less. mean = mean of E-L;',
         'worst = mean |E-L| over the worst years; found = share of the true worst years among the worst years of E;',
         'first, last = mean |E-L| in that year; disaster = mean E-L in the disaster year.',
         '',
         '%3s %-15s %-6s %7s %7s %11s %11s %11s %11s %11s %11s'%('T','case','way','error','<=0','mean','worst','found',
                                                              'first','last','disaster')]
    out+=one+['','Table 2: score of a made-up index (r = 0.6) with the true loss and with the estimated loss.',
              'left = records without a meaningful score in one of the two, left out.',
              '',
              '%3s %-15s %-6s %7s %13s %13s %12s %12s'%('T','case','way','left','median true','median est.',
                                                      'median diff','95th diff')]
    out+=two+['','Fixed before the result: PASS if at least 0.70 of the worst years are found and the median difference of',
              'the score is at most 0.25 (chosen way). T=15 has no verdict.']+verdict
    (ROOT/'results/yield_level.txt').write_text('\n'.join(out)+'\n',encoding='utf8',newline='\n')
    print('\n'.join(out))

if __name__=='__main__': main()
