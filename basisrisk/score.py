"""Floor-to-ceiling score of one index in one province. Loss is a share from 0 to 1, years are whole units.
0 = as good as no insurance at a premium without costs or profit, 1 = as good as a contract that pays the part of the true loss above the
80th percentile of the other years' loss, at the same premium (ceiling_payments). x is high = bad."""
import numpy as np
from .contract import payout,terms

NO_SCORE='the score cannot be worked out: the loss file has no bad years to insure, or losses are too large'
NO_GAIN=('the score cannot be worked out: with this index a year of near-total loss would leave the insured with '
         'nothing')

def judged_payments(x,q_trigger=.80,q_exit=.95):
    """Payment (share of the sum insured) in each year, with terms from the other years."""
    x=np.asarray(x,float)
    return np.array([payout(x[t],*terms(np.delete(x,t),q_trigger,q_exit)) for t in range(len(x))],float)

def judged_terms(x,q_trigger=.80,q_exit=.95):
    """(trigger, exit) of each year, from the other years: the terms behind judged_payments. Shape (years, 2)."""
    x=np.asarray(x,float)
    return np.array([terms(np.delete(x,t),q_trigger,q_exit) for t in range(len(x))])

def fixed_payments(x,start,full):
    """Payment with the same given levels in every year, x high = bad: 0 at or below start, 1 at or above full.
    Equal levels: all or nothing, and a value exactly at the level pays."""
    x=np.asarray(x,float)
    return (x>=full).astype(float) if start==full else payout(x,start,full)

def ceiling_payments(loss,q=.80):
    """Loss above the quantile q of the other years' loss."""
    loss=np.asarray(loss,float)
    return np.array([max(0,loss[t]-np.quantile(np.delete(loss,t),q)) for t in range(len(loss))],float)

def _certain(w,rho):
    """Certainty equivalent over the last axis (CRRA rho). NaN where any wealth is <= 0."""
    bad=~(w>0).all(-1); w=np.where(w>0,w,1.)
    ce=((w**(1-rho)).mean(-1))**(1/(1-rho)) if rho!=1 else np.exp(np.log(w).mean(-1))
    return np.where(bad,np.nan,ce)

def gains(pay,loss,ceiling,rho=2.):
    """(gain of the index, gain of the ceiling) over no insurance, at the same premium; years on the last axis.
    The index payments are scaled to the mean ceiling payment; a contract without payment costs nothing."""
    pay,loss,ceiling=(np.asarray(v,float) for v in (pay,loss,ceiling))
    mp=pay.mean(-1,keepdims=True); prem=ceiling.mean(-1,keepdims=True); paid=mp>0
    s=np.where(paid,prem/np.where(paid,mp,1),0)
    none=_certain(1-loss,rho)
    return (_certain(1-loss+s*pay-np.where(paid,prem,0),rho)-none,_certain(1-loss+ceiling-prem,rho)-none)

def largest_addition(pay,loss,ceiling,rho=2.):
    """How far the premium can rise above the average payment (0.25 = 25%) before the contract is no better than no
    insurance. Payments scaled as in gains(). None if there is no gain even without an addition."""
    pay,loss,ceiling=(np.asarray(v,float) for v in (pay,loss,ceiling))
    if not pay.any(): return None
    prem=ceiling.mean(); paid=1-loss+pay*prem/pay.mean(); none=_certain(1-loss,rho)
    better=lambda add: bool(_certain(paid-prem*(1+add),rho)-none>1e-12)   # nothing left in some year: NaN, not better
    if not better(0): return None
    low,high=0.,1.
    while better(high): low,high=high,2*high
    for _ in range(60):
        mid=(low+high)/2
        if better(mid): low=mid
        else: high=mid
    return low

def perfect_index_score(loss):
    """RIB of the loss itself used as the index, under the same terms. None if it cannot be worked out."""
    loss=np.asarray(loss,float)
    pay=judged_payments(loss)
    if not pay.any(): return None
    a,b=gains(pay,loss,ceiling_payments(loss),2.)
    if np.isnan(a) or np.isnan(b) or not b>1e-12: return None
    return float(a/b)

def score(pay,loss,ceiling=None,rho=2.,n=10000,seed=1,extra=0):
    """rib = gain of the index / gain of the ceiling. low, high: 95% interval over resampled whole years (None if more
    than 1% of resamples cannot be scored). random_mean, random_95: the same payments moved to random years; random_p:
    share of those (counting the observed order once) that score at least rib. All three are None if more than 1% of
    them cannot be scored. extra = further random orders, used for random_p only."""
    pay=np.asarray(pay,float); loss=np.asarray(loss,float)
    ceiling=ceiling_payments(loss) if ceiling is None else np.asarray(ceiling,float)
    T=len(loss)
    a,b=gains(pay,loss,ceiling,rho)
    if not b>1e-12: raise ValueError(NO_SCORE)
    if np.isnan(a): raise ValueError(NO_GAIN)
    draw=np.random.default_rng(seed).integers(0,T,(n,T))
    A,B=gains(pay[draw],loss[draw],ceiling[draw],rho)
    use=(B>1e-12)&~np.isnan(A); left=int((~use).sum()); low=high=None
    if left<=.01*n: low,high=(float(v) for v in np.quantile(A[use]/B[use],(.025,.975)))
    rng=np.random.default_rng(seed+1); moved=pay[np.array([rng.permutation(T) for _ in range(n)])]
    A,B=gains(moved,np.broadcast_to(loss,moved.shape),np.broadcast_to(ceiling,moved.shape),rho)
    random=A/B; random=random[~np.isnan(random)]; rib=float(a/b); mean=q95=p=None
    if n-len(random)<=.01*n:
        mean=float(random.mean()); q95=float(np.quantile(random,.95))
        reached,counted=int((random>=rib-1e-12).sum()),len(random)
        for start in range(0,extra,10000):   # further random orders, for random_p only
            m=min(10000,extra-start); moved=rng.permuted(np.tile(pay,(m,1)),axis=1)
            A,B=gains(moved,np.broadcast_to(loss,moved.shape),np.broadcast_to(ceiling,moved.shape),rho)
            more=A/B; more=more[~np.isnan(more)]
            reached+=int((more>=rib-1e-12).sum()); counted+=len(more)
        p=(1+reached)/(counted+1)
    return dict(rib=rib,low=low,high=high,random_mean=mean,random_95=q95,random_p=p,left_out=left)

def worst_years(loss,k=None):
    """Mask of the k years with the largest loss (default 20% of the years); ties go to the earlier position."""
    loss=np.asarray(loss,float); m=len(loss)
    if k is None: k=int(np.floor(0.2*m+0.5))
    out=np.zeros(m,bool); out[np.argsort(-loss,kind='stable')[:k]]=True
    return out

def hit_score(pay,worst):
    """pay by year, worst = mask of the worst years. score: 0 = chance, 1 = as many hits as possible."""
    pay=np.asarray(pay,float); worst=np.asarray(worst,bool); got=pay>0
    paid=int(got.sum()); k=int(worst.sum()); hits=int((got&worst).sum()); chance=paid*k/len(pay)
    bottom=min(paid,k)-chance; total=pay.sum()
    return dict(paid=paid,hits=hits,chance=float(chance),worst_unpaid=k-hits,
                money_outside=float(pay[~worst].sum()/total) if total>0 else None,
                score=float((hits-chance)/bottom) if bottom else None)
