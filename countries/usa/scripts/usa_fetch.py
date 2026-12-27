"""Download the RMA cause-of-loss and Summary of Business zips, 1989-2025, no login. About 230 MB, kept outside git.
Run: python countries/usa/scripts/usa_fetch.py FOLDER [first last]"""
import sys,time,urllib.request,zipfile
from pathlib import Path
BASE='https://pubfs-rma.fpac.usda.gov/pub/Web_Data_Files/Summary_of_Business/'
FILES={'colsom':'cause_of_loss/colsom_{}.zip','sobcov':'state_county_crop/sobcov_{}.zip'}

def get(url,out):
    part=out.with_suffix('.part')
    for n in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'python'}),timeout=90) as r: part.write_bytes(r.read())
            if zipfile.ZipFile(part).testzip(): raise OSError('damaged zip')
            part.replace(out); return
        except (OSError,zipfile.BadZipFile) as e: err=e; time.sleep(4*(n+1))
    raise RuntimeError(f'{url}: {err!r}')

if __name__=='__main__':
    if len(sys.argv) not in (2,4): sys.exit(__doc__)
    folder=Path(sys.argv[1]); folder.mkdir(parents=True,exist_ok=True)
    a,b=map(int,sys.argv[2:]) if len(sys.argv)==4 else (1989,2025)
    for y in range(a,b+1):
        for name,path in FILES.items():
            out=folder/f'{name}_{y}.zip'
            if not out.exists(): get(BASE+path.format(y),out); time.sleep(.5)
    print(len(list(folder.glob('*.zip'))),'zips in',folder)
