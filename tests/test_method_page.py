"""Plan P54: the figures on the method page agree with the result files, and its links work."""
import pathlib,re

ROOT=pathlib.Path(__file__).parents[1]
read=lambda name:(ROOT/name).read_text(encoding='utf-8')
PAGES={'METHOD.md':read('METHOD.md'),'METHOD_TH.md':read('METHOD_TH.md')}

def part_a(name):
    return read(name).split('\nA. ')[1].split('\nB. ')[0].splitlines()

def test_level_figures():
    rows=[m.groups() for l in part_a('results/level_choice.txt')
          if (m:=re.match(r'\s*[\d.]+\s+(10/3|30/10)\s+\S+\s+\S+\s+\d+\s+([\d.]+)\s+([\d.]+)\s*$',l))]
    assert len(rows)==8
    median=[float(r[1]) for r in rows]; high=[float(r[2]) for r in rows]
    assert (f'{min(median):.2f}',f'{max(median):.2f}')==('0.08','0.22')
    assert (f'{min(high):.2f}',f'{max(high):.2f}')==('0.24','0.54')

def ceiling():
    """(r, contract, risk) -> (median score, median diff)"""
    rows={}
    for l in part_a('results/ceiling_choice.txt'):
        m=re.match(r'\s*([\d.]+)\s+(70th|80th|90th|whole loss)\s+([123])\s+([+-][\d.]+)\s+[\d.]+\s+([\d.]+)\s+[\d.]+\s+\d+\s*$',l)
        if m: rows[m[1],m[2],m[3]]=(float(m[4]),float(m[5]))
    assert len(rows)==4*4*3
    return rows

R=('0.0','0.3','0.6','0.9')

def test_contract_and_risk_figures():
    rows=ceiling()
    near=[rows[r,c,'2'][1] for r in R for c in ('70th','90th')]
    assert (f'{min(near):.2f}',f'{max(near):.2f}')==('0.03','0.25')
    whole=[rows[r,'whole loss','2'][1] for r in R]
    assert (round(min(whole)),round(max(whole)))==(2,4)
    assert all(rows[r,'whole loss','2'][0]<rows[r,'80th','2'][0] for r in R)
    assert max(rows[r,'80th',a][1] for r in R for a in '13')<0.03

def test_the_loss_itself_scores_below_zero_against_the_whole_loss():
    found=re.findall(r'^loss itself\s+whole loss\s+2\s+([+-][\d.]+)',read('results/ceiling_choice.txt'),re.M)
    assert len(found)==1 and float(found[0])<0

def test_pages_state_the_figures():
    for name,text in PAGES.items():
        for figure in ('0.08','0.22','0.24','0.54','0.03','0.25'):
            assert re.search(rf'(?<![\d.]){re.escape(figure)}(?!\d)',text),(name,figure)

def test_links_and_headings():
    for name,text in PAGES.items():
        for link in re.findall(r'\]\(([^)\s]+)\)',text):
            if not link.startswith(('http://','https://')): assert (ROOT/link.split('#')[0]).is_file(),(name,link)
    count=[len(re.findall(r'^#+ ',t,re.M)) for t in PAGES.values()]
    assert count[0]==count[1]
    for guide,own,other in (('CONTRIBUTING.md','METHOD.md','METHOD_TH.md'),('CONTRIBUTING_TH.md','METHOD_TH.md','METHOD.md')):
        links=re.findall(r'\]\(([^)\s]+)\)',read(guide))
        assert own in links and other not in links

def test_drift_and_yield_figures():
    """Plan P61: the part on drift and yields states what the two trials found."""
    found={(int(m[1]),m[2]):float(m[3]) for l in read('results/yield_level.txt').splitlines()
           if (m:=re.match(r'\s*(44|30) (flat|rise|jump|curve)\s+chosen\s+\d+\s+\d+\s+\S+\s+\S+\s+([\d.]+)',l))}
    assert len(found)==8
    span=lambda T: [f'{f(found[T,c] for c in ("flat","rise","curve")):.2f}' for f in (min,max)]
    jump=[f'{found[T,"jump"]:.2f}' for T in (44,30)]
    luck={}
    for l in read('results/trend_trial.txt').splitlines():
        c=l.split()
        if len(c)>9 and c[0] in ('44','30') and c[1:4]==['B','drifting','noise'] and c[4] in ('before','after'):
            luck.setdefault(c[4],[]).append(round(100*float(c[9])))
    before,after=([min(luck[k]),max(luck[k])] for k in ('before','after'))
    assert (span(44),span(30),jump,before,after)==(['0.90','0.92'],['0.88','0.90'],['0.68','0.67'],[13,16],[4,5])
    for name,to,both in (('METHOD.md','to','and'),('METHOD_TH.md','ถึง','และ')):
        part=PAGES[name].split('\n## ')[-2]
        for words in (f' {to} '.join(span(44)),f' {to} '.join(span(30)),f' {both} '.join(jump),
                      f'{before[0]} {to} {before[1]}%',f'{after[0]} {to} {after[1]}%','0.3','0.25','15',
                      'results/yield_level.txt','results/trend_trial.txt','48467'):
            assert words in part,(name,words)
