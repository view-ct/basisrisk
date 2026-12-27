"""Held-out units with constant 1981 boundaries (plan P01): a child province is added back to its parent in all years."""
import pandas as pd
from panel import R,Y

# unit -> (polygons, Thai names); the first of each is the parent
HELDOUT={
    'Chaiyaphum':(('Chaiyaphum',),('ชัยภูมิ',)),
    'Nakhon Phanom':(('Nakhon Phanom','Mukdahan'),('นครพนม','มุกดาหาร')),
    'Roi Et':(('Roi Et',),('ร้อยเอ็ด',)),
    'Nong Khai':(('Nong Khai','Bueng Kan'),('หนองคาย','บึงกาฬ')),
    'Udon Thani':(('Udon Thani','Nong Bua Lam Phu'),('อุดรธานี','หนองบัวลำภู')),
    'Ubon Ratchathani':(('Ubon Ratchathani','Amnat Charoen'),('อุบลราชธานี','อำนาจเจริญ')),
}
PLANTED,HARVESTED='เนื้อที่เพาะปลูก','เนื้อที่เก็บเกี่ยว'

def unit_loss(units,table=None,allow_heldout=False):
    """1 - sum(harvested)/sum(planted), percent; years x units. units is in the format of HELDOUT. For each unit and year
    the Thai names that have a row are summed. NaN if the parent (first name) has no row or a missing value, or if any
    row that is summed has a missing value. table has the format of wet_rice_product.csv (tests)."""
    wanted={n for _,names in units.values() for n in names}
    if table is None:
        held={n for _,names in HELDOUT.values() for n in names}
        if wanted&held and not allow_heldout: raise PermissionError('held-out loss data requested without allow_heldout=True')
        table=pd.read_csv(R/'data_raw/wet_rice_product.csv',encoding='utf-8-sig')
    d=table.assign(p=table.prov_dsc.str.strip(),y=table.year-543)
    d=d[d.p.isin(wanted)&d['item'].isin((PLANTED,HARVESTED))]
    v={(y,p,i):x for y,p,i,x in zip(d.y,d.p,d['item'],d['data'])}
    assert len(v)==len(d), 'more than one row for a province, year and item'
    rows={(y,p) for y,p,_ in v}; nan=float('nan')
    out=pd.DataFrame(nan,index=Y,columns=list(units))
    for u,(_,names) in units.items():
        for y in Y:
            if (y,names[0]) not in rows: continue
            have=[n for n in names if (y,n) in rows]
            planted=sum(v.get((y,n,PLANTED),nan) for n in have); harvested=sum(v.get((y,n,HARVESTED),nan) for n in have)
            out.loc[y,u]=100*(1-harvested/planted)
    return out
