"""The page shows only numbers that the analysis produces, and never a held-out province."""
import base64,json,os,pathlib,re,shlex,subprocess,sys,zlib,numpy as np,pytest
R=pathlib.Path(__file__).parents[1]; sys.path.insert(0,str(R/'code'))
read=lambda f:json.loads((R/f).read_text(encoding='utf8'))
LIST=read('results/web_provinces.json'); SLUGS=[q['slug'] for q in LIST]; HELD=['Chaiyaphum','Nakhon Phanom','Roi Et','Nong Khai','Udon Thani','Ubon Ratchathani','ชัยภูมิ','นครพนม','ร้อยเอ็ด','หนองคาย','อุดรธานี','อุบลราชธานี','Mukdahan','Bueng Kan','Nong Bua Lam Phu','Amnat Charoen','มุกดาหาร','บึงกาฬ','หนองบัวลำภู','อำนาจเจริญ']
data=lambda s:read(f'results/web_data/{s}.json')
maps=lambda s:read(f'results/web_map/{s}.json')
index=lambda:(R/'web/dist/index.html').read_text(encoding='utf8')
def test_only_korat_and_the_training_provinces():
    from panel import KORAT,TRAIN
    from web_data import EXTRA
    assert not {*EXTRA,*EXTRA.values()}&{*HELD}   # EXTRA stays empty in this repository until the planner allows more (web/PLAN.md, W4b)
    assert [(q['th'],q['en']) for q in LIST]==list({**KORAT,**TRAIN,**EXTRA}.items()) and len(LIST)==10+len(EXTRA) and SLUGS[0]=='nakhon-ratchasima'
    assert SLUGS==[q['en'].lower().replace(' ','-') for q in LIST]
    for d in ('web_data','web_map'): assert sorted(f.stem for f in (R/'results'/d).iterdir())==sorted(SLUGS)
    names=HELD+[h.lower().replace(' ','-') for h in HELD]
    for f in [R/'web/dist/index.html',*(f for f in (R/'web/dist/data').iterdir() if f.name!='country.js'),*(R/'results').glob('web_*/*'),R/'results/web_provinces.json',*(f for f in (R/'web/src').rglob('*') if f.suffix in ('.ts','.tsx','.js'))]:
        t=f.read_text(encoding='utf8'); assert not any(n in t or n in f.name for n in names),f
@pytest.fixture(scope='module')
def source():
    from panel import chirps_wide_rain,power_rain,era5_rain,loss_table
    en=[q['en'] for q in LIST]; return dict(chirps=chirps_wide_rain(en),power=power_rain(en),era5land=era5_rain(en)),loss_table([q['th'] for q in LIST])
@pytest.mark.parametrize('s',SLUGS)
def test_page_numbers(s,source):
    from contract import terms,payout
    from panel import indices,Y
    n=SLUGS.index(s); j=data(s); L=source[1].iloc[:,n]; assert j['datasets'].keys()==maps(s)['datasets'].keys()==source[0].keys()
    assert j['years']==[int(y) for y in Y] and np.allclose(j['loss'],L,atol=.051) and sum(j['worst9'])==9 and L[j['worst9']].min()>=L[[not w for w in j['worst9']]].max()
    for d,r in source[0].items():
        p=r[:,:,n]; I=indices(p); assert np.allclose(j['datasets'][d]['rain'],p,atol=.051)
        for k,c in (('total','I1_total_JulOct'),('driest30','I2_driest30d'),('run','I3_dry_run(-)')):
            x=-I[c].to_numpy(float); q=j['datasets'][d]['index'][k]; t,e=terms(x); assert np.allclose(q['value'],np.abs(x),atol=.0006) and np.allclose([q['trigger'],q['exit']],[abs(t),abs(e)],atol=.051); assert np.allclose(q['payout'],payout(x,t,e),atol=.00051)
def test_first_view_disagrees_as_the_page_says():
    j=data(SLUGS[0]); i=j['years'].index(2019); a,b=(j['datasets'][d]['index']['run']['payout'][i] for d in ('chirps','power')); assert (a>0)!=(b>0)
def test_readme_example_is_true():
    """The opening example of the page on the Thai study, in both languages: loss and all three payouts in 2019, and in how many years the three do not all agree on paying."""
    j=data(SLUGS[0]); i=j['years'].index(2019); pay=lambda k:np.array([j['datasets'][d]['index'][k]['payout'] for d in ('chirps','power','era5land')]); split=lambda k:int(((pay(k)>0).any(0)&(pay(k)<=0).any(0)).sum())
    a,b,c=(f'{100*v:.0f}%' for v in pay('run')[:,i]); n,m,o=map(split,('run','driest30','total')); assert m==o and len(j['datasets'])==3
    en,th=((R/f).read_text(encoding='utf8') for f in ('THAI_RICE.md','THAI_RICE_TH.md'))
    assert f"{j['loss'][i]}% of the planted rice area" in en and f'{a} of the insured sum with CHIRPS, {b} with NASA POWER and {c} with ERA5-Land' in en and f'whether to pay in {n} of 44 years; with each of the two other contracts on the page it is {m} of 44' in en
    assert f"พื้นที่ปลูกข้าว {j['loss'][i]}%" in th and f'CHIRPS จะให้จ่าย {a} ของวงเงิน NASA POWER ให้จ่าย {b} และ ERA5-Land ให้จ่าย {c}' in th and f'มี {n} จาก 44 ปี' in th and f'สัญญาละ {m} จาก 44 ปี' in th
    assert not any(h in t for h in HELD for t in (en,th)) and (R/'web/preview.webp').stat().st_size<=2_000_000
