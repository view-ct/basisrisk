"""data_raw/README.md says what the files are (plan P52). The loss file: only its column `year` is read."""
import pathlib,re,subprocess,sys
import numpy as np,pandas as pd
R=pathlib.Path(__file__).parents[1]; D=R/'data_raw'
TEXT=(D/'README.md').read_text(encoding='utf8')

def row(name):
    lines=[l for l in TEXT.splitlines() if l.startswith(f'| `{name}` |')]
    assert len(lines)==1,name
    return [c.strip() for c in lines[0].strip('|').split('|')]

def test_rain_rows_match_the_files():
    for folder,pattern in (('chirps_v3_pentad','*.npy'),('chirps_v3_wide','*.npz'),('nasa_power','*.npz'),('era5_land_pentad','*.npz')):
        files=sorted((D/folder).glob(pattern)); cells=row(folder)
        assert len(cells)==8 and int(cells[1].split()[0])==len(files),folder
        found=set()
        for f in files:
            if pattern=='*.npy': a=np.load(f); found.add(((None,a.shape,a.dtype.name),))
            else:
                with np.load(f) as z: found.add(tuple((k,z[k].shape,z[k].dtype.name) for k in z.files))
        assert len(found)==1,folder
        said=re.findall(r'(?:`(\w+)`|unnamed array per file,) (\([\d, ]+\)) (\w+?\d+)',cells[2])
        assert {(n or None,s,t) for n,s,t in said}=={(n,str(s),t) for n,s,t in found.pop()},folder

def test_lines_and_years():
    assert len(TEXT.splitlines())<=60
    for f,period in (('wet_rice_product.csv','1981-2024'),('wet_rice_plant_month.csv','1992-2025')):
        y=pd.read_csv(D/f,encoding='utf-8-sig',usecols=['year'])['year']-543
        assert f'{y.min()}-{y.max()}' == period and period in row(f)[5]

def test_example_and_a_second_way():
    code=re.findall(r'```python\n(.*?)```',TEXT,re.S)
    assert len(code)==1 and len(code[0].splitlines())<=8
    run=subprocess.run([sys.executable,'-c',code[0]],cwd=R,capture_output=True,text=True,check=True)
    mm=int(run.stdout.split()[0])
    with np.load(D/'era5_land_pentad/era5land_2011.npz') as z: v=z['v'].astype(np.int64)
    land=v[0]!=65535
    assert 300<mm<3000 and mm==round(float((v[12:36][:,land].sum(axis=0)/50).mean()))
