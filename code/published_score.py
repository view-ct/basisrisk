"""Plan P57: the tool's score beside the definition of Kenduiywo et al. 2021, on made-up records. For information.
usage: published_score.py   (from the repository root)"""
import pathlib
import numpy as np
from scipy.stats import spearmanr
from level_choice import made_up,CORR
from basisrisk.score import judged_payments,ceiling_payments,gains,_certain

ROOT=pathlib.Path(__file__).parents[1]
ADD=(0.,.10,.25)
WAYS=('tool','published')

def published_payments(x,L):
    """Payment: loss predicted by a straight line on the other years, above their 80th percentile of loss."""
    out=np.empty(len(x))
    for t in range(len(x)):
        a=np.delete(x,t); b=np.delete(L,t); da=a-a.mean()
        slope=(da*b).sum()/(da*da).sum()
        out[t]=max(0,b.mean()+slope*(x[t]-a.mean())-np.quantile(b,.80))
    return out

def gain(L,pay,premium):
    return float(_certain(1-L+pay-premium,2.)-_certain(1-L,2.))

def record(x,L,c=None):
    """Gains and scores of one record. score: {(m, way): value, NaN if the contract on the true loss gains nothing}."""
    c=ceiling_payments(L) if c is None else c
    tool=judged_payments(x); paid=tool.sum()>0
    scaled=tool*c.mean()/tool.mean() if paid else tool
    pub=published_payments(x,L)
    out=dict(never=dict(tool=not paid,published=not pub.any()),index={},true={},score={})
    for m in ADD:
        b=gain(L,c,(1+m)*c.mean()); out['true'][m]=b
        a=dict(tool=gain(L,scaled,(1+m)*c.mean()) if paid else 0.,published=gain(L,pub,(1+m)*pub.mean()))
        for way in WAYS:
            assert not np.isnan(a[way]) and not np.isnan(b),('nothing left in some year',m,way)
            out['index'][m,way]=a[way]
            out['score'][m,way]=a[way]/b if b>1e-12 else np.nan
    a,b=gains(tool,L,c)                                   # check (a): the package gives the same
    assert abs(out['index'][0.,'tool']-a)<1e-12 and abs(out['true'][0.]-b)<1e-12,'check (a)'
    return out

def rows(r,got):
    """Table rows and the rank correlation line of one value of r."""
    out=[]; base=np.array([g['score'][0.,'tool'] for g in got])
    for m in ADD:
        for way in WAYS:
            s=np.array([g['score'][m,way] for g in got]); ok=np.isfinite(s); both=ok&np.isfinite(base)
            d=np.abs(s[both]-base[both])
            out.append('%4.1f %5.2f %-10s %5d %+13.3f %15.3f %11.3f %12.3f %11.3f'%(r,m,way,(~ok).sum(),np.median(s[ok]),
                       (s[ok]>0).mean(),np.mean([g['never'][way] for g in got]),np.median(d),np.quantile(d,.95)))
    other=np.array([g['score'][0.,'published'] for g in got]); both=np.isfinite(base)&np.isfinite(other)
    return out,'r = %.1f: %.3f (%d records)'%(r,spearmanr(base[both],other[both])[0],both.sum())

def main():
    loss,index=made_up()
    ceiling=[ceiling_payments(l) for l in loss]
    table=[]; ranks=[]
    for r in CORR:
        a,b=rows(r,[record(x,l,c) for x,l,c in zip(index[r],loss,ceiling)])
        table+=a; ranks.append(b)
    out=['For information. Made-up data: 1000 records of 44 years; r = how closely the index follows what drives the loss.',
         'The published program itself was not run; their paper uses a fixed deductible of 23% and livestock losses.',
         '',
         'tool = the score of this tool: the contract costs the same as the contract on the true loss.',
         'published = after Kenduiywo et al. 2021: a straight line from index to loss, payment above the 80th percentile of',
         'loss (our deductible in place of theirs), and each contract costs what it pays.',
         'add = addition to the premium (0.10 = 10% above the average payment). none = records without a meaningful score',
         '(the contract on the true loss gains nothing); the other columns leave them out. never = share of records whose',
         'contract never pays. diff = |score - score of the way tool at add 0| (median, 95th percentile).',
         '',
         '%4s %5s %-10s %5s %13s %15s %11s %12s %11s'%('r','add','way','none','median score','share above 0','never',
                                                       'median diff','95th diff')]
    out+=table+['','Spearman rank correlation between the scores of the two ways at add 0:']+ranks
    (ROOT/'results/published_score.txt').write_text('\n'.join(out)+'\n',encoding='utf8',newline='\n')
    print('\n'.join(out))

if __name__=='__main__': main()
