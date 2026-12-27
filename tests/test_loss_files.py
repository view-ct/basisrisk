"""Plan P33: every country loss file under countries/. No country is named here.
Rows of kept-back regions are only counted: their loss is not looked at."""
import csv,pathlib
from basisrisk import userdata

ROOT=pathlib.Path(__file__).parents[1]/'countries'

def loss_files():
    out=[]
    for f in sorted(ROOT.rglob('*.csv')):
        with open(f,encoding='utf-8-sig',errors='replace',newline='') as g: first=g.readline().rstrip('\r\n')
        if first==','.join(userdata.COUNTRY_HEADER): out.append(f)
    return out

def test_every_country_loss_file():
    files=loss_files()
    assert files
    for f in files:
        country=ROOT/f.relative_to(ROOT).parts[0]
        assert (country/'README.md').is_file(),country
        held=[d/'held_back.txt' for d in (f.parent,f.parent.parent) if (d/'held_back.txt').is_file()]
        assert held,f
        with open(f,encoding='utf-8-sig',newline='') as g: rows=list(csv.DictReader(g))
        codes={userdata._fold(r['region_code']) for r in rows}
        kept=userdata._kept_back(f)
        assert kept<=codes,(f,kept-codes)
        pairs=set(); kept_pairs=set()
        for r in rows:
            if userdata._fold(r['region_code']) in kept:
                kept_pairs.add((r['region_code'],r['crop'])); continue
            pairs.add((r['region_code'],r['crop']))
            if r['loss_percent'] and r['planted'] and float(r['planted'])>0:
                want=100*(1-float(r['harvested'])/float(r['planted']))
                assert abs(float(r['loss_percent'])-want)<=0.06,(f,r['region_code'],r['crop'],r['year'])
        for code,crop in sorted(pairs): userdata.read_country_loss(f,code,crop)
        print(f'{f.name}: {len(pairs)} pairs read, {len(kept_pairs)} kept back')
