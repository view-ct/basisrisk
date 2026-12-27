"""Writes results/web_bench_cases.json: what the command `python -m basisrisk test` says for made-up indices and odd files, as the yardstick
for its copy in web/src/bench (web/PLAN.md, T1). Every index here is made up; no weather is read. Kept-back regions are refused by the reader itself.
Run from the root: python code/web_bench_cases.py"""
import base64,contextlib,io,json,os,pathlib,re,sys,tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
R=pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0,str(R))
from basisrisk import bench,drift,userdata
from basisrisk.score import judged_payments as real_payments,score as real_score,hit_score as real_hits,perfect_index_score as real_perfect,judged_terms as real_terms
real_yields=userdata.read_yields
OUT=R/'results/web_bench_cases.json'; SEEDS=[1,*range(1001,1020)]   # 1 is the command's own; seed and seed+1 are both used, so they stand apart
# The sentences that compare the result with the second one, by the names they have in web/src/bench/drift.ts
SAYS={'  With or without the drift,':'neither','  Good only while the drift is in':'onlyDrift','  Better without the drift.':'better','  About the same without the drift':'same','  Lower without the drift':'lower'}
BRAZIL,SUDAN='countries/brazil/data/brazil_loss.csv','countries/sudan/sudan_loss.csv'
# Lines of the output that hold figures (compared as numbers, the payment levels too) or say what was tested. Everything else must be a caution or a note the page also gives
FIGURES=re.compile(r'Payment levels, |  In \d+ of the \d+ years both levels are the same|Tested: |Years used: |Dropped, |  +year |  \d{4}(?!:)|Paid in |Worst years without payment: |Share of the money |Floor to ceiling |  0 = |  1 = |  the same payments |  chance that |Base premium: |Notes$|$')

def text(column,years,values): return f'year,{column}\n'+''.join(f'{y},{"" if v is None or v!=v else v}\n' for y,v in zip(years,values))
def follow(loss,share,seed,digits=3):
    """A made-up index that follows the loss in part: share 0 = noise only."""
    v=np.asarray(loss,float); ok=~np.isnan(v); s=v[ok].std() or 1; z=np.where(ok,(v-v[ok].mean())/s,0)
    return [round(float(a),digits) for a in share*z+(1-share)*np.random.default_rng(seed).normal(size=len(v))]

