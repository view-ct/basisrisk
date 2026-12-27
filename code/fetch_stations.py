"""Daily station rain, NOAA GHCN-Daily, stations inside the study window (lon 101-105.7, lat 14.3-18.6), all months 1981-2024.
Writes data_extra/ghcn_daily/rain.csv (station,date,mm,mflag,qflag,sflag) and stations.csv. A day that NOAA does not report is absent, NOT zero.
Run: python code/fetch_stations.py"""
import csv, io, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
OUT = Path(__file__).resolve().parents[1]/'data_extra/ghcn_daily'
IDS = {'TH000048353':'Loei','TH000048356':'Sakon Nakhon','TH000048357':'Nakhon Phanom','TH000048381':'Khon Kaen','TH000048383':'Mukdahan','TH000048405':'Roi Et',
       'TH000048407':'Ubon Ratchathani','TH000048431':'Nakhon Ratchasima','TH000048432':'Surin','THW00041018':'Udon Thani'}
def get(i):
    u = f'https://www.ncei.noaa.gov/data/global-historical-climatology-network-daily/access/{i}.csv'
    t = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'python'}), timeout=90).read().decode()
    rows, at = [], None
    for r in csv.DictReader(io.StringIO(t)):
        at = (i, IDS[i], r['LATITUDE'], r['LONGITUDE'], r['ELEVATION'])
        v = (r.get('PRCP') or '').strip()
        if v and '1981' <= r['DATE'][:4] <= '2024':
            f = ((r.get('PRCP_ATTRIBUTES') or '') + ',,,').split(',')
            rows.append((i, r['DATE'], int(v)/10, *(x.strip() for x in f[:3])))
    return at, rows
if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as p: got = list(p.map(get, IDS))
    for name, head, rows in (('stations.csv', ('station','name','lat','lon','elevation_m'), [a for a, _ in got]),
                             ('rain.csv', ('station','date','mm','mflag','qflag','sflag'), [r for _, q in got for r in q])):
        with open(OUT/name, 'w', newline='', encoding='utf8') as f: w = csv.writer(f, lineterminator='\n'); w.writerow(head); w.writerows(rows)
