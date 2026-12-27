"""Plan P15: when rice is planted, province by province. Planted area and planting months only; no loss, no rain.
Run from the repository root with PYTHONPATH=code."""
import json
import numpy as np,pandas as pd
from shapely.geometry import shape,box
from panel import R,TRAIN,KORAT
from units import HELDOUT

PLANTED='เนื้อที่เพาะปลูก'; PERCENT='ร้อยละเนื้อที่เพาะปลูก'
MONTHS={'เมษายน':'apr','พฤษภาคม':'may','มิถุนายน':'jun','กรกฎาคม':'jul','สิงหาคม':'aug','กันยายน':'sep','ตุลาคม':'oct',
        'พฤศจิกายน':'nov','ธันวาคม':'dec','มกราคม':'jan_mar','กุมภาพันธ์':'jan_mar','มีนาคม':'jan_mar'}
ORDER=['apr','may','jun','jul','aug','sep','oct','nov','dec','jan_mar']
PERIODS={'p1':(1992,2004),'p2':(2015,2024)}
SOUTH='ชุมพร สุราษฎร์ธานี นครศรีธรรมราช ระนอง พังงา ภูเก็ต กระบี่ ตรัง พัทลุง สงขลา สตูล ปัตตานี ยะลา นราธิวาส'.split()
BOX=box(97,11.5,106,20.75)

def outlines():
    """{Thai name: outline}; every province matches exactly one outline and every outline is used once."""
    F=json.loads((R/'data_raw/tha_adm1_simplified.geojson').read_text(encoding='utf8'))['features']
    names=[f['properties']['shapeName'].removesuffix(' Province') for f in F]
    assert len(set(names))==len(names)==77
    by=dict(zip(names,(shape(f['geometry']) for f in F)))
    P=json.loads((R/'results/web_country.json').read_text(encoding='utf8'))['provinces']
    assert len({p['th'] for p in P})==len({p['en'] for p in P})==77 and {p['en'] for p in P}==set(names)
    return {p['th']:by[p['en']] for p in P}

def build():
    area=pd.read_csv(R/'data_raw/wet_rice_product.csv',encoding='utf-8-sig').loc[lambda t:t['item']==PLANTED]
    area=area.assign(p=area.prov_dsc.str.strip(),y=area.year-543).loc[lambda t:t.y.between(1981,2024)&t['data'].notna()]
    assert not area.duplicated(['p','y']).any()
    m=pd.read_csv(R/'data_raw/wet_rice_plant_month.csv',encoding='utf-8-sig')
    m=m.assign(p=m.prov_dsc.str.strip(),y=m.year-543,mon=m.month.str.strip().map(MONTHS),name=m.month.str.strip())
    m=m.loc[lambda t:t.y.between(1992,2024)&t['data'].notna()]
    assert m.mon.notna().all() and not m.duplicated(['p','y','name','item']).any()
    G=outlines(); names=sorted(area.p.unique()); assert len(names)==77 and set(names)==set(G) and set(m.p)<=set(names)
    role={t:'korat' for t in KORAT}|{t:'training' for t in TRAIN}|{t:'heldout' for _,th in HELDOUT.values() for t in th}
    rows=[]
    for p in names:
        a=area[area.p==p]; recent=a[a.y>=2015]['data']
        mine=m[m.p==p]; rai=mine[mine['item']==PLANTED]
        S=rai.pivot_table(index='y',columns='mon',values='data',aggfunc='sum').reindex(columns=ORDER).fillna(0)
        total=S.sum(axis=1); S=100*S[total>0].div(total[total>0],axis=0)
        row=dict(province_th=p,south=int(p in SOUTH),role=role.get(p,'new'),planted_years=len(a),first_year=int(a.y.min()),
                 planted_rai=round(float(recent.mean()),1) if len(recent) else np.nan,month_years=len(S))
        median=''
        for k,(lo,hi) in PERIODS.items():
            share=S[(S.index>=lo)&(S.index<=hi)]
            mean=share.mean() if len(share) else pd.Series(np.nan,index=ORDER)
            row.update({f'{k}_{c}':mean[c] for c in ORDER})
            if k=='p2' and len(share): median=ORDER[int(np.argmax(mean.to_numpy().cumsum()>=50-1e-9))]
        sums=mine[mine['item']==PERCENT].groupby('y')['data'].sum()
        row.update(p2_median_month=median,odd_years=int(((sums<99)|(sums>101)).sum()),inside_box=int(BOX.covers(G[p])))
        rows.append(row)
    return pd.DataFrame(rows)

def summary(T):
    out=['Planting only. No loss and no rain was read.','',f'Provinces: {len(T)}.']
    out.append('By role: '+', '.join(f'{k} {(T.role==k).sum()}' for k in ('korat','training','heldout','new'))+'.')
    out.append(f'South: {(T.south==1).sum()} south, {(T.south==0).sum()} not south.')
    out.append(f'Inside the box (lon 97-106, lat 11.5-20.75): {(T.inside_box==1).sum()} inside, {(T.inside_box==0).sum()} not inside.')
    short=T[T.planted_years<44]
    out.append(f'Provinces with fewer than 44 planted years ({len(short)}), with first year: '
               +(', '.join(f'{p} {y}' for p,y in zip(short.province_th,short.first_year)) or 'none')+'.')
    n=T[T.south==0].p2_median_month.value_counts()
    out.append('Provinces not south by median planting month 2015-2024: '
               +', '.join(f'{c} {n[c]}' for c in ORDER if c in n)+(f', no data {n[""]}' if '' in n else '')+'.')
    top=T.sort_values(['odd_years','province_th'],ascending=[False,True]).head(10)
    out.append('Ten provinces with the most odd years (percentages not summing to 99-101): '
               +', '.join(f'{p} {v}' for p,v in zip(top.province_th,top.odd_years))+'.')
    return '\n'.join(out)+'\n'

def main():
    T=build()
    T.to_csv(R/'results/planting_calendar.csv',index=False,float_format='%.4f',encoding='utf-8',lineterminator='\n')
    (R/'results/planting_calendar.txt').write_text(summary(T),encoding='utf8')
    print(summary(T))

if __name__=='__main__': main()