def scored():
    """(name, index text, loss text, bad, tries, country region crop or None, own payment levels or None)"""
    Y=range(1981,2025); rng=np.random.default_rng(7); made=[round(float(v),1) for v in rng.gamma(1.2,9,44).clip(0,95)]
    example=(R/'examples/my_index.csv').read_text(); own=(R/'examples/my_yearly_loss.csv').read_text(); c=[]
    def add(name,index,loss,bad='high',tries=1,country=None,own=None): c.append((name,index,loss,bad,tries,country,own))
    I=lambda v,years=Y: text('value',years,v); L=lambda v,years=Y: text('loss',years,v)
    add('example, low is bad',example,own,'low'); add('example, high is bad',example,own); add('example, 20 tries',example,own,'low',20)
    add('example against made-up loss',example,L(made),'low'); add('loss itself',L(made).replace('loss','value'),L(made)); add('loss itself, 5 tries',L(made).replace('loss','value'),L(made),'high',5)
    add('good index, 3 tries',I(follow(made,.6,1)),L(made),'high',3); add('weak index, 20 tries',I(follow(made,.35,2)),L(made),'high',20); add('noise',I(follow(made,0,3)),L(made)); add('pays when loss is small',I(made),L(made),'low')
    for path,places in ((BRAZIL,(('Mato Grosso','rice'),('Paraná','maize'),('Pernambuco','maize'),('Roraima','maize'),('Piauí','beans'),('Rondônia','rice'),('São Paulo','soybean'))),
                        (SUDAN,(('Gedaref','sorghum, mechanized rainfed'),('North Darfur','sorghum, traditional rainfed'),('Sinnar','millet, traditional rainfed'),('Khartoum','sorghum, traditional rainfed'),('Gedaref','groundnut, traditional rainfed')))):
        for n,(region,crop) in enumerate(places):
            loss=userdata.read_country_loss(R/path,region,crop)[3]
            add(f'{region}, {crop}',text('value',loss.index,follow(loss,(.55,0,.3)[n%3],20+n)),text('loss',loss.index,[float(v) for v in loss]),'high',1,(path,region,crop))
    years=range(1974,2025); loss=userdata.read_country_loss(R/BRAZIL,'Mato Grosso','rice')[3]
    add('calendar year as the index',text('value',years,years),text('loss',loss.index,[float(v) for v in loss]),'low',2,(BRAZIL,'Mato Grosso','rice'))
    drift=[round(5+.5*i+3*float(z),2) for i,z in enumerate(np.random.default_rng(8).uniform(size=44))]
    add('trend in both',I([round(i+float(z),2) for i,z in enumerate(np.random.default_rng(9).normal(0,6,44))]),L(drift)); add('opposite trends',I([-i for i in range(44)]),L(drift))
    add('ties in the index',I([i*7%5 for i in range(44)]),L(made)); add('ties in the loss',I(follow(made,.5,4)),L([5*round(v/5) for v in made])); add('ties in both',I([round(v/10) for v in made]),L([10*round(v/10) for v in made]))
    add('ties at the trigger',I([0]*30+[1]*9+[2]*5),L(made)); add('one year stands out',I([0]*20+[1]+[0]*23),L(made)); add('no payment at all',I([0]*24+list(range(1,21))),L(made),'low')
    add('missing index years',I([None if i%6==2 else v for i,v in enumerate(follow(made,.5,5))]),L(made)); add('missing loss years',I(follow(made,.5,6)),L([None if i%7==3 else v for i,v in enumerate(made)]))
    top=sorted(range(44),key=lambda i:-made[i])[:9]
    add('worst years without an index',I([None if i in top[:6] else v for i,v in enumerate(follow(made,.2,35))]),L(made)); add('worst year without an index, good otherwise',I([None if i==top[0] else v for i,v in enumerate(made)]),L(made))
    add('years that overlap in part',I(follow(made,.5,7),range(1971,2015)),L(made)); add('years in reverse order',I(follow(made,.5,10)[::-1],range(2024,1980,-1)),L(made)); add('semicolons, BOM, spaces','\ufeff Year ; VALUE \r\n'+''.join(f' {y} ; {v}\r\n' for y,v in zip(Y,follow(made,.5,11))),L(made).replace(',',';'))
    add('ten years',I(follow(made[:10],.6,12),Y[:10]),L(made[:10],Y[:10])); add('29 years',I(follow(made[:29],.6,13),Y[:29]),L(made[:29],Y[:29])); add('30 years',I(follow(made[:30],.6,14),Y[:30]),L(made[:30],Y[:30])); add('nine years',I(follow(made[:9],.6,12),Y[:9]),L(made[:9],Y[:9]))
    few=[0]*20; few[6]=40; few[13]=30; add('two years with loss',I([7*i%20 for i in range(20)],Y[:20]),L(few,Y[:20]),'low'); add('loss never varies',I(follow(made,0,15)),L([12]*44)); add('no loss at all',I(follow(made,0,15)),L([0]*44)); add('constant index',I([3]*44),L(made))
    near=list(made); near[top[0]]=99; far=[v for v in made]; far[top[8]]=99
    add('loss of 99, paid',I([80 if v==99 else v for v in near]),L(near)); add('index with a code, 99',I(near),L(near)); add('loss of 99, unpaid',I([0 if v==99 else v for v in far]),L(far)); add('loss of 99.9 in two years',I([60 if y in (9,14) else 10+y%5 for y in range(20)],Y[:20]),L([99.9 if y in (9,14) else 10+y%5 for y in range(20)],Y[:20]),'low')
    ruin=list(made); ruin[top[0]]=96; add('loss of 96, a few resamples leave nothing',I(follow(ruin,.2,100)),L(ruin)); add('loss of 96, many resamples leave nothing',I(follow(ruin,.2,125)),L(ruin))
    whole=list(made); whole[top[0]]=100; add('total loss, paid',I(whole),L(whole)); high=[round(60+v/3,1) for v in made]; add('near-total losses throughout',I(follow(high,.8,17)),L(high)); add('large losses, noise',I(follow(high,0,18)),L(high))
    add('losses mostly as shares',I(follow(made,.5,19)),L([12.0 if i==top[0] else round(v/100,3) for i,v in enumerate(made)])); add('far value -3000',I([-3000 if i in (5,20,33) else round(.55+v/12,3) for i,v in enumerate(follow(made,.4,20))]),L(made),'low'); add('far value 1234567.8',I([1234567.8 if i==5 else round(.55+v/12,3) for i,v in enumerate(follow(made,.4,20))]),L(made))
    add('very small values',I([round(v/1e6,10) for v in follow(made,.5,21,6)]),L(made)); add('values near 1e9',I([round(1e9+1000*v) for v in follow(made,.5,22)]),L(made)); add('values near 1e9 with ties',I([round(1e9+v) for v in follow(made,.5,22,0)]),L(made))
    # payment levels given by the visitor (T2b)
    add('own levels',example,own,'low',own=(100,60)); add('own levels, 2 tries',I(follow(made,.6,1)),L(made),'high',2,own=(.3,1.2)); add('own levels, all or nothing',example,own,'low',own=(117.4,117.4)); add('own levels, below zero',I(follow(made,.5,7)),L(made),own=(-.5,.25))
    add('own levels never reached',example,own,'low',own=(5,1)); add('own levels that always pay',example,own,'low',own=(3000,2000)); add('own levels that pay well',I(made),L(made),own=(12,40)); add('own levels, worst year without an index',I([None if i==top[0] else v for i,v in enumerate(made)]),L(made),own=(12,40))
    add('own levels, trend in both',I([round(i+float(z),2) for i,z in enumerate(np.random.default_rng(9).normal(0,6,44))]),L(drift),own=(30,40)); add('own levels in the wrong order, low',example,own,'low',own=(60,100)); add('own levels in the wrong order, high',example,own,own=(300.5,200))
    loss=userdata.read_country_loss(R/SUDAN,'Gedaref','sorghum, mechanized rainfed')[3]; add('own levels, Sudan',text('value',loss.index,follow(loss,.55,30)),text('loss',loss.index,[float(v) for v in loss]),'high',1,(SUDAN,'Gedaref','sorghum, mechanized rainfed'),(.2,1))
    # two cases for the second result, without the drift: one where part of the score comes from the drift, one where the drift hides a good index
    for name,seed,loss_drift,index_drift,noise in (('drift lifts the score',45,.8,.8,5),('drift in the index hides it',3,0,1.3,1.5)):
        r=np.random.default_rng(seed); dev=r.gamma(1.2,7,44); i=np.arange(44); L0=np.round(np.clip(dev+loss_drift*i,0,95),1); add(name,I([round(float(v),2) for v in dev+index_drift*i+r.normal(0,noise,44)]),L([float(v) for v in L0]))
    # yields instead of the percentage lost (web task T5). The yields rise slowly and fall short in the years with a loss
    r=np.random.default_rng(12); grown=[round(float((1.5+.03*i)*(1-v/100)*(1+z)),3) for i,(v,z) in enumerate(zip(made,r.normal(0,.04,44)))]; W=lambda v,years=Y: text('yield',years,v); good=follow(made,.6,41); put=lambda v,at: [at.get(i,x) for i,x in enumerate(v)]
    add('yields, the example file',example,(R/'examples/my_yields.csv').read_text(),'low'); add('yields, good index, 3 tries',I(good),W(grown),'high',3); add('yields, noise',I(follow(made,0,42)),W(grown)); add('yields, the index drifts',I([round(v+.15*i,3) for i,v in enumerate(good)]),W(grown))
    add('yields, own levels, the index drifts',I([round(v+.15*i,3) for i,v in enumerate(good)]),W(grown),own=(2,5)); add('yields, missing years on both sides',I(put(good,{3:None,20:None})),W(put(grown,{7:None,30:None}))); add('yields, one far off',I(good),W(put(grown,{10:60})))
    add('yields, one of zero',I(good),W(put(grown,{10:0}))); add('yields, two of zero',I(good),W(put(grown,{10:0,25:0}))); add('yields, one of zero without an index',I(put(good,{10:None})),W(put(grown,{10:0}))); add('yields that never fall short',I(good),W([2+i/50 for i in range(44)]))
    # plan P65: the refusals that name a loss of 100 or no loss at all
    one=list(made); one[top[0]]=100; two=list(one); two[top[1]]=100
    add('one loss of 100',I(follow(made,.5,4)),L(one)); add('two losses of 100',I(follow(made,.5,4)),L(two)); add('a loss of 100 without an index',I([None if i==top[0] else v for i,v in enumerate(follow(made,.5,4))]),L(one)); add('every loss 0',I(follow(made,.5,4)),L([0]*44))
    return c

