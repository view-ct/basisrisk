"""Plan P06: final contract comparison. usage: contract_final.py rehearse|open   (from the repository root)
'rehearse' uses the nine training provinces. 'open' uses the held-out units and needs notes/05_freeze.md AND
notes/05_opening.md; run it only under an approved plan that says so. Descriptive only."""
import sys,numpy as np,pandas as pd
from panel import R,TRAIN,NAMES,chirps_wide_rain,power_rain,era5_rain,indices
from units import HELDOUT,unit_loss
from contract import payout,terms,premium,wrong_payouts

FREEZE=R/'notes/05_freeze.md'; OPENING=R/'notes/05_opening.md'
HEAD='Descriptive. 2 indices x 7 cases + 1 dry-and-wet case, 2 damage definitions; single differences must not be picked out.'
IDX={'I1':NAMES[0],'I2':NAMES[1]}
CASES={'A':'CHIRPS own terms','B':'POWER own terms','C':'POWER with CHIRPS terms','D':'POWER scaled, CHIRPS terms',
       'E':'ERA5-Land own terms','F':'ERA5-Land with CHIRPS terms','G':'ERA5-Land scaled, CHIRPS terms',
       'H':'CHIRPS dry-and-wet cover (I2 dry half + wet half, 90th/97.5th percentiles), compared with A of I2'}
DEFS={'9':'9 worst known loss years','10':'loss above 10%'}

def damaged_years(loss):
    """{definition: mask} for one unit; loss in percent, NaN = unknown (never damaged)."""
    nine=np.zeros(len(loss),bool); nine[pd.Series(loss).nlargest(9).index]=True
    return {'9':nine,'10':np.nan_to_num(loss,nan=-np.inf)>10}

def unit_row(pay,loss):
    """One unit. Unknown-loss years count in burn cost and premium, not in paid, hits or money share."""
    pay=np.asarray(pay,float); loss=np.asarray(loss,float); known=~np.isnan(loss)
    row=dict(burn_cost=float(pay.mean()),premium=premium(pay),known_years=int(known.sum()))
    for d,m in damaged_years(loss).items():
        w=wrong_payouts(pay[known],m[known]); row['paid']=w['paid']
        assert w['hit']+w['damaged_not_paid']==w['damaged'] and w['hit']+w['paid_not_damaged']==w['paid']
        total=pay[known].sum()
        row.update({f'damaged{d}':w['damaged'],f'hit{d}':w['hit'],f'damaged_not_paid{d}':w['damaged_not_paid'],
            f'paid_not_damaged{d}':w['paid_not_damaged'],f'chance{d}':w['chance_hit'],
            f'money_share{d}':float(pay[m&known].sum()/total) if total>0 else np.nan})
    return row

def dryness(rain,col):
    """rain: (year, 24) of one unit."""
    return -indices(rain)[col].to_numpy(float)

def wet30(rain):
    return np.array([max(x[i:i+6].sum() for i in range(19)) for x in rain])

def loyo_pay(x,source,q=(.80,.95),x_by_year=None):
    """Year t is paid with terms from source without t. x_by_year[t] replaces x (scaled rain)."""
    out=np.empty(len(source))
    for t in range(len(source)):
        v=x if x_by_year is None else x_by_year[t]
        out[t]=payout(v[t],*terms(np.delete(source,t),*q))
    return out

def payouts(C,P,E):
    """C, P, E: (year, 24, unit) CHIRPS, POWER, ERA5-Land. Returns {(index, case): (year, unit)}."""
    ny,_,n=C.shape; keys=[(k,c) for k in IDX for c in 'ABCDEFG']+[('I2','H')]
    out={k:np.empty((ny,n)) for k in keys}
    for j in range(n):
        ct=C[:,:,j].sum(1)
        def factor(D,t): return np.delete(ct,t).mean()/np.delete(D[:,:,j].sum(1),t).mean()
        for k,col in IDX.items():
            c,p,e=(dryness(D[:,:,j],col) for D in (C,P,E))
            sp,se=([dryness(D[:,:,j]*factor(D,t),col) for t in range(ny)] for D in (P,E))
            for case,x,src,by in (('A',c,c,None),('B',p,p,None),('C',p,c,None),('D',None,c,sp),
                                  ('E',e,e,None),('F',e,c,None),('G',None,c,se)):
                out[k,case][:,j]=loyo_pay(x,src,x_by_year=by)
        dry=dryness(C[:,:,j],IDX['I2']); wet=wet30(C[:,:,j]); q=(.90,.975)
        out['I2','H'][:,j]=np.minimum(1,loyo_pay(dry,dry,q)+loyo_pay(wet,wet,q))
    return out

