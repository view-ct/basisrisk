"""Writes my_rain.csv, my_loss.csv (seed 0) and my_index.csv (seed 2026). Made-up numbers: they show the file formats and
say nothing about rain."""
import datetime as dt,pathlib,sys
import numpy as np

def main(folder):
    rng=np.random.default_rng(0); rain=['date,mm']; loss=['year,loss']
    for y in range(1985,2025):
        day=dt.date(y,7,1)
        while day<=dt.date(y,10,31):
            mm=f'{rng.gamma(0.8,15.0):.2f}' if rng.random()<0.4 else '0.00'
            if not (y==1997 and day.month==8 and 11<=day.day<=20):   # ten days are absent
                if day==dt.date(2003,9,15): mm=''                    # one empty field
                rain.append(f'{day.isoformat()},{mm}')
            day+=dt.timedelta(1)
        loss.append(f'{y},{rng.uniform(0,40):.1f}')
    for name,lines in (('my_rain.csv',rain),('my_loss.csv',loss)):
        (pathlib.Path(folder)/name).write_bytes(('\n'.join(lines)+'\n').encode())
    values=np.random.default_rng(2026).gamma(4.0,50.0,44)
    index=['year,value']+[f'{y},{v:.2f}' for y,v in zip(range(1981,2025),values)]
    (pathlib.Path(folder)/'my_index.csv').write_bytes(('\n'.join(index)+'\n').encode())

if __name__=='__main__': main(sys.argv[1] if len(sys.argv)>1 else pathlib.Path(__file__).parent)
