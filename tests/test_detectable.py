"""Plan P21: the fit, the 15% check at k = 9 and the arithmetic in results/detectable.txt."""
import pathlib,re,sys,numpy as np
R=pathlib.Path(__file__).parents[1]; sys.path.insert(0,str(R/'code'))
from detectable import fit
text=(R/'results/detectable.txt').read_text(encoding='utf8')
NUM=r'([\d.]+)'
A=re.findall(r'^([VDHCM]) +(RIB|money share in worst years|hits per 9 worst years) +'+' +'.join([NUM]*8)+'$',text,re.M)
D=re.findall(r'^([VDHCM]) +(RIB|money share in worst years|hits per 9 worst years) +'+NUM+' +'+NUM+r' +[+-][\d.]+$',text,re.M)
B=re.search(r'a [\d.]+  b [\d.]+  sd k=9 '+NUM+'  direct 9 '+NUM,text)

def test_fit_known():
    k=np.arange(3,10); a,b=fit(k,.02+.3/k)
    assert abs(a-.02)<1e-9 and abs(b-.3)<1e-9
    a,b=fit(k,.3/k-.01); assert a==0 and b>0      # a is not allowed below 0

def test_first_line():
    assert text.startswith('No new loss read. Planning figures from nine neighbouring provinces, not a result.')

def test_sd_at_nine():
    assert len(A)==14
    for row in A: assert abs(float(row[8])/float(row[9])-1)<=.15,row
    assert abs(float(B.group(1))/float(B.group(2))-1)<=.15

def test_detectable_is_2_8_sd():
    sds={(r[0],r[1]):(float(r[6]),float(r[7])) for r in A}; assert len(D)==14
    for row,m,d14,d27 in D:
        for got,s in zip((d14,d27),sds[row,m]): assert abs(float(got)-2.8*s)<=2.8*.00005+.0005
    lines=re.findall(r'^  (\d+) +'+NUM+' +'+NUM+' +'+NUM+'$',text,re.M)
    assert [l[0] for l in lines]==['6','8']
    for _,s,det,_p in lines: assert abs(float(det)-2.8*float(s))<=2.8*.00005+.0005
