"""PLANS.md P03: do very wet years also lose? CHIRPS, nine training provinces; Korat listed apart. From the repository root."""
import numpy as np,pandas as pd
from scipy.stats import rankdata,spearmanr
from panel import *

def top(v,n=9):
    """Boolean mask of the n largest values; ties go to the earlier year. NaN is never picked."""
    v=np.asarray(v,float); idx=[i for i in np.argsort(-v,kind='stable') if not np.isnan(v[i])][:n]
    m=np.zeros(len(v),bool); m[idx]=True; return m

GROUPS=('dry only','wet only','both','neither')
th=list(KORAT)+list(TRAIN); en=list(KORAT.values())+list(TRAIN.values())
P=chirps_wide_rain(en); L=loss_table(th).to_numpy()
S=[indices(P[:,:,j]) for j in range(len(en))]
wet30=np.array([[max(x[i:i+6].sum() for i in range(19)) for x in P[:,:,j]] for j in range(len(en))])
dry=np.array([top(-s['I2_driest30d']) for s in S]); wet=np.array([top(w) for w in wet30])
G=np.where(dry&wet,'both',np.where(dry,'dry only',np.where(wet,'wet only','neither')))
worst=np.array([top(L[:,j]) for j in range(len(en))])
T9=range(1,10)   # training provinces; 0 is Korat
assert all((G[j][:,None]==np.array(GROUPS)).sum()==44 for j in T9)
assert sum(worst[j].sum() for j in T9)==81
assert not np.isnan(L[:,1:]).any()

print('CHIRPS, July-October, 1981-2024. DRY = 9 lowest driest-30-day totals; WET = 9 highest 30-day totals, per province.')
print('\nPooled over the nine training provinces (loss = 1 - harvested/planted, percent)')
print('%-10s %6s %9s %11s %10s %9s'%('group','n','mean loss','median loss','worst-9 yr','expected'))
for g in GROUPS:
    l=np.concatenate([L[G[j]==g,j] for j in T9]); w=sum(worst[j][G[j]==g].sum() for j in T9)
    print('%-10s %6d %9.2f %11.2f %10d %9.1f'%(g,len(l),l.mean(),np.median(l),w,len(l)*9/44))

# one test
R9=np.column_stack([rankdata(L[:,j]) for j in T9])                       # years x provinces
A=np.column_stack([G[j]=='wet only' for j in T9]); B=np.column_stack([G[j]=='neither' for j in T9])
assert A.sum(0).min()>0 and B.sum(0).min()>0
def stat(order):
    r=R9[order]; return float(((r*A).sum(0)/A.sum(0)-(r*B).sum(0)/B.sum(0)).mean())
obs=stat(np.arange(44)); rng=np.random.default_rng(1)
count=sum(stat(rng.permutation(44))>=obs-1e-9 for _ in range(20000)); p=(1+count)/20001
cc=sum(stat(np.roll(np.arange(44),k))>=obs-1e-9 for k in range(1,44)); pc=(1+cc)/44
long=pd.DataFrame([dict(prov=en[j],g=G[j][i],rank=R9[i,j-1]) for j in T9 for i in range(44)])
m=long.groupby(['prov','g'])['rank'].mean().unstack(); T2=float((m['wet only']-m['neither']).mean())
assert abs(T2-obs)<1e-9,(T2,obs)
verdict='PASS: very wet years also lose more' if p<.05 and pc<.05 else ('suggestive' if p<.05 else 'not shown')
print(f'\nT = mean over provinces of (mean loss rank, wet only - neither) = {obs:+.3f} (pandas check {T2:+.3f})')
print(f'one-sided p, 20000 whole-year permutations = {p:.4f}; 43 circular shifts p = {pc:.4f}; result: {verdict}')
print('wet only minus neither by province:',{en[j]:round(float(m.loc[en[j],'wet only']-m.loc[en[j],'neither']),1) for j in T9})

print('\nDescriptive: mean loss rank (1 = smallest, 22.5 = average) by fifth of July-October total, driest to wettest')
sizes=(9,9,8,9,9); fifth=np.empty((9,5))
for k,j in enumerate(T9):
    order=np.argsort(S[j]['I1_total_JulOct'].to_numpy(),kind='stable')
    for q,part in enumerate(np.split(order,np.cumsum(sizes)[:-1])): fifth[k,q]=R9[part,k].mean()
print('  '+'  '.join(f'{v:.1f}' for v in fifth.mean(0)))

print('\nDescriptive: mean Spearman with loss over the nine provinces')
for col in ('I2_driest30d','I5_dry_run_Oct(-)'):
    for name,keep in (('all years',lambda j:np.ones(44,bool)),('without WET years',lambda j:~wet[j])):
        r=[spearmanr(S[j][col].to_numpy()[keep(j)],L[keep(j),j])[0] for j in T9]
        v=float(np.mean(r)); print(f'  {col}, {name}: {v:+.3f} (negative in {sum(x<0 for x in r)}/9)')
        if col.startswith('I2') and name=='all years': assert abs(v+.197)<.0005,v

print('\nKorat (listed apart, not pooled): 9 worst loss years')
for i in sorted(np.flatnonzero(worst[0]),key=lambda i:-L[i,0]): print(f'  {Y[i]}  loss {L[i,0]:5.1f}  {G[0][i]}')
print('  groups of 1990, 2010, 2013:',{int(y):str(G[0][y-1981]) for y in (1990,2010,2013)})
