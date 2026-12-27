"""Plan P08: numbers in REPORT.md equal the result files."""
import re,pathlib,numpy as np,pandas as pd
R=pathlib.Path(__file__).parents[1]
def read(p): return (R/p).read_text(encoding='utf8')
REPORT=read('REPORT.md')

def has(s): assert s in REPORT,s

def test_nine_provinces():
    main=read('results/train_chirps.txt').split('MAIN (years 44)')[1].split('rho by province')[0]
    q={m[0]:(float(m[1]),float(m[2])) for m in re.findall(r'(I\d)_\S+\s+mean rho ([+-][\d.]+)\s+p [\d.]+\s+adj ([\d.]+)',main)}
    for k in ('I2','I5'): has(f'{k} {q[k][0]:.2f} (adjusted p {q[k][1]:.3f})')
    has(f'I3 fails (adjusted p {q["I3"][1]:.3f})'); has(f'Total rain has a correlation of {q["I1"][0]:.2f}')
    line=re.search(r'circular shifts \([^)]*\): adjusted p (\{.*\})',read('results/train_chirps_review.txt')).group(1)
    c={k:float(v) for k,v in re.findall(r"'(I\d)': ([\d.]+)",line)}
    has(f'With circular shifts the adjusted p are {c["I2"]:.2f} and {c["I5"]:.2f}, so neither passes.')

def test_wet_years():
    s=read('results/wet_dry.txt')
    T=float(re.search(r'wet only - neither\) = \+([\d.]+)',s).group(1))
    p,pc=map(float,re.search(r'permutations = ([\d.]+); 43 circular shifts p = ([\d.]+)',s).groups())
    has(f'T = +{T:.1f} ranks, p {p:.3f} by permutation and {pc:.3f} by circular shifts')
    row={g:re.search(r'^%s\s+\d+\s+([\d.]+)\s+[\d.]+\s+(\d+)'%g,s,re.M).groups() for g in ('dry only','wet only','both','neither')}
    has(f'Mean loss was {float(row["wet only"][0]):.1f}% against {float(row["neither"][0]):.1f}%')
    worst=sum(int(w) for _,w in row.values())
    has(f'Of the {worst} worst province-years, {row["neither"][1]} are in neither group')

def test_contract_tables():
    s=read('results/contract_training.txt')
    block=s.split('damaged = 9 worst loss years')[1].split('damaged =')[0]
    T=pd.read_csv(R/'results/contract_training.csv'); T=T[T.terms=='loyo']
    names={'A':'CHIRPS, own terms','B':'POWER, own terms','C':'POWER, CHIRPS terms','D':'POWER scaled, CHIRPS terms'}
    for k in ('I1','I2'):
        cells=[]
        for c in 'ABCD':
            f=re.search(r'^\s*%s\s+%s\s+loyo\s+(\d+)\s+\d+\s+(\d+)\s+\d+\s+\d+\s+([\d.]+)'%(k,c),block,re.M).groups()
            has(f'| {k} | {c} | {names[c]} | {f[0]} | {f[1]} | {f[2]} |')
            if c!='A':
                get=lambda case:T[(T['index']==k)&(T.case==case)].set_index('province').premium
                d=get(c)-get('A'); cells.append(f'{np.median(d):+.3f} ({d.min():+.3f} to {d.max():+.3f})')
        has(f'| {k} | '+' | '.join(cells)+' |')

def test_wording_and_figures():
    for bad in ('drought loss','flood loss','proves'): assert bad not in REPORT.lower(),bad
    for f in ('fig1_rho.png','fig2_groups.png','fig3_premium.png'): assert (R/'results'/f).exists()
    assert len(REPORT.split())<=2950

def test_three_datasets():
    s=read('results/contract_final_training.txt')
    block=s.split('damaged = 9 worst known loss years ==')[1].split('== Pooled')[0]
    prem={(a,b):c for a,b,c in re.findall(r'^(I\d) (\w): ([\d.]+)$',s,re.M)}
    names={'A':'CHIRPS, own terms','E':'ERA5-Land, own terms','F':'ERA5-Land, CHIRPS terms',
           'G':'ERA5-Land scaled, CHIRPS terms','H':'CHIRPS, dry-and-wet cover'}
    for k,cases in (('I1','AEFG'),('I2','AEFGH')):
        for c in cases:
            f=re.search(r'^\s*%s\s+%s\s+\d+\s+(\d+)\s+\d+\s+(\d+)\s+\d+\s+\d+\s+([\d.]+)\s+([\d.]+)'%(k,c),block,re.M).groups()
            has(f'| {k} | {c} | {names[c]} | {f[0]} | {f[1]} | {f[2]} | {f[3]} | {prem[k,c]} |')
    boot=s.split('(payouts fixed) ==')[1].split('damaged = loss above')[0]
    iv={(k,c):v for k,c,*v in re.findall(r'(I\d) (\w)-A: hits ([+-]\d+) \(([^)]*)\); money share ([+-][\d.]+) \(([^)]*)\)',boot)}
    e1,e2,h=iv['I1','E'],iv['I2','E'],iv['I2','H']
    has(f'(I1 {e1[0]}, {e1[1]}, I2 {e2[0]}, {e2[1]})')
    has(f'hits {h[0]}, {h[1]}, money share {h[2]}, {h[3]}.')
    r3=lambda k,c:f'{float(prem[k,c]):.3f}'
    has(f'from {r3("I1","A")} to {r3("I1","F")} for I1 and from {r3("I2","A")} to {r3("I2","F")} for I2')
    has(f'brought I1 closer ({r3("I1","G")}) but not I2 ({r3("I2","G")})')
    assert r3('I2','H')==r3('I2','A'); has(f'({r3("I2","A")} each)')