def yields_of(seen): return [[int(y),float(a),float(b),float(c)] for y,a,b,c in zip(seen['yields'][0].index,*seen['yields'])] if 'yields' in seen else None

def run(case,seeds):
    """The command itself, once for each seed, with the numbers it works with caught on the way."""
    name,index,loss,bad,tries,country,own=case; seen={}
    def caught(pay,L,ceiling,extra=0): seen['pay'],seen['ceiling']=pay,ceiling; seen['score']=real_score(pay,L,ceiling,extra=extra,seed=seen['seed']); return seen['score']
    def hits(pay,worst): seen['worst']=worst; seen['hits']=real_hits(pay,worst); return seen['hits']
    def perfect(L): seen['perfect']=real_perfect(L); return seen['perfect']
    def judged(x): seen['terms']=real_terms(x); return seen['terms']
    def second_pay(x): seen['x2']=x; seen['pay2']=real_payments(x); return seen['pay2']
    def second_score(pay,L,extra=0): seen['loss2']=L; seen['score2']=real_score(pay,L,extra=extra,seed=seen['seed']); return seen['score2']
    def second_hits(pay,worst): seen['worst2']=worst; seen['hits2']=real_hits(pay,worst); return seen['hits2']
    def worked_out(path): seen['yields']=real_yields(path); return seen['yields']
    bench.read_yields=worked_out
    drift.judged_payments,drift.score,drift.hit_score=second_pay,second_score,second_hits; second=None; scores2=[]
    bench.score,bench.hit_score,bench.perfect_index_score,bench.judged_terms=caught,hits,perfect,judged; out=dict(name=name,index=index,loss=loss,bad=bad,tries=tries,country=bool(country),own=own and list(own)); scores=[]; said=[]
    with tempfile.TemporaryDirectory() as d:
        for f,t in (('i.csv',index),('l.csv',loss)): (pathlib.Path(d)/f).write_text(t,encoding='utf-8',newline='')
        argv=[f'{d}/i.csv','--bad',bad,'--tries',str(tries),*([f'--start={own[0]}',f'--full={own[1]}'] if own else []),*(['--loss',str(R/country[0]),'--region',country[1],'--crop',country[2]] if country else ['--loss',f'{d}/l.csv'])]
        for seed in seeds:
            seen['seed']=seed; text=io.StringIO()
            try:
                with contextlib.redirect_stdout(text): bench.run(argv)
            except ValueError as e: return {**out,'error':str(e)}
            except AssertionError: return {**out,'crash':'AssertionError'}   # the command stops without a sentence: a finding, web/LOG.md T1
            # How the loss was worked out from yields is kept as figures, not as sentences
            worked=re.search(r'(?s)\nLoss worked out from your yields\..*?has been taken out by this step\.\n',text.getvalue()); assert bool(worked)==('yields' in seen)
            if worked: text=io.StringIO(text.getvalue().replace(worked[0],'\n'))
            # The second result, without the drift, is a block of its own and is kept as one (web task T2c)
            found=re.search(r'(?ms)^With the drift over the years taken out$.*?(?:^$\n)',text.getvalue()); lines=(text.getvalue().replace(found[0],'') if found else text.getvalue()).splitlines()
            if found:
                b=found[0]; second=second or {'who':'index' if '  The index changes' in b else 'both' if '  Index and loss both' in b else 'loss' if '  The loss changes' in b else None,'says':[],
                    'left':'ownLevels' if 'Left out here' in b else 'nothing' if 'Nothing is left of the index' in b else 'failed' if 'cannot be worked out' in b else None}
                if second['left'] is None: scores2.append(seen['score2']); second['says']=sorted({*second['says'],*(v for k,v in SAYS.items() if '\n'+k in b)})
            scores.append(seen['score']); line=[l for l in lines if not FIGURES.match(l)]
            if line not in said: said.append(line)
    h,s=seen['hits'],seen['score']; used=[int(l[:6]) for l in lines if re.match(r'  \d{4}(?!:)',l)]; assert len(used)==len(seen['pay'])
    levels=None   # what the line "Payment levels, set by this tool" is made from: the lowest and highest start and full level over the years, and in how many years the two are equal
    if not own:
        v=(1 if bad=='high' else -1)*seen['terms']; levels=[float(q) for c in (v[:,0],v[:,1]) for q in (c.min(),c.max())]+[int((np.abs(v[:,1]-v[:,0])<=1e-8).sum())]
        same=[l for l in lines if l.startswith('  In ')]; assert (int(same[0].split()[1]) if same else 0)==levels[4]
    if second and second['left'] is None:
        h2=seen['hits2']; second.update(x=[float(v) for v in seen['x2']],loss=[float(v) for v in seen['loss2']],payments=[float(v) for v in seen['pay2']],worst=[int(y) for y,w in zip(used,seen['worst2']) if w],rib=scores2[0]['rib'],
            paid=h2['paid'],hits=h2['hits'],chance_hits=h2['chance'],random={k:[x[k] for x in scores2] for k in ('low','high','random_mean','random_95','random_p')})
    ends={k:[x[k] for x in scores] for k in ('low','high','random_mean','random_95','random_p')}
    return {**out,'years':used,'payments':[float(v) for v in seen['pay']],'ceiling':[float(v) for v in seen['ceiling']],'worst':[int(y) for y,w in zip(used,seen['worst']) if w],'rib':s['rib'],'perfect':seen['perfect'],'premium':float(seen['pay'].mean()),'levels':levels,
            'paid':h['paid'],'hits':h['hits'],'chance_hits':h['chance'],'money_outside':h['money_outside'],'dropped':[l.split(': ')[1] for l in lines if l.startswith('Dropped, ')],'random':ends,'said':said,'drift':second,'yields':yields_of(seen)}

