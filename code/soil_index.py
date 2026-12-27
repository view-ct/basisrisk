"""Plan P22: ERA5-Land soil water as an index, nine training provinces, already seen. Exploratory.
usage: soil_index.py   (from the repository root)"""
import numpy as np,pandas as pd
from scipy.stats import spearmanr
from panel import R,Y,NAMES,weights,chirps_wide_rain,era5_rain,indices
from contract_final import damaged_years
from index_table import NINE,YEARS,pay_years,fixed,rib,rib_parts

ROWS={'s':'S: dry soil water Sep-Oct, ERA5-Land','e':'E: driest 30 days (I2), ERA5-Land rain',
      'r':'R: driest 30 days (I2), CHIRPS [baseline]','ceiling':'ceiling: pays on province loss'}
P20=['v','d','h','c']       # indices of plan P20, in the adjusted test together with S
HEAD='Training provinces only, already seen; exploratory. 1 further index tried (S).'
LIMIT=('ERA5-Land soil water comes from a land model driven by ERA5 weather. It is not a measurement in rice fields '
       'and knows nothing of flooded paddies or irrigation.')

def soil_water(names):
    """ERA5-Land soil water: (year, 24, province) in m3/m3, July-October, all 44 years."""
    P=[];grid=None
    for y in Y:
        with np.load(R/f'data_extra/era5_land_soil_country/soil_{y}.npz') as z:
            v=z['v'][12:36]; lat=np.round(z['lat'].astype(float),1); lon=np.round(z['lon'].astype(float),1)
        if grid is None:
            grid=(lat,lon); nodata=np.zeros(v.shape[1:],bool)
            assert v.shape==(24,94,91) and np.allclose(np.diff(lat),-.1) and np.allclose(np.diff(lon),.1)
        assert np.array_equal(lat,grid[0]) and np.array_equal(lon,grid[1]),y
        nodata|=(v==65535).any(0); P.append(np.where(v==65535,0,v*0.0001))
    lat,lon=grid
    w=weights(names,(.1,0,lon[0]-.05,0,-.1,lat[0]+.05),(94,91))
    assert not (nodata&(w.sum(0)>0)).any(),'no-data cell inside a province'
    return np.einsum('ytij,nij->ytn',np.array(P),w)