def test_readme_states_the_held_out_result_as_filed():
    """Hits among the 9 worst years and the number expected by chance, CHIRPS with its own terms (case A), from the file of the single opening."""
    t=(R/'results/contract_final_heldout.txt').read_text(encoding='utf8').split('damaged = 9 worst known loss years ==')[1].split('==')[0]; head,*rows=[l.split() for l in t.strip().splitlines()]; A={r[0]:dict(zip(head,r)) for r in rows if r[1]=='A'}
    a,b=((q['hit9'],f"{float(q['chance9']):.0f}") for q in (A['I2'],A['I1'])); en,th=((R/f).read_text(encoding='utf8') for f in ('THAI_RICE.md','THAI_RICE_TH.md'))
    assert f'{a[0]} against about {a[1]} for the driest 30 days with CHIRPS, {b[0]} against about {b[1]} for total rain' in en and f'30 วันแห้งสุดตรง {a[0]} ครั้ง เทียบกับราว {a[1]} ครั้งถ้าสุ่ม ส่วนเกณฑ์ฝนรวมตรง {b[0]} ครั้ง เทียบกับราว {b[1]} ครั้ง' in th
    x,y=((R/f).read_text(encoding='utf8') for f in ('README.md','README_TH.md')); assert f'caught {a[0]} or {b[0]} of the bad years' in x and f'have caught about {a[1]}.' in x and f'{a[0]} หรือ {b[0]} ครั้ง' in y and f'จะตรงราว {a[1]} ครั้ง' in y and a[1]==b[1]
    h=index(); assert 'In six other provinces set aside for testing' in h and 'ในอีกหกจังหวัดที่กันไว้ทดสอบ' in h
def test_readmes_quote_what_the_command_prints():
    """The example command of both READMEs is run as written; the quoted lines stand in its output, unbroken and unchanged."""
    quoted=[]
    for f in ('README.md','README_TH.md'):
        t=(R/f).read_text(encoding='utf8'); cmd,=re.findall(r'^    python (-m basisrisk test .*)$',t,re.M); q,=re.findall(r'```text\n(.*?\n)```',t,re.S); quoted.append((cmd,q))
        assert t.index(cmd)<t.index('](results/results_table.md)') and cmd in (R/'CONTRIBUTING.md').read_text(encoding='utf8')
    assert quoted[0]==quoted[1]; cmd,q=quoted[0]
    r=subprocess.run([sys.executable,*shlex.split(cmd)],cwd=R,env={**os.environ,'PYTHONIOENCODING':'utf8'},capture_output=True,text=True,encoding='utf8'); assert r.returncode==0,r.stderr
    assert '\n'+q in r.stdout and len(q.splitlines())>=12 and 'Not shown to be better than no insurance.' in q and 'random years: mean' in q
def test_readmes_lead_an_own_file_to_a_result(tmp_path):
    """web/PLAN.md, W20: the two small tables and the command for daily rain, as printed in both READMEs, are used as a visitor would use them. All rain here is made up."""
    import datetime as D
    rows,cmds=[],[]
    for f in ('README.md','README_TH.md'):
        t=(R/f).read_text(encoding='utf8'); top=t.split('\n## ')[0]; rows.append(re.findall(r'^\| (\d{4}) \| ([\d.]+) \| \| (\d{4}) \| ([\d.]+) \|$',t,re.M)); cmds.append(re.findall(r'^    python (-m basisrisk RAIN\.csv --yearly .*)$',t,re.M))
        assert '1,000' in t and '880' in t and not re.search(r'Thai|rice|ไทย|ข้าว',''.join(top.split('\n\n')[:4])),f
    assert rows[0]==rows[1] and len(rows[0])==3 and all(a==c for a,_,c,_ in rows[0]) and rows[0][1][3]==f'{100*(1-880/1000):.0f}' and cmds[0]==cmds[1] and len(cmds[0])==1
    days=[D.date(1995,1,1)+D.timedelta(i) for i in range(30*365)]; rain={d:(d.toordinal()*7919%97)/10 for d in days}; run=lambda a:subprocess.run([sys.executable,*a],cwd=tmp_path,env={**os.environ,'PYTHONPATH':str(R),'PYTHONIOENCODING':'utf8'},capture_output=True,text=True,encoding='utf8')
    (tmp_path/'RAIN.csv').write_text('date,mm\n'+''.join(f'{d},{v}\n' for d,v in rain.items())); r=run(shlex.split(cmds[0][0])); assert r.returncode==0,r.stderr
    got=dict(l.split(',') for l in (tmp_path/'T.csv').read_text().split()[1:]); assert len(got)>=29 and all(abs(float(v)-sum(x for d,x in rain.items() if d.year==int(y) and 5<=d.month<=9))<.01 for y,v in got.items())
    (tmp_path/'L.csv').write_text('year,loss\n'+''.join(f'{y},{int(y)*31%23}\n' for y in got)); r=run(['-m','basisrisk','test','T.csv','--bad','low','--loss','L.csv','--tries','1']); assert r.returncode==0 and 'Floor to ceiling (RIB)' in r.stdout,r.stderr
