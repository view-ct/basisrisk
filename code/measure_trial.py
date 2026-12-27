"""Dry run of the "floor to ceiling" measures on results/vhi_training.csv: nine training provinces, already seen. Not a test
of any index; it only shows whether the measures behave. The hits of these contracts had been seen before the measures were chosen.
Loss L is the share of the planted area not harvested. Wealth = 1 - L + s*pay - m*s*mean(pay), CRRA 2 (Kenduiywo et al. 2021).
Ceiling: pays L minus the 80th percentile of the other years' losses when that is positive, on the province's own loss.
s is set per province so that every contract has the ceiling's fair premium (equal premium)."""
import numpy as np, pandas as pd
d=pd.read_csv('results/vhi_training.csv'); d=d[d.province!='Nakhon Ratchasima']; P=sorted(d.province.unique()); g=lambda c:np.array([d[d.province==p].sort_values('year')[c] for p in P])
L=g('loss')/100; T=L.shape[1]; ceil=np.array([[max(0,l[t]-np.quantile(np.delete(l,t),.8)) for t in range(T)] for l in L]); bad=(-L).argsort(1).argsort(1)<9
def rib(pay,m=1.,rho=2.,L=L,ceil=ceil):
    ce=lambda w:((w**(1-rho)).mean(1))**(1/(1-rho)) if rho!=1 else np.exp(np.log(w).mean(1))
    prem=ceil.mean(1,keepdims=True); s=prem/np.maximum(pay.mean(1,keepdims=True),1e-12); n=ce(1-L); return ce(1-L+s*pay-m*prem)-n, ce(1-L+ceil-m*prem)-n
score=lambda pay,**k:(lambda a,b:a.sum()/b.sum())(*rib(pay,**k))
def hits(pay):
    q=pay>0; h=(q&bad).sum(); c=(q.sum(1)*9/T).sum(); return h,c,(h-c)/(np.minimum(q.sum(1),9).sum()-c)
def money(pay): x=(pay*bad).sum()/pay.sum(); return x,(x-9/T)/(1-9/T)
C={'rain (I2, CHIRPS)':g('pay_r'),'plant health (SMN)':g('pay_v'),'half and half':g('pay_m'),'ceiling':ceil}; r=np.random.default_rng(1)
print('Dry run of the measures, training provinces, already seen. Nothing here is a verdict.\n')
print(f"{'contract':22}{'hit score':>10}{'money score':>12}{'RIB fair':>10}{'95% by year':>18}{'RIB +25%':>10}{'rho 1':>8}{'rho 3':>8}{'missed bad':>12}{'paid in bad / premium':>23}")
idx=[r.integers(0,T,T) for _ in range(2000)]
for k,v in C.items():
    b=[score(v[:,i],L=L[:,i],ceil=ceil[:,i]) for i in idx]; miss=((v<=0)&bad).sum()/bad.sum(); cpr=np.mean([(v[j][bad[j]].mean())/v[j].mean() for j in range(9)])
    print(f"{k:22}{hits(v)[2]:10.3f}{money(v)[1]:12.3f}{score(v):10.3f}{'%8.2f to %5.2f'%tuple(np.quantile(b,[.025,.975])):>18}{score(v,m=1.25):10.3f}{score(v,rho=1.):8.3f}{score(v,rho=3.):8.3f}{miss:12.2f}{cpr:23.2f}")
z=np.array([(lambda v:(hits(v)[2],money(v)[1],score(v)))(C['rain (I2, CHIRPS)'][:,r.permutation(T)]) for _ in range(2000)])
print('rain payments moved to random years: mean hit, money, RIB',z.mean(0).round(3),' RIB 95th percentile',np.quantile(z[:,2],.95).round(3))
a,b=rib(ceil,m=1.25); print('gain from the ceiling contract by province, % of a full harvest: fair',(rib(ceil)[1]*100).round(3),' +25%',(b*100).round(3))
pre=ceil.mean(1)*100; print('premium, % of a full harvest',pre.round(2)); s=ceil.mean(1)/C['rain (I2, CHIRPS)'].mean(1); print('sum insured under rain, share of a harvest',s.round(3))
print('squared correlation of loss with payment, mean over provinces')
for k,v in C.items():
    print(f'  {k:22}',round(float(np.mean([np.corrcoef(L[j],v[j])[0,1]**2 for j in range(9)])),3))