def yearly_files():
    """Every file that tests/test_userdata.py writes, except daily ones: the tests run once with the reader watched, and what they leave on disk is added."""
    import pytest
    found=set(); lines=userdata._lines
    def watched(path):
        if os.path.isfile(path): found.add(pathlib.Path(path).read_bytes())
        return lines(path)
    with tempfile.TemporaryDirectory() as d:
        userdata._lines=watched
        try:
            with contextlib.redirect_stdout(io.StringIO()): code=pytest.main(['-q','-p','no:cacheprovider','--basetemp',d+'/t','-o','tmp_path_retention_policy=all',str(R/'tests/test_userdata.py')])
        finally: userdata._lines=lines
        assert code==0,code
        for f in pathlib.Path(d,'t').rglob('*'):
            if f.is_file() and f.suffix in ('.csv','.xlsx'): found.add(f.read_bytes())
    daily=re.compile(rb'(\xef\xbb\xbf)?\s*date\s*[,;]',re.I)
    return sorted(b for b in found if not daily.match(b) and not b.startswith(b'year,index,') and len(b)<20000)
# Odd files the tests do not have: quotes, line ends, spaces and spellings on which a copy in another language could differ
MORE=[t.encode() for t in ('year,value\n"2001","1.5"\n2002,"2"\n','year,value\n2001,"1,5"\n','year,value\n2001,"1\n2002,2\n','year,value\n2001,"1"2\n','year,value\r2001,1\r2002,2\r','year,value\n2001,1\x0c2002,2\n','year,value\n2001,1\u20282002,2\n',
    'year,value\n2001,\u00a01\u3000\n','year,value\n2001,\ufeff1\n','\ufeff\ufeffyear,value\n2001,1\n','year,value\n2001,+.5e1\n2002,5.\n2003,-0\n','year,value\n2001,1_0\n','year,value\n2001,0x10\n','year,value\n2001,Infinity\n','year,value\n2001,\u0661\n','year,value\n\u0662\u0660\u0660\u0661,1\n',
    'year,value\n2001,1,\n','year,value,\n2001,1,\n','year;value\n2001,1\n','year,value\n;\n','year,value\n2001,1\n\n \n2002,2','','\n','year,value','\nyear,value\n2001,1\n','YEAR,Value\n2001,1\n','year\tvalue\n2001\t1\n','year,value\n2001,1 000\n','year,value\n2001,-1e15\n2002,9.99e14\n',
    'year,value\n2300,1\n','year,value\n2101,1\n','year,value\n2700,1\n','year,value\n2701,1\n','year,value\n1799,1\n','year,value\n1800,1\n2100,2\n','year,value\n2001,abc\n2002\n','year;value\n2001;1.192\n2002;99\n','year;value\n2001;1.192\n2002;100\n2003;\n',
    'year,loss\n2001,abc\n2002\n','year,loss\n2001,\n2002,\n','year,loss\n2001,1\n','year,loss\n2001,1.0001\n','year,loss\n2001,100\n2002,100.0001\n','year,loss\n2001,-0.0\n2002,3\n','year,loss\n2001,12%\n','year,loss\n2001,5\n2001,abc\n','year;loss\n2001;1.192\n2002;100\n','year,loss\n2001,999\n','year,value\n2001,12.5%\n','year,value\n2001,-3 %\n','year,value\n2001,"1,234.5"\n','year,value\n2001,"1,234"\n')]+[b'year,value\n2001,\xe9\n','year,value\n2001,1\n'.encode('utf-16')]

