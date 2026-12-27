"""python -m basisrisk RAIN.csv [--loss LOSS.csv] ...."""
import argparse,calendar,csv,os,re,sys
import pandas as pd
from .cli_parser import Parser as _Parser
from .userdata import (read_rain,read_loss,season_index,run_contract,far_outside_warnings,
                       missing_loss_warnings,shares_warning,yields_warning,refuse_overwrite)

def _run(argv):
    argv=sys.argv[1:] if argv is None else list(argv)
    if argv[:1]==['test']:
        from .bench import run
        return run(argv[1:])
    p=_Parser(prog='python -m basisrisk',description='Index, terms, payments and premium from your own rainfall file.',
              epilog='To test an index of your own against loss: python -m basisrisk test --help',
              formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('rain',help='CSV file: date,mm with one row per day, or year,value with one row per year')
    p.add_argument('--loss',help='your own loss file, CSV year,loss in percent')
    p.add_argument('--index',choices=('total','driest30','run'),
                   help='daily file only, the figure taken from each season: total = all rain in mm; driest30 = rain in the '
                        'driest 30 days in a row, in mm (this is used if you choose nothing); run = longest dry spell, counted '
                        'in 5-day periods with less than 10 mm')
    p.add_argument('--season',help='daily file only: first and last month, such as 5-9. Without it 7-10, July to October, '
                   'the rice season in Thailand')
    p.add_argument('--pay-share',type=float,default=20,help='the contract pays in about this percentage of the years, 5 to 50 '
                   '(20 if you choose nothing)')
    p.add_argument('--dry-is',choices=('low','high'),help='yearly file only: are low or high values the dry ones? (low if you '
                   'choose nothing)')
    p.add_argument('--out',help='write the table of years, index and payments to this CSV file')
    p.add_argument('--yearly',help='daily file only: write one number per year to this CSV file, ready for "python -m basisrisk '
                   'test"')
    a=p.parse_args(argv)
    refuse_overwrite(a.out,a.rain,a.loss); refuse_overwrite(a.yearly,a.rain,a.loss,option='--yearly')
    kind,series=read_rain(a.rain)
    if kind=='daily':
        if a.dry_is: raise ValueError('--dry-is is only for a yearly file')
        index=a.index or 'driest30'
        season=re.fullmatch(r'([0-9]{1,2})-([0-9]{1,2})',a.season or '7-10')
        if not season: raise ValueError('--season must look like 7-10')
        values,missing=season_index(series,index,int(season[1]),int(season[2]))
        dry_is='high' if index=='run' else 'low'
        unit='5-day periods' if index=='run' else 'mm'
        what=f'Index {index}, months {int(season[1])}-{int(season[2])}'
        gaps=[f'{y} ({n} day{"s" if n>1 else ""})' for y,n in missing]
        with_value={d.month for d in series.dropna().index}
        empty=[calendar.month_name[m] for m in range(int(season[1]),int(season[2])+1) if m not in with_value]
    else:
        if a.index or a.season: raise ValueError('--index and --season are only for a daily file')
        if a.yearly: raise ValueError('--yearly is only for a daily file, this one has one number per year already')
        values=series.dropna(); dry_is=a.dry_is or 'low'; unit='units of the file'
        what=f'Yearly values, {dry_is} is dry'
        gaps=[str(y) for y in range(series.index.min(),series.index.max()+1) if y not in values.index] if len(series) else []
    loss=read_loss(a.loss) if a.loss else None
    r=run_contract(values,dry_is,a.pay_share,loss)
    pay=r['payments']
    table=pd.DataFrame({'year':r['values'].index,'index':r['values'].to_numpy(),
                        'payment_percent':float('nan') if pay is None else 100*pay.to_numpy()})
    if a.out: table.to_csv(a.out,index=False,float_format='%.2f')
    if a.yearly:
        every=values.reindex(sorted({*values.index,*(y for y,_ in missing)}))
        pd.DataFrame({'year':every.index,'value':every.to_numpy()}).to_csv(a.yearly,index=False,float_format='%.2f')
    print(what)
    if a.yearly:
        n=r['years']
        if n>=10:
            print(f'One number per year is in {a.yearly}, {dry_is} values are bad. To test it against crop loss: '
                  f'python -m basisrisk test {a.yearly} --bad {dry_is} --loss LOSS.csv --tries N')
        else:
            have='but no year has one' if not n else f'but only {n} year{"s have" if n>1 else " has"} one'
            print(f'The yearly numbers are in {a.yearly}, {have}, and the test needs at least 10.')
    print(f'Usable years: {r["years"]}')
    print('Missing seasons: '+(', '.join(gaps) or 'none'))
    if kind=='daily' and gaps:
        print('A season is left out when even one of its days has no rain value, because a missing day is not a dry day. '
              'If your file lists only the days with rain, add the dry days with 0.')
    if kind=='daily' and empty:
        months=' and '.join([', '.join(empty[:-1]),empty[-1]]) if len(empty)>1 else empty[0]
        print(f'The file has no rain values for {months} in any year. Choose the months with --season.')
    if kind=='yearly':
        for w in far_outside_warnings(values): print(w)
    if pay is not None:
        print(f'Payment starts at {r["trigger"]:.2f} and is full at {r["exit"]:.2f} ({unit})')
    print(f'{"year":>6}{"index":>12}{"payment %":>12}')
    for y,v,q in table.itertuples(index=False):
        print(f'{y:>6}{v:>12.2f}'+(f'{q:>12.1f}' if q==q else f'{"-":>12}'))
    if pay is not None:
        print(f'Burn cost: {100*r["burn_cost"]:.2f}% of the sum insured')
        print(f'Premium: {100*r["premium"]:.2f}% of the sum insured')
    for w in r['warnings']: print('Warning: '+w)
    print(r['note'])
    c=r['comparison']
    if c:
        used=loss[loss.index.isin(r['payments'].index)]
        for w in missing_loss_warnings(used): print(w)
        if shares_warning(used): print(shares_warning(used))
        if yields_warning(used): print(yields_warning(used))
        print(f'Against loss, {c["years"]} years: paid {c["paid"]}, hits {c["hit"]} of the {c["worst"]} worst years, '
              f'worst years not paid {c["worst_not_paid"]}, hits expected by chance {c["chance_hit"]:.1f}')

def main(argv=None):
    for stream in (sys.stdout,sys.stderr):   # a console that lacks a letter of a name prints ? instead of stopping
        if hasattr(stream,'reconfigure'): stream.reconfigure(errors='replace')
    try:
        _run(argv); sys.stdout.flush()
    except BrokenPipeError:   # the reader, such as head, has closed the output
        os.dup2(os.open(os.devnull,os.O_WRONLY),sys.stdout.fileno()); return 1
    except (ValueError,OSError,csv.Error) as e:
        print('error: '+' '.join(str(e).split()),file=sys.stderr); return 2
    return 0

if __name__=='__main__': sys.exit(main())
