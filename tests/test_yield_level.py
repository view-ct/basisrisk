"""Plan P56: the loss worked out from a yield record, on made-up records."""
import numpy as np
import yield_level as Y

def text():
    return (Y.ROOT/'results/yield_level.txt').read_text(encoding='utf-8').splitlines()

def test_a_rising_level_without_bad_years_gives_no_loss():
    years,_,_,_=Y.made(30,'rise',np.zeros((3,30)))
    y=np.tile(100+100*np.arange(30)/29,(3,1))
    for way in ('chosen','line'):
        E,use,error,low=Y.estimate(y,years,way)
        assert use.all() and error==low==0 and E.max()<1e-9

def test_the_straight_line_a_second_time():
    z,_=Y.draws(30); years,y,_,_=Y.made(30,'rise',z)
    E,use,_,_=Y.estimate(y,years,'line')
    assert use.all()
    for i in range(5):
        for t in range(30):
            other=[k for k in range(30) if k!=t]
            slope,start=np.polyfit(years[other],y[i,other],1)
            assert abs(E[i,t]-max(0,1-y[i,t]/(start+slope*years[t])))<1e-9

def test_one_row_of_each_table_again():
    z,e=Y.draws(30)
    line,_,E,use=Y.table1_row(30,'rise','chosen',z)
    assert line in text()
    assert Y.table2_row(30,'rise','chosen',z,e,E,use)[0] in text()