def heldout_block():
    return REPORT.split('## Held-out provinces')[1].split('## Contracts with three datasets')[0]

def test_heldout_section():
    """Plan P12: tables, p-values and verdicts rebuilt from the held-out result files."""
    H=heldout_block(); s=read('results/heldout_test.txt'); t=read('results/contract_final_heldout.txt')
    V=dict(re.findall(r'^(I2|I5|wet years): (.+?)\s*$',s.split('Frozen verdicts')[1],re.M))
    for k,name in (('I2','I2_driest30d'),('I5','I5_dry_run_Oct(-)')):
        m,p,c=re.search(r'^%s\s+mean rho ([+-][\d.]+)\s+permutation p [\d.]+ adj ([\d.]+)\s+circular p [\d.]+ adj ([\d.]+)'%re.escape(name),s,re.M).groups()
        assert f'| {k} | mean rho {m} | {p} | {c} | {V[k]} |' in H
    T,p,c=re.search(r'^T = ([+-][\d.]+)\s+permutation p ([\d.]+)\s+circular p ([\d.]+)',s,re.M).groups()
    assert f'| Very wet years | T {T} | {p} | {c} | {V["wet years"]} |' in H
    assert f'I2 alone was {V["I2"]}.' in H and 'not confirmed for both indices' in H
    block=t.split('damaged = 9 worst known loss years ==')[1].split('== Pooled')[0]
    prem={(a,b):v for a,b,v in re.findall(r'^(I\d) (\w): ([\d.]+)$',t,re.M)}
    rows=[l for l in H.splitlines() if re.match(r'\| I[12] \| [A-H] \|',l)]
    want=[(k,c) for k,cs in (('I1','ABCDEFG'),('I2','ABCDEFGH')) for c in cs]
    assert len(rows)==len(want)
    for l,(k,c) in zip(rows,want):
        f=re.search(r'^\s*%s\s+%s\s+\d+\s+(\d+)\s+\d+\s+(\d+)\s+\d+\s+\d+\s+([\d.]+)\s+([\d.]+)'%(k,c),block,re.M).groups()
        cells=[x.strip() for x in l.strip('|').split('|')]
        assert cells[:2]==[k,c] and cells[3:]==[*f,prem[k,c]]
    boot=t.split('damaged = 9 worst known loss years\n')[1].split('damaged = loss above')[0]
    for k in ('I1','I2'):
        d=re.findall(r'%s (\w)-A: hits ([+-]\d+) \(([^)]*)\)'%k,boot)
        assert f'- {k}, hits minus those of A (95% interval): '+'; '.join(f'{c} {v} ({i})' for c,v,i in d)+'.' in H

def test_heldout_chance_paragraph():
    """Plan P12 item 7: its numbers rebuilt from the two contract_final text files."""
    def get(path,k,c):
        b=read(path).split('damaged = 9 worst known loss years ==')[1].split('== Pooled')[0].split('== Mean')[0]
        f=re.search(r'^\s*%s\s+%s\s+\d+\s+\d+\s+\d+\s+(\d+)\s+\d+\s+\d+\s+([\d.]+)'%(k,c),b,re.M).groups()
        return f
    h='results/contract_final_heldout.txt'; parts={}
    for k in ('I2','I1'):
        v=[get(h,k,c) for c in 'ABE']
        parts[k]=[f'{a[0]}, {b[0]} and {c[0]}' if i==0 else f'{a[1]}, {b[1]} and {c[1]}' for i in (0,1) for a,b,c in [v]]
    has(f'for I2 {parts["I2"][0]} hits against {parts["I2"][1]} by chance (CHIRPS, POWER, ERA5-Land), for I1 {parts["I1"][0]} against {parts["I1"][1]}.')
    tr=get('results/contract_final_training.txt','I2','A')
    has(f'On the training provinces I2 with CHIRPS had {tr[0]} against {tr[1]}.')

def test_published_terms_section():
    """Plan P19: the table and the counts rebuilt from results/published_terms.txt."""
    H=REPORT.split('## Terms set by others')[1].split('## Prior work')[0]
    s=read('results/published_terms.txt')
    for k,name in (('CHIRPS','CHIRPS'),('POWER','NASA POWER'),('ERA5-Land','ERA5-Land')):
        a,b,c,paid,lo,hi=re.search(r'^%s: July below 100 mm (\d+), Aug-Sep below 220 mm (\d+), Aug-Sep 220 to below 320 mm (\d+); paid in (\d+) years; mean payment [\d.]+ \(95%% interval ([\d.]+) to ([\d.]+)\)'%k,s,re.M).groups()
        # mean from the counts: the file's four decimals would be rounded twice
        mean=100*(.10*int(a)+.40*int(b)+.15*int(c))/44
        hit,chance=re.search(r'^Khon Kaen, %s: paid %s, hits (\d+), expected by chance ([\d.]+)'%(k,paid),s,re.M).groups()
        assert f'| {name} | {paid} | {mean:.1f}% ({100*float(lo):.1f} to {100*float(hi):.1f}) | {hit} | {chance} |' in H
    n=re.search(r'^Years that differ: (\d+) of 44',s,re.M).group(1)
    assert f'In {n} of 44 years' in H
    a,b,c=re.search(r'paid by all three (\d+), by exactly two (\d+), by exactly one (\d+)',s).groups()
    assert f'all three datasets paid in {a} province-years, exactly two in {b} and exactly one in {c}.' in H
