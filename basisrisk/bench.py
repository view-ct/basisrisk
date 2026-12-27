"""python -m basisrisk test INDEX.csv --bad low|high (--province NAME | --loss LOSS.csv) --tries N.
Any yearly index against the loss of a province or of an own loss file. Trigger 80th and exit 95th percentile, fixed."""
import math,pathlib
import numpy as np,pandas as pd
from scipy.stats import spearmanr
from .cli_parser import Parser
from .drift import block as drift_block,chance_words
from .score import (judged_payments,judged_terms,fixed_payments,ceiling_payments,score,worst_years,hit_score,
                    perfect_index_score,largest_addition,NO_GAIN,NO_SCORE)
from .userdata import (read_rain,read_loss,read_country_loss,is_country_loss,far_outside_warnings,
                       missing_loss_warnings,shares_warning,yields_warning,refuse_overwrite,
                       is_yields,read_yields)

DATA=pathlib.Path(__file__).parent/'data'
KEPT_BACK=('Other provinces are kept back by agreement, so that an index can still be tested on data nobody has tuned on. '
           'Their loss figures are public at the source; please do not tune on them.')

def province_loss(name):
    """(shipped name, loss in percent by year)."""
    d=pd.read_csv(DATA/'training_loss.csv')
    known={n.lower():n for n in d.province.unique()}
    if name.strip().lower() not in known:
        raise ValueError(f'unknown province "{name}". The ten are: {", ".join(known.values())}. '
                         f'For any other place, give a loss record of your own with --loss FILE. {KEPT_BACK}')
    n=known[name.strip().lower()]
    return n,d[d.province==n].set_index('year')['loss'].sort_index()

def both_follow_years(x,loss,years,limit=.3):
    """True if index (high = bad) and loss both rise or both fall with the calendar year: both rank correlations with
    the year are beyond the limit and have the same sign."""
    if np.ptp(x)==0 or np.ptp(loss)==0: return False
    a,b=(float(spearmanr(v,years)[0]) for v in (x,loss))
    return min(abs(a),abs(b))>limit and a*b>0

def _tries(text):
    if not (text.isascii() and text.isdigit()) or int(text)<1: raise ValueError('--tries must be a whole number of at least 1')
    return int(text)

def _level(text,name):
    """A payment level given by the user, as a number."""
    try: v=float(text) if text.isascii() and '_' not in text else math.nan
    except ValueError: v=math.nan
    if not math.isfinite(v): raise ValueError(f'{name} must be a plain number such as 100 or 0.35, not "{text}"')
    return v

def _own_levels(start,full,bad):
    """(start, full) as numbers, or None if neither is given."""
    if start is None and full is None: return None
    if start is None or full is None:
        raise ValueError('--start and --full are given together: the value where payment starts and the value where it is full')
    a,b=_level(start,'--start'),_level(full,'--full')
    if bad=='low' and b>a:
        raise ValueError(f'with --bad low the payment grows as the value falls, so --full ({b:g}) must not be above --start ({a:g})')
    if bad=='high' and b<a:
        raise ValueError(f'with --bad high the payment grows as the value rises, so --full ({b:g}) must not be below --start ({a:g})')
    return a,b

def _levels_text(x,bad,own,form):
    """One or two lines that name the payment levels in the unit of the index."""
    side='below' if bad=='low' else 'above'
    if own:
        a,b=own
        if a==b: return [f'Payment levels, given by you: pays in full at {a:g} or {side}, and nothing otherwise.']
        return [f'Payment levels, given by you: starts to pay {side} {a:g}, pays in full at {b:g} or {side}.']
    sign=1 if bad=='high' else -1
    v=sign*judged_terms(sign*x)
    def written(q):
        text=format(q,form)
        return text.lstrip('-') if float(text)==0 else text
    def about(c):
        a,b=(written(q) for q in (c.min(),c.max()))
        return f'about {a}' if a==b else f'about {a} to {b}'
    out=['Payment levels, set by this tool from the worst 20% and the worst 5% of the other years, so they differ a little '
         f'from year to year: starts to pay {side} {about(v[:,0])}, pays in full at {about(v[:,1])} or {side}.']
    same=int((np.abs(v[:,1]-v[:,0])<=1e-8).sum())
    if same: out.append(f'  In {same} of the {len(x)} years both levels are the same, because many years share one value; '
                        'payment there is all or nothing.')
    return out

