"""Second computation for plan P06: case E for I1 and case H. Does not import contract.py, basisrisk.contract or
contract_final.py. Training provinces only. Run from the repository root."""
import sys,types,pathlib,numpy as np,pandas as pd
# register the package without running its __init__, which would load basisrisk.contract
pkg=types.ModuleType('basisrisk'); pkg.__path__=[str(pathlib.Path(__file__).parents[1]/'basisrisk')]; sys.modules['basisrisk']=pkg
from panel import R,TRAIN,chirps_wide_rain,era5_rain,loss_table

en=list(TRAIN.values()); L=loss_table(list(TRAIN)).to_numpy(); assert np.isfinite(L).all()
C=chirps_wide_rain(en); E=era5_rain(en)

def windows(season):
    s=np.concatenate(([0.],np.cumsum(season))); return s[6:]-s[:-6]

def quantile(values,level):
    v=sorted(values); h=level*(len(v)-1); i=int(h); return v[i]+(h-i)*(v[min(i+1,len(v)-1)]-v[i])

def share(value,others,lo,hi):
    a,b=quantile(others,lo),quantile(others,hi); b=b if b>a else a+1e-9
    return min(max((value-a)/(b-a),0.),1.)

def summary(pay):                                          # pay: (unit, year)
    paid=hits=0; prem=[]
    for j,q in enumerate(pay):
        worst=set(sorted(range(44),key=lambda t:-L[t,j])[:9])
        paid+=sum(v>0 for v in q); hits+=sum(q[t]>0 and t in worst for t in range(44))
        m=sum(q)/44; prem.append(m+.2*(sum((v-m)**2 for v in q)/44)**.5)
    return int(paid),int(hits),float(np.mean(prem))

E1=[]; H=[]
for j in range(9):
    x=[-float(E[t,:,j].sum()) for t in range(44)]
    dry=[-float(windows(C[t,:,j]).min()) for t in range(44)]; wet=[float(windows(C[t,:,j]).max()) for t in range(44)]
    rest=lambda v,t:v[:t]+v[t+1:]
    E1.append([share(x[t],rest(x,t),.80,.95) for t in range(44)])
    H.append([min(1.,share(dry[t],rest(dry,t),.90,.975)+share(wet[t],rest(wet,t),.90,.975)) for t in range(44)])

T=pd.read_csv(R/'results/contract_final_training.csv'); bad=[]
for k,case,pay in (('I1','E',E1),('I2','H',H)):
    s=T[(T['index']==k)&(T.case==case)]; got=(int(s.paid.sum()),int(s.hit9.sum()),float(s.premium.mean())); here=summary(pay)
    ok=got[:2]==here[:2] and abs(got[2]-here[2])<=.0001
    print(f'{k} {case}: paid, hit9, mean premium: main {got[:2]} {got[2]:.4f}; review {here[:2]} {here[2]:.4f}; {"same" if ok else "DIFFER"}')
    if not ok: bad.append(case)
assert not bad,bad
assert 'basisrisk.contract' not in sys.modules and 'contract' not in sys.modules and 'contract_final' not in sys.modules
