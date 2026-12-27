"""Plan P57: the score beside the published definition, on made-up records."""
import numpy as np
import published_score as P

def plain_gain(L,pay,premium):
    n=len(L)
    with_it=n/sum(1/(1-L[t]+pay[t]-premium) for t in range(n))
    return with_it-n/sum(1/(1-L[t]) for t in range(n))

def test_published_way_a_second_time():
    loss,index=P.made_up()
    for i in range(20):
        x,L=index[.6][i],loss[i]; got=P.record(x,L)
        c=[]; pay=[]
        for t in range(44):
            other=[k for k in range(44) if k!=t]
            d=np.quantile(L[other],.80)
            slope,start=np.polyfit(x[other],L[other],1)
            c.append(max(0,L[t]-d)); pay.append(max(0,start+slope*x[t]-d))
        for m in P.ADD:
            b=plain_gain(L,c,(1+m)*sum(c)/44)
            a=plain_gain(L,pay,(1+m)*sum(pay)/44)
            assert abs(got['index'][m,'published']-a)<1e-9 and abs(got['true'][m]-b)<1e-9
            if b>1e-12: assert abs(got['score'][m,'published']-a/b)<1e-9
            else: assert np.isnan(got['score'][m,'published'])

def test_a_row_of_the_table_again():
    loss,index=P.made_up()
    got=[P.record(x,l) for x,l in zip(index[.6],loss)]
    table,rank=P.rows(.6,got)
    text=(P.ROOT/'results/published_score.txt').read_text(encoding='utf-8').splitlines()
    assert all(line in text for line in table+[rank])

def test_a_contract_that_never_pays_gains_nothing():
    loss,_=P.made_up()
    got=P.record(np.zeros(44),loss[0])
    assert got['never']['tool'] and all(got['index'][m,'tool']==0 for m in P.ADD)
