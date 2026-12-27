"""Plan P23: the floor-to-ceiling score."""
import itertools
import numpy as np,pandas as pd,pytest
from panel import R,NAMES,chirps_wide_rain,indices
from index_table import NINE,YEARS
from basisrisk.score import perfect_index_score
from basisrisk import judged_payments,ceiling_payments,gains,score,worst_years,hit_score
from basisrisk.bench import province_loss

D=pd.read_csv(R/'results/index_table.csv')
def col(name,c): return D[D.province==name].set_index('year')[c].loc[YEARS].to_numpy(float)

def test_payments_and_ceiling_equal_the_p20_table():
    years=np.array(YEARS); rain=chirps_wide_rain(NINE)[years-1981]
    for j,n in enumerate(NINE):
        x=-indices(rain[:,:,j],years)[NAMES[1]].to_numpy(float)
        assert np.abs(judged_payments(x)-col(n,'pay_r')).max()<1e-9
        assert np.abs(ceiling_payments(col(n,'loss'))-col(n,'ceiling')).max()<1e-9

@pytest.mark.parametrize('c,want',[('pay_r',.113),('pay_v',-.260)])
def test_summed_gains_equal_the_p20_table(c,want):
    g=np.array([gains(col(n,c),col(n,'loss'),col(n,'ceiling')) for n in NINE])
    assert abs(g[:,0].sum()/g[:,1].sum()-want)<.001

def test_ceiling_scores_one():
    loss=col('Khon Kaen','loss'); c=ceiling_payments(loss)
    assert score(c,loss,n=200)['rib']==pytest.approx(1)

def test_three_years_by_hand():
    # loss 0, 0, 1/2; payments 0, 1, 1; ceiling 0, 0, 3/10. Premium = 1/10, scale s = (1/10)/(2/3) = 3/20.
    # CRRA 2: the certainty equivalent is 3 / sum(1/wealth).
    # no insurance: wealth 1, 1, 1/2                 -> 3/(1+1+2) = 3/4
    # index:        wealth 9/10, 21/20, 11/20        -> 3/(10/9+20/21+20/11) = 2079/2690
    # ceiling:      wealth 9/10, 9/10, 7/10          -> 3/(10/9+10/9+10/7) = 189/230
    a,b=gains([0,1,1],[0,0,.5],[0,0,.3])
    assert a==pytest.approx(2079/2690-3/4) and b==pytest.approx(189/230-3/4)

def test_no_payment_scores_zero():
    loss=col('Khon Kaen','loss')
    assert score(np.zeros(len(loss)),loss,n=200)['rib']==0

def test_constant_loss_is_an_error():
    with pytest.raises(ValueError,match='cannot be worked out'): score(np.arange(20)>15,np.full(20,.1),n=10)

def test_same_seed_same_dict():
    loss=col('Khon Kaen','loss'); pay=col('Khon Kaen','pay_r')
    a=score(pay,loss,n=500,seed=3)
    assert a==score(pay,loss,n=500,seed=3) and a['low']<a['rib']<a['high'] and a['random_mean']<a['random_95']

def test_hits_of_r_with_nine_worst_years():
    hits=sum(hit_score(col(n,'pay_r'),worst_years(col(n,'loss'),9))['hits'] for n in NINE)
    assert hits==34

def test_worst_years_and_hit_score_by_hand():
    w=worst_years([1,3,3,2,0],2)
    assert list(w)==[False,True,True,False,False] and worst_years(np.arange(42)).sum()==8
    r=hit_score([1,1,0,0,0],w)
    assert (r['paid'],r['hits'],r['worst_unpaid'])==(2,1,1) and r['chance']==pytest.approx(.8)
    assert r['money_outside']==pytest.approx(.5) and r['score']==pytest.approx((1-.8)/(2-.8))
    none=hit_score(np.zeros(5),w)
    assert none['money_outside'] is None and none['score'] is None

