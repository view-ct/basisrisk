"""Plan P21: how large a real difference must be before a test on new provinces would show it. No new loss is read.
usage: detectable.py   (from the repository root)"""
from itertools import combinations
import numpy as np
import pandas as pd
from scipy.optimize import nnls
from scipy.stats import norm
from panel import R,Y,TRAIN,NAMES,chirps_wide_rain,indices
from units import unit_loss
from contract_final import damaged_years
from index_table import rib_parts
from basisrisk.stats import _z

NINE=list(TRAIN.values()); KS=range(3,10); N=2000
ROWS={'v':'V','d':'D','h':'H','c':'C','m':'M'}
MEASURES={'rib':'RIB','money':'money share in worst years','hits':'hits per 9 worst years'}

def fit(ks,v):
    """v(k) = a + b/k with a, b >= 0."""
    ks=np.asarray(ks,float); x,_=nnls(np.stack([np.ones(len(ks)),1/ks],1),np.asarray(v,float)); return float(x[0]),float(x[1])

def sd(a,b,k): return float(np.sqrt(a+b/k))

def block_a():
    """{(row, measure): (v(k) list, difference on the nine)}, and the count of resamples left out."""
    d=pd.read_csv(R/'results/index_table.csv')
    w=lambda c:np.array([d[d.province==p].sort_values('year')[c].to_numpy(float) for p in NINE])
    L=w('loss'); ceil=w('ceiling'); T=L.shape[1]; assert L.shape==(9,42)
    bad=np.stack([damaged_years(100*L[j])['9'] for j in range(9)])
    draw=np.random.default_rng(1).integers(0,T,(N,T))
    def parts(pay,idx):
        """Per province: RIB gain, ceiling gain, money in worst years, money, hits; each (province, resample)."""
        g=[rib_parts(pay[j:j+1][:,idx],L[j:j+1][:,idx],ceil[j:j+1][:,idx]) for j in range(9)]
        q=pay[:,idx]; b=bad[:,idx]
        return dict(a=np.stack([x[0] for x in g]),b=np.stack([x[1] for x in g]),
                    worst=(q*b).sum(-1),money=q.sum(-1),hits=((q>0)&b).sum(-1).astype(float))
    pays={k:w('pay_'+k) for k in ('r',*ROWS)}
    every=np.arange(T)[None,:]
    boot={k:parts(v,draw) for k,v in pays.items()}; seen={k:parts(v,every) for k,v in pays.items()}
    def measures(p,s):
        s=list(s); den=p['b'][s].sum(0); use=den>0
        return dict(rib=p['a'][s].sum(0)[use]/den[use],money=p['worst'][s].sum(0)/p['money'][s].sum(0),
                    hits=p['hits'][s].mean(0)),use
    out={(k,m):([],None) for k in ROWS for m in MEASURES if not (k=='m' and m=='hits')}
    dropped=0; total=0
    var={key:[] for key in out}
    for k in KS:
        each={key:[] for key in out}
        for s in combinations(range(9),k):
            base,use=measures(boot['r'],s); total+=N; dropped+=int((~use).sum())
            for row in ROWS:
                other,_=measures(boot[row],s)
                for m in MEASURES:
                    if (row,m) in out:
                        diff=other[m]-base[m]; assert np.isfinite(diff).all(); each[row,m].append(diff.var())
        for key in out: var[key].append(float(np.mean(each[key])))
    base,_=measures(seen['r'],range(9))
    res={}
    for row,m in out:
        other,_=measures(seen[row],range(9)); res[row,m]=(var[row,m],float(other[m][0]-base[m][0]))
    return res,dropped,total

