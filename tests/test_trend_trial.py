"""Plan P58: index and loss with the trend taken out, on made-up records."""
import numpy as np
import trend_trial as Q
from basisrisk.trend import level
from basisrisk.bench import both_follow_years

def test_a_straight_line_leaves_nothing_and_means_are_kept():
    for T in Q.TS:
        years,losses,index=Q.made(T)
        assert Q.nothing_left(Q.detrended(index['calendar'][:2],years),index['calendar'][:2]).all()
        for v in (losses['A'],losses['B'],losses['C'],index['noise'],index['drifting noise']):
            assert np.abs(Q.detrended(v[:20],years).mean(1)-v[:20].mean(1)).max()<1e-9

def test_values_after_a_second_time():
    for T in Q.TS:
        years,losses,index=Q.made(T)
        x=index['drifting noise']; L=losses['B']
        x2=Q.detrended(x,years); L2=np.clip(Q.detrended(L,years),0,1)
        for i in range(3):
            for v,after,clip in ((x[i],x2[i],False),(L[i],L2[i],True)):
                lev=level(v,years); mean=sum(lev)/T
                for t in range(T):
                    w=v[t]-lev[t]+mean
                    if clip: w=min(max(w,0),1)
                    assert abs(after[t]-w)<1e-9
        assert any(both_follow_years(index['calendar'][i],L[i],years) for i in range(Q.RECORDS))

def test_the_rows_of_one_pair_again():
    text=(Q.ROOT/'results/trend_trial.txt').read_text(encoding='utf-8').splitlines()
    table,diff=Q.lines(30,'A','real',Q.pair(30,'A','real'))
    assert all(line in text for line in table+[diff])