def test_random_p_equals_all_orders_of_six_years():
    loss=np.array([.05,.30,.10,.02,.20,.08]); pay=np.array([0,.6,.1,0,.3,.2])
    c=ceiling_payments(loss); a,b=gains(pay,loss,c)
    all_=np.array([pay[list(o)] for o in itertools.permutations(range(6))])
    A,B=gains(all_,np.broadcast_to(loss,all_.shape),np.broadcast_to(c,all_.shape))
    assert len(all_)==720 and not np.isnan(A).any()
    assert abs(score(pay,loss,n=20000)['random_p']-(A/B>=a/b-1e-12).mean())<.02

def test_a_payment_record_that_cannot_be_scored_is_an_error():
    loss=np.full(20,.1); loss[[3,8]]=.999; pay=np.zeros(20); pay[[0,1]]=1
    with pytest.raises(ValueError,match='near-total loss'): score(pay,loss,n=10)

def test_noise_best_of_twenty_is_rarely_called_above_random():
    # 400 standard normal indices for Loei in groups of 20; the best of each group is judged with 20 tries stated
    L=province_loss('Loei')[1].dropna().to_numpy(float)/100; c=ceiling_payments(L)
    x=np.random.default_rng(5).standard_normal((400,len(L)))
    pays=np.array([judged_payments(v) for v in x])
    a,b=gains(pays,np.broadcast_to(L,pays.shape),np.broadcast_to(c,pays.shape))
    assert not np.isnan(a).any()
    flagged=0
    for g in range(20):
        best=g*20+int(np.argmax((a/b)[g*20:g*20+20]))
        flagged+=1-(1-score(pays[best],L,c,n=2000)['random_p'])**20<=.05
    assert flagged<=4

def perfect_by_hand(loss):
    """Second version with sorted lists, nothing from score.py."""
    def quantile(v,q):
        v=sorted(v); h=(len(v)-1)*q; i=int(h)
        return v[i]+(h-i)*(v[min(i+1,len(v)-1)]-v[i])
    T=len(loss); pay=[]; top=[]
    for t in range(T):
        rest=loss[:t]+loss[t+1:]
        a=quantile(rest,.80); b=quantile(rest,.95); b=b if b>a else a+1e-9
        pay.append(min(1,max(0,(loss[t]-a)/(b-a))))
        top.append(max(0,loss[t]-quantile(rest,.80)))
    premium=sum(top)/T; scale=premium/(sum(pay)/T)
    certain=lambda wealth:T/sum(1/w for w in wealth)
    none=certain([1-l for l in loss])
    index=certain([1-l+scale*p-premium for l,p in zip(loss,pay)])
    ceiling=certain([1-l+c-premium for l,c in zip(loss,top)])
    return (index-none)/(ceiling-none)

def test_perfect_index_score_of_the_ten_provinces():
    want={'Khon Kaen':.953,'Buri Ram':.799,'Sakon Nakhon':.999,'Nakhon Ratchasima':.838}
    names=NINE+['Nakhon Ratchasima'] if 'Nakhon Ratchasima' not in NINE else NINE
    assert len(set(names))==10 and set(want)<=set(names)
    for n in names:
        loss=province_loss(n)[1].dropna().to_numpy(float)/100
        got=perfect_index_score(loss)
        assert got==pytest.approx(perfect_by_hand(loss.tolist()),abs=1e-9),n
        if n in want: assert abs(got-want[n])<5e-4,(n,got)

def test_perfect_index_score_of_a_loss_that_never_varies():
    assert perfect_index_score([.2]*20) is None and perfect_index_score([0]*20) is None

def test_extra_orders_change_random_p_only():
    loss=col('Khon Kaen','loss'); pay=col('Khon Kaen','pay_r')
    a=score(pay,loss); b=score(pay,loss,extra=20000)
    assert a.keys()==b.keys() and all(a[k]==b[k] for k in a if k!='random_p')

def breaker_index():   # breaker run 3, finding 1
    loss=province_loss('Khon Kaen')[1].to_numpy(float)
    x=np.round(np.random.default_rng(16).normal(size=44)+.45*(loss-loss.mean())/loss.std(),3)
    return x,loss/100

@pytest.mark.parametrize('seed',[1,2,3])
def test_chance_after_twenty_tries_is_steady(seed):
    x,loss=breaker_index()
    p=score(judged_payments(x),loss,seed=seed,extra=500000)['random_p']
    assert .048<=1-(1-p)**20<=.058