# The same for files of yields
def yield_file(v,head='year,yield',start=1990): return (head+'\n'+''.join(f'{start+i}{";" if ";" in head else ","}{x}\n' for i,x in enumerate(v))).encode()
Y20=[2,2.1,1.4,2.2,2,2.3,2.1,1.9,2.4,2.2,1.1,2.5,2.3,2.4,2.6,2.2,2.5,2.7,1.8,2.6]
MORE+=[yield_file(Y20),yield_file(Y20[:14]),yield_file(Y20[:15]),yield_file(Y20[:14]+['','']),yield_file(Y20,'Year , YIELD'),yield_file(Y20,'\ufeffyear;yield'),yield_file([-1]+Y20),yield_file([-9]+Y20),yield_file([-999]+Y20),yield_file([999]+Y20),yield_file([99]+Y20),yield_file(['n/a']+Y20),yield_file([0]+Y20),
    yield_file([2]*20),yield_file([0]*12+[2]*8),yield_file([2]*8+[0]*12),yield_file([0]*20),yield_file(['1.192','1.250','900']*6,'year;yield'),yield_file([]),b'year,yield\n2001,1,2\n',b'year,yield\n2001,1\n2001,2\n',b'year,yield\n'+b''.join(b'%d,%d\n'%(y,3+y%4) for y in (*range(1801,1809),*range(2001,2009))),
    b'year,yields\n2001,1\n',b'year,yield (t/ha)\n2001,1\n']

