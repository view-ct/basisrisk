"""NOAA STAR blended vegetation health, weekly means by province over cropland, 1982-2024, no login.
Writes data_extra/noaa_vhi/vhi.csv (province,year,week,SMN,SMT,VCI,TCI,VHI). Values NOAA marks as missing (negative) are left out, never set to zero.
VCI is greenness and TCI temperature, each against the same place's own history (0 worst, 100 best); VHI is their mean. Province names and borders are NOAA's.
Run: python code/fetch_vhi.py"""
import csv,re,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]/'data_extra/noaa_vhi'
URL='https://www.star.nesdis.noaa.gov/smcd/emb/vci/VH/get_TS_admin.php?country=THA&provinceID={}&year1=1981&year2=2024&type=Mean'
def get(i):
    for n in range(4):
        try: t=urllib.request.urlopen(urllib.request.Request(URL.format(i),headers={'User-Agent':'python'}),timeout=60).read().decode('utf8','replace'); break
        except Exception as e: err=e; time.sleep(4*(n+1))
    else: raise RuntimeError(f'{i} {err!r}')
    t=re.sub('<[^>]*>','\n',t); m=re.search(r'Province=\s*(\d+):\s*([^,]*),',t); rows=[]
    if not m or not m[2].strip(): return i,None,rows
    for l in t.splitlines():
        p=[x.strip() for x in l.split(',')]
        if len(p)>=7 and p[0].isdigit() and len(p[0])==4 and all(float(x)>=0 for x in p[2:7]): rows.append([m[2].strip(),int(p[0]),int(p[1]),*p[2:7]])
    return i,m[2].strip(),rows
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(4) as ex: got=list(ex.map(get,range(1,81)))
    rows=[r for _,n,q in got if n for r in q]
    with open(OUT/'vhi.csv','w',newline='',encoding='utf8') as f: w=csv.writer(f,lineterminator='\n'); w.writerow('province year week SMN SMT VCI TCI VHI'.split()); w.writerows(rows)
    print(len({r[0] for r in rows}),'provinces',len(rows),'rows; empty ids',[i for i,n,q in got if not q])
