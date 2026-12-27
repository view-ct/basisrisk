"""Plan P50: how much does a result move with the levels 20% and 5%? For information, not for choosing.
usage: level_choice.py   (from the repository root)"""
import numpy as np
from panel import R,TRAIN,NAMES,chirps_wide_rain,indices
from units import unit_loss
from index_table import NINE,YEARS,fixed,ceiling_pay,rib
from basisrisk.contract import payout,terms
from basisrisk.score import judged_payments,ceiling_payments,gains

LEVELS={'10/3':(.90,.97),'20/5':(.80,.95),'30/10':(.70,.90)}
CORR=(0.,.3,.6,.9)
T,N=44,1000

def made_up():
    """(loss, {r: index}), each (records, years). Seed 1, one generator: z of all records first, then the noise."""
    rng=np.random.default_rng(1)
    z=rng.standard_normal((N,T)); e=rng.standard_normal((N,T))
    loss=np.clip(.03+.10*np.maximum(0,z)+.05*np.maximum(0,z-1),0,.9)
    return loss,{r:r*z+np.sqrt(1-r*r)*e for r in CORR}

def one_record(x,loss,ceiling):
    """(scores, paid years) of one record for the three pairs; a score is NaN where it cannot be worked out."""
    s=[]; paid=[]
    for q in LEVELS.values():
        pay=judged_payments(x,*q); a,b=gains(pay,loss,ceiling,2.)
        s.append(float(a/b) if b>1e-12 else np.nan); paid.append(int((pay>0).sum()))
    return s,paid

def part_a():
    loss,index=made_up()
    ceiling=[ceiling_payments(l) for l in loss]
    out=['A. Made-up data: 1000 records of 44 years; r = how closely the index follows what drives the loss.',
         'diff = how far the score of one record is from its score at 20/5 (median and 95th percentile of |difference|).',
         '%4s %7s %13s %15s %11s %12s %11s'%('r','levels','median score','share above 0','paid years','median diff','95th diff')]
    left=set(); counts=[]
    for r in CORR:
        got=[one_record(x,l,c) for x,l,c in zip(index[r],loss,ceiling)]
        s=np.array([g[0] for g in got]); paid=np.array([g[1] for g in got])
        ok=np.isfinite(s).all(1); left|=set(np.flatnonzero(~ok).tolist()); counts.append(int((~ok).sum()))
        s=s[ok]; paid=paid[ok]; base=s[:,list(LEVELS).index('20/5')]
        for k,name in enumerate(LEVELS):
            d=np.abs(s[:,k]-base)
            out.append('%4.1f %7s %+13.3f %15.3f %11g %12.3f %11.3f'%(r,name,np.median(s[:,k]),(s[:,k]>0).mean(),
                       np.median(paid[:,k]),np.median(d),np.quantile(d,.95)))
    out.append('Records left out (score cannot be worked out), for r = 0, 0.3, 0.6, 0.9: '
               +', '.join(map(str,counts))+f'; different records in all: {len(left)}')
    return out,len(left)

def part_b():
    years=np.array(YEARS)
    units={en:((en,),(th,)) for th,en in TRAIN.items()}
    L=unit_loss(units).loc[years,NINE].to_numpy(float).T/100
    rain=chirps_wide_rain(NINE)[years-1981]
    ceil=np.array([ceiling_pay(L[j]) for j in range(len(NINE))])
    out=['B. Records already seen: pooled score (RIB), nine training provinces, 42 years, CHIRPS.',
         '%-22s %7s %8s %21s'%('row','levels','RIB','paid province-years')]
    for key,label,name in (('t','total rain',NAMES[0]),('r','driest 30 days',NAMES[1])):
        x=[fixed(-indices(rain[:,:,j],years)[name].to_numpy(float)) for j in range(len(NINE))]
        for lev,q in LEVELS.items():
            pay=np.array([[payout(v[t,t],*terms(np.delete(v[t],t),*q)) for t in range(len(years))] for v in x],float)
            out.append('%-22s %7s %+8.3f %21d'%(f'{key}: {label}',lev,rib(pay,L,ceil),(pay>0).sum()))
    out.append('Part B: looked at after the levels 20/5 had been fixed; exploratory, 2 indices at 2 further pairs of levels.')
    return out

def main():
    a,left=part_a()
    assert left<10,('BLOCKED: records left out',left)
    out=["For information. The tool's levels stay 20% and 5%; no level is recommended here.",
         "Levels 10/3 = payment starts in the worst 10% of years and is full in the worst 3%; 20/5 and 30/10 likewise.",
         '']+a+['']+part_b()
    (R/'results/level_choice.txt').write_text('\n'.join(out)+'\n',encoding='utf8',newline='\n')
    print('\n'.join(out))

if __name__=='__main__': main()
