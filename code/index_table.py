"""Plan P20: one table for all indices on the nine training provinces, already seen. Exploratory.
usage: index_table.py   (from the repository root)"""
import numpy as np,pandas as pd
from panel import R,TRAIN,NAMES,chirps_wide_rain,indices
from units import unit_loss
from contract_final import damaged_years
from basisrisk.contract import payout,terms

NINE=list(TRAIN.values()); WEEKS=list(range(36,44))
YEARS=[y for y in range(1982,2025) if y!=1994]
# column -> label; every x is oriented so that high = bad
ROWS={'t':'T: total rain Jul-Oct (I1), CHIRPS','r':'R: driest 30 days (I2), CHIRPS [baseline]',
      'v':'V: greenness, -SMN','d':'D: greenness, -SMN, trend removed','h':'H: warm surface, SMT',
      'c':'C: z(-SMN) and z(SMT), mean','m':'M: half R + half V','ceiling':'ceiling: pays on province loss'}
NEW=['v','d','h','c']          # the rows of the adjusted test
HEAD='Training provinces only, already seen; exploratory. 3 further indices tried (D, H, C).'

def vhi_means():
    """(year x province) SMN and SMT, plain means of weeks 36-43. Stops before loss is read if a week is missing."""
    d=pd.read_csv(R/'data_extra/noaa_vhi/vhi.csv',usecols=['province','year','week','SMN','SMT']).query('province in @NINE and week in @WEEKS and year in @YEARS')
    n=d.groupby(['year','province'])[['SMN','SMT']].count()
    full=pd.MultiIndex.from_product([YEARS,sorted(NINE)],names=['year','province'])
    bad=n.reindex(full).fillna(0).ne(len(WEEKS)).any(axis=1)
    assert not bad.any(),('BLOCKED: SMN or SMT missing',list(bad[bad].index))
    g=d.groupby(['year','province'])
    return tuple(g[c].mean().unstack().loc[YEARS,NINE].to_numpy(float) for c in ('SMN','SMT'))

def pay_years(x_by_year):
    """x_by_year[t, s]: index of year s as it is built when year t is judged. Terms from all years but t."""
    T=len(x_by_year)
    return np.array([payout(x_by_year[t,t],*terms(np.delete(x_by_year[t],t))) for t in range(T)],float)

def fixed(x): return np.tile(x,(len(x),1))

def detrended(smn,years):
    """(t, s) badness: minus the residual of year s from the line fitted to the years other than t."""
    years=np.asarray(years,float); out=np.empty((len(smn),len(smn)))
    for t in range(len(smn)):
        line=np.polyfit(np.delete(years,t),np.delete(smn,t),1); out[t]=-(smn-np.polyval(line,years))
    return out

def combined(smn,smt):
    out=np.empty((len(smn),len(smn)))
    for t in range(len(smn)):
        z=[(v-np.delete(v,t).mean())/np.delete(v,t).std() for v in (-smn,smt)]
        out[t]=(z[0]+z[1])/2
    return out

def ceiling_pay(L):
    return np.array([max(0,L[t]-np.quantile(np.delete(L,t),.8)) for t in range(len(L))])

def rib_parts(pay,L,ceil,rho=2.):
    """pay, L, ceil: (province, ..., year). Returns (gain of the index, gain of the ceiling), summed over provinces.
    s = mean ceiling payment / mean payment; with no payment s = 0 and no premium is charged."""
    mp=pay.mean(-1,keepdims=True); prem=ceil.mean(-1,keepdims=True); paid=mp>0
    s=np.where(paid,prem/np.where(paid,mp,1),0)
    def ce(w):
        assert (w>0).all(),'wealth <= 0'
        return ((w**(1-rho)).mean(-1))**(1/(1-rho)) if rho!=1 else np.exp(np.log(w).mean(-1))
    none=ce(1-L)
    return (ce(1-L+s*pay-np.where(paid,prem,0))-none).sum(0),(ce(1-L+ceil-prem)-none).sum(0)

def rib(pay,L,ceil,rho=2.):
    a,b=rib_parts(pay,L,ceil,rho); return a/b

