"""Plan P18: satellite greenness of September-October as an index, training provinces and Korat only. Exploratory.
usage: vhi_training.py   (from the repository root)"""
# SMN is used, not the scaled index, because the latter is scaled with the whole record, later years included.
import numpy as np,pandas as pd
from scipy.stats import spearmanr
from panel import R,TRAIN,KORAT,NAMES,chirps_wide_rain,indices,panel_test
from units import unit_loss
from heldout_test import circular
from contract_final import loyo_pay,unit_row,damaged_years
from basisrisk.contract import premium

TEN={**KORAT,**TRAIN}                       # Thai -> English; Korat first
NAMES10=list(TEN.values()); NINE=list(TRAIN.values()); WEEKS=list(range(36,44))
EXPECTED=[y for y in range(1982,2025) if y!=1994]
HEAD='Training provinces only; exploratory. 1 further index tried.'
CONTRACTS={'R':'I2 (driest 30 days) with CHIRPS','V':'greenness (-G)','M':'half R plus half V'}

def greenness():
    """(year x province) G; only years with all 8 weeks in all ten provinces."""
    d=pd.read_csv(R/'data_extra/noaa_vhi/vhi.csv',usecols=['province','year','week','SMN']).query('province in @NAMES10')
    d=d[d.week.isin(WEEKS)&d.SMN.notna()]
    n=d.groupby(['year','province']).week.nunique().unstack().reindex(columns=NAMES10)
    years=[int(y) for y in n.index[(n==len(WEEKS)).all(axis=1)]]
    assert years==EXPECTED,('BLOCKED: years differ from the expected ones',years)   # before any loss is read
    return d.groupby(['year','province']).SMN.mean().unstack().loc[years,NAMES10]

def resid(v,years):
    ok=~np.isnan(v); out=np.full(len(v),np.nan)
    out[ok]=v[ok]-np.polyval(np.polyfit(years[ok],v[ok],1),years[ok]); return out

def mean_rho(X,L):
    each=[spearmanr(X[:,j],L[:,j],nan_policy='omit').statistic for j in range(X.shape[1])]
    return np.array(each),float(np.mean(each))

def main():
    G=greenness(); years=np.array(G.index); g=G.to_numpy()
    units={en:((en,),(th,)) for th,en in TEN.items()}
    L=unit_loss(units).loc[years,NAMES10].to_numpy(float)
    rain=chirps_wide_rain(NAMES10)[years-1981]
    i2=np.stack([indices(rain[:,:,j],years)[NAMES[1]].to_numpy(float) for j in range(10)],1)
    assert np.isfinite(g).all() and np.isfinite(i2).all() and np.isfinite(L).all()
    nine=[NAMES10.index(n) for n in NINE]; k=NAMES10.index('Nakhon Ratchasima')
    X=g[:,nine].T[:,:,None]; l=L[:,nine]
    rho,mean,p,_=panel_test(X,l,n=20000,seed=1); cp,_=circular(X,l)
    passed=p[0]<.01 and cp[0]<.05
    out=[HEAD,f'{len(years)} years, {years[0]}-{years[-1]} without 1994. G = mean SMN of weeks 36-43. Low G is bad.',
         '','Test, nine provinces without Korat, one-sided (less green = more loss)',
         '  mean rho %+.4f  permutation p %.4f  circular p %.4f'%(mean[0],p[0],cp[0]),
         '  '+('passes' if passed else 'does not pass')+' on the training provinces (needs permutation p < 0.01 and circular p < 0.05)']
    gd=np.stack([resid(g[:,j],years) for j in nine],1); ld=np.stack([resid(l[:,j],years) for j in range(9)],1)
    out+=['','Without verdict',
          '  mean rho after a straight line over the years is taken from G and loss: %+.4f'%mean_rho(gd,ld)[1],
          '  rho by province:']
    out+=['    %-18s %+.3f'%(n,r) for n,r in zip(NINE,rho[:,0])]
    out+=['  Korat on its own: rho %+.3f'%mean_rho(g[:,[k]],L[:,[k]])[1],
          '  mean rank correlation between G and I2, nine provinces: %+.4f'%mean_rho(g[:,nine],i2[:,nine])[1]]
    pay={c:np.empty((len(years),10)) for c in CONTRACTS}
    for j in range(10):
        pay['R'][:,j]=loyo_pay(-i2[:,j],-i2[:,j]); pay['V'][:,j]=loyo_pay(-g[:,j],-g[:,j])
    pay['M']=(pay['R']+pay['V'])/2
    dam=np.stack([damaged_years(L[:,j])['9'] for j in nine],1)
    out+=['','Contracts, nine provinces, leave-one-year-out, trigger 80th, exit 95th percentile; damaged = 9 worst of the 42 years',
          '%-36s %5s %5s %7s %12s %8s'%('contract','paid','hits','chance','money share','premium')]
    yearly={}
    for c,title in CONTRACTS.items():
        q=pay[c][:,nine]; t=pd.DataFrame([unit_row(q[:,m],l[:,m]) for m in range(9)])
        yearly[c]=(((q>0)&dam).sum(1),(q*dam).sum(1),q.sum(1))
        out.append('%-36s %5d %5d %7.1f %12.4f %8.4f'%(c+': '+title,t.paid.sum(),t.hit9.sum(),t.chance9.sum(),
            (q*dam).sum()/q.sum(),np.mean([premium(q[:,m]) for m in range(9)])))
    out.append('Hits of M are not compared: it pays small sums in more years.')
    draw=np.random.default_rng(1).integers(0,len(years),(10000,len(years)))
    def share(c,d): return yearly[c][1][d].sum(-1)/yearly[c][2][d].sum(-1)
    out.append('Differences (95% interval from 10,000 resamples of whole years, seed 1, payments kept)')
    h=yearly['V'][0]-yearly['R'][0]; lo,hi=np.quantile(h[draw].sum(1),(.025,.975))
    out.append('  V - R hits: %+d (%+.0f to %+.0f)'%(h.sum(),lo,hi))
    all_=np.arange(len(years))
    for c in ('V','M'):
        b=share(c,draw)-share('R',draw); assert np.isfinite(b).all()
        lo,hi=np.quantile(b,(.025,.975))
        out.append('  %s - R money share: %+.4f (%+.4f to %+.4f)'%(c,share(c,all_)-share('R',all_),lo,hi))
    rows=[dict(province=n,year=int(y),g=g[t,j],i2=i2[t,j],loss=L[t,j],pay_r=pay['R'][t,j],pay_v=pay['V'][t,j],pay_m=pay['M'][t,j])
          for j,n in enumerate(NAMES10) for t,y in enumerate(years)]
    pd.DataFrame(rows).to_csv(R/'results/vhi_training.csv',index=False,float_format='%.10f',lineterminator='\n')
    (R/'results/vhi_training.txt').write_text('\n'.join(out)+'\n',encoding='utf8',newline='\n')
    print('\n'.join(out))

if __name__=='__main__': main()
