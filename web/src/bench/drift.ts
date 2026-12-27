// The second result, with the slow drift over the years taken out of index and loss: basisrisk/drift.py. The Python package is the reference: change it first, then this copy.
import {afterTries, ceilingPayments, chance, correlation, gains, judgedPayments, mean, ranks, worstYears, type Exact} from './score.ts'
import {level} from './trend.ts'
import {Refused} from './words.ts'

const FOLLOWS = .3, SAME = .25
const same = (v: number[]) => v.every(w => w === v[0]), spread = (v: number[]) => Math.max(...v) - Math.min(...v)
/** The series rises or falls with the calendar year. */
export const follows = (v: number[], years: number[]) => !same(v) && Math.abs(correlation(ranks(v), ranks(years))) > FOLLOWS
const withoutDrift = (v: number[], years: number[]) => { const usual = level(v, years); if (!usual) return null; const m = mean(usual); return v.map((x, i) => x - usual[i] + m) }

/** What was found to change slowly. */
export type Who = 'index' | 'loss' | 'both'
export type Second = {who: Who, left: 'ownLevels' | 'nothing' | 'failed'} | ({who: Who, left: null, x: number[], paid: number, hits: number, worstCount: number, chanceHits: number, worst: boolean[]} & Pick<Exact, 'pay' | 'loss' | 'ceiling' | 'rib'>)
/** The second result without its random part; null if neither series follows the years. A loss worked out from yields has no drift left, so there only the index can have one. `x` is high = bad. Its random part is worked out like the first one's, with chance(). */
export function second({years, x, loss, own, yields}: Pick<Exact, 'years' | 'x' | 'loss' | 'own' | 'yields'>, bad: 'low' | 'high'): Second | null {
  const high = bad === 'high' ? x : x.map(v => -v), a = follows(high, years), b = !yields && follows(loss, years); if (!a && !b) return null
  const who = a && b ? 'both' : a ? 'index' : 'loss'; if (own) return {who, left: 'ownLevels'}
  const x2 = withoutDrift(high, years), l2 = yields ? loss : withoutDrift(loss, years)?.map(v => Math.min(1, Math.max(0, v))); if (!x2 || !l2) return {who, left: 'failed'}
  if (spread(x2) <= 1e-9 * spread(high)) return {who, left: 'nothing'}
  try {
    const pay = judgedPayments(x2), ceiling = ceilingPayments(l2), worst = worstYears(l2), [g, best] = gains(pay, l2, ceiling, years.map((_, i) => i)); if (!(best > 1e-12) || Number.isNaN(g)) return {who, left: 'failed'}
    const paid = pay.filter(v => v > 0).length, k = worst.filter(Boolean).length
    return {who, left: null, x: x2, loss: l2, pay, ceiling, worst, rib: g / best, paid, hits: pay.filter((v, i) => v > 0 && worst[i]).length, worstCount: k, chanceHits: paid * k / years.length}
  } catch (e) { if (e instanceof Refused) return {who, left: 'failed'}; throw e }
}
export type Compared = 'neither' | 'onlyDrift' | 'better' | 'same' | 'lower'
/** A chance figure of 5% or less after all versions tried. */
export const clear = (p: number | null) => p !== null && p <= .05
/** How the two results compare. `before` and `after`: chance of the first and of the second result after all versions tried. A better second result is no praise. */
export function compare(rib: number, before: number | null, second: number, after: number | null): Compared {
  return !clear(before) && !clear(after) ? 'neither' : !clear(after) ? 'onlyDrift' : !clear(before) ? 'better' : Math.abs(second - rib) <= SAME ? 'same' : second < rib ? 'lower' : 'better'
}
export const secondChance = (s: Second & {left: null}, tries: number, seed = 1) => { const c = chance(s, tries, seed); return {...c, afterTries: afterTries(c, tries)} }