def test_launch_picture_shows_what_the_command_prints():
    """The text stored in notes/launch/command.png is what code/web_picture.py would draw now; all of it is printed by the command, except the title and the marked gaps."""
    from PIL import Image
    sys.path.insert(0,str(R/'code')); import web_picture as W
    cmd,out=W.run(); lines=W.choose(out); im=Image.open(W.OUT); assert W.OUT.stat().st_size<=300_000 and im.text['drawn']==W.stored(cmd,lines)
    shown=[l for k,l in lines if k!='left']; assert all(l in [o.rstrip() for o in out]+out for l in shown) and W.VERDICT in shown and [k for k,_ in lines].count('bad')==1
    text='\n'.join(out); a=text.index('Paid in'); b=text.index('\n',text.index('Base premium')); assert text[a:b] in '\n'.join(shown)
def test_readmes_link_every_country_and_every_link_leads_somewhere():
    """Each folder directly under countries/ with a README.md, except survey, in both languages; no link in the READMEs to a missing file or heading."""
    en,th=((R/f).read_text(encoding='utf8') for f in ('README.md','README_TH.md')); names=sorted(p.parent.name for p in (R/'countries').glob('*/README.md') if p.parent.name!='survey'); assert len(names)>=3
    for n in names: assert f'](countries/{n}/README.md)' in en,n; assert f"](countries/{n}/{'README_TH.md' if (R/'countries'/n/'README_TH.md').exists() else 'README.md'})" in th,n
    assert '](CONTRIBUTING.md' not in th and 'GHCN-Daily' in en and 'GHCN-Daily' in th
    for t in (en,th,*((R/f).read_text(encoding='utf8') for f in ('THAI_RICE.md','THAI_RICE_TH.md'))):
        for path,_,anchor in (l.partition('#') for l in re.findall(r'\]\((?!https?:)([^)]+)\)',t)):
            assert (R/path).exists(),path
            if anchor: assert anchor in [h.strip().lower().replace(' ','-') for h in re.findall(r'^#+ (.*)$',(R/path).read_text(encoding='utf8'),re.M)],anchor
def test_readmes_say_where_a_yearly_number_comes_from_and_whose_work_it_is():
    """web/PLAN.md, W25: the DOI under "Data" is linked before the command for daily rain, and the publisher is the name in LICENSE, in the paragraph that says that no expert has checked the work."""
    name=re.search(r'Copyright \(c\) \d+ (.+)',(R/'LICENSE').read_text(encoding='utf8'))[1].strip()
    for f,daily,expert in (('README.md','**From daily rain.**','No independent expert has checked it'),('README_TH.md','**ถ้ามีฝนรายวัน**','ยังไม่มีผู้เชี่ยวชาญอิสระตรวจ')):
        t=(R/f).read_text(encoding='utf8'); doi=re.search(r'CHIRPS v3.*doi:(\S+)',t)[1]; before=t[:t.index(daily)].rstrip().split('\n')[-1]
        assert f'](https://doi.org/{doi})' in before and '`--tries`' in before,f
        whose=[p for p in t.split('\n') if expert in p]; assert len(whose)==1 and name in whose[0] and '](LICENSE)' in whose[0] and 'MIT' in whose[0],f
def test_readmes_say_that_missing_days_are_not_dry_days():
    """web/PLAN.md, T11: missing days, maps instead of tables, and the number of complete seasons at six weather stations, counted again from their rain."""
    import csv
    from collections import Counter
    D=R/'data_extra/ghcn_daily'; six={'Loei','Sakon Nakhon','Khon Kaen','Mukdahan','Nakhon Ratchasima','Surin'}
    with (D/'stations.csv').open(encoding='utf8') as f: ids={r['station'] for r in csv.DictReader(f) if r['name'] in six}
    with (D/'rain.csv').open(encoding='utf8') as f: days={(r['station'],r['date']) for r in csv.DictReader(f) if r['station'] in ids and r['mm'] and not r['qflag'] and '07'<=r['date'][5:7]<='10' and '1981'<=r['date'][:4]<='2024'}
    full=Counter(s for (s,_),n in Counter((s,d[:4]) for s,d in days).items() if n==123); low,high=min(full.values()),max(full.values()); assert len(ids)==len(full)==6
    for f,quotes in (('README.md',('because a missing day is not a dry day. Days without rain must stand in your file as 0.','Satellite rainfall comes as maps, not as a table',f'only {low} to {high} of the 44 years from 1981 to 2024')),('README_TH.md',('เพราะวันที่ไม่มีข้อมูลไม่ได้แปลว่าฝนไม่ตก วันที่ฝนไม่ตกต้องใส่เป็น 0 ในไฟล์','ฝนจากดาวเทียมมาเป็นแผนที่ ไม่ใช่ตาราง',f'เพียง {low} ถึง {high} ปี จาก 44 ปี (พ.ศ. {1981+543} ถึง {2024+543})'))):
        t=(R/f).read_text(encoding='utf8')
        for q in quotes: assert q in t,(f,q)
def test_era5_land_is_credited():
    h=index(); assert 'Contains modified Copernicus Climate Change Service information' in h and 'contains modified Copernicus Climate Change Service information' in h and 'CC BY 4.0' in h