def _yield_lines(yields,usual,loss):
    """How the loss was worked out from a yield file, one line each."""
    form='.2f' if yields.max()>=.1 else '.3g'
    return (['Loss worked out from your yields. It is an estimate, not a measured loss.',
             'Expected = what the other years around it suggest for that year (a slowly moving level, fitted without '
             'the year itself). Loss = how far the yield falls short of it.',
             f'{"year":>6}{"yield":>12}{"expected":>12}{"loss %":>10}']
            +[f'{y:>6}{yields[y]:>12{form}}{usual[y]:>12{form}}{loss[y]:>10.1f}' for y in yields.index]
            +['Compare it with what you remember. If yields jumped at one point (a new variety, irrigation, another way '
              'of counting), good years just before the jump can look like bad ones: in made-up records with a jump of '
              '40%, about a third of the worst years found were the wrong ones, against about one in ten without a jump.',
              'If your yield is per harvested area, fields that were given up are missing and the loss is too small. '
              'Yield per planted area is better.',
              'The slow change of the yields has been taken out by this step.'])

def run(argv):
    p=Parser(prog='python -m basisrisk test',description='Test a yearly index of your own against crop loss.')
    p.add_argument('index',help='CSV file year,value')
    p.add_argument('--bad',choices=('low','high'),required=True,help='are low or high values bad?')
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--province',help='one of the ten Thai provinces shipped with the package')
    g.add_argument('--loss',help='your own loss file, CSV year,loss in percent, or a yield file, CSV year,yield in any '
                   'one unit')
    p.add_argument('--region',help='region name or code, for a country file')
    p.add_argument('--crop',help='crop, for a country file')
    p.add_argument('--tries',required=True,help='how many versions of the index you looked at, this one included; '
                   'places, crops, first years, directions and pairs of payment levels count too')
    p.add_argument('--start',help='your own contract: the index value where payment starts, together with --full')
    p.add_argument('--full',help='your own contract: the index value where payment is full, together with --start')
    p.add_argument('--out',help='write the yearly table to this CSV file')
    a=p.parse_args(argv)
    tries=_tries(a.tries)
    own=_own_levels(a.start,a.full,a.bad)
    refuse_overwrite(a.out,a.index,a.loss)
    kind,values=read_rain(a.index,yearly_only=True)
    if kind=='daily':
        raise ValueError('this is a daily rain file, one number per year is needed: run "python -m basisrisk RAIN.csv '
                         '--yearly T.csv" and test T.csv. That takes the driest 30 days of July to October; --index and '
                         '--season choose another figure or other months, and each choice you try counts in --tries')
    name=country=yields=None
    if a.loss and is_country_loss(a.loss):
        *country,loss=read_country_loss(a.loss,a.region,a.crop)
    else:
        if a.province: name,loss=province_loss(a.province)
        elif is_yields(a.loss): yields,usual,loss=read_yields(a.loss)
        else: loss=read_loss(a.loss)
        if a.region is not None or a.crop is not None: raise ValueError('--region and --crop are only for a country file')
    every=set(values.index)|set(loss.index)
    values=values.dropna(); loss=loss.dropna()
    years=[int(y) for y in values.index if y in loss.index]
    T=len(years)
    if T<10: raise ValueError(f'only {T} years have both an index value and a loss, at least 10 are needed')
    if yields is not None:
        zero=[y for y in years if yields[y]==0]
        if zero:
            one=len(zero)==1
            raise ValueError(f'the {"yield" if one else "yields"} of {", ".join(map(str,zero))} {"is" if one else "are"} 0, '
                             'which counts as the loss of the whole crop, and the score cannot be worked out with such '
                             + ('a year. If no yield was recorded, leave the cell empty' if one else
                                'years. If no yields were recorded, leave the cells empty'))
    else:
        whole=[y for y in years if loss[y]==100]
        if whole:
            one=len(whole)==1
            raise ValueError(f'the {"loss" if one else "losses"} of {", ".join(map(str,whole))} {"is" if one else "are"} 100%, '
                             'which is the whole crop, and the score cannot be worked out with such '
                             + ('a year. If 100 stands for a missing value, leave the cell empty' if one else
                                'years. If 100 stands for a missing value, leave the cells empty'))
    x=values.loc[years].to_numpy(float); L=loss.loc[years].to_numpy(float)/100
    if np.ptp(x)==0: raise ValueError('the index has the same value in every year')
    if own: pay=fixed_payments(x,*own) if a.bad=='high' else fixed_payments(-x,-own[0],-own[1])
    else:
        try: pay=judged_payments(x if a.bad=='high' else -x)
        except AssertionError:   # the step between two equal levels is lost in rounding
            raise ValueError('the index values are too large and too many of them are the same: divide all of them by the '
                             'same number, such as 1000000') from None
    ceiling=ceiling_payments(L); worst=worst_years(L)
    try: s=score(pay,L,ceiling,extra=0 if tries==1 else 500000)
    except ValueError as e:
        if str(e)==NO_SCORE and yields is not None:
            raise ValueError('the score cannot be worked out: the loss worked out from your yields has no bad years to '
                             'insure, or is too large') from None
        if str(e)==NO_SCORE and not L.any():
            raise ValueError('the score cannot be worked out: none of the years used has a loss') from None
        if str(e)!=NO_GAIN: raise
        i=int(np.argmax(L))
        raise ValueError(f'{e}; the largest loss is {loss.loc[years[i]]:g}% in {years[i]}, if that is a code for a '
                         'missing value, leave the cell empty') from None
    h=hit_score(pay,worst)
    if a.out:
        more={} if yields is None else {'yield':yields.loc[years].to_numpy(float),
                                        'expected_yield':usual.loc[years].to_numpy(float)}
        pd.DataFrame({'year':years,'index':x,'loss_percent':100*L,'payment_percent':100*pay,
                      'worst':worst.astype(int),**more}).to_csv(a.out,index=False,lineterminator='\n')

    listed=lambda v:', '.join(str(int(y)) for y in sorted(v)) or 'none'
    place=(f'province {name}' if name else f'{", ".join(country)} (file {a.loss})' if country
           else f'your loss file {a.loss}' if yields is None
           else f'your yield file {a.loss}, loss worked out from it')
    print(f'Tested: index file {a.index}, {a.bad} values are bad, against {place}.')
    print(f'Years used: {T} ({years[0]} to {years[-1]})')
    print('Dropped, no index value: '+listed(every-set(values.index)))
    record=loss.sort_index(); bad=record.index[worst_years(record.to_numpy(float))]
    unjudged=len(set(bad)-set(values.index))
    if unjudged:
        print(f'  Not judged for that reason: {unjudged} of the {len(bad)} worst loss years of the whole record. '
              'The score can look better or worse without them.')
    print('Dropped, an index value but no loss: '+listed(set(values.index)-set(loss.index)))
    if T<30: print(f'Warning: only {T} years; with fewer than 30 the result is very uncertain.')
    if L[worst].min()==0:
        print(f'Warning: only {int((L>0).sum())} years have any loss, so some of the worst years counted here had none.')
    for w in far_outside_warnings(values.loc[years]): print(w)
    if yields is not None:
        for w in far_outside_warnings(yields,'yield'): print(w)
    elif not a.province:
        for w in missing_loss_warnings(loss.loc[years]): print(w)
        if not country and shares_warning(loss.loc[years]): print(shares_warning(loss.loc[years]))
        if not country and yields_warning(loss.loc[years]): print(yields_warning(loss.loc[years]))
    form='.2f' if np.abs(x).max()>=.1 else '.3g'
    if yields is not None: print('\n'+'\n'.join(_yield_lines(yields,usual,loss)))
    for l in _levels_text(x,a.bad,own,form): print(l)
    print()
    print(f'{"year":>6}{"index":>12}{"loss %":>10}{"payment %":>12}{"":>8}')
    for y,v,l,q,w in zip(years,x,L,pay,worst):
        print(f'{y:>6}{v:>12{form}}{100*l:>10.1f}{100*q:>12.1f}'+('   worst' if w else ''))
    print()
    if own and h['paid']==0:
        print('This contract never pays on these years: no value reaches the level where payment starts.')
    elif own and h['paid']==T:
        print('This contract pays in every year here, so its hits say nothing: every worst year is hit by itself.')
    elif h['paid']==0:
        print('This index never pays under these terms (often because too many years share the same worst value).')
    print(f'Paid in {h["paid"]} years. Hits: {h["hits"]} of the {int(worst.sum())} worst years; by chance {h["chance"]:.1f}.')
    print(f'Worst years without payment: {h["worst_unpaid"]}')
    print('Share of the money paid outside the worst years: '
          +('no payment' if h['money_outside'] is None else f'{100*h["money_outside"]:.0f}%'))
    print()
    interval=('no interval, too many resamples could not be scored' if s['low'] is None
              else f'95% interval {s["low"]:+.3f} to {s["high"]:+.3f}')
    print(f'Floor to ceiling (RIB): {s["rib"]:+.3f}, {interval}')
    print('  0 = as good as no insurance, at a premium without costs or profit')
    p_tries=None if s['random_p'] is None else 1-(1-s['random_p'])**tries
    if p_tries is None:
        print('  no comparison with random years, too many of them could not be scored')
    else:
        print(f'  the same payments in random years: mean {s["random_mean"]:+.3f}, 95th percentile {s["random_95"]:+.3f}')
        who='a useless index' if tries==1 else f'the best of {tries} useless indices'
        print(f'  chance that {who} scores this high: {chance_words(p_tries)}')
    print('  1 = pays on the '+("province's true loss" if name else "region's loss in the file" if country
                             else 'loss in your file' if yields is None
                             else 'loss worked out from your yields')+', but only the part above its worst-20% level, for the same premium')
    room=[largest_addition(v,L,ceiling) for v in (pay,ceiling)]
    percent=lambda v: 'less than 1%' if v<.01 else f'about {100*v:.0f}%'
    print('A real premium is higher, because it also pays for costs and profit. On these years the contract that scores 1 is '
          f'no longer better than no insurance once the premium is {percent(room[1])} above the average payment'
          +('.' if room[0] is None else f'; your index, once it is {percent(room[0])} above.'))
    low,high=s['low'],s['high']
    if high is not None and high<0: print('Worse than no insurance on these years.')
    elif low is None or low<=0: print('Not shown to be better than no insurance.')
    if p_tries is None or p_tries>0.05:
        print('Not clearly better than paying in random years'+('.' if tries==1 else f' after {tries} versions tried.'))
    trend=both_follow_years(x if a.bad=='high' else -x,L,years)
    if trend:
        print('Warning: the index and the loss both follow the calendar year here, so the score may only show that both '
              'changed over time. Any index that drifts the same way can score like this.')
    if low is not None and low>0 and p_tries is not None and p_tries<=0.05:
        if trend: print('Above both floors, but because of this shared trend this score alone says nothing about the index.')
        else: print('Above both floors on these years. That is a reason to test it on years or places nobody has looked at, '
                    'not proof. It counts only if the index was not fitted to these losses'
                    +(' and the payment levels were not chosen by looking at these years.' if own else '.')
                    +(f' And {unjudged} of the {len(bad)} worst loss years were not judged, because the index has no value '
                      'there.' if unjudged else ''))
    second=drift_block(x if a.bad=='high' else -x,L,years,tries,(s['rib'],p_tries),own,
                       yields is None)   # a loss from yields has no drift left
    if second:
        print()
        print('\n'.join(second))
    if own:
        print()
        print('This score shows whether the contract pays in the right years, not whether it pays enough: before scoring, '
              'all payments are scaled to an equal premium. As your contract really pays:')
        print(f'  average payment {100*pay.mean():.1f}% of the sum insured per year; in the {int(worst.sum())} worst years '
              f'{100*pay[worst].mean():.1f}%, where the average loss was {100*L[worst].mean():.1f}%')
        for i in sorted(np.flatnonzero(worst),key=lambda i:-L[i]):
            print(f'  {years[i]}: loss {100*L[i]:.1f}%, payment {100*pay[i]:.1f}%')
    print()
    print(f'Base premium: {100*pay.mean():.2f}% of the sum insured (mean payment, no loading)')
    print()
    print('Notes')
    print(f'- You stated {tries} version{"" if tries==1 else "s"} tried. The more versions are tried, the better the best '
          'one looks by luck.')
    print('- Places, crops, first years and both directions of --bad count as versions too, if you looked at them.')
    print('- An index whose weights or model were fitted to these losses cannot be judged here, whatever number is '
          'stated: test it on years that were not used for the fit.')
    print('- The chance figure treats the versions as independent tries and trusts the number you stated.')
    print('- The chance figure also treats the years as independent. If index and loss both drift slowly over the years, '
          'chance alone reaches such a score more often than stated.')
    if a.province:
        print('- These years have been seen before. A good score here proves nothing; a bad one is a reason to doubt the index.')
    else:
        print('- If the index was chosen or tuned on these same years, a good score here proves nothing. '
              'Test it on years or places it was not chosen on.')
    if own:
        print('- Payment levels chosen after looking at these years flatter the result. Every pair of levels you tried '
              'counts as a version in --tries.')
        print('- Payments use your levels in every year; the scaling to equal premium uses all years.')
    else:
        print('- Payments use terms from the other years; the scaling to equal premium uses all years.')
    perfect=perfect_index_score(L)
    if perfect is not None:
        print(f'- The loss itself, used as the index{" with levels set by this tool" if own else ""}, would score '
              f'{perfect:+.3f} here, not always 1, because the payment stops rising at the 95th percentile.')
    if pay.any():
        cover=100*ceiling.mean()/pay.mean()
        print(f'- The score is about a cover whose full payment is worth {cover:.1f}% of the crop: that makes its premium equal to '
              'that of the contract scoring 1. A larger or smaller cover can score very differently, and the score does not '
              'say whether the cover is large enough.')
    if low is not None:
        print('- The 95% interval shows how far the score moves when the same years are drawn again by lot. The score of new '
              'years falls outside it more often than 1 time in 20.')
    if p_tries is None or p_tries>.05 or low is None or low<=0:
        print('- With few bad years, even a useful index often cannot be told from luck.')
    print('- The score assumes a farmer with a relative risk aversion of 2, who minds one very bad year more than several '
          'small losses.')
    if country:
        print("- Loss is for the whole region and has many causes. A farmer's own risk of a wrong payment is larger and is not measured.")
        print('- Read the page beside the loss file first: source, licence, gaps.')
    if name:
        print("- Loss is for the whole province and has many causes. A farmer's own risk of a wrong payment is larger and is not measured.")
        print('- The loss data are for non-commercial use only (CC BY-NC, Office of Agricultural Economics).')
