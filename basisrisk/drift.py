"""The result once more with the slow drift over the years taken out of index and loss.
It is printed beside the first result and never replaces it. The limits 0.3 and 0.25 are our own choice."""
import numpy as np
from scipy.stats import spearmanr
from .score import score,judged_payments,worst_years,hit_score
from .trend import level

SAME=.25                       # two scores this close count as about the same

def chance_words(p): return 'less than 0.1%' if p<.001 else f'about {100*p:.1f}%'   # a chance is never 0

def follows(v,years,limit=.3):
    """True if the series rises or falls with the calendar year."""
    return bool(np.ptp(v)!=0 and abs(spearmanr(v,years)[0])>limit)

def without_drift(v,years):
    """The series with its slowly changing level replaced by the mean of that level."""
    usual=level(v,years)
    return v-usual+usual.mean()

def block(x,L,years,tries,first,own,loss_has_drift=True):
    """Lines to print, [] if there is nothing to say. x: index with high = bad. L: loss as a share. first: (score,
    chance after all tries) of the main result. own: payment levels given by the user, or None. loss_has_drift: False
    for a loss that was worked out from yields, which has no drift left."""
    x=np.asarray(x,float); L=np.asarray(L,float); years=np.asarray(years,float)
    index,loss=follows(x,years),loss_has_drift and follows(L,years)
    if not (index or loss): return []
    head='With the drift over the years taken out'
    if own is not None:
        return [head,'  Left out here: your payment levels hold for the real values, not for values with the drift removed.']
    who='The index changes' if not loss or not loss_has_drift else 'Index and loss both change' if index else 'The loss changes'
    what='index and loss' if loss_has_drift else 'the index; the loss from yields has none left'
    out=[head,f'  {who} slowly over the years here. For this second result a slowly moving level was taken out of {what}.']
    last=('  Taking the drift out can also remove something true, such as droughts that really become more frequent. The '
          'first result stays the main one, because insurance pays on real losses.')
    try:
        x2=without_drift(x,years)
        L2=np.clip(without_drift(L,years),0,1) if loss_has_drift else L
        if np.ptp(x2)<=1e-9*np.ptp(x):
            return out+['  Nothing is left of the index then: it only follows the years.',last]
        pay=judged_payments(x2)
        s=score(pay,L2,extra=0 if tries==1 else 500000)
        worst=worst_years(L2); h=hit_score(pay,worst)
    except (ValueError,AssertionError):
        return out+['  This second result cannot be worked out for this record.',last]
    p=None if s['random_p'] is None else 1-(1-s['random_p'])**tries
    interval=('no interval, too many resamples could not be scored' if s['low'] is None
              else f'95% interval {s["low"]:+.3f} to {s["high"]:+.3f}')
    who='a useless index' if tries==1 else f'the best of {tries} useless indices'
    out+=[f'  Paid in {h["paid"]} years. Hits: {h["hits"]} of the {int(worst.sum())} worst years; by chance {h["chance"]:.1f}.',
          f'  Floor to ceiling (RIB): {s["rib"]:+.3f}, {interval}',
          '  No comparison with random years, too many of them could not be scored' if p is None
          else f'  Chance that {who} scores this high: {chance_words(p)}']
    rib,before=first
    clear=lambda q: q is not None and q<=.05
    better='  Better without the drift. That is no praise and does not replace the first result.'
    if not clear(before) and not clear(p):
        says='  With or without the drift, the index is not clearly better than paying in random years.'
    elif not clear(p):
        says='  Good only while the drift is in: the index may just follow the years. Some useful indices end up here too.'
    elif not clear(before): says=better
    elif abs(s['rib']-rib)<=SAME: says='  About the same without the drift, so the drift alone does not explain the score.'
    elif s['rib']<rib: says='  Lower without the drift, so part of the score may come from the drift.'
    else: says=better
    return out+[says,last]
