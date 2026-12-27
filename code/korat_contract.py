"""Task 7: the contract on Korat, in-sample, to test the code. Run from the repository root."""
import pathlib,numpy as np,pandas as pd
from contract import *
R=pathlib.Path(__file__).parents[1]
o=pd.read_csv(R/'results/korat_yearly.csv',index_col=0); L=o.loss_pct
X={'I1_total_JulOct':-o['I1_total_JulOct'].to_numpy(),'I3_dry_run':-o['I3_dry_run(-)'].to_numpy()}
D={'worst9':L.index.isin(L.nlargest(9).index),'loss>10%':(L>10).to_numpy()}
print('Korat 1981-2024, in-sample. Share of sum insured. One dataset only (CHIRPS v3): no dataset comparison yet.')
for name,x in X.items():
    t,e=terms(x); p=payout(x,t,e)
    fit=fitted_total_rain(-x,t,e) if name.startswith('I1') else fitted_run(x,t,e)
    sd=np.std(p)
    print(f'\n{name}: trigger {t:.1f}  exit {e:.1f}  years paid {(p>0).sum()}  years paid in full {(p==1).sum()}')
    print('  burn cost %.3f  fitted %.3f'%(p.mean(),fit))
    print('  premium (burn + 0.2 sd) %.3f  (fitted + 0.2 sd) %.3f'%(premium(p),fit+.2*sd))
    print('  bootstrap 95%%, terms fixed %.3f-%.3f'%bootstrap(x,t,e))
    print('  bootstrap 95%%, terms re-estimated %.3f-%.3f'%bootstrap(x))
    for dn,d in D.items():
        print(f'  {dn}:',wrong_payouts(p,d))
        loo=np.array([payout(x[i],*terms(np.delete(x,i))) for i in range(len(x))])
        print(f'  {dn}, terms from the other 43 years:',wrong_payouts(loo,d))
