"""Writes results/web_bench_page.json, the data that the test page (web/bench.html) carries: the made-up example, made-up values for the files to
fill in, and the loss series of Brazil and Sudan that can be judged. Regions kept back by agreement are left out before their loss is looked at.
Run from the root: python code/web_bench_page.py"""
import csv,json,pathlib,sys
import numpy as np
R=pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0,str(R))
from basisrisk import userdata
from basisrisk.score import perfect_index_score
OUT=R/'results/web_bench_page.json'; FILES={'Brazil':'countries/brazil/data/brazil_loss.csv','Sudan':'countries/sudan/sudan_loss.csv'}
YEARS=range(1995,2025); RANGES={'rain':(60,420,0),'heat':(29,39,1),'green':(.25,.75,2),'river':(1.5,9.5,1),'other':(10,90,0)}   # made-up values, only to be replaced

def countries():
    out=[]
    for country,path in FILES.items():
        kept=userdata._kept_back(R/path)
        with open(R/path,encoding='utf-8-sig',newline='') as f: rows=[r for r in csv.DictReader(f) if userdata._fold(r['region_code']) not in kept]
        places=sorted({(r['region'],r['crop']) for r in rows}); planted={}   # area planted, of the years with a known loss
        for r in rows:
            if r['loss_percent']: planted.setdefault((r['region'],r['crop']),[]).append(float(r['planted']))
        for region,crop in places:
            loss=userdata.read_country_loss(R/path,region,crop)[3]; known=loss.dropna()
            if len(known)<10 or perfect_index_score(known.to_numpy(float)/100) is None: continue   # nothing to judge an index against
            area=planted[(region,crop)]; out.append(dict(country=country,region=region,crop=crop,area=round(float(np.median(area))),years=[int(y) for y in loss.index],loss=[None if v!=v else float(v) for v in loss]))
    return out
def templates():
    out={}
    for n,(kind,(low,high,digits)) in enumerate(RANGES.items()): out[kind]=[round(float(low+(high-low)*u),digits) if digits else int(low+(high-low)*u) for u in np.random.default_rng(100+n).beta(2,2,len(YEARS))]
    out['loss']=[round(float(v),1) for v in np.random.default_rng(200).gamma(1.3,8,len(YEARS)).clip(0,90)]
    # yields in tonnes per hectare that rise slowly, with a few bad harvests
    r=np.random.default_rng(201); out['yield']=[round(float(v),2) for v in (2+.03*np.arange(len(YEARS)))*(1-.5*r.beta(1,5,len(YEARS)))]
    return out
def content():
    example=lambda f:(R/'examples'/f).read_text(encoding='utf-8')
    return dict(example=dict(index=example('my_index.csv'),loss=example('my_yearly_loss.csv')),years=[YEARS[0],YEARS[-1]],templates=templates(),files=FILES,countries=countries())
if __name__=='__main__':
    c=content(); OUT.write_text(json.dumps(c,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n',encoding='utf-8',newline='\n'); print(len(c['countries']),'series,',OUT.stat().st_size,'bytes')
