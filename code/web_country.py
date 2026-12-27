"""Outlines and names for the page's region and country maps. Reads boundary files only: no rain, no loss, no remark on any province.
Drawing units: x = longitude x cos(13 degrees), y = down, 1 unit = 0.01 degree of latitude, origin at the north-west corner of Thailand's bounds.
results/web_country.json: w and h of the drawing, regions (en, th) and per province en, th, r (number of its region), at (a point well inside, for the name), d (SVG path)
and, for the ten provinces with data on the page, slug. Provinces are simplified together, so no gaps appear between them.
results/web_neighbours.json: box, the edges of the file's window (longitude 85-117, latitude 0-26), the countries around Thailand (en, th, d, at where a name is written) and the two seas (en, th, at). They are drawn below Thailand.
Natural Earth's border differs a little from the province file, so narrow gaps along the land border are given to the country beside them."""
import json,numpy as np,shapely
from shapely.geometry import shape
from shapely.ops import unary_union,polylabel
from panel import R
from web_data import PROVINCES
TH=dict(p.split('=') for p in '''Amnat Charoen=อำนาจเจริญ|Ang Thong=อ่างทอง|Bangkok=กรุงเทพมหานคร|Bueng Kan=บึงกาฬ|Buri Ram=บุรีรัมย์|Chachoengsao=ฉะเชิงเทรา|Chai Nat=ชัยนาท|Chaiyaphum=ชัยภูมิ|Chanthaburi=จันทบุรี|Chiang Mai=เชียงใหม่|Chiang Rai=เชียงราย|Chon Buri=ชลบุรี|Chumphon=ชุมพร|Kalasin=กาฬสินธุ์|Kamphaeng Phet=กำแพงเพชร|Kanchanaburi=กาญจนบุรี|Khon Kaen=ขอนแก่น|Krabi=กระบี่|Lampang=ลำปาง|Lamphun=ลำพูน|Loei=เลย|Lopburi=ลพบุรี|Mae Hong Son=แม่ฮ่องสอน|Maha Sarakham=มหาสารคาม|Mukdahan=มุกดาหาร|Nakhon Nayok=นครนายก|Nakhon Pathom=นครปฐม|Nakhon Phanom=นครพนม|Nakhon Ratchasima=นครราชสีมา|Nakhon Sawan=นครสวรรค์|Nakhon Si Thammarat=นครศรีธรรมราช|Nan=น่าน|Narathiwat=นราธิวาส|Nong Bua Lam Phu=หนองบัวลำภู|Nong Khai=หนองคาย|Nonthaburi=นนทบุรี|Pathum Thani=ปทุมธานี|Pattani=ปัตตานี|Phangnga=พังงา|Phatthalung=พัทลุง|Phayao=พะเยา|Phetchabun=เพชรบูรณ์|Phetchaburi=เพชรบุรี|Phichit=พิจิตร|Phitsanulok=พิษณุโลก|Phra Nakhon Si Ayutthaya=พระนครศรีอยุธยา|Phrae=แพร่|Phuket=ภูเก็ต|Prachin Buri=ปราจีนบุรี|Prachuap Khiri Khan=ประจวบคีรีขันธ์|Ranong=ระนอง|Ratchaburi=ราชบุรี|Rayong=ระยอง|Roi Et=ร้อยเอ็ด|Sa Kaeo=สระแก้ว|Sakon Nakhon=สกลนคร|Samut Prakan=สมุทรปราการ|Samut Sakhon=สมุทรสาคร|Samut Songkhram=สมุทรสงคราม|Saraburi=สระบุรี|Satun=สตูล|Si Sa Ket=ศรีสะเกษ|Sing Buri=สิงห์บุรี|Songkhla=สงขลา|Sukhothai=สุโขทัย|Suphan Buri=สุพรรณบุรี|Surat Thani=สุราษฎร์ธานี|Surin=สุรินทร์|Tak=ตาก|Trang=ตรัง|Trat=ตราด|Ubon Ratchathani=อุบลราชธานี|Udon Thani=อุดรธานี|Uthai Thani=อุทัยธานี|Uttaradit=อุตรดิตถ์|Yala=ยะลา|Yasothon=ยโสธร'''.split('|'))
# The four regions of the Office of Agricultural Economics' rice statistics. Its site could not be opened when this was written; the list is the usual four-region grouping,
# and the order of the provinces in the office's own file (data_raw/wet_rice_product.csv) agrees with it: north, north-east, central, south, then the provinces created later (tests/test_web.py).
REGIONS=[('North-east','ภาคตะวันออกเฉียงเหนือ','Amnat Charoen|Bueng Kan|Buri Ram|Chaiyaphum|Kalasin|Khon Kaen|Loei|Maha Sarakham|Mukdahan|Nakhon Phanom|Nakhon Ratchasima|Nong Bua Lam Phu|Nong Khai|Roi Et|Sakon Nakhon|Si Sa Ket|Surin|Ubon Ratchathani|Udon Thani|Yasothon'),
 ('North','ภาคเหนือ','Chiang Mai|Chiang Rai|Kamphaeng Phet|Lampang|Lamphun|Mae Hong Son|Nakhon Sawan|Nan|Phayao|Phetchabun|Phichit|Phitsanulok|Phrae|Sukhothai|Tak|Uthai Thani|Uttaradit'),
 ('Central','ภาคกลาง','Ang Thong|Bangkok|Chachoengsao|Chai Nat|Chanthaburi|Chon Buri|Kanchanaburi|Lopburi|Nakhon Nayok|Nakhon Pathom|Nonthaburi|Pathum Thani|Phetchaburi|Phra Nakhon Si Ayutthaya|Prachin Buri|Prachuap Khiri Khan|Ratchaburi|Rayong|Sa Kaeo|Samut Prakan|Samut Sakhon|Samut Songkhram|Saraburi|Sing Buri|Suphan Buri|Trat'),
 ('South','ภาคใต้','Chumphon|Krabi|Nakhon Si Thammarat|Narathiwat|Pattani|Phangnga|Phatthalung|Phuket|Ranong|Satun|Songkhla|Surat Thani|Trang|Yala')]
