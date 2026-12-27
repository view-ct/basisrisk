"""Second computation for PLANS.md P02 (I2, cases A and D, leave-one-year-out). Does not import contract.py."""
import numpy as np,pandas as pd
from panel import TRAIN,R,chirps_wide_rain,power_rain,loss_table

en=list(TRAIN.values()); L=loss_table(list(TRAIN)).to_numpy()
C=chirps_wide_rain(en); P=power_rain(en)

def i2_dryness(season):                                   # season: 24 five-day totals
    s=np.concatenate(([0.],np.cumsum(season))); return -(s[6:]-s[:-6]).min()

T=pd.read_csv(R/'results/contract_training.csv'); bad=[]
for case,rain in (('A',C),('D',P)):
    paid=hit9=hit10=0; prem=[]
    for j in range(9):
        ref=np.array([i2_dryness(C[t,:,j]) for t in range(44)]); q=[]
        worst=set(sorted(range(44),key=lambda t:-L[t,j])[:9])
        for t in range(44):
            others=[u for u in range(44) if u!=t]
            f=1. if case=='A' else C[others,:,j].sum()/rain[others,:,j].sum()
            v=sorted(ref[others]); at=[]
            for level in (.80,.95):
                h=level*42; i=int(h); at.append(v[i]+(h-i)*(v[i+1]-v[i]))
            a,b=at; b=b if b>a else a+1e-9
            share=min(max((i2_dryness(rain[t,:,j]*f)-a)/(b-a),0.),1.); q.append(share)
            if share>0: paid+=1; hit9+=t in worst; hit10+=bool(L[t,j]>10)
        m=sum(q)/44; prem.append(m+.2*(sum((s-m)**2 for s in q)/44)**.5)
    s=T[(T['index']=='I2')&(T.case==case)&(T.terms=='loyo')]
    got=(int(s.paid.sum()),int(s.hit9.sum()),int(s.hit10.sum()),float(s.premium.mean()))
    here=(paid,int(hit9),int(hit10),float(np.mean(prem)))
    ok=got[:3]==here[:3] and abs(got[3]-here[3])<=.001
    print(f'I2 loyo {case}: paid, hit9, hit10, mean premium: main {got[:3]} {got[3]:.4f}; review {here[:3]} {here[3]:.4f}; {"same" if ok else "DIFFER"}')
    if not ok: bad.append(case)
assert not bad,bad