def main():
    smn,smt=vhi_means(); years=np.array(YEARS); T=len(years)
    units={en:((en,),(th,)) for th,en in TRAIN.items()}
    L=unit_loss(units).loc[years,NINE].to_numpy(float).T/100
    rain=chirps_wide_rain(NINE)[years-1981]
    pay={k:np.empty((9,T)) for k in ROWS}
    for j in range(9):
        I=indices(rain[:,:,j],years)
        for k,x in (('t',fixed(-I[NAMES[0]].to_numpy(float))),('r',fixed(-I[NAMES[1]].to_numpy(float))),
                    ('v',fixed(-smn[:,j])),('d',detrended(smn[:,j],years)),('h',fixed(smt[:,j])),
                    ('c',combined(smn[:,j],smt[:,j]))):
            assert np.isfinite(x).all(); pay[k][j]=pay_years(x)
        pay['ceiling'][j]=ceiling_pay(L[j])
    pay['m']=(pay['r']+pay['v'])/2
    assert np.isfinite(L).all() and all(np.isfinite(v).all() for v in pay.values())
    ceil=pay['ceiling']
    bad=np.stack([damaged_years(100*L[j])['9'] for j in range(9)])
    point={k:{rho:float(rib(v,L,ceil,rho)) for rho in (2.,1.,3.)} for k,v in pay.items()}

    # resamples of whole years, the same draws for all rows
    draw=np.random.default_rng(1).integers(0,T,(10000,T))
    Ld=L[:,draw]; Cd=ceil[:,draw]
    boot={}; den=None
    for k,v in pay.items():
        a,b=rib_parts(v[:,draw],Ld,Cd)
        den=b; boot[k]=a
    use=den>0; dropped=int((~use).sum())
    assert dropped<=100,('BLOCKED: resamples with a denominator <= 0',dropped)
    boot={k:v[use]/den[use] for k,v in boot.items()}

    # the payments moved to random years
    rng=np.random.default_rng(2); perm=np.array([rng.permutation(T) for _ in range(10000)])
    Lp=np.broadcast_to(L[:,None,:],(9,len(perm),T)); Cp=np.broadcast_to(ceil[:,None,:],(9,len(perm),T))
    rand={k:rib(v[:,perm],Lp,Cp) for k,v in pay.items() if k!='ceiling'}
    z={k:(rand[k]-rand[k].mean())/rand[k].std() for k in NEW}
    zmax=np.max([z[k] for k in NEW],0)
    adj={k:float((1+(zmax>=(point[k][2.]-rand[k].mean())/rand[k].std()).sum())/(len(perm)+1)) for k in NEW}
    plain={k:float((1+(rand[k]>=point[k][2.]).sum())/(len(perm)+1)) for k in ('t','r','m')}

    q=lambda a:np.quantile(a,(.025,.975))
    diff={k:(point[k][2.]-point['r'][2.],q(boot[k]-boot['r'])) for k in pay if k!='r'}
    cand=[k for k in NEW if adj[k]<.05 and point[k][2.]>point['r'][2.]]
    if diff['m'][1][0]>0: cand.append('m')
    best=max(cand,key=lambda k:point[k][2.]) if cand else None

    out=[HEAD,f'Nine training provinces, {T} years (1982-2024 without 1994). Loss = 1 - harvested/planted (all causes).',
         'Trigger 80th, exit 95th percentile; year t is judged with terms from the other 41 years. High index = bad.',
         'VCI and TCI are not rows: they are scaled with the whole record, later years included, and within a province and',
         'week they only rescale SMN and SMT. V, H and C stand for VCI, TCI and VHI.',
         'Soil water: data not on main, not judged',
         '(Note by the worker: the soil-water files reached main after this plan was written. They were not read here.)',
         '','RIB at fair and equal premium, CRRA 2 (main measure); 95% intervals from 10,000 resamples of whole years, seed 1',
         '%-44s %7s %18s %24s %7s %7s'%('row','RIB','95%','RIB - R (95%)','rho 1','rho 3')]
    iv=lambda a:'%+.3f to %+.3f'%tuple(q(a))
    for k,n in ROWS.items():
        d='' if k=='r' else '%+.3f (%+.3f to %+.3f)'%(diff[k][0],*diff[k][1])
        out.append('%-44s %+7.3f %18s %24s %+7.3f %+7.3f'%(n,point[k][2.],iv(boot[k]),d,point[k][1.],point[k][3.]))
    out+=['The ceiling pays on province loss. A farmer\'s own basis risk is larger and cannot be measured here.',
          'RIB 0 is as good as no insurance; random payments lie below 0.',
          f'Resamples with a pooled denominator <= 0, left out: {dropped} of 10000',
          '','Counts. Worst = the 9 years with the largest loss in each province (81 province-years). Chance = paid x 9/42.',
          '%-44s %5s %5s %7s %10s %12s %15s %15s'%('row','paid','hits','chance','hit score','worst unpaid','money not worst','loss var. left')]
    for k,n in ROWS.items():
        v=pay[k]; got=v>0; paid=int(got.sum()); hit=int((got&bad).sum()); chance=paid*9/T
        most=np.minimum(got.sum(1),9).sum()
        score='       -' if k=='m' else '%+.3f'%((hit-chance)/(most-chance))
        left=1-np.mean([np.corrcoef(L[j],v[j])[0,1]**2 for j in range(9)])
        unpaid=((~got)&bad).sum()/bad.sum(); outside=v[~bad].sum()/v.sum()
        assert np.isfinite([left,unpaid,outside]).all()
        out.append('%-44s %5d %5d %7.1f %10s %12.3f %15.3f %15.3f'%(n,paid,hit,chance,score,unpaid,outside,left))
    out.append('M pays small sums in more years, so it has no hit score. "loss var. left" = 1 - mean squared correlation of loss and payment.')
    out+=['','The same payments moved to random years (10,000 permutations, seed 2)',
          '%-44s %8s %8s %8s %12s'%('row','mean RIB','95th pct','z','p')]
    for k,v in rand.items():
        s=(point[k][2.]-v.mean())/v.std()
        p='adjusted %.4f'%adj[k] if k in NEW else 'plain %.4f'%plain[k]
        out.append('%-44s %+8.3f %+8.3f %+8.2f  %s'%(ROWS[k],v.mean(),np.quantile(v,.95),s,p))
    out+=['','Candidate rule (fixed before): V, D, H or C with adjusted p < 0.05 and RIB above R; M only if the 95% interval of',
          'M - R lies above 0.  -> '+('Candidate: '+ROWS[best] if best else 'No candidate'),
          'R was picked as good on these same provinces (33 hits against 17.0 here, 13 against 12.1 on the held-out ones),',
          'so R looks better here than it is.']
    (R/'results/index_table.txt').write_text('\n'.join(out)+'\n',encoding='utf8',newline='\n')
    cols=[dict(province=n,year=int(y),loss=L[j,t],**{('ceiling' if k=='ceiling' else 'pay_'+k):pay[k][j,t] for k in ROWS})
          for j,n in enumerate(NINE) for t,y in enumerate(years)]
    pd.DataFrame(cols).to_csv(R/'results/index_table.csv',index=False,float_format='%.10f',lineterminator='\n')
    print('\n'.join(out))

if __name__=='__main__': main()
