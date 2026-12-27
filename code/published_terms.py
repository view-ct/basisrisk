"""Plan P14: terms published for Khon Kaen, set by others, on three rainfall datasets. Descriptive; nothing is tuned.
Run from the repository root with PYTHONPATH=code. No held-out unit is read."""
import numpy as np,pandas as pd
from panel import R,Y,TRAIN,KORAT,chirps_wide_rain,power_rain,era5_rain,indices
from units import unit_loss
from contract_final import damaged_years

DATA={'CHIRPS':chirps_wide_rain,'POWER':power_rain,'ERA5-Land':era5_rain}
PUBLISHED=0.0575; KK='Khon Kaen'

def pay_of(j,s):
    """Share of the loan. j = July rain, s = August-September rain, mm. 'Below' is strict."""
    if j<100: return 0.10
    if s<220: return 0.40
    if s<320: return 0.15
    return 0.0

def main():
    units={**KORAT,**TRAIN}; th=list(units); en=[units[t] for t in th]
    rows=[]
    for name,load in DATA.items():
        P=load(en); assert P.shape==(len(Y),24,len(en)) and np.isfinite(P).all()
        for j,prov in enumerate(en):
            x=P[:,:,j]; J=x[:,:6].sum(1); S=x[:,6:18].sum(1); O=x[:,18:].sum(1)
            assert np.abs(J+S+O-indices(x)['I1_total_JulOct'].to_numpy()).max()<1e-6
            rows+=[(prov,name,int(y),a,b,pay_of(a,b)) for y,a,b in zip(Y,J,S)]
    T=pd.DataFrame(rows,columns=['province','dataset','year','july_mm','augsep_mm','payment'])
    assert np.isfinite(T[['july_mm','augsep_mm','payment']].to_numpy()).all()
    L=unit_loss({e:((e,),(t,)) for t,e in units.items()})
    assert not L.isna().any().any(), 'unknown loss year'
    pay={(n,p):g.sort_values('year').payment.to_numpy() for (n,p),g in T.groupby(['dataset','province'])}

    out=['Terms published for Khon Kaen (Sompo Japan and BAAC, example of 2010-2012), made for station rain. '
         'Descriptive; nothing was tuned; no test.','',
         'b. Khon Kaen, 1981-2024 (44 years). Payment is a share of the loan.']
    draws=np.random.default_rng(1).integers(0,len(Y),(10000,len(Y)))
    for n in DATA:
        p=pay[n,KK]; lo,hi=np.quantile(p[draws].mean(1),(.025,.975))
        out.append(f'{n}: July below 100 mm {(p==.10).sum()}, Aug-Sep below 220 mm {(p==.40).sum()}, '
                   f'Aug-Sep 220 to below 320 mm {(p==.15).sum()}; paid in {(p>0).sum()} years; '
                   f'mean payment {p.mean():.4f} (95% interval {lo:.4f} to {hi:.4f}); '
                   f'minus {PUBLISHED} = {p.mean()-PUBLISHED:+.4f}')
    out+=['','c. Khon Kaen: years in which the three datasets do not give the same payment (July mm / Aug-Sep mm / payment).']
    K=T[T.province==KK].set_index(['year','dataset']); diff=0
    for y in Y:
        v=[K.loc[(y,n)] for n in DATA]
        if len({float(r.payment) for r in v})>1:
            diff+=1
            out.append(f'{y}: '+'; '.join(f'{n} {r.july_mm:.1f} / {r.augsep_mm:.1f} / {r.payment:.2f}' for n,r in zip(DATA,v)))
    out.append(f'Years that differ: {diff} of {len(Y)}.')
    out+=['','d. Illustrative: these terms are documented for Khon Kaen only. Years paid (of 44) and mean payment.']
    for prov in [e for e in en if e!=KK]:
        out.append(f'{prov}: '+'; '.join(f'{n} {(pay[n,prov]>0).sum()}, {pay[n,prov].mean():.4f}' for n in DATA))
    nine=list(TRAIN.values())
    paid=sum((np.stack([pay[n,p] for p in nine])>0).astype(int) for n in DATA)
    out.append(f'Nine training provinces pooled ({paid.size} province-years): paid by all three {(paid==3).sum()}, '
               f'by exactly two {(paid==2).sum()}, by exactly one {(paid==1).sum()}, by none {(paid==0).sum()}.')
    out+=['','e. Against loss: damaged years are the 9 with the largest loss per province. '
          'Chance is the sum over provinces of paid x 9 / 44.']
    worst={p:damaged_years(L[p].to_numpy(float))['9'] for p in en}
    for label,group in ((KK,[KK]),('Nine training provinces pooled',nine)):
        for n in DATA:
            paid_n=sum(int((pay[n,p]>0).sum()) for p in group)
            hit=sum(int(((pay[n,p]>0)&worst[p]).sum()) for p in group)
            out.append(f'{label}, {n}: paid {paid_n}, hits {hit}, expected by chance {paid_n*9/44:.1f}')

    T.to_csv(R/'results/published_terms.csv',index=False,float_format='%.3f',lineterminator='\n')
    (R/'results/published_terms.txt').write_text('\n'.join(out)+'\n',encoding='utf8')
    print('\n'.join(out))

if __name__=='__main__': main()