def test_every_source_is_credited_in_both_languages_and_the_limits_stay_on_the_first_card():
    h=index()
    for q in ('สำนักงานเศรษฐกิจการเกษตร (CC BY-NC','Thai Office of Agricultural Economics (CC BY-NC','ฝน CHIRPS v3','Rain, CHIRPS v3','ฝน NASA POWER','Rain, NASA POWER','ฝน ERA5-Land','Rain, ERA5-Land','geoBoundaries/ผู้ร่วมสร้าง OpenStreetMap (ODbL)','geoBoundaries/OpenStreetMap contributors (ODbL)','Natural Earth (สาธารณสมบัติ)','Natural Earth (public domain)'): assert q in h,q
    assert h.count('Climate Hazards Center, UC Santa Barbara')==2 and h.count('NASA Earth Science/Applied Science Program')==2 and h.count('Muñoz Sabater 2019, CC BY 4.0')==2 and h.count('SIL Open Font License')>=2
    a=(R/'web/src/App.tsx').read_text(encoding='utf8'); card=a.split('{!started && <Card')[1].split('</Card>}')[0]; assert '{L.why}' in card and '{L.by}' in card and a.count('setSources(true)')==2   # one button on the first card, one in the title card of every view
    for q in ('ยังไม่ผ่านการตรวจจากผู้เชี่ยวชาญ ภาพทุ่งนาเป็นภาพจำลอง ตัวเลขเป็นผลระดับจังหวัด','not checked by an independent expert. The landscape is illustrative; the numbers are for the whole province','because the rainfall datasets disagree there','เพราะเป็นปีที่ข้อมูลฝนแต่ละชุดให้ผลไม่เหมือนกัน'): assert q in h,q
def test_link_preview_and_code_button_follow_the_one_setting():
    """web/src/site.ts: null = no tags, no picture beside the page, no address."""
    from PIL import Image
    f=R/'web/share.jpg'; assert f.stat().st_size<=300_000 and Image.open(f).size==(1200,630)
    off='published: Site | null = null' in (R/'web/src/site.ts').read_text(encoding='utf8'); h=index(); tags=re.findall(r'<meta (?:property|name)="(?:og|twitter):[^>]*>',h)
    assert (not tags and not (R/'web/dist/share.jpg').exists()) if off else (len(tags)>=12 and h.find('og:image')<10_000 and (R/'web/dist/share.jpg').read_bytes()==f.read_bytes())
def test_built_page_holds_this_data_and_makes_no_requests():
    h=index(); j=data(SLUGS[0]); n=lambda a:[float(v) for v in a]
    arrays={tuple(n(m.split(','))) for m in re.findall(r'\[([-\d.e]+(?:,[-\d.e]+){43})\]',h)}
    assert tuple(n(j['loss'])) in arrays
    for d in j['datasets'].values():
        for i in d['index'].values(): assert tuple(n(i['payout'])) in arrays and tuple(n(i['value'])) in arrays and f'''trigger:{i["trigger"]:g}''' in h.replace('"','')
    assert not re.findall(r'<(?:script|link|img)[^>]+(?:src|href)="(?!data:)',h)
def call(f,name):
    t=f.read_text(encoding='utf8').strip(); assert t.startswith(name+'(') and t.endswith(')') and f.stat().st_size<400_000; return json.loads('['+t[len(name)+1:-1]+']')
