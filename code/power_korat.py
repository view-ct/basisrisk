"""Task 6: NASA POWER against CHIRPS on Korat (descriptive). Run from the repository root."""
import numpy as np,pandas as pd
from scipy.stats import spearmanr,pearsonr
from panel import *
from contract import *
g=json.loads((R/'data_raw/chirps_v3_pentad/grid.json').read_text()); w=weights(['Nakhon Ratchasima'],g['transform'],g['shape'])[0]
C=np.array([[(np.load(R/f'data_raw/chirps_v3_pentad/{y}_{m:02d}_{p}.npy')*w).sum() for m in (7,8,9,10) for p in range(1,7)] for y in Y])
P=power_rain(['Nakhon Ratchasima'])[:,:,0]
r_season=pearsonr(C.sum(1),P.sum(1)).statistic
print('Korat 1981-2024, CHIRPS v3 and NASA POWER (MERRA-2)')
print('Jul-Oct total mm: CHIRPS %.0f  POWER %.0f  ratio %.3f'%(C.sum(1).mean(),P.sum(1).mean(),P.sum()/C.sum()))
print('Pearson r: 5-day values %.2f, Jul-Oct totals %.2f (sanity rule > 0.5: %s)'%(pearsonr(C.ravel(),P.ravel()).statistic,r_season,'met' if r_season>.5 else 'NOT MET'))
print('5-day periods under 10 mm per season: CHIRPS %.2f  POWER %.2f'%((C<10).sum(1).mean(),(P<10).sum(1).mean()))
assert r_season>.5
A,B=indices(C),indices(P); L=loss_table(KORAT).iloc[:,0]; assert L.notna().all()
o=pd.read_csv(R/'results/korat_yearly.csv',index_col=0); assert np.abs(A.iloc[:,:4]-o.iloc[:,:4]).max().max()<.011
print('\nindex               Spearman between datasets   rho with loss: CHIRPS  POWER   (in-sample, no p-value)')
for c in A: print('  %-20s %.2f %30.2f %6.2f'%(c,spearmanr(A[c],B[c]).statistic,spearmanr(A[c],L).statistic,spearmanr(B[c],L).statistic))
dam={'worst9':L.index.isin(L.nlargest(9).index),'loss>10%':(L>10).to_numpy()}
for name,col in (('total rain','I1_total_JulOct'),('dry run','I3_dry_run(-)')):
    X={'CHIRPS':-A[col].to_numpy(),'POWER':-B[col].to_numpy()}
    for dn,d in dam.items():
        print(f'\n{name}, damaged = {dn}'); print(compare(X,d,'CHIRPS').round(3).to_string(index=False))
    t,e=terms(X['CHIRPS']); a=payout(X['CHIRPS'],t,e)>0
    for how,(t2,e2) in (('own',terms(X['POWER'])),('CHIRPS',(t,e))):
        b=payout(X['POWER'],t2,e2)>0
        print(f'  years paid by both {(a&b).sum()}, CHIRPS only {(a&~b).sum()}, POWER only {(b&~a).sum()}  (POWER with {how} terms)')