REGION={p:k for k,q in enumerate(REGIONS) for p in q[2].split('|')}
# Thai name and, where there is room for one, the place of the name (longitude, latitude)
AROUND=dict(MMR=('เมียนมา',(96.3,17.4)),LAO=('ลาว',(102.4,19.9)),KHM=('กัมพูชา',(105,12.7)),VNM=('เวียดนาม',(108.2,13.9)),MYS=('มาเลเซีย',(102.2,4.6)),CHN=('จีน',(104,24.5)),IDN=('อินโดนีเซีย',(97.4,3.6)),IND=('อินเดีย',None),BGD=('บังกลาเทศ',None),SGP=('สิงคโปร์',None),PHL=('ฟิลิปปินส์',None),BRN=('บรูไน',None),HKG=('ฮ่องกง',None),MAC=('มาเก๊า',None))
SEAS=[('Gulf of Thailand','อ่าวไทย',(100.95,11.7)),('Andaman Sea','ทะเลอันดามัน',(96.1,10.2))]
KX=np.cos(np.deg2rad(13)); TOL=.008; GAP=.08; SMALL=.002   # degrees; islands below SMALL square degrees are left out unless they are the largest part
def provinces():
    F=json.loads((R/'data_raw/tha_adm1_simplified.geojson').read_text(encoding='utf8'))['features']
    return [f['properties']['shapeName'].removesuffix(' Province') for f in F],shapely.coverage_simplify(np.array([shape(f['geometry']) for f in F]),TOL)
def drawing(G):
    """Functions that turn a point (longitude, latitude) and an outline into drawing units."""
    w,s,e,n=shapely.total_bounds(G); at=lambda x,y:[int(v) for v in np.rint([(x-w)*KX*100,(n-y)*100])]
    def ring(c):
        p=[tuple(at(x,y)) for x,y in c]; p=[q for i,q in enumerate(p) if i==0 or q!=p[i-1]]
        if p[-1]==p[0]: p=p[:-1]
        return f'M{p[0][0]} {p[0][1]}l'+' '.join(f'{b[0]-a[0]} {b[1]-a[1]}' for a,b in zip(p,p[1:]))+'z' if len(p)>2 else ''
    def path(g):
        parts=sorted(getattr(g,'geoms',[g]),key=lambda q:-q.area); parts=parts[:1]+[q for q in parts[1:] if q.area>=SMALL]
        return ''.join(ring(r.coords) for q in parts for r in (q.exterior,*q.interiors))
    return at,path,int(np.ceil((e-w)*KX*100)),int(np.ceil((n-s)*100))
def build():
    names,G=provinces(); at,path,w,h=drawing(G); out=[]; slug={q['en']:q['slug'] for q in PROVINCES}
    for en,g in zip(names,G):
        c=polylabel(max(getattr(g,'geoms',[g]),key=lambda q:q.area),.01)
        out.append(dict(en=en,th=TH[en],r=REGION[en],at=at(c.x,c.y),d=path(g),**({'slug':slug[en]} if en in slug else {})))
    return dict(w=w,h=h,regions=[dict(en=a,th=b) for a,b,_ in REGIONS],provinces=sorted(out,key=lambda q:q['en']))
def around():
    """The neighbours with the gaps along Thailand's land border filled: {iso3: (name, outline)}."""
    F=json.loads((R/'data_extra/natural_earth/neighbours.geojson').read_text(encoding='utf8'))['features']; T=unary_union(provinces()[1]); N={f['properties']['iso3']:(f['properties']['name'],shape(f['geometry']).buffer(0)) for f in F}
    A=unary_union([g for _,g in N.values()]); both=unary_union([A,T]); gaps=both.buffer(GAP).buffer(-GAP).difference(both).intersection(T.buffer(2*GAP)).intersection(A.buffer(2*GAP)); add={k:[] for k in N}
    for q in getattr(gaps,'geoms',[gaps]):
        if q.area>0: add[min(N,key=lambda k:N[k][1].distance(q))].append(q.buffer(.004))
    return {k:(n,unary_union([g,*add[k]]).simplify(.01)) for k,(n,g) in N.items()}
def build_neighbours():
    at,path,_,_=drawing(provinces()[1])
    return dict(box=[*at(85,26),*at(117,0)],countries=[dict(en=n,th=AROUND[k][0],d=path(g),**({'at':at(*AROUND[k][1])} if AROUND[k][1] else {})) for k,(n,g) in around().items()],seas=[dict(en=a,th=b,at=at(*p)) for a,b,p in SEAS])
if __name__=='__main__':
    for name,j in (('country',build()),('neighbours',build_neighbours())): f=R/f'results/web_{name}.json'; f.write_text(json.dumps(j,ensure_ascii=False,separators=(',',':')),encoding='utf8'); print(f.stat().st_size)
