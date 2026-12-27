"""basisrisk/trend.py: the level of a yearly series."""
import numpy as np,pytest
from basisrisk.trend import level,expected

YEARS=[1981,1982,1983,*range(1985,1997)]
Y=[102,97,110,95,60,113,108,121,116,104,125,119,131,90,128]
# worked out once with statsmodels 0.14 lowess(frac=10/15, it=2, delta=0), an independent program
OUTSIDE=[100.040741,100.841027,101.801967,104.310635,105.066601,106.490278,109.406888,112.566412,115.069609,116.994182,
         117.889228,118.808022,120.103146,121.399922,122.534859]

def test_equals_an_independent_program():
    assert np.abs(level(Y,YEARS)-OUTSIDE).max()<1e-6

def test_straight_line_is_kept_and_records_do_not_mix():
    line=100+3.*np.arange(30); years=np.arange(1990,2020)
    assert np.abs(expected(line,years)-line).max()<1e-9
    y=100+np.random.default_rng(1).normal(0,8,(4,30))
    assert np.abs(expected(y,years)[2]-expected(y[2],years)).max()<1e-9

def test_the_judged_year_has_no_say():
    y=np.array(Y,float); z=y.copy(); z[4]=1.
    assert expected(y,YEARS)[4]==expected(z,YEARS)[4]

def test_too_few_years():
    with pytest.raises(ValueError): level([1.,2.,3.],[2000,2001,2002])
