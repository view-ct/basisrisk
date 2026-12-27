"""PLANS.md P02: price and wrong payouts, CHIRPS against NASA POWER, nine training provinces. Descriptive.
Contract settings are those of contract.py, unchanged. Run from the repository root."""
import re,numpy as np,pandas as pd
from panel import *
from contract import *

HEAD=('Descriptive, training provinces. 4 indices x 4 cases x 2 term rules x 2 damage definitions; '
      'single differences must not be picked out.')
IDX={'I1':NAMES[0],'I2':NAMES[1],'I3':NAMES[2],'I5':NAMES[4]}
CASES='ABCD'; TERMS=('all','loyo'); DEFS=('9','10')
en=list(TRAIN.values()); N=len(en); ny=len(Y)
L=loss_table(list(TRAIN)).to_numpy(); assert np.isfinite(L).all()
C=chirps_wide_rain(en); P=power_rain(en)
CT=C.sum(1); PT=P.sum(1)                                  # (year, province) July-October totals

def dryness(R):
    return {k:np.stack([-indices(R[:,:,j])[c].to_numpy() for j in range(N)],1) for k,c in IDX.items()}

keep=[np.arange(ny)!=t for t in range(ny)]
f_all=CT.mean(0)/PT.mean(0)
D_all=P*f_all[None,None,:]
assert np.abs(D_all.sum(1).mean(0)-CT.mean(0)).max()<=.01, 'D mean July-October total differs from CHIRPS'
XC,XP,XD=dryness(C),dryness(P),dryness(D_all)
XD_loyo=[dryness(P*(CT[keep[t]].mean(0)/PT[keep[t]].mean(0))[None,None,:]) for t in range(ny)]

pay={}                                                    # (index, case, terms) -> (year, province)
for k in IDX:
    for case in CASES:
        x,src={'A':(XC,XC),'B':(XP,XP),'C':(XP,XC),'D':(XD,XC)}[case]
        pay[k,case,'all']=np.stack([payout(x[k][:,j],*terms(src[k][:,j])) for j in range(N)],1)
        q=np.empty((ny,N))
        for t in range(ny):
            xt=XD_loyo[t] if case=='D' else x
            for j in range(N): q[t,j]=payout(xt[k][t,j],*terms(src[k][keep[t],j]))
        pay[k,case,'loyo']=q

damaged={d:np.zeros((ny,N),bool) for d in DEFS}
for j in range(N):
    damaged['9'][pd.Series(L[:,j]).nlargest(9).index,j]=True
    damaged['10'][:,j]=L[:,j]>10

rows=[]
for (k,case,how),p in pay.items():
    for j,name in enumerate(en):
        row=dict(index=k,case=case,terms=how,province=name,burn_cost=float(p[:,j].mean()),premium=premium(p[:,j]))
        for d in DEFS:
            w=wrong_payouts(p[:,j],damaged[d][:,j]); row['paid']=w['paid']
            assert w['hit']+w['damaged_not_paid']==w['damaged'] and w['hit']+w['paid_not_damaged']==w['paid']
            row.update({f'damaged{d}':w['damaged'],f'hit{d}':w['hit'],f'damaged_not_paid{d}':w['damaged_not_paid'],
                        f'paid_not_damaged{d}':w['paid_not_damaged'],f'chance{d}':w['chance_hit']})
        rows.append(row)
T=pd.DataFrame(rows)

# check against results/compare_datasets.txt (all terms, I1 and I3, cases A, B, C)
old=(R/'results/compare_datasets.txt').read_text()
for k,title,hits in (('I1','total rain',(27,31,50)),('I3','dry run',(17,17,17))):
    block=old.split(f'=== {title} ===')[1].split('POWER (own terms) minus')[0]
    seen={m[0].strip():[float(v) for v in m[1:]] for m in re.findall(r'^([A-Z][A-Za-z ]+?)\s+(\d\.\d+)\s+(\d\.\d+)\s+(\d\.\d+)\s*$',block,re.M)}
    assert sorted(seen)==sorted(en),sorted(seen)
    for i,case in enumerate('ABC'):
        s=T[(T['index']==k)&(T.case==case)&(T.terms=='all')]
        diff=max(abs(b-seen[n][i]) for n,b in zip(s.province,s.burn_cost))
        assert diff<=.001,(k,case,diff)
        assert s.hit9.sum()==hits[i],(k,case,int(s.hit9.sum()),hits[i])
    print(f'check {k}: burn costs and hits {hits} reproduce compare_datasets.txt')

T.to_csv(R/'results/contract_training.csv',index=False,float_format='%.6f',lineterminator='\n')

out=[HEAD,'Cases: A CHIRPS own terms; B POWER own terms; C POWER with CHIRPS terms; D POWER scaled to CHIRPS mean, CHIRPS terms.',
     'Terms: all = 44 years; loyo = each year paid with terms (and, for D, scale) from the other 43 years.',
     f'Scale factor of D by province (all years): '+', '.join(f'{n} {f:.3f}' for n,f in zip(en,f_all)),'',
     '== Pooled over the nine provinces (396 province-years) ==']
cols=['paid']+[f'{c}{d}' for d in DEFS for c in ('damaged','hit','damaged_not_paid','paid_not_damaged','chance')]
pooled=T.groupby(['index','case','terms'],sort=False)[cols].sum().reset_index()
for d in DEFS:
    c=['index','case','terms','paid']+[f'{n}{d}' for n in ('damaged','hit','damaged_not_paid','paid_not_damaged','chance')]
    out+=[f'damaged = {"9 worst loss years" if d=="9" else "loss above 10%"}',
          pooled[c].to_string(index=False,float_format=lambda v:f'{v:.1f}'),'']

out.append('== Premium difference from A over provinces (median, minimum, maximum) ==')
for k in IDX:
    for how in TERMS:
        get=lambda case:T[(T['index']==k)&(T.case==case)&(T.terms==how)].premium.to_numpy()
        for case in 'BCD':
            d=get(case)-get('A'); out.append(f'{k} {how} {case}-A: median {np.median(d):+.3f}, range {d.min():+.3f} to {d.max():+.3f}')
out+=['','== Province-years paid by both, only CHIRPS (A), only the other case ==']
for k in IDX:
    for how in TERMS:
        a=pay[k,'A',how]>0
        for case in 'BCD':
            b=pay[k,case,how]>0
            out.append(f'{k} {how} {case}: both {(a&b).sum()}, only A {(a&~b).sum()}, only {case} {(b&~a).sum()}')
out+=['','== Hits minus hits of A, with 95% interval from 10,000 bootstrap draws of whole years (payouts fixed) ==']
draw=np.random.default_rng(1).integers(0,ny,(10000,ny))
for d in DEFS:
    out.append(f'damaged = {"9 worst loss years" if d=="9" else "loss above 10%"}')
    for k in IDX:
        for how in TERMS:
            for case in 'BCD':
                diff=(((pay[k,case,how]>0)&damaged[d]).sum(1)-((pay[k,'A',how]>0)&damaged[d]).sum(1))
                lo,hi=np.quantile(diff[draw].sum(1),(.025,.975))
                out.append(f'  {k} {how} {case}-A: {diff.sum():+d} ({lo:+.0f} to {hi:+.0f})')
(R/'results/contract_training.txt').write_text('\n'.join(out)+'\n',encoding='utf8',newline='\n')
print('\n'.join(out))