def is_yields(path):
    try: return userdata.is_yields(path)
    except ValueError: return False

def both_readers(content):
    """What the reader for an index and the reader for a loss make of one file."""
    folder=os.getcwd()
    with tempfile.TemporaryDirectory() as d:
        os.chdir(d)
        try:
            pathlib.Path('file.csv').write_bytes(content); out={}
            yields=[('as_yields',lambda:userdata.read_yields('file.csv')[2])] if is_yields('file.csv') else []
            for key,read in (('as_index',lambda:userdata.read_rain('file.csv',yearly_only=True)[1]),('as_loss',lambda:userdata.read_loss('file.csv')),*yields):
                try: out[key]=[[int(y),None if v!=v else float(v)] for y,v in read().items()]
                except ValueError as e: out[key]=str(e)
        finally: os.chdir(folder)
    try: return {'text':content.decode('utf-8'),**out}
    except UnicodeDecodeError: return {'base64':base64.b64encode(content).decode(),**out}
def content_of(f): return f['text'].encode() if 'text' in f else base64.b64decode(f['base64'])

if __name__=='__main__':
    C=scored(); assert len({c[0] for c in C})==len(C)
    with ProcessPoolExecutor() as pool: results=list(pool.map(run,C,[SEEDS]*len(C)))
    files=[both_readers(b) for b in dict.fromkeys(yearly_files()+MORE)]
    OUT.write_text(json.dumps({'cases':results,'files':files},ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n',encoding='utf-8',newline='\n')
    print(len(results),'cases,',sum('error' in r for r in results),'of them refused,',sum('crash' in r for r in results),'crashed;',len(files),'files;',OUT.stat().st_size,'bytes')