def block_b():
    """v(k) of the mean Spearman of I2 with loss under whole-year permutation, and the mean rho of the nine."""
    units={en:((en,),(th,)) for th,en in TRAIN.items()}
    L=unit_loss(units).loc[Y,NINE].to_numpy(float)
    rain=chirps_wide_rain(NINE)
    rng=np.random.default_rng(1); perm=np.vstack([np.arange(len(Y)),[rng.permutation(len(Y)) for _ in range(N)]])
    rho=np.empty((9,N+1))
    for j in range(9):
        x=indices(rain[:,:,j],Y)[NAMES[1]].to_numpy(float)
        l=L[perm,j]; ok=~np.isnan(l); m=int(ok[0].sum()); where=np.nonzero(ok)[1].reshape(N+1,m)
        rho[j]=(_z(x[where])*_z(np.take_along_axis(l,where,1))).mean(1)
    assert np.isfinite(rho).all()
    v=[float(np.mean([rho[list(s),1:].mean(0).var() for s in combinations(range(9),k)])) for k in KS]
    return v,float(rho[:,0].mean())

def main():
    a,dropped,total=block_a(); vb,rho=block_b()
    out=['No new loss read. Planning figures from nine neighbouring provinces, not a result.',
         'Subsets of the same nine provinces overlap, and k above 9 is extrapolated. Provinces spread over two regions may share',
         'less of their weather, so the real sd can be smaller, or larger where loss has other causes.',
         '','v(k) = a + b/k, fitted over k = 3 to 9 (a, b >= 0). k = number of provinces. Differences are row minus R (driest 30 days).',
         '','A. sd of the paired difference from R (2,000 resamples of whole years, seed 1, mean over all subsets of size k)',
         '%-4s %-28s %10s %10s %8s %8s %8s %8s %8s %9s'%('row','measure','a','b','sd k=6','sd k=8','sd k=14','sd k=27','sd k=9','direct 9')]
    fits={}
    for (row,m),(v,_) in a.items():
        x,y=fit(KS,v); fits[row,m]=(x,y)
        out.append('%-4s %-28s %10.5f %10.5f %8.4f %8.4f %8.4f %8.4f %8.4f %9.4f'%(ROWS[row],MEASURES[m],x,y,
            *[sd(x,y,k) for k in (6,8,14,27,9)],np.sqrt(v[-1])))
    out+=['M pays small sums in more years, so it has no hit comparison.',
          f'Resamples with a RIB denominator <= 0, left out: {dropped} of {total} (subsets x 2,000)',
          '','Difference detectable with 80% power (2.80 x sd; 95% interval, two sides), beside the difference seen in P20',
          '%-4s %-28s %12s %12s %16s'%('row','measure','k=14','k=27','seen on the nine')]
    for (row,m),(x,y) in fits.items():
        out.append('%-4s %-28s %12.3f %12.3f %+16.3f'%(ROWS[row],MEASURES[m],2.8*sd(x,y,14),2.8*sd(x,y,27),a[row,m][1]))
    x,y=fit(KS,vb)
    out+=['','B. Link test of notes/09_country_design.md: mean Spearman of I2 (CHIRPS) with loss, 1981-2024, 2,000 permutations, seed 1',
          '  a %.5f  b %.5f  sd k=9 %.4f  direct 9 %.4f  (mean rho of the nine, known before: %+.3f)'%(x,y,sd(x,y,9),np.sqrt(vb[-1]),rho),
          '  %-4s %8s %28s %30s'%('k','sd','detectable (2.80 x sd)','power for a real rho of -0.20')]
    for k in (6,8,14,27):
        s=sd(x,y,k)
        det='%.3f'%(2.8*s) if k in (6,8) else '-'; power='%.2f'%(1-norm.cdf(1.96-.20/s)) if k in (6,8) else '-'
        out.append('  %-4d %8.4f %28s %30s'%(k,s,det,power))
    out.append('  (one side, 0.025; detectable size and power are asked for k = 6 and 8 only)')
    (R/'results/detectable.txt').write_text('\n'.join(out)+'\n',encoding='utf8',newline='\n')
    print('\n'.join(out))

if __name__=='__main__': main()
