"""Plan P17: the whole-country test, mechanical. usage: country_test.py rehearse|open   (from the repository root)
'rehearse' uses the nine training provinces as one region. 'open' uses group 'rain' and needs
notes/10_country_freeze.md and notes/11_country_opening.md; run it only under an approved plan that says so."""
import sys,numpy as np,pandas as pd
from panel import R,TRAIN,NAMES,indices,panel_test
from units import unit_loss
from heldout_test import circular
from contract_final import loyo_pay,dryness,unit_row
from country import units,chirps_country_rain,power_country_rain,country_loss

I2=NAMES[1]; IDX={'I1':NAMES[0],'I2':NAMES[1]}
PREFIX='REHEARSAL, not a result: '

def verdict(p,cp):
    """notes/09_country_design.md."""
    return 'not confirmed' if not p<.025 else ('confirmed' if cp<.05 else 'weakly supported')

def report(names,regions,loss,chirps,power):
    """names: units; regions: region of each unit; loss: (year, unit) percent, NaN = unknown;
    chirps, power: (year, 24, unit) mm. Returns the text lines."""
    L=np.asarray(loss,float); out=[]
    groups=list(dict.fromkeys(regions))
    for g in groups:
        J=[j for j,r in enumerate(regions) if r==g]
        X=np.array([indices(chirps[:,:,j])[[I2]].to_numpy(float) for j in J])
        rho,mean,p,_=panel_test(X,L[:,J],n=20000,seed=1); cp,_=circular(X,L[:,J])
        out+=[f'Test, {g}: CHIRPS, driest 30 days (I2), one-sided (drier = more loss).']
        out+=['  %-26s rho %+.3f'%(names[j],r) for j,r in zip(J,rho[:,0])]
        out+=['  mean rho %+.4f  permutation p %.4f  circular p %.4f'%(mean[0],p[0],cp[0]),
              f'  verdict: {verdict(p[0],cp[0])}']
    out+=['','Descriptive: contracts with own terms, leave-one-year-out, trigger 80th, exit 95th percentile,',
          'premium = mean + 0.2 sd. Sums over units; money share and premium are plain means over units',
          '(money share over units that have a payment). No pass rule.',
          'Descriptive  %-10s %-6s %-6s %5s %8s %5s %7s %12s %8s'%('region','index','data','paid','damaged','hits','chance','money share','premium')]
    for g in groups:
        J=[j for j,r in enumerate(regions) if r==g]
        for k,col in IDX.items():
            for data,D in (('CHIRPS',chirps),('POWER',power)):
                rows=[]
                for j in J:
                    x=dryness(D[:,:,j],col); rows.append(unit_row(loyo_pay(x,x),L[:,j]))
                t=pd.DataFrame(rows)
                out.append('Descriptive  %-10s %-6s %-6s %5d %8d %5d %7.1f %12.3f %8.4f'%(g,k,data,t.paid.sum(),
                    t.damaged9.sum(),t.hit9.sum(),t.chance9.sum(),t.money_share9.mean(),t.premium.mean()))
    return out

def rehearse():
    names=list(TRAIN.values()); polys=[(n,) for n in names]
    L=unit_loss({en:((en,),(th,)) for th,en in TRAIN.items()}).to_numpy(float)
    out=report(names,['training']*len(names),L,chirps_country_rain(polys),power_country_rain(polys))
    out=['nine training provinces as one region, country files, 1981-2024.']+out
    return [PREFIX+line for line in out]

def open_country(loss=None):
    """loss: only for tests with made-up numbers. The real loss is read through country_loss."""
    U=units('rain')
    if loss is None: loss=country_loss('rain',allow=True).to_numpy(float)
    polys=[p for p,_,_ in U.values()]
    out=report(list(U),[r for _,_,r in U.values()],loss,chirps_country_rain(polys),power_country_rain(polys))
    return ['Country test, group "rain", CHIRPS and NASA POWER, 1981-2024.']+out

def main(mode):
    if mode=='rehearse':
        out=rehearse()
        (R/'results/country_rehearsal.txt').write_text('\n'.join(out)+'\n',encoding='utf8',newline='\n')
    elif mode=='open': out=open_country()
    else: sys.exit('usage: country_test.py rehearse|open')
    print('\n'.join(out))

if __name__=='__main__':
    if len(sys.argv)!=2: sys.exit('usage: country_test.py rehearse|open')
    main(sys.argv[1])