def report(units,allow_heldout,label,stem):
    L=unit_loss(units,allow_heldout=allow_heldout).to_numpy(float); names=list(units); n=len(names)
    polys=[p for p,_ in units.values()]
    pay=payouts(chirps_wide_rain(polys),power_rain(polys),era5_rain(polys))
    T=pd.DataFrame([dict(index=k,case=c,unit=u,**unit_row(p[:,j],L[:,j])) for (k,c),p in pay.items() for j,u in enumerate(names)])
    known=~np.isnan(L); ny=len(L)
    dam={d:np.stack([damaged_years(L[:,j])[d] for j in range(n)],1)&known for d in DEFS}
    out=[HEAD,f'{label} Leave-one-year-out terms (and scale factors); trigger 80th, exit 95th percentile; premium = mean + 0.2 sd.']
    out+=[f'Case {c}: {v}.' for c,v in CASES.items()]
    cols=['known_years','paid']+[f'{a}{d}' for d in DEFS for a in ('damaged','hit','damaged_not_paid','paid_not_damaged','chance')]
    pooled=T.groupby(['index','case'],sort=False)[cols].sum().reset_index()
    for d,title in DEFS.items():
        x=pooled[['index','case','known_years','paid']+[f'{a}{d}' for a in ('damaged','hit','damaged_not_paid','paid_not_damaged','chance')]].copy()
        share=[]; right=[]
        for k,c,paid,hit in zip(x['index'],x.case,x.paid,x[f'hit{d}']):
            q=np.where(known,pay[k,c],0); share.append(q[dam[d]].sum()/q.sum() if q.sum()>0 else np.nan)
            right.append(hit/paid if paid else np.nan)
        x[f'money_share{d}']=share; x[f'paid_damaged_share{d}']=right
        fmt={c:(lambda v:f'{v:.1f}') for c in x.columns if c.startswith('chance')}
        fmt.update({c:(lambda v:f'{v:.3f}') for c in x.columns if 'share' in c})
        out+=['',f'== Pooled counts and shares, damaged = {title} ==',x.to_string(index=False,formatters=fmt)]
    out+=['','== Mean premium over units ==']
    out+=[f'{k} {c}: {T[(T["index"]==k)&(T.case==c)].premium.mean():.4f}' for k,c in pay]
    others=[(k,c) for k,c in pay if c!='A']
    out+=['','== Premium difference from A over units (median, minimum, maximum) ==']
    get=lambda k,c:T[(T['index']==k)&(T.case==c)].premium.to_numpy()
    for k,c in others:
        v=get(k,c)-get(k,'A'); out.append(f'{k} {c}-A: median {np.median(v):+.3f}, range {v.min():+.3f} to {v.max():+.3f}')
    out+=['','== Unit-years with known loss paid by both, only A, only the other case ==']
    for k,c in others:
        a=(pay[k,'A']>0)&known; b=(pay[k,c]>0)&known
        out.append(f'{k} {c}: both {(a&b).sum()}, only A {(a&~b).sum()}, only {c} {(b&~a).sum()}')
    out+=['','== Difference from A in hits and in pooled money share, 95% interval from 10,000 bootstrap draws of whole years (payouts fixed) ==']
    draw=np.random.default_rng(1).integers(0,ny,(10000,ny))
    for d,title in DEFS.items():
        out.append(f'damaged = {title}')
        def yearly(k,c):
            q=np.where(known,pay[k,c],0)
            return ((q>0)&dam[d]).sum(1),(q*dam[d]).sum(1),q.sum(1)
        for k,c in others:
            h0,m0,s0=yearly(k,'A'); h1,m1,s1=yearly(k,c)
            lo,hi=np.quantile((h1-h0)[draw].sum(1),(.025,.975))
            with np.errstate(invalid='ignore'): boot=m1[draw].sum(1)/s1[draw].sum(1)-m0[draw].sum(1)/s0[draw].sum(1)
            assert np.isfinite(boot).all(),(k,c,'a draw without any payout')
            mlo,mhi=np.quantile(boot,(.025,.975))
            out.append(f'  {k} {c}-A: hits {(h1-h0).sum():+d} ({lo:+.0f} to {hi:+.0f}); money share {m1.sum()/s1.sum()-m0.sum()/s0.sum():+.3f} ({mlo:+.3f} to {mhi:+.3f})')
    T.to_csv(R/f'results/{stem}.csv',index=False,float_format='%.6f',lineterminator='\n')
    (R/f'results/{stem}.txt').write_text('\n'.join(out)+'\n',encoding='utf8',newline='\n')
    print('\n'.join(out))

def main(mode):
    if mode=='rehearse':
        report({en:((en,),(th,)) for th,en in TRAIN.items()},False,'REHEARSAL: nine training provinces.','contract_final_training')
    elif mode=='open':
        for f in (FREEZE,OPENING):
            if not f.exists(): sys.exit(f'refused: notes/{f.name} does not exist')
        report(HELDOUT,True,'HELD-OUT: six units.','contract_final_heldout')
    else: sys.exit('usage: contract_final.py rehearse|open')

if __name__=='__main__':
    if len(sys.argv)!=2: sys.exit('usage: contract_final.py rehearse|open')
    main(sys.argv[1])
