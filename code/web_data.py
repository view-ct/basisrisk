"""Numbers for the web page: Korat, the nine training provinces and any in EXTRA, three datasets, three indices, 44 years. Contract settings as everywhere else (contract.py), each dataset and province with its own terms.
Writes results/web_provinces.json (the list, first one = first view) and results/web_data/<slug>.json. In-sample and descriptive. Held-out provinces are never read here."""
import json,numpy as np
from panel import *
from contract import terms,payout,premium
IDX={'total':'I1_total_JulOct','driest30':'I2_driest30d','run':'I3_dry_run(-)'}
RAIN={'chirps':chirps_wide_rain,'power':power_rain,'era5land':era5_rain}
EXTRA={}   # more provinces for the page, Thai name: English name as in the boundary file; how to add one: web/README.md. Never a held-out province.
PROVINCES=[dict(slug=en.lower().replace(' ','-'),th=th,en=en) for th,en in {**KORAT,**TRAIN,**EXTRA}.items()]
def page(q,L,rain):
    """One province: q = entry of PROVINCES, L = loss by year, rain = {dataset: (year, 24)}."""
    bad=set(L.nlargest(9).index); o=dict(slug=q['slug'],years=[int(y) for y in Y],loss=[round(float(v),1) for v in L],worst9=[y in bad for y in L.index],datasets={}); assert np.isfinite(L).all()
    for d,p in rain.items():
        I=indices(p); o['datasets'][d]=dict(rain=[[round(float(v),1) for v in r] for r in p],index={})
        for k,c in IDX.items():
            x=-I[c].to_numpy(float); t,e=terms(x); y=payout(x,t,e)
            o['datasets'][d]['index'][k]=dict(value=[round(float(-v if k!='run' else v),3) for v in x],trigger=round(abs(t),1),exit=round(abs(e),1),payout=[round(float(v),3) for v in y],premium=round(premium(y),3))
    return o
if __name__=='__main__':
    P={d:f([q['en'] for q in PROVINCES]) for d,f in RAIN.items()}; L=loss_table([q['th'] for q in PROVINCES]); out=R/'results/web_data'; out.mkdir(exist_ok=True)
    (R/'results/web_provinces.json').write_text(json.dumps(PROVINCES,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
    for n,q in enumerate(PROVINCES):
        s=json.dumps(page(q,L[q['th']],{d:p[:,:,n] for d,p in P.items()}),ensure_ascii=False,separators=(',',':')); (out/f"{q['slug']}.json").write_text(s,encoding='utf8'); print(q['slug'],len(s))
