"""Plan P01: the one-time held-out test, mechanical. usage: heldout_test.py rehearse|open   (from the repository root)
'rehearse' uses the nine training provinces. 'open' uses the held-out units and needs notes/05_freeze.md and
notes/05_opening.md; run it only under an approved plan that says so."""
import sys,numpy as np,pandas as pd
from scipy.stats import rankdata
from panel import R,TRAIN,NAMES,chirps_wide_rain,indices,panel_test
from units import HELDOUT,unit_loss

FREEZE=R/'notes/05_freeze.md'; OPENING=R/'notes/05_opening.md'
GROUPS=('dry only','wet only','both','neither')
TESTED=['I2_driest30d','I5_dry_run_Oct(-)']

def circular(X,L):
    """Mean rho over units for the rows of L rolled by 0..43. p counts shifts 1..43."""
    q=np.array([panel_test(X,np.roll(L,s,0),n=1)[0].mean(0) for s in range(len(L))]); obs=q[0]; q=q[1:]
    n=len(q)+1
    return (1+(q<=obs+1e-12).sum(0))/n,(1+(q.min(1)[:,None]<=obs+1e-12).sum(0))/n

def nine_largest(v):
    """Mask of the 9 largest values; ties go to the earlier year."""
    m=np.zeros(len(v),bool); m[np.argsort(-np.asarray(v,float),kind='stable')[:9]]=True; return m

def wet_test(P,L):
    """Wet-year test of code/wet_dry.py. P: (year, 24, unit) rain; L: (year, unit) loss, NaN = unknown.
    Returns (groups (year, unit), T by unit, T, permutation p, circular p)."""
    ny,_,n=P.shape
    dry=np.stack([nine_largest(-indices(P[:,:,j])[TESTED[0]].to_numpy(float)) for j in range(n)],1)
    wet=np.stack([nine_largest([max(x[i:i+6].sum() for i in range(19)) for x in P[:,:,j]]) for j in range(n)],1)
    G=np.where(dry&wet,'both',np.where(dry,'dry only',np.where(wet,'wet only','neither')))
    rank=np.full(L.shape,np.nan)
    for j in range(n):
        ok=~np.isnan(L[:,j]); rank[ok,j]=rankdata(L[ok,j])
    A=G=='wet only'; B=G=='neither'
    def by_unit(order):
        r=rank[order]
        return np.nanmean(np.where(A,r,np.nan),0)-np.nanmean(np.where(B,r,np.nan),0)
    stat=lambda order:float(np.nanmean(by_unit(order)))
    each=by_unit(np.arange(ny)); obs=stat(np.arange(ny)); rng=np.random.default_rng(1)
    p=(1+sum(stat(rng.permutation(ny))>=obs-1e-9 for _ in range(20000)))/20001
    cp=(1+sum(stat(np.roll(np.arange(ny),k))>=obs-1e-9 for k in range(1,ny)))/ny
    return G,each,obs,p,cp

def verdict_dry(adj,cadj):
    """notes/05_freeze.md section 3."""
    return 'not confirmed' if not adj<.05 else ('confirmed' if cadj<.05 else 'weakly supported')

def verdict_wet(p,cp):
    """notes/05_freeze.md section 4."""
    return 'not confirmed' if not p<.025 else ('confirmed' if cp<.05 else 'weakly supported')

def report(units,allow_heldout,prefix=''):
    L=unit_loss(units,allow_heldout=allow_heldout)
    P=chirps_wide_rain([polys for polys,_ in units.values()])
    X=np.array([indices(P[:,:,j])[TESTED].to_numpy(float) for j in range(len(units))])
    rho,mean,p,adj=panel_test(X,L.to_numpy(),n=20000,seed=1); cp,cadj=circular(X,L.to_numpy())
    print('rho by unit'); print(pd.DataFrame(rho,index=list(units),columns=TESTED).round(3).to_string())
    for k,c in enumerate(TESTED):
        print('%-20s mean rho %+.3f  permutation p %.4f adj %.4f  circular p %.4f adj %.4f'%(c,mean[k],p[k],adj[k],cp[k],cadj[k]))
    l=L.to_numpy(float); G,each,T,wp,wcp=wet_test(P,l)
    print('\nWet-year test: mean loss rank, wet only minus neither')
    for u,v in zip(units,each): print('  %-17s %+.3f'%(u,v))
    print('T = %+.3f  permutation p %.4f  circular p %.4f'%(T,wp,wcp))
    print('%-10s %10s %9s %11s'%('group','unit-years','mean loss','median loss'))
    for g in GROUPS:
        x=l[(G==g)&~np.isnan(l)]; print('%-10s %10d %9.2f %11.2f'%(g,len(x),x.mean(),np.median(x)))
    print('\nFrozen verdicts (notes/05_freeze.md sections 3 and 4)')
    for k,c in enumerate(TESTED): print('%s%s: %s'%(prefix,c.split('_')[0],verdict_dry(adj[k],cadj[k])))
    print('%swet years: %s'%(prefix,verdict_wet(wp,wcp)))

def main(mode):
    if mode=='rehearse':
        print('REHEARSAL: nine training provinces, CHIRPS, 1981-2024.')
        report({en:((en,),(th,)) for th,en in TRAIN.items()},False,'REHEARSAL, not a result: ')
    elif mode=='open':
        for f in (FREEZE,OPENING):
            if not f.exists(): sys.exit(f'refused: notes/{f.name} does not exist')
        print('HELD-OUT: six units, CHIRPS, 1981-2024.')
        report(HELDOUT,True)
    else: sys.exit('usage: heldout_test.py rehearse|open')

if __name__=='__main__':
    if len(sys.argv)!=2: sys.exit('usage: heldout_test.py rehearse|open')
    main(sys.argv[1])
