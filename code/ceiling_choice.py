"""Plan P53: how much does a score move with the contract that scores 1, and with the risk aversion? For information,
not for choosing. usage: ceiling_choice.py   (from the repository root)"""
import numpy as np,pandas as pd
from panel import R
from level_choice import made_up,CORR
from basisrisk.bench import province_loss
from basisrisk.score import judged_payments,ceiling_payments,gains

CONTRACTS={'70th':.70,'80th':.80,'90th':.90,'whole loss':None}
RHO=(1,2,3)
PAIRS=[(c,r) for c in CONTRACTS for r in RHO]
BASE=PAIRS.index(('80th',2))

def ceilings(loss):
    return {c:np.asarray(loss,float) if q is None else ceiling_payments(loss,q) for c,q in CONTRACTS.items()}

def scores(pay,loss,tops):
    """Score of one record for the 12 pairs; NaN where it cannot be worked out."""
    out=[]
    for c,rho in PAIRS:
        a,b=gains(pay,loss,tops[c],float(rho))
        out.append(float(a/b) if b>1e-12 else np.nan)
    return out

def part_a():
    loss,index=made_up()
    tops=[ceilings(l) for l in loss]
    out=['A. Made-up data: 1000 records of 44 years; r = how closely the index follows what drives the loss.',
         'diff = |score - score of the same record at 80th/2| (median and 95th percentile, records with both scores).',
         '%4s %11s %5s %13s %14s %12s %10s %9s'%('r','contract','risk','median score','share above 0','median diff','95th diff','left out')]
    for r in CORR:
        s=np.array([scores(judged_payments(x),l,t) for x,l,t in zip(index[r],loss,tops)])
        for k,(c,rho) in enumerate(PAIRS):
            v=s[np.isfinite(s[:,k]),k]
            both=np.isfinite(s[:,k])&np.isfinite(s[:,BASE]); d=np.abs(s[both,k]-s[both,BASE])
            out.append('%4.1f %11s %5d %+13.3f %14.3f %12.3f %10.3f %9d'%(r,c,rho,np.median(v),(v>0).mean(),
                       np.median(d),np.quantile(d,.95),int((~np.isfinite(s[:,k])).sum())))
    return out

def khon_kaen():
    """(loss as a share, {index name: values, high = bad}) on the years of the shipped Khon Kaen record."""
    record=province_loss('Khon Kaen')[1]
    mine=pd.read_csv(R/'examples/my_index.csv').set_index('year')['value'].loc[record.index]
    loss=record.to_numpy(float)/100
    return loss,{'example index':-mine.to_numpy(float),'loss itself':loss}

def part_b():
    loss,index=khon_kaen(); tops=ceilings(loss)
    out=['B. Khon Kaen as shipped. cover = what a full payment is worth, in % of the crop.',
         '%-14s %11s %5s %8s %7s'%('index','contract','risk','score','cover')]
    for name,x in index.items():
        pay=judged_payments(x)
        for (c,rho),v in zip(PAIRS,scores(pay,loss,tops)):
            out.append('%-14s %11s %5d %+8.3f %7.1f'%(name,c,rho,v,100*tops[c].mean()/pay.mean()))
    return out

def main():
    out=['For information. The tool keeps the 80th percentile and risk aversion 2; no other choice is recommended here.',
         'contract = what the contract scoring 1 pays: the loss above that percentile of the other years, or the whole loss.',
         '']+part_a()+['']+part_b()
    (R/'results/ceiling_choice.txt').write_text('\n'.join(out)+'\n',encoding='utf8',newline='\n')
    print('\n'.join(out))

if __name__=='__main__': main()