def main():
    years=np.array(YEARS); T=len(years); at=years-1981
    soil=soil_water(NINE)[at]; e_rain=era5_rain(NINE)[at]; c_rain=chirps_wide_rain(NINE)[at]
    x={'s':-soil[:,12:24].mean(1)}                     # (year, province); high = bad
    for k,rain in (('e',e_rain),('r',c_rain)):
        x[k]=np.column_stack([-indices(rain[:,:,j],years)[NAMES[1]].to_numpy(float) for j in range(9)])
    assert all(np.isfinite(v).all() and v.shape==(T,9) for v in x.values())

    # sign and year check, before any loss is read
    sp={k:[float(spearmanr(x['s'][:,j],x[k][:,j]).statistic) for j in range(9)] for k in ('e','r')}
    check=['Spearman of the dryness of S with that of E and of R, by province, 42 years (computed before loss was read)',
           '%-18s %7s %7s'%('province','S-E','S-R')]
    check+=['%-18s %+7.3f %+7.3f'%(n,sp['e'][j],sp['r'][j]) for j,n in enumerate(NINE)]
    check.append('%-18s %+7.3f %+7.3f'%('mean',np.mean(sp['e']),np.mean(sp['r'])))
    print('\n'.join(check),flush=True)
    assert np.mean(sp['e'])>0,'BLOCKED: mean rank correlation of S with E is not above 0'

    d=pd.read_csv(R/'results/index_table.csv')
    grab=lambda c:np.stack([d[d.province==n].set_index('year')[c].loc[YEARS].to_numpy(float) for n in NINE])
    assert len(d)==9*T
    L=grab('loss'); ceil=grab('ceiling')
    pay={k:grab('pay_'+k) for k in ['r','m']+P20}
    for k in ('s','e'): pay[k]=np.stack([pay_years(fixed(x[k][:,j])) for j in range(9)])
    again=np.stack([pay_years(fixed(x['r'][:,j])) for j in range(9)])
    assert np.abs(again-pay['r']).max()<1e-9,'R does not reproduce index_table.csv'
    pay['ceiling']=ceil
    assert np.isfinite(L).all() and all(np.isfinite(v).all() for v in pay.values())
    bad=np.stack([damaged_years(100*L[j])['9'] for j in range(9)])
    point={k:{rho:float(rib(pay[k],L,ceil,rho)) for rho in (2.,1.,3.)} for k in list(ROWS)+P20}
    assert abs(point['r'][2.]-.113)<.001

    draw=np.random.default_rng(1).integers(0,T,(10000,T)); Ld=L[:,draw]; Cd=ceil[:,draw]
    boot={}
    for k in ROWS:
        a,den=rib_parts(pay[k][:,draw],Ld,Cd); boot[k]=a
    use=den>0; dropped=int((~use).sum())
    assert dropped<=100,('BLOCKED: resamples with a denominator <= 0',dropped)
    boot={k:v[use]/den[use] for k,v in boot.items()}

    rng=np.random.default_rng(2); perm=np.array([rng.permutation(T) for _ in range(10000)])
    Lp=np.broadcast_to(L[:,None,:],(9,len(perm),T)); Cp=np.broadcast_to(ceil[:,None,:],(9,len(perm),T))
    rand={k:rib(pay[k][:,perm],Lp,Cp) for k in ['s','e','r']+P20}
    z={k:(rand[k]-rand[k].mean())/rand[k].std() for k in ['s']+P20}
    zmax=np.max(list(z.values()),0)
    adj=float((1+(zmax>=(point['s'][2.]-rand['s'].mean())/rand['s'].std()).sum())/(len(perm)+1))
    plain={k:float((1+(rand[k]>=point[k][2.]).sum())/(len(perm)+1)) for k in ('e','r')}
    assert all(np.isfinite(v).all() for v in list(rand.values())+list(boot.values()))

    q=lambda a:np.quantile(a,(.025,.975))
    diff=lambda a,b:'%+.3f (%+.3f to %+.3f)'%(point[a][2.]-point[b][2.],*q(boot[a]-boot[b]))
    cand=adj<.05 and point['s'][2.]>point['r'][2.]
    out=[HEAD,f'Nine training provinces, {T} years (1982-2024 without 1994). Loss = 1 - harvested/planted (all causes).',
         'Trigger 80th, exit 95th percentile; year t is judged with terms from the other 41 years. High index = bad.',
         'S = minus the mean soil water (0.19 to 0.48 m3/m3 in the files) of the 12 five-day periods of September and October.',
         LIMIT,'']+check+['',
         'RIB at fair and equal premium, CRRA 2 (main measure); 95% intervals from 10,000 resamples of whole years, seed 1',
         '%-44s %7s %18s %24s %7s %7s'%('row','RIB','95%','RIB - R (95%)','rho 1','rho 3')]
    iv=lambda a:'%+.3f to %+.3f'%tuple(q(a))
    for k,n in ROWS.items():
        out.append('%-44s %+7.3f %18s %24s %+7.3f %+7.3f'%(n,point[k][2.],iv(boot[k]),'' if k=='r' else diff(k,'r'),point[k][1.],point[k][3.]))
    out+=['S - E (paired): '+diff('s','e'),
          'The ceiling pays on province loss. A farmer\'s own basis risk is larger and cannot be measured here.',
          'RIB 0 is as good as no insurance; random payments lie below 0.',
          f'Resamples with a pooled denominator <= 0, left out: {dropped} of 10000',
          '','Counts. Worst = the 9 years with the largest loss in each province (81 province-years). Chance = paid x 9/42.',
          '%-44s %5s %5s %7s %10s %12s %15s %15s'%('row','paid','hits','chance','hit score','worst unpaid','money not worst','loss var. left')]
    for k,n in ROWS.items():
        v=pay[k]; got=v>0; paid=int(got.sum()); hit=int((got&bad).sum()); chance=paid*9/T
        most=np.minimum(got.sum(1),9).sum()
        left=1-np.mean([np.corrcoef(L[j],v[j])[0,1]**2 for j in range(9)])
        unpaid=((~got)&bad).sum()/bad.sum(); outside=v[~bad].sum()/v.sum()
        assert np.isfinite([left,unpaid,outside]).all()
        out.append('%-44s %5d %5d %7.1f %+10.3f %12.3f %15.3f %15.3f'%(n,paid,hit,chance,(hit-chance)/(most-chance),unpaid,outside,left))
    out+=['','The same payments moved to random years (10,000 permutations, seed 2)',
          '%-44s %8s %8s %8s %12s'%('row','mean RIB','95th pct','z','p')]
    for k in ('s','e','r'):
        v=rand[k]; s=(point[k][2.]-v.mean())/v.std()
        p='adjusted %.4f'%adj if k=='s' else 'plain %.4f'%plain[k]
        out.append('%-44s %+8.3f %+8.3f %+8.2f  %s'%(ROWS[k],v.mean(),np.quantile(v,.95),s,p))
    out+=['Adjusted p of S: largest z of five indices (S, V, D, H, C). V, D, H and C keep the adjusted p of plan P20.',
          '','Candidate rule (fixed before): S if its adjusted p < 0.05 and its RIB is above that of R.  -> '
          +('Candidate: '+ROWS['s'] if cand else 'No candidate'),
          'R was picked as good on these same provinces (33 hits against 17.0 here, 13 against 12.1 on the held-out ones),',
          'so R looks better here than it is.']
    (R/'results/soil_index.txt').write_text('\n'.join(out)+'\n',encoding='utf8',newline='\n')
    cols=[dict(province=n,year=int(y),loss=L[j,t],pay_s=pay['s'][j,t],pay_e=pay['e'][j,t])
          for j,n in enumerate(NINE) for t,y in enumerate(years)]
    pd.DataFrame(cols).to_csv(R/'results/soil_index.csv',index=False,float_format='%.10f',lineterminator='\n')
    print('\n'.join(out))

if __name__=='__main__': main()