def test_files_beside_the_page_hold_exactly_the_results():
    D=R/'web/dist/data'; seen=set()
    for s in SLUGS:
        j,m=data(s),maps(s); grids={d:{k:v for k,v in g.items() if k!='mm'} for d,g in m['datasets'].items()}
        if s!=SLUGS[0]: f=D/f'{s}.js'; seen.add(f.name); assert call(f,'rainProvince')==[{**j,'map':dict(outline=m['outline'],datasets=grids)}]
        got={d:{} for d in grids}
        for d in grids:
            for t in range(1980,2030,10):
                f=D/f'{s}-{d}-{t}.js'; seen.add(f.name); slug,p=call(f,'rainMap'); assert slug==s and p.keys()=={d} and all(int(y)//10*10==t for y in p[d]); got[d].update(p[d])
        for d,g in m['datasets'].items(): assert len(got[d])==44 and [got[d][str(y)] for y in j['years']]==g['mm']
    assert call(D/'country.js','rainCountry')==[read('results/web_country.json')] and call(D/'loss.js','rainLoss')==[{s:data(s)['loss'] for s in SLUGS}]
    assert call(D/'neighbours.js','rainNeighbours')==[read('results/web_neighbours.json')]
    t=call(D/'lesson.js','rainLesson')[0]; assert t.keys()=={'th','en'} and [len(t[k]) for k in t]==[8,8] and not re.search(r'\d',json.dumps([[{k:v for k,v in s.items() if k!='right'} for s in t[l]] for l in t],ensure_ascii=False))   # no figure is typed into the lesson
    assert seen|{'country.js','neighbours.js','loss.js','lesson.js'}=={f.name for f in D.iterdir()}
def test_country_map_holds_only_outlines_and_names():
    """The one place where held-out provinces are named (web/PLAN.md, W3c): name and outline, no figure, no remark, nothing that sets them apart from the other grey ones. The outlines are the boundary file's."""
    import csv
    from shapely.geometry import Point,shape
    from shapely.ops import unary_union
    from web_country import KX,REGIONS,SMALL,build
    assert (R/'web/dist/data/country.js').stat().st_size<=150_000; j=read('results/web_country.json'); P=j['provinces']; assert j==build() and j.keys()=={'w','h','regions','provinces'} and len(P)==77 and j['regions']==[{'en':a,'th':b} for a,b,_ in REGIONS]
    assert {p['slug']:(p['th'],p['en']) for p in P if 'slug' in p}=={q['slug']:(q['th'],q['en']) for q in LIST}
    assert all(p.keys()-{'slug'}=={'en','th','r','at','d'} and re.fullmatch(r'(?:M\d+ \d+l-?\d+ -?\d+(?: -?\d+ -?\d+)+z)+',p['d']) for p in P)
    with open(R/'data_raw/wet_rice_product.csv',encoding='utf-8-sig') as f: assert {p['th'] for p in P}=={r['prov_dsc'].strip() for r in csv.DictReader(f)}
    F={f['properties']['shapeName'].removesuffix(' Province'):shape(f['geometry']) for f in read('data_raw/tha_adm1_simplified.geojson')['features']}; assert F.keys()=={p['en'] for p in P}; w,_,_,n=unary_union([g.envelope for g in F.values()]).bounds
    for p in P:
        g=drawn(p['d'],w,n,KX); q=sorted(getattr(F[p['en']],'geoms',[F[p['en']]]),key=lambda s:-s.area); f=unary_union(q[:1]+[s for s in q[1:] if s.area>=SMALL]); assert g.symmetric_difference(f).area<.005*f.length and abs(g.area/f.area-1)<.02,p['en']   # border moved by less than 0.005 degrees on average; small islands are left out on purpose
        assert g.contains(Point(w+p['at'][0]/100/KX,n-p['at'][1]/100)),p['en']   # the name stands inside its province
def drawn(d,w,n,kx):
    """An outline of the flat map, back in degrees."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    parts=[]
    for r in d[1:-1].split('zM'):
        a,b=r.split('l'); q=np.array([a.split(),*np.array(b.split()).reshape(-1,2)],int).cumsum(0); parts.append(Polygon(np.c_[w+q[:,0]/100/kx,n-q[:,1]/100]).buffer(0))
    return unary_union(parts)
def test_every_province_has_one_region_as_in_the_rice_file():
    """77 provinces, each in exactly one of four regions. The rice file of the Office of Agricultural Economics lists them region by region, with five provinces created later (or left out before) at its end."""
    import csv
    from web_country import REGIONS
    P=read('results/web_country.json')['provinces']; lists=[r[2].split('|') for r in REGIONS]; assert [len(q) for q in lists]==[20,17,26,14] and sorted(sum(lists,[]))==[p['en'] for p in P] and all(p['en'] in lists[p['r']] for p in P)
    with open(R/'data_raw/wet_rice_product.csv',encoding='utf-8-sig') as f: order=list(dict.fromkeys(r['prov_dsc'].strip() for r in csv.DictReader(f)))
    r={p['th']:p['r'] for p in P}; q=[r[t] for t in order[:72]]; assert [a for k,a in enumerate(q) if not k or q[k-1]!=a]==[1,0,2,3] and {t for t in order[72:]}=={'มุกดาหาร','หนองบัวลำภู','อำนาจเจริญ','สระแก้ว','บึงกาฬ'}
def test_neighbours_are_only_names_and_outlines_and_leave_no_gap():
    from shapely.geometry import Point,shape
    from shapely.ops import unary_union
    from web_country import KX,build_neighbours
    j=read('results/web_neighbours.json'); assert j==build_neighbours() and j.keys()=={'box','countries','seas'} and all(c.keys()-{'at'}=={'en','th','d'} for c in j['countries']) and all(c.keys()=={'en','th','at'} for c in j['seas']) and [c['en'] for c in j['seas']]==['Gulf of Thailand','Andaman Sea']
    assert sum((R/f'web/dist/data/{f}.js').stat().st_size for f in ('country','neighbours'))<=150_000
    F={f['properties']['name']:shape(f['geometry']).buffer(0) for f in read('data_extra/natural_earth/neighbours.geojson')['features']}; assert F.keys()=={c['en'] for c in j['countries']}
    T=unary_union([shape(f['geometry']).buffer(0) for f in read('data_raw/tha_adm1_simplified.geojson')['features']]); w,_,_,n=T.bounds; place=lambda a:Point(w+a[0]/100/KX,n-a[1]/100); G={c['en']:drawn(c['d'],w,n,KX) for c in j['countries']}
    for c in j['countries']:
        far=G[c['en']].symmetric_difference(F[c['en']]).difference(T.buffer(.2)); assert far.area<=.02*F[c['en']].length,c['en']   # away from Thailand the outline is Natural Earth's; only small islands and a slight smoothing differ
        assert G[c['en']].difference(T).difference(F[c['en']].buffer(.17)).area<1e-3,c['en']   # beside Thailand only narrow gaps were filled
        if 'at' in c: assert G[c['en']].contains(place(c['at'])) and not T.contains(place(c['at'])),c['en']
    land=unary_union([T,*G.values()]); assert not any(land.contains(place(c['at'])) for c in j['seas'])
    old=unary_union([T,*F.values()]); inner=lambda g:sum(area(r) for q in getattr(g,'geoms',[g]) for r in q.interiors if r.distance(T.boundary)<.02)
    assert inner(old)>.001 and inner(land)<.1*inner(old)   # enclosed slivers of sea along the land border
def area(r):
    from shapely.geometry import Polygon
    return Polygon(r).area
def test_index_stays_small_and_holds_no_map_rain():
    assert (R/'web/dist/index.html').stat().st_size<=1_700_000
    h=index(); assert not any(q in h for s in SLUGS for g in maps(s)['datasets'].values() for q in g['mm'])
def cells(g):
    b=np.array([np.frombuffer(zlib.decompress(base64.b64decode(t)),np.uint8).astype(int) for t in g['mm']]); n=b.shape[1]//2; return (b[:,:n]+256*b[:,n:]).reshape(44,25,g['ny'],g['nx'])
@pytest.mark.parametrize('s',SLUGS)
def test_map_cells_average_to_the_province_rain(s):
    """Area-weighted mean of the drawn cells, by sampling points inside the outline, against the separately computed province rain."""
    from shapely.geometry import Polygon
    from shapely import contains_xy
    j=maps(s); g=Polygon(j['outline']); x0,y0,x1,y1=g.bounds
    X,Y=np.meshgrid(np.arange(x0,x1,.012),np.arange(y0,y1,.012)); m=contains_xy(g,X,Y); X,Y=X[m],Y[m]
    for d,v in j['datasets'].items():
        a=cells(v)[:,24][:,np.floor((v['north']-Y)/v['dy']).astype(int),np.floor((X-v['west'])/v['dx']).astype(int)].mean(1)
        assert np.allclose(a,np.array(data(s)['datasets'][d]['rain']).sum(1),rtol=.02),d
@pytest.fixture(scope='module')
def grids():
    """Source rain by plain reading of the files: {dataset: (rain of 1981, 2011, 2019 (year, 24, lat, lon), function lon -> column, function lat -> row)}."""
    from panel import pentads
    T=read('data_raw/chirps_v3_wide/grid.json')['transform']; C=[]; P=[]; E=[]
    for y in (1981,2011,2019):
        with np.load(R/f'data_raw/chirps_v3_wide/chirps_{y}.npz') as z: C.append(z['mm'][12:36].astype(float))
        with np.load(R/f'data_raw/nasa_power/power_{y}.npz') as z: lat,lon=z['lat'],z['lon']; P.append(pentads(z['mm'].astype(float)))
        with np.load(R/f'data_raw/era5_land_pentad/era5land_{y}.npz') as z: e,la,lo=z['v'][12:36],z['lat'].astype(float),z['lon'].astype(float); E.append(np.where(e==65535,np.nan,e*.02))
    return dict(chirps=(np.array(C),lambda x:np.floor((x-T[2])/T[0]).astype(int),lambda y:np.floor((y-T[5])/T[4]).astype(int)),power=(np.array(P),lambda x:np.abs(lon[None]-x[:,None]).argmin(1),lambda y:np.abs(lat[None]-y[:,None]).argmin(1)),era5land=(np.array(E),lambda x:np.abs(lo[None]-x[:,None]).argmin(1),lambda y:np.abs(la[None]-y[:,None]).argmin(1)))
@pytest.mark.parametrize('s',SLUGS)
def test_map_periods_match_the_rain_files(s,grids):
    """Unpack the map rain and compare with the source grids for three years, in every cell that touches the province; cells that do not touch it (they could lie in a held-out province) must be empty; season total for all years."""
    from shapely.geometry import box
    from web_map import outline
    M=maps(s); g=outline(LIST[SLUGS.index(s)]['en'])
    for d,v in M['datasets'].items():
        m=np.array([[g.intersects(box(v['west']+i*v['dx'],v['north']-(j+1)*v['dy'],v['west']+(i+1)*v['dx'],v['north']-j*v['dy'])) for i in range(v['nx'])] for j in range(v['ny'])]); c=cells(v)
        assert m.sum()==v['cells']>=5 and not c[:,:,~m].any() and np.abs(c[:,:24].sum(1)-c[:,24]).max()<=12.5
        a,col,row=grids[d]; X=v['west']+(np.arange(v['nx'])+.5)*v['dx']; Z=v['north']-(np.arange(v['ny'])+.5)*v['dy']; a=a[:,:,row(Z)][:,:,:,col(X)]
        for n,i in enumerate((0,30,38)): assert np.abs(c[i,:24]-a[n])[:,m].max()<=.51 and np.abs(c[i,24]-a[n].sum(0))[m].max()<=.51
def test_bench_cases_are_what_the_command_says_now():
    # The yardstick of web/src/bench (web/PLAN.md, T1): a change in the package fails here until code/web_bench_cases.py is run again
    from web_bench_cases import OUT,SEEDS,scored,run,both_readers,content_of,MORE
    d=json.loads(OUT.read_text(encoding='utf8')); C=scored(); assert [c['name'] for c in d['cases']]==[c[0] for c in C] and len(C)>=40
    def same(a,b,where):
        if isinstance(a,float) or isinstance(b,float): assert abs(a-b)<1e-9,where
        elif isinstance(a,list): assert len(a)==len(b),where; [same(x,y,where) for x,y in zip(a,b)]
        else: assert a==b,where
    for old,c in zip(d['cases'],C):
        new=run(c,SEEDS[:1]); assert set(old)==set(new),c[0]
        for k in set(new)-{'random','said','drift'}: same(old[k],new[k],(c[0],k))
        # The second result, without the drift: the same block or none, its exact figures, and the first seed of its random ones
        was,now=old.get('drift'),new.get('drift'); assert (was is None)==(now is None) and (was is None or set(was)==set(now)),c[0]
        for k in set(now or {})-{'random','says'}: same(was[k],now[k],(c[0],'drift',k))
        if now: assert set(now['says'])<=set(was['says']) and (now['left'] is not None or now['says']),c[0]
        for k,v in (now or {}).get('random',{}).items(): same(was['random'][k][:1],v,(c[0],'drift',k)); assert len(was['random'][k])==len(SEEDS)
        if 'said' in new:
            assert new['said'][0]==old['said'][0],c[0]
            for k,v in new['random'].items(): same(old['random'][k][:1],v,(c[0],k)); assert len(old['random'][k])==len(SEEDS)
    assert len(d['files'])>=100 and {content_of(f) for f in d['files']}>=set(MORE)
    near=lambda x: float(f'{x:.10g}') if isinstance(x,float) else [near(v) for v in x] if isinstance(x,list) else {k:near(v) for k,v in x.items()} if isinstance(x,dict) else x   # the last digits of an estimate differ from one computer to the next
    for f in d['files']: assert near(both_readers(content_of(f)))==near(f)
    assert not any(h in OUT.read_text(encoding='utf8') for h in HELD)
def test_bench_page_carries_the_source_figures_and_nothing_kept_back():
    from web_bench_page import OUT,content
    from basisrisk.userdata import read_country_loss
    d=json.loads(OUT.read_text(encoding='utf8')); assert d==json.loads(json.dumps(content()))
    kept={'Brazil':{'Rio Grande do Norte','Alagoas','Mato Grosso do Sul'},'Sudan':{'Darfur without North Darfur','Kordofan (North, South, West)','White Nile'}}
    for p in d['countries']:
        assert p['region'] not in kept[p['country']]; loss=read_country_loss(R/d['files'][p['country']],p['region'],p['crop'])[3]   # the reader refuses a kept-back region itself
        assert p['years']==list(loss.index) and [np.nan if v is None else v for v in p['loss']]==pytest.approx(list(loss),abs=1e-9,nan_ok=True)
    f=R/'web/dist/bench.html'; h=f.read_text(encoding='utf8'); assert f.stat().st_size<=850_000   # 600,000 until the opening brought its picture (web/PLAN.md, T7 point 7), 700,000 until the pages for reading came in; 850,000 since the page Results is linked, with room kept for T9, T2c and T5 (T8c point 2)
    assert not any(n in h for n in {*HELD,*kept['Brazil'],*kept['Sudan']}) and not re.findall(r'<(?:script|link|img)[^>]+(?:src|href)="(?!data:)',h) and 'WebGLRenderer' not in h
    assert not re.search(r'\bfetch\(|XMLHttpRequest|sendBeacon|new WebSocket',h)   # nothing on the page can send a file
def test_built_method_page_holds_the_present_method_files():
    # web/PLAN.md, W23 (c): METHOD.md is taken in when the page is built, so a later change of it must not go unseen
    h=(R/'web/dist/bench.html').read_text(encoding='utf8')
    for f in ('METHOD.md','METHOD_TH.md'):
        parts=[p for p in re.split(r'[\n\r"\'`\\$]',(R/f).read_text(encoding='utf8')) if len(p)>=30]; assert len(parts)>=10,f
        for p in parts: assert p in h,(f,'build web/ again',p)
def test_method_files_give_the_figures_of_the_trial_on_missing_days():
    """web/PLAN.md, T12: the median changes of the score for total rain in results/missing_days.txt."""
    t=(R/'results/missing_days.txt').read_text(encoding='utf8'); rows={tuple(c[:4]):float(c[5]) for c in (re.split(r'\s+(?!out)',l.strip()) for l in t.split('\n')) if len(c)==7 and c[0]=='total'}
    one,two,out,usual=(rows[k] for k in (('total','1','wettest','mean'),('total','2','wettest','mean'),('total','-','-','left out'),('total','1','scattered','mean'))); assert usual<.01 and rows['total','1','block','mean']<.01
    assert '1000 used' in t and '15 of the 30 seasons lose days' in t
    for f,quotes in (('METHOD.md',('on 1,000 made-up records','moved by less than 0.01',f'typically by {one:.2f} for total rain if the missing day was the wettest',f'With one or two missing days the figure for that worst case was {two:.2f},',f'leaving the years out ({out:.2f})')),
                     ('METHOD_TH.md',('ข้อมูลสมมติ 1,000 ชุดที่สร้างจากฝนของสถานีตรวจอากาศหกแห่ง','คะแนนมักขยับไม่ถึง 0.01',f'คะแนนมักขยับราว {one:.2f} ',f'คะแนนมักขยับ {two:.2f} ',f'การตัดปีเหล่านั้นออก ({out:.2f})'))):
        p=[l for l in (R/f).read_text(encoding='utf8').split('\n') if quotes[0] in l]; assert len(p)==1,f
        for q in quotes: assert q in p[0],(f,q)
def test_opening_land_is_small_asks_nobody_and_belongs_to_no_country():
    # web/PLAN.md, T7: the 3D land beside the test page, and the still picture inside it
    f=R/'web/dist/land.js'; h=f.read_text(encoding='utf8'); assert f.stat().st_size+(R/'web/dist/bench.html').stat().st_size<=1_500_000 and (R/'web/src/land/still.webp').stat().st_size<=120_000
    assert 'WebGLRenderer' in h and 'basisLand' in h and not re.search(r'XMLHttpRequest|sendBeacon|new WebSocket|^\s*import\b',h) and not any(n in h for n in HELD)
    own=(R/'web/src/land/land.js').read_text(encoding='utf8')+(R/'web/src/bench/game.ts').read_text(encoding='utf8'); assert not re.search(r'Thai|Korat|Brazil|Sudan|buffalo|temple|palm|stilt|ไทย|fetch\(|https?:',own)
def test_field_page_is_small_asks_nobody_and_belongs_to_no_country():
    # web/PLAN.md, T4. Its figures are checked in web/src/bench/bench.test.ts ("field: ...")
    f=R/'web/dist/field.html'; h=f.read_text(encoding='utf8'); assert f.stat().st_size<=1_000_000
    assert not re.findall(r'<(?:script|link|img)[^>]+(?:src|href)="(?!data:)',h) and not re.search(r'XMLHttpRequest|sendBeacon|new WebSocket',h) and not any(n in h for n in HELD)
    own=''.join((R/'web/src/field'/n).read_text(encoding='utf8') for n in ('scene.js','story.ts','Field.tsx')); assert not re.search(r'Thai(?!\w)|Korat|Brazil|Sudan|buffalo|temple|palm|stilt|ไทย(?!\')',own)
    farm=(R/'web/dist/index.html').read_text(encoding='utf8'); assert 'field.html' not in farm and 'field.html#' in (R/'web/dist/bench.html').read_text(encoding='utf8') and 'bench.html#' in h
    for r in ('README.md','README_TH.md'):
        t=(R/r).read_text(encoding='utf8'); pic='web/bench_th.webp' if '_TH' in str(r) else 'web/bench.webp'; assert f']({pic})' in t and '](web/preview.webp)' not in t and (R/pic).stat().st_size<=300_000
def test_notices_name_the_packages_of_the_lock_file_and_every_page_names_the_notices():
    # web/PLAN.md, W21. That no package is missing is checked by building the pages again (web/src/contract.test.ts); here: versions as in package-lock.json, no tools, and a licence text or a plain word that there is none
    t=(R/'web/dist/THIRD_PARTY_NOTICES.txt').read_text(encoding='utf8'); parts=t.split('#'*78+'\n')[1:]; lock=json.loads((R/'web/package-lock.json').read_text(encoding='utf8'))['packages']
    have={(k.split('node_modules/')[-1],v.get('version')) for k,v in lock.items()}; assert len(parts)>=20
    for p in parts:
        head,text=p.split('\n\n',1); name=head.split('\n')[0]; assert 'Used in: ' in head and (len(text)>300 or 'comes without a licence file' in text),name
        if name!='shadcn/ui': assert tuple(name.rsplit(' ',1)) in have,name
        assert not re.match(r'(vite|typescript|@types/|@vitejs/|rolldown)',name),name
    for f in ('index','bench','field'): assert 'THIRD_PARTY_NOTICES.txt' in (R/f'web/dist/{f}.html').read_text(encoding='utf8'),f
def test_bench_files_to_fill_in_are_read_by_the_command(tmp_path):
    d=json.loads((R/'results/web_bench_page.json').read_text(encoding='utf8')); y0=d['years'][0]
    for k,v in d['templates'].items(): (tmp_path/f'{k}.csv').write_text('\ufeffyear,'+(k if k in ('loss','yield') else 'value')+'\r\n'+''.join(f'{y0+i},{x:g}\r\n' for i,x in enumerate(v)),encoding='utf-8',newline='')
    for k,loss in (('rain','loss'),('heat','loss'),('green','loss'),('river','loss'),('other','loss'),('rain','yield')):
        r=subprocess.run([sys.executable,'-m','basisrisk','test',str(tmp_path/f'{k}.csv'),'--bad','high' if k=='heat' else 'low','--loss',str(tmp_path/f'{loss}.csv'),'--tries','1'],cwd=R,capture_output=True,text=True); assert r.returncode==0 and 'Years used: 30 (1995 to 2024)' in r.stdout,(k,r.stderr)
def test_bench_daily_command_adds_up_the_months_the_page_names(tmp_path):
    # web/PLAN.md, T9 point 4: the line on the page is run as it stands, on made-up rain, and set against a plain sum from July to October, which is also what the formula beside it adds up
    import pandas as pd
    page=(R/'web/src/bench/page.ts').read_text(encoding='utf8'); line=re.search(r"command: '(python -m basisrisk RAIN\.csv [^']+)'",page)[1]; assert '&DATE(D2,7,1)' in page and '&DATE(D2,10,31)' in page
    d=pd.date_range('1995-01-01','2010-12-31'); mm=np.round(np.random.default_rng(5).gamma(.5,8,len(d)),1); pd.DataFrame({'date':d.strftime('%Y-%m-%d'),'mm':mm}).to_csv(tmp_path/'RAIN.csv',index=False)
    r=subprocess.run([sys.executable,*line.split()[1:]],cwd=tmp_path,env={**os.environ,'PYTHONPATH':str(R)},capture_output=True,text=True); assert r.returncode==0,r.stderr
    got=pd.read_csv(tmp_path/'my_index.csv').set_index('year')['value']; want=pd.Series(mm,d)[(d.month>=7)&(d.month<=10)]; assert list(got)==pytest.approx(list(want.groupby(want.index.year).sum()),abs=.011) and list(got.index)==list(range(1995,2011))
