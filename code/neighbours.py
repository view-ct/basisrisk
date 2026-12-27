"""Land around Thailand for the page's country map, cut from Natural Earth 1:50m countries v5.1.2 (public domain).
usage: neighbours.py ne_50m_admin_0_countries.geojson   (from github.com/nvkelso/natural-earth-vector, tag v5.1.2, folder geojson)
Writes data_extra/natural_earth/neighbours.geojson: land without Thailand, by country, lon 85-117, lat 0-26. Needs shapely."""
import json,sys,pathlib
from shapely.geometry import shape,mapping,box
from shapely import set_precision
OUT=pathlib.Path(__file__).resolve().parents[1]/'data_extra/natural_earth/neighbours.geojson'; B=box(85,0,117,26); F=[]
for f in json.load(open(sys.argv[1],encoding='utf8'))['features']:
    p=f['properties']; g=shape(f['geometry']).buffer(0).intersection(B)
    if p['ADM0_A3']!='THA' and not g.is_empty: F.append({'type':'Feature','properties':{'iso3':p['ADM0_A3'],'name':p['NAME']},'geometry':mapping(set_precision(g.simplify(.02),.001))})
OUT.write_text(json.dumps({'type':'FeatureCollection','features':F},separators=(',',':')),encoding='utf8'); print(len(F),[f['properties']['iso3'] for f in F],OUT.stat().st_size)
